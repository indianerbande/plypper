import { KeybindingContribution, KeybindingRegistry } from '@theia/core/lib/browser/keybinding.js';
import { CommandContribution, CommandRegistry } from '@theia/core/lib/common/command.js';
import { MenuContribution, MenuModelRegistry } from '@theia/core/lib/common/menu/index.js';
import { MessageService } from '@theia/core/lib/common/message-service.js';
import { URI } from '@theia/core/lib/common/uri.js';
import { inject, injectable } from '@theia/core/shared/inversify/index.js';
import { Diagnostic, DiagnosticSeverity } from '@theia/core/shared/vscode-languageserver-protocol/index.js';
import { DebugSessionManager } from '@theia/debug/lib/browser/debug-session-manager.js';
import { EditorManager } from '@theia/editor/lib/browser/editor-manager.js';
import { FileService } from '@theia/filesystem/lib/browser/file-service.js';
import { FileNode } from '@theia/filesystem/lib/browser/file-tree/file-tree.js';
import { ProblemContribution } from '@theia/markers/lib/browser/problem/problem-contribution.js';
import { ProblemManager } from '@theia/markers/lib/browser/problem/problem-manager.js';
import { FileNavigatorContribution, NAVIGATOR_CONTEXT_MENU } from '@theia/navigator/lib/browser/navigator-contribution.js';
import { WorkspaceService } from '@theia/workspace/lib/browser/workspace-service.js';
import { WorkspaceTrustService } from '@theia/workspace/lib/browser/workspace-trust-service.js';
import { BuildDiagnostic, PlypperToolchain, plypperDebugType, projectFileName } from '../common/plypper-toolchain.js';
import { ClipperTextPanel } from './clipper-text-panel.js';

export const buildProject = { id: 'plypper.buildProject', category: 'Plypper', label: 'Build Project' };
export const buildAndRun = { id: 'plypper.buildAndRun', category: 'Plypper', label: 'Build and Run' };
export const debugProject = { id: 'plypper.debugProject', category: 'Plypper', label: 'Debug Project' };
const compileClp = { id: 'plypper.compileClp', label: 'Compile' };
const compileAndRunClp = { id: 'plypper.compileAndRunClp', label: 'Compile and Run' };
const runArtifact = { id: 'plypper.runArtifact', label: 'Run' };

@injectable()
export class PlypperBuildContribution implements CommandContribution, KeybindingContribution, MenuContribution {
    private busy = false;
    private readonly markerFiles = new Map<string, URI[]>();

    constructor(
        @inject(PlypperToolchain) private readonly toolchain: PlypperToolchain,
        @inject(WorkspaceService) private readonly workspace: WorkspaceService,
        @inject(WorkspaceTrustService) private readonly trust: WorkspaceTrustService,
        @inject(FileService) private readonly files: FileService,
        @inject(EditorManager) private readonly editors: EditorManager,
        @inject(ProblemManager) private readonly problems: ProblemManager,
        @inject(ProblemContribution) private readonly problemsView: ProblemContribution,
        @inject(ClipperTextPanel) private readonly textPanel: ClipperTextPanel,
        @inject(DebugSessionManager) private readonly debuggerSessions: DebugSessionManager,
        @inject(MessageService) private readonly messages: MessageService,
        @inject(FileNavigatorContribution) private readonly navigator: FileNavigatorContribution,
    ) {}

    registerCommands(commands: CommandRegistry): void {
        commands.registerCommand(buildProject, {
            execute: () => this.build(false),
            isEnabled: () => !this.busy && this.workspace.opened,
        });
        commands.registerCommand(buildAndRun, {
            execute: () => this.build(true),
            isEnabled: () => !this.busy && this.workspace.opened && !this.debugging,
        });
        commands.registerCommand(debugProject, {
            execute: () => this.debug(),
            isEnabled: () => !this.busy && this.workspace.opened && !this.debugging,
        });
        for (const [command, run] of [[compileClp, false], [compileAndRunClp, true]] as const) {
            commands.registerCommand(command, {
                isVisible: () => this.selectedFile('.clp') !== undefined,
                isEnabled: () => !this.busy && (!run || !this.debugging) && this.selectedFile('.clp') !== undefined,
                execute: () => {
                    const target = this.selectedFile('.clp');
                    if (target) {
                        return this.build(run, target);
                    }
                },
            });
        }
        commands.registerCommand(runArtifact, {
            isVisible: () => this.selectedFile('.ply') !== undefined,
            isEnabled: () => !this.busy && !this.debugging && this.selectedFile('.ply') !== undefined,
            execute: () => this.runSelectedArtifact(),
        });
    }

    registerMenus(menus: MenuModelRegistry): void {
        const group = [...NAVIGATOR_CONTEXT_MENU, '1_plypper_compile'];
        menus.registerMenuAction(group, { commandId: compileClp.id, order: '0' });
        menus.registerMenuAction(group, { commandId: compileAndRunClp.id, order: '1' });
        menus.registerMenuAction(group, { commandId: runArtifact.id });
    }

    private selectedFile(extension: string): URI | undefined {
        const nodes = this.navigator.tryGetWidget()?.model.selectedNodes;
        if (nodes?.length === 1 && FileNode.is(nodes[0])) {
            const { uri } = nodes[0];
            if (uri.scheme === 'file' && uri.path.ext.toLowerCase() === extension) {
                return uri;
            }
        }
        return undefined;
    }

    registerKeybindings(keys: KeybindingRegistry): void {
        keys.registerKeybinding({ command: buildProject.id, keybinding: 'f9', when: '!inDebugMode' });
        keys.registerKeybinding({ command: buildAndRun.id, keybinding: 'ctrl+f9' });
        keys.registerKeybinding({ command: debugProject.id, keybinding: 'f5', when: '!inDebugMode' });
    }

    private async project(): Promise<URI> {
        const active = this.workspace.getWorkspaceRootUri(this.editors.currentEditor?.editor.uri);
        if (active) {
            const manifest = active.resolve(projectFileName);
            if (await this.files.exists(manifest)) {
                return manifest;
            }
        }
        const roots = await this.workspace.roots;
        const manifests = await Promise.all(roots.map(async ({ resource }) => {
            const manifest = resource.resolve(projectFileName);
            return await this.files.exists(manifest) ? manifest : undefined;
        }));
        const projects = manifests.filter((manifest): manifest is URI => manifest !== undefined);
        if (projects.length === 1) {
            return projects[0];
        }
        throw new Error(projects.length === 0
            ? `Open a project folder containing ${projectFileName}.`
            : 'Select a source file from the Plypper project you want to build.');
    }

    private get debugging(): boolean {
        return this.debuggerSessions.sessions.some(session => session.configuration.type === plypperDebugType);
    }

    private async debug(): Promise<void> {
        if (this.busy || this.debugging) {
            return;
        }
        this.busy = true;
        try {
            const manifest = await this.project();
            const name = 'Plypper Project';
            await this.debuggerSessions.start({
                name,
                workspaceFolderUri: manifest.parent.toString(),
                startedByUser: true,
                configuration: {
                    name, type: plypperDebugType, request: 'launch', project: projectFileName,
                    openDebug: 'openOnSessionStart', internalConsoleOptions: 'neverOpen',
                },
            });
        } catch (error) {
            void this.messages.error(error instanceof Error ? error.message : String(error));
        } finally {
            this.busy = false;
        }
    }

    private async build(run: boolean, selected?: URI): Promise<void> {
        if (this.busy || (run && this.debugging)) {
            return;
        }
        this.busy = true;
        try {
            if (!await this.trust.getWorkspaceTrust()) {
                throw new Error('Trust this workspace before running a Plypper build.');
            }
            const target = selected ?? await this.project();
            for (const editor of this.editors.all) {
                if (editor.saveable.dirty && target.parent.isEqualOrParent(editor.editor.uri)) {
                    await editor.saveable.save();
                    if (editor.saveable.dirty) {
                        throw new Error(`Save ${editor.editor.uri.path.base} before building.`);
                    }
                }
            }
            const result = await this.toolchain.build(target.toString());
            this.publishProblems(target, result.diagnostics);
            if (result.diagnostics.length) {
                await this.problemsView.openView({ reveal: true });
            }
            if (result.exitCode !== 0) {
                void this.messages.error(`Plypper build failed (exit status ${result.exitCode}).`);
                return;
            }
            void this.messages.info('Plypper build succeeded.');
            if (run) {
                await this.run(target);
            }
        } catch (error) {
            void this.messages.error(error instanceof Error ? error.message : String(error));
        } finally {
            this.busy = false;
        }
    }

    private async runSelectedArtifact(): Promise<void> {
        const target = this.selectedFile('.ply');
        if (!target || this.busy || this.debugging) {
            return;
        }
        this.busy = true;
        try {
            if (!await this.trust.getWorkspaceTrust()) {
                throw new Error('Trust this workspace before running a Plypper program.');
            }
            await this.run(target);
        } catch (error) {
            void this.messages.error(error instanceof Error ? error.message : String(error));
        } finally {
            this.busy = false;
        }
    }

    private async run(target: URI): Promise<void> {
        const execution = await this.textPanel.run(target.toString());
        if (execution.stderr.trim()) {
            void this.messages.error(execution.stderr.trim());
        } else if (!execution.stopped) {
            void this.messages.info(`Plypper program exited with status ${execution.exitCode}.`);
        }
    }

    private publishProblems(manifest: URI, diagnostics: BuildDiagnostic[]): void {
        const owner = `plypper:${manifest.toString()}`;
        const byFile = new Map<string, Diagnostic[]>();
        for (const diagnostic of diagnostics) {
            const uri = diagnostic.uri ?? manifest.toString();
            const position = { line: (diagnostic.line ?? 1) - 1, character: (diagnostic.column ?? 1) - 1 };
            const marker: Diagnostic = {
                source: 'Plypper',
                message: diagnostic.message,
                code: diagnostic.code ?? undefined,
                severity: diagnostic.severity === 'warning' ? DiagnosticSeverity.Warning : DiagnosticSeverity.Error,
                range: { start: position, end: position },
            };
            const group = byFile.get(uri) ?? [];
            group.push(marker);
            byFile.set(uri, group);
        }
        for (const uri of this.markerFiles.get(owner) ?? []) {
            this.problems.setMarkers(uri, owner, []);
        }
        const files = [];
        for (const [file, markers] of byFile) {
            const uri = new URI(file);
            this.problems.setMarkers(uri, owner, markers);
            files.push(uri);
        }
        this.markerFiles.set(owner, files);
    }
}
