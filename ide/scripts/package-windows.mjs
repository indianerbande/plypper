import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { access, cp, mkdir, mkdtemp, readFile, realpath, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { basename, dirname, extname, join } from 'node:path';
import { Arch, Platform, build } from 'electron-builder';

const pythonVersion = '3.14.10';
const pythonArchive = `python-${pythonVersion}-embed-amd64.zip`;
// https://www.python.org/downloads/release/python-31410/
const pythonSha256 = '90905e64a840557d8c1bc4f5b74db3d7ee85e3ffb217611cac1c7813acea4159';

if (process.platform !== 'win32' || process.arch !== 'x64') {
    throw new Error('Build the Plypper Windows installer on Windows with x64 Node.js.');
}

const ide = dirname(import.meta.dirname);
const manifest = JSON.parse(await readFile(join(ide, 'package.json'), 'utf8'));
const electron = join(ide, 'node_modules', 'electron', 'dist');
await access(join(electron, 'electron.exe'));
await access(join(ide, manifest.main));

const temp = await realpath(tmpdir());
const stage = await mkdtemp(join(temp, 'plypper-setup-'));
try {
    const application = join(stage, 'app');
    const python = join(stage, 'python');
    await mkdir(python);
    const response = await fetch(`https://www.python.org/ftp/python/${pythonVersion}/${pythonArchive}`);
    if (!response.ok) {
        throw new Error(`Python download returned HTTP ${response.status}.`);
    }
    const archive = Buffer.from(await response.arrayBuffer());
    if (createHash('sha256').update(archive).digest('hex') !== pythonSha256) {
        throw new Error('The downloaded Python package does not match the release checksum.');
    }
    const zip = join(stage, pythonArchive);
    await writeFile(zip, archive);
    execFileSync(join(process.env.SystemRoot, 'System32', 'tar.exe'), ['-xf', zip, '-C', python], { stdio: 'inherit' });

    await cp(join(ide, '..', 'plypper'), join(python, 'plypper'), {
        recursive: true,
        filter: path => basename(path) !== '__pycache__' && extname(path) !== '.pyc',
    });
    execFileSync(join(python, 'python.exe'), ['-B', '-m', 'plypper', '--help'], { stdio: 'inherit' });

    await cp(join(ide, 'lib'), join(application, 'lib'), {
        recursive: true,
        filter: path => extname(path) !== '.map',
    });
    await writeFile(join(application, 'package.json'), JSON.stringify({
        name: manifest.name,
        version: manifest.version,
        main: manifest.main,
        description: 'Clipper desktop IDE with the Plypper compiler and runtime',
        author: 'Plypper',
    }));

    await build({
        projectDir: application,
        targets: Platform.WINDOWS.createTarget(['nsis'], Arch.x64),
        publish: 'never',
        config: {
            appId: 'Plypper.IDE',
            productName: 'Plypper IDE',
            electronVersion: manifest.devDependencies.electron,
            electronDist: electron,
            npmRebuild: false,
            asar: false,
            directories: { output: join(ide, 'dist') },
            extraResources: [{ from: python, to: 'python' }],
            win: { signExecutable: false },
            nsis: {
                artifactName: 'Plypper-IDE-Setup-${version}-x64.${ext}',
                oneClick: false,
                perMachine: false,
                allowElevation: false,
                allowToChangeInstallationDirectory: true,
                createDesktopShortcut: false,
            },
        },
    });
} finally {
    const resolvedStage = await realpath(stage);
    if (dirname(resolvedStage) !== temp || !basename(resolvedStage).startsWith('plypper-setup-')) {
        throw new Error('The temporary packaging directory is outside the expected temp directory.');
    }
    await rm(resolvedStage, { recursive: true, force: true });
}
