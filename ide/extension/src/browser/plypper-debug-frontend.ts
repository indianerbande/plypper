import { FrontendApplicationContribution } from '@theia/core/lib/browser/frontend-application-contribution.js';
import { KeybindingRegistry } from '@theia/core/lib/browser/keybinding.js';
import { MessageService } from '@theia/core/lib/common/message-service.js';
import { inject, injectable } from '@theia/core/shared/inversify/index.js';
import { DebugSession } from '@theia/debug/lib/browser/debug-session.js';
import { DebugSessionManager } from '@theia/debug/lib/browser/debug-session-manager.js';
import { DebugCommands } from '@theia/debug/lib/browser/debug-commands.js';
import { ClipperScreen, plypperDebugType } from '../common/plypper-toolchain.js';
import { ClipperTextPanel } from './clipper-text-panel.js';

@injectable()
export class PlypperDebugFrontend implements FrontendApplicationContribution {
    constructor(
        @inject(DebugSessionManager) private readonly sessions: DebugSessionManager,
        @inject(ClipperTextPanel) private readonly panel: ClipperTextPanel,
        @inject(MessageService) private readonly messages: MessageService,
        @inject(KeybindingRegistry) private readonly keys: KeybindingRegistry,
    ) {}

    onStart(): void {
        // Plypper already uses F9 for Build Project outside a debug session.
        this.keys.unregisterKeybinding(DebugCommands.TOGGLE_BREAKPOINT);
        this.keys.registerKeybinding({ command: DebugCommands.TOGGLE_BREAKPOINT.id, keybinding: 'f9', when: 'inDebugMode && editorTextFocus' });
        this.sessions.onDidCreateDebugSession(session => {
            if (session.configuration.type === plypperDebugType) {
                this.attachTextPanel(session);
            }
        });
    }

    private attachTextPanel(session: DebugSession): void {
        let started = false;
        let ended = false;
        let paused = false;
        const finish = (status: string) => {
            if (!ended) {
                ended = true;
                if (started) {
                    this.panel.finish(status);
                }
            }
        };
        session.onDidCustomEvent(event => {
            if (event.event !== 'plypperScreen' || ended) {
                return;
            }
            if (!started) {
                try {
                    this.panel.begin(key => session.sendCustomRequest('plypperKey', { key }),
                        mode => session.sendCustomRequest('plypperTextMode', { mode }),
                        () => this.sessions.terminateSession(session), true,
                        pointer => session.sendCustomRequest('plypperPointer', { pointer }));
                    started = true;
                    this.panel.setPaused(paused);
                } catch (error) {
                    ended = true;
                    void this.messages.error(String(error));
                    void this.sessions.terminateSession(session);
                    return;
                }
            }
            this.panel.showScreen(event.body as ClipperScreen);
        });
        const setPaused = (value: boolean) => {
            paused = value;
            if (started && !ended) {
                this.panel.setPaused(paused);
            }
        };
        session.on('stopped', () => setPaused(true));
        session.on('continued', () => setPaused(false));
        session.on('exited', event => finish(`Exit status ${event.body.exitCode}`));
        session.onDispose(() => finish('Stopped'));
    }
}
