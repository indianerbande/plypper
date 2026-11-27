import { CommonCommands } from '@theia/core/lib/browser/common-commands.js';
import { MAIN_MENU_BAR, MenuModelRegistry } from '@theia/core/lib/common/menu/index.js';
import { isOSX } from '@theia/core/lib/common/os.js';
import { ElectronCommands } from '@theia/core/lib/electron-browser/menu/electron-menu-contribution.js';
import { DebugCommands } from '@theia/debug/lib/browser/debug-commands.js';
import { EditorCommands } from '@theia/editor/lib/browser/editor-command.js';
import { WorkspaceCommands } from '@theia/workspace/lib/browser/workspace-commands.js';
import { buildAndRun, buildProject, debugProject } from './plypper-build-contribution.js';

type MenuEntry = { readonly id: string; readonly label?: string };

export function configurePlypperMenus(menus: MenuModelRegistry): void {
    // Only replace the main menu. The editor, navigator and debugger keep their context menus.
    for (const menu of [...(menus.getMenu(MAIN_MENU_BAR)?.children ?? [])]) {
        menus.unregisterMenuAction(menu.id, MAIN_MENU_BAR);
    }

    const register = (id: string, label: string, ...groups: readonly MenuEntry[][]): void => {
        const menu = [...MAIN_MENU_BAR, id];
        menus.registerSubmenu(menu, label);
        groups.forEach((entries, group) => {
            entries.forEach((entry, index) => menus.registerMenuAction([...menu, String(group)], {
                commandId: entry.id,
                label: entry.label,
                order: String(index),
            }));
        });
    };

    register('1_file', 'File', [
        CommonCommands.NEW_UNTITLED_TEXT_FILE,
        { id: (isOSX ? WorkspaceCommands.OPEN : WorkspaceCommands.OPEN_FILE).id, label: isOSX ? 'Open...' : 'Open File...' },
        { ...WorkspaceCommands.OPEN_FOLDER, label: 'Open Project Folder...' },
        { ...WorkspaceCommands.OPEN_RECENT_WORKSPACE, label: 'Open Recent...' },
    ], [
        CommonCommands.SAVE, CommonCommands.SAVE_AS, CommonCommands.SAVE_ALL,
    ], [
        { ...CommonCommands.CLOSE_MAIN_TAB, label: 'Close Editor' },
        { ...WorkspaceCommands.CLOSE, label: 'Close Project' },
        ElectronCommands.CLOSE_WINDOW,
    ]);

    register('2_edit', 'Edit', [CommonCommands.UNDO, CommonCommands.REDO], [
        CommonCommands.CUT, CommonCommands.COPY, CommonCommands.PASTE, CommonCommands.SELECT_ALL,
    ], [
        { id: 'expandLineSelection', label: 'Select Line' },
        { id: 'editor.action.indentLines', label: 'Indent' },
        { id: 'editor.action.outdentLines', label: 'Outdent' },
        { id: 'editor.action.commentLine', label: 'Toggle Line Comment' },
    ]);

    register('3_search', 'Search', [
        CommonCommands.FIND, CommonCommands.REPLACE,
        { id: 'editor.action.nextMatchFindAction', label: 'Find Next' },
        { id: 'editor.action.previousMatchFindAction', label: 'Find Previous' },
    ], [
        { id: 'file-search.openFile', label: 'Find File by Name...' },
        EditorCommands.GOTO_LINE_COLUMN, EditorCommands.GO_BACK, EditorCommands.GO_FORWARD,
    ]);

    register('4_window', 'Window', [
        { id: 'fileNavigator:toggle', label: 'Explorer' },
        { ...EditorCommands.SHOW_ALL_OPENED_EDITORS, label: 'List Open Editors...' },
        { ...CommonCommands.NEXT_TAB_IN_GROUP, label: 'Next Editor' },
        { ...CommonCommands.PREVIOUS_TAB_IN_GROUP, label: 'Previous Editor' },
        { ...CommonCommands.CLOSE_ALL_MAIN_TABS, label: 'Close All Editors' },
    ], [
        EditorCommands.SPLIT_EDITOR_RIGHT, EditorCommands.SPLIT_EDITOR_DOWN,
        { ...EditorCommands.TOGGLE_WORD_WRAP, label: 'Toggle Word Wrap' },
    ], [
        ElectronCommands.ZOOM_IN, ElectronCommands.ZOOM_OUT, ElectronCommands.RESET_ZOOM, ElectronCommands.TOGGLE_FULL_SCREEN,
    ], [
        { ...CommonCommands.OPEN_PREFERENCES, label: 'Settings' },
        { ...CommonCommands.SELECT_COLOR_THEME, label: 'Color Theme...' },
    ]);

    register('5_project', 'Project', [buildProject, buildAndRun], [
        { id: 'problemsView:toggle', label: 'Problems' },
        { id: 'editor.action.marker.nextInFiles', label: 'Next Problem' },
        { id: 'editor.action.marker.prevInFiles', label: 'Previous Problem' },
    ]);

    register('6_debug', 'Debug', [
        debugProject, DebugCommands.CONTINUE, DebugCommands.PAUSE, DebugCommands.STOP,
    ], [
        DebugCommands.STEP_OVER, DebugCommands.STEP_INTO, DebugCommands.STEP_OUT,
    ], [
        DebugCommands.TOGGLE_BREAKPOINT, DebugCommands.REMOVE_ALL_BREAKPOINTS,
        { id: 'debug:toggle', label: 'Debugger View' },
    ]);

    register('9_help', 'Help', [CommonCommands.ABOUT_COMMAND]);
}
