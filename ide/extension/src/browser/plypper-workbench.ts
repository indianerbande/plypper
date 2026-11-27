import { FrontendApplicationContribution } from '@theia/core/lib/browser/frontend-application-contribution.js';
import { KeybindingRegistry } from '@theia/core/lib/browser/keybinding.js';
import { ThemeService } from '@theia/core/lib/browser/theming.js';
import { CommandRegistry } from '@theia/core/lib/common/command.js';
import { MenuModelRegistry } from '@theia/core/lib/common/menu/index.js';
import { PreferenceService } from '@theia/core/lib/common/preferences/index.js';
import { ElectronCommands } from '@theia/core/lib/electron-browser/menu/electron-menu-contribution.js';
import { inject, injectable } from '@theia/core/shared/inversify/index.js';
import { DebugCommands } from '@theia/debug/lib/browser/debug-commands.js';
import { MonacoThemingService } from '@theia/monaco/lib/browser/monaco-theming-service.js';
import { TerminalFrontendContribution } from '@theia/terminal/lib/browser/terminal-frontend-contribution.js';
import { TerminalQuickOpenContribution } from '@theia/terminal/lib/browser/terminal-quick-open-service.js';
import { TerminalWidgetImpl } from '@theia/terminal/lib/browser/terminal-widget-impl.js';
import { configurePlypperMenus } from './plypper-menus.js';
import '../../style/plypper-workbench.css';

const themeId = 'plypper-dos-blue';
const blue = '#000080';
const darkBlue = '#000050';
const selectionBlue = '#2543A6';
const white = '#FFFFFF';
const muted = '#BEC9F5';
const border = '#556AC2';
const cyan = '#80FFFF';
const yellow = '#FFFF80';

@injectable()
export class PlypperTerminalService extends TerminalFrontendContribution {
    // Keep the service required by Theia's debug frontend without adding a shell to the workbench.
    override async initializeLayout(): Promise<void> {}
    override registerCommands(): void {}
    override registerKeybindings(): void {}
    override registerMenus(): void {}
    override registerToolbarItems(): void {}
}

@injectable()
export class PlypperTerminalQuickOpen extends TerminalQuickOpenContribution {
    override registerCommands(): void {}
    override registerQuickAccessProvider(): void {}
}

@injectable()
export class PlypperTerminalWidget extends TerminalWidgetImpl {
    override restoreState(): void {
        // Discard the old workbench tab before it can start or reconnect a shell.
        this.dispose();
    }
}

@injectable()
export class PlypperWorkbench implements FrontendApplicationContribution {
    constructor(
        @inject(MonacoThemingService) private readonly theming: MonacoThemingService,
        @inject(ThemeService) private readonly themes: ThemeService,
        @inject(PreferenceService) private readonly preferences: PreferenceService,
        @inject(CommandRegistry) private readonly commands: CommandRegistry,
        @inject(KeybindingRegistry) private readonly keybindings: KeybindingRegistry,
        @inject(MenuModelRegistry) private readonly menus: MenuModelRegistry,
    ) {}

    initialize(): void {
        this.theming.registerParsedTheme({
            id: themeId,
            label: 'Plypper DOS Blue',
            uiTheme: 'vs-dark',
            json: {
                colors: {
                    'foreground': white,
                    'descriptionForeground': muted,
                    'focusBorder': cyan,
                    'contrastBorder': border,
                    'editor.background': blue,
                    'editor.foreground': white,
                    'editorCursor.foreground': white,
                    'editorLineNumber.foreground': muted,
                    'editorLineNumber.activeForeground': white,
                    'editorGutter.background': blue,
                    'editor.lineHighlightBackground': '#101096',
                    'editor.selectionBackground': selectionBlue,
                    'editor.inactiveSelectionBackground': '#172C88',
                    'editorGroupHeader.tabsBackground': darkBlue,
                    'editorGroup.emptyBackground': blue,
                    'tab.activeBackground': blue,
                    'tab.activeForeground': white,
                    'tab.activeBorderTop': cyan,
                    'tab.inactiveBackground': darkBlue,
                    'tab.inactiveForeground': muted,
                    'tab.border': border,
                    'titleBar.activeBackground': darkBlue,
                    'titleBar.activeForeground': white,
                    'titleBar.inactiveBackground': darkBlue,
                    'titleBar.inactiveForeground': muted,
                    'menubar.selectionBackground': selectionBlue,
                    'menubar.selectionForeground': white,
                    'menu.background': darkBlue,
                    'menu.foreground': white,
                    'menu.selectionBackground': selectionBlue,
                    'menu.selectionForeground': white,
                    'menu.separatorBackground': border,
                    'activityBar.background': darkBlue,
                    'activityBar.foreground': white,
                    'activityBar.inactiveForeground': muted,
                    'activityBar.activeBorder': cyan,
                    'sideBar.background': darkBlue,
                    'sideBar.foreground': white,
                    'sideBarSectionHeader.background': blue,
                    'sideBarTitle.foreground': cyan,
                    'panel.background': darkBlue,
                    'panel.border': border,
                    'panelTitle.activeForeground': white,
                    'panelTitle.activeBorder': cyan,
                    'panelTitle.inactiveForeground': muted,
                    'statusBar.background': darkBlue,
                    'statusBar.foreground': white,
                    'statusBar.noFolderBackground': darkBlue,
                    'statusBar.debuggingBackground': selectionBlue,
                    'list.activeSelectionBackground': selectionBlue,
                    'list.activeSelectionForeground': white,
                    'list.inactiveSelectionBackground': '#172C88',
                    'list.hoverBackground': selectionBlue,
                    'quickInput.background': darkBlue,
                    'quickInput.foreground': white,
                    'input.background': blue,
                    'input.foreground': white,
                    'input.border': border,
                    'dropdown.background': darkBlue,
                    'dropdown.foreground': white,
                    'button.background': selectionBlue,
                    'button.foreground': white,
                    'button.hoverBackground': '#3557BD',
                    'widget.shadow': '#00000044',
                },
                tokenColors: [
                    { scope: 'identifier, delimiter, operator', settings: { foreground: white } },
                    { scope: 'keyword, keyword.directive', settings: { foreground: cyan } },
                    { scope: 'string, number, constant.language', settings: { foreground: yellow } },
                    { scope: 'comment', settings: { foreground: muted } },
                ],
            },
        });
        const applyStyle = (): void => {
            document.body.classList.toggle(themeId, this.themes.getCurrentTheme().id === themeId);
        };
        this.themes.onDidColorThemeChange(applyStyle);
        applyStyle();
    }

    onStart(): void {
        const developerTools = ElectronCommands.TOGGLE_DEVELOPER_TOOLS;
        this.menus.unregisterMenuAction(developerTools);
        this.keybindings.unregisterKeybinding(developerTools);
        this.commands.unregisterCommand(developerTools);
        this.keybindings.unregisterKeybinding(DebugCommands.START);
        configurePlypperMenus(this.menus);
    }

    async onDidInitializeLayout(): Promise<void> {
        await Promise.all([this.themes.initialized, this.preferences.ready]);
        const configured = this.preferences.inspect<string>('workbench.colorTheme');
        if (!configured?.globalValue && !configured?.workspaceValue && !configured?.workspaceFolderValue && !configured?.sessionValue) {
            this.themes.setCurrentTheme(themeId, false);
        }
    }
}
