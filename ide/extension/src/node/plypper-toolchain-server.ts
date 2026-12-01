import { ChildProcessWithoutNullStreams, execFile, spawn } from 'node:child_process';
import { basename, dirname, extname } from 'node:path';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';
import { FileUri } from '@theia/core/lib/common/file-uri.js';
import { BuildDiagnostic, BuildResult, ClipperPointer, ClipperScreen, ClipperTextMode, PlypperToolchain, PlypperToolchainClient, RunResult, clipperTextModes, projectFileName } from '../common/plypper-toolchain.js';
import { plypperCommand } from './plypper-command.js';

interface CliDiagnostic extends Omit<BuildDiagnostic, 'uri'> {
    readonly file: string | null;
}

interface RunningProgram {
    readonly child: ChildProcessWithoutNullStreams;
    stopTimer?: NodeJS.Timeout;
}

export class PlypperToolchainServer implements PlypperToolchain {
    private running?: RunningProgram;

    constructor(private readonly client: PlypperToolchainClient) {}

    async build(projectUri: string): Promise<BuildResult> {
        const { exitCode, stderr } = await this.execute(projectUri, 'compile', ['--diagnostics-format', 'json']);
        let diagnostics: CliDiagnostic[];
        try {
            diagnostics = JSON.parse(stderr) as CliDiagnostic[];
            if (!Array.isArray(diagnostics)) {
                throw new Error('expected a JSON array');
            }
        } catch {
            throw new Error(`Plypper did not return JSON diagnostics. ${stderr.trim() || `Exit status ${exitCode}.`}`);
        }
        return {
            exitCode,
            diagnostics: diagnostics.map(({ file, ...diagnostic }) => ({
                ...diagnostic,
                uri: file === null ? null : FileUri.create(file).toString(),
            })),
        };
    }

    async run(projectUri: string): Promise<RunResult> {
        if (this.running) {
            throw new Error('A Clipper program is already running.');
        }
        const { executable, args, cwd } = this.invocation(projectUri, 'run', ['--text-panel']);
        const child = spawn(executable, args, { cwd, windowsHide: true });
        const running: RunningProgram = { child };
        this.running = running;

        return new Promise((resolve, reject) => {
            let stderr = '';
            let failure: Error | undefined;
            const output = createInterface({ input: child.stdout, crlfDelay: Infinity });
            child.stderr.setEncoding('utf8').on('data', (chunk: string) => {
                stderr = (stderr + chunk).slice(-65536);
            });
            // An input event can arrive just as the program closes the pipe.
            child.stdin.on('error', () => undefined);
            child.on('error', (error: NodeJS.ErrnoException) => {
                failure = this.commandError(error.code, error.message);
            });
            output.on('line', line => {
                if (failure) {
                    return;
                }
                try {
                    const screen = JSON.parse(line) as ClipperScreen;
                    if (!Array.isArray(screen?.lines) || typeof screen.attributes !== 'string' || !Array.isArray(screen.palette)) {
                        throw new Error('invalid frame');
                    }
                    void this.client.onScreen(screen).catch(() => this.stop());
                } catch {
                    failure = new Error('Plypper returned an invalid text screen.');
                    void this.stop();
                }
            });
            child.once('close', (code, signal) => {
                output.close();
                clearTimeout(running.stopTimer);
                this.running = undefined;
                if (failure) {
                    reject(failure);
                } else {
                    const stopped = running.stopTimer !== undefined;
                    resolve({ exitCode: code ?? 1, stderr: stderr || (signal && !stopped ? `Plypper ended with ${signal}.` : ''), stopped });
                }
            });
        });
    }

    async notifyKey(key: string): Promise<void> {
        if (this.running && !this.running.stopTimer && typeof key === 'string' && key.length <= 16) {
            this.running.child.stdin.write(JSON.stringify(key) + '\n');
        }
    }

    async notifyPointer(pointer: ClipperPointer): Promise<void> {
        if (this.running && !this.running.stopTimer && pointer
            && [pointer.x, pointer.y, pointer.buttons].every(Number.isInteger)) {
            this.running.child.stdin.write(JSON.stringify({ pointer }) + '\n');
        }
    }

    async setTextMode(mode: ClipperTextMode): Promise<void> {
        if (this.running && !this.running.stopTimer && clipperTextModes.includes(mode)) {
            this.running.child.stdin.write(JSON.stringify({ textMode: mode }) + '\n');
        }
    }

    async stop(): Promise<void> {
        const running = this.running;
        if (running && !running.stopTimer) {
            // EOF lets the Runtime unwind and close its files while waiting for a key.
            running.child.stdin.end();
            running.stopTimer = setTimeout(() => running.child.kill(), 1500);
            running.stopTimer.unref();
        }
    }

    private invocation(projectUri: string, command: 'compile' | 'run', options: string[]) {
        const target = fileURLToPath(projectUri);
        const extension = extname(target).toLowerCase();
        const option = extension === '.clp' ? '--clp'
            : extension === '.ply' && command === 'run' ? '--artifact'
            : basename(target) === projectFileName ? '--project' : undefined;
        if (!option) {
            throw new Error(command === 'run' ? `Expected ${projectFileName}, a .CLP file, or a .ply file.`
                : `Expected ${projectFileName} or a .CLP file.`);
        }
        const { command: executable, args } = plypperCommand(command, option, target, ...options);
        return { executable, args, cwd: dirname(target) };
    }

    private commandError(code: string | null | undefined, message: string): Error {
        return new Error(code === 'ENOENT'
            ? 'Could not start Plypper. Put Python on PATH or set PLYPPER_PYTHON before starting the IDE.'
            : message);
    }

    private execute(projectUri: string, command: 'compile', options: string[]): Promise<RunResult> {
        const { executable, args, cwd } = this.invocation(projectUri, command, options);
        return new Promise((resolve, reject) => {
            execFile(executable, args, { cwd, windowsHide: true, encoding: 'utf8' }, (error, _, stderr) => {
                const exitCode = error ? error.code : 0;
                if (typeof exitCode !== 'number') {
                    reject(this.commandError(exitCode, stderr.trim() || error?.message || 'Plypper could not be started.'));
                    return;
                }
                resolve({ exitCode, stderr });
            });
        });
    }
}
