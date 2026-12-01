import { EncodingRegistry } from '@theia/core/lib/browser/encoding-registry.js';
import { FrontendApplicationContribution } from '@theia/core/lib/browser/frontend-application-contribution.js';
import { KeybindingContribution } from '@theia/core/lib/browser/keybinding.js';
import { WebSocketConnectionProvider } from '@theia/core/lib/browser/messaging/index.js';
import { CommandContribution } from '@theia/core/lib/common/command.js';
import { EncodingService } from '@theia/core/lib/common/encoding-service.js';
import { Emitter } from '@theia/core/lib/common/event.js';
import { MenuContribution } from '@theia/core/lib/common/menu/index.js';
import { ContainerModule } from '@theia/core/shared/inversify/index.js';
import { TerminalFrontendContribution } from '@theia/terminal/lib/browser/terminal-frontend-contribution.js';
import { TerminalQuickOpenContribution } from '@theia/terminal/lib/browser/terminal-quick-open-service.js';
import { TerminalWidget } from '@theia/terminal/lib/browser/base/terminal-widget.js';
import { Cp437EncodingService } from '../common/cp437-encoding-service.js';
import { ClipperScreen, PlypperToolchain, PlypperToolchainClient, plypperToolchainPath } from '../common/plypper-toolchain.js';
import { ClipperEncodingRegistry } from './clipper-encoding-registry.js';
import { ClipperLanguageContribution } from './clipper-language.js';
import { ClipperTextPanel, onClipperScreen } from './clipper-text-panel.js';
import { PlypperBuildContribution } from './plypper-build-contribution.js';
import { PlypperDebugFrontend } from './plypper-debug-frontend.js';
import { PlypperTerminalQuickOpen, PlypperTerminalService, PlypperTerminalWidget, PlypperWorkbench } from './plypper-workbench.js';

export default new ContainerModule((bind, _unbind, _isBound, rebind) => {
    rebind(EncodingRegistry).to(ClipperEncodingRegistry).inSingletonScope();
    rebind(EncodingService).to(Cp437EncodingService).inSingletonScope();
    rebind(TerminalFrontendContribution).to(PlypperTerminalService).inSingletonScope();
    rebind(TerminalQuickOpenContribution).to(PlypperTerminalQuickOpen).inSingletonScope();
    rebind(TerminalWidget).to(PlypperTerminalWidget).inTransientScope();
    bind(FrontendApplicationContribution).to(ClipperLanguageContribution).inSingletonScope();
    bind(FrontendApplicationContribution).to(PlypperDebugFrontend).inSingletonScope();
    bind(FrontendApplicationContribution).to(PlypperWorkbench).inSingletonScope();
    const screens = new Emitter<ClipperScreen>();
    const client: PlypperToolchainClient = { onScreen: async screen => screens.fire(screen) };
    bind(onClipperScreen).toConstantValue(screens.event);
    bind<PlypperToolchain>(PlypperToolchain).toDynamicValue(({ container }) =>
        container.get(WebSocketConnectionProvider).createProxy<PlypperToolchain>(plypperToolchainPath, client),
    ).inSingletonScope();
    bind(ClipperTextPanel).toSelf().inSingletonScope();
    bind(PlypperBuildContribution).toSelf().inSingletonScope();
    bind(CommandContribution).toService(PlypperBuildContribution);
    bind(KeybindingContribution).toService(PlypperBuildContribution);
    bind(MenuContribution).toService(PlypperBuildContribution);
});
