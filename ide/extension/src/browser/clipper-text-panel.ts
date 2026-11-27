import { Event } from '@theia/core/lib/common/event.js';
import { inject, injectable } from '@theia/core/shared/inversify/index.js';
import { ClipperScreen, ClipperTextMode, PlypperToolchain, RunResult, clipperTextModes } from '../common/plypper-toolchain.js';
import '../../style/clipper-text-panel.css';

export const onClipperScreen = Symbol('onClipperScreen');

const clipperKeys = new Map([
    ['Enter', 'enter'], ['Escape', 'esc'], ['Backspace', 'backspace'], ['Delete', 'delete'], ['Tab', 'tab'],
    ['ArrowLeft', 'left'], ['ArrowRight', 'right'], ['ArrowUp', 'up'], ['ArrowDown', 'down'],
    ['Home', 'home'], ['End', 'end'], ['PageUp', 'pageup'], ['PageDown', 'pagedown'], ['Insert', 'insert'],
    ...Array.from({ length: 12 }, (_, index) => [`F${index + 1}`, `f${index + 1}`] as const),
]);

const clipperControlKeys = new Map([
    ['Home', 'ctrl-home'], ['End', 'ctrl-end'], ['PageUp', 'ctrl-pageup'], ['PageDown', 'ctrl-pagedown'],
    ['ArrowLeft', 'ctrl-left'], ['ArrowRight', 'ctrl-right'],
]);

@injectable()
export class ClipperTextPanel {
    private readonly content = document.createElement('div');
    private readonly viewport = document.createElement('div');
    private readonly canvas = document.createElement('canvas');
    private readonly status = document.createElement('span');
    private readonly stopButton = document.createElement('button');
    private readonly resolution = document.createElement('select');
    private outputWindow?: Window;
    private framePending = false;
    private screen?: ClipperScreen;
    private attributes = new Uint8Array();
    private running = false;
    private debug = false;
    private paused = false;
    private input?: (key: string) => Promise<unknown>;
    private changeResolution?: (mode: ClipperTextMode) => Promise<unknown>;
    private cancel?: () => Promise<unknown>;
    private blinkVisible = true;

    constructor(
        @inject(PlypperToolchain) private readonly toolchain: PlypperToolchain,
        @inject(onClipperScreen) screens: Event<ClipperScreen>,
    ) {
        this.content.className = 'plypper-text-panel';
        const controls = document.createElement('div');
        controls.className = 'plypper-text-controls';
        this.status.setAttribute('role', 'status');
        this.status.textContent = 'Run a Plypper project to open its screen.';
        this.stopButton.textContent = 'Stop';
        this.stopButton.disabled = true;
        this.stopButton.addEventListener('click', () => this.stop());
        const resolutionLabel = document.createElement('label');
        resolutionLabel.textContent = 'Text resolution ';
        this.resolution.disabled = true;
        this.resolution.append(new Option('Project default', ''));
        for (const mode of clipperTextModes) {
            this.resolution.append(new Option(mode.replace('x', ' × '), mode));
        }
        this.resolution.addEventListener('change', () => {
            const mode = clipperTextModes.find(candidate => candidate === this.resolution.value);
            if (mode && this.changeResolution) {
                void this.changeResolution(mode).catch(() => { this.status.textContent = 'Text resolution could not be changed'; });
                this.canvas.focus();
            }
        });
        resolutionLabel.append(this.resolution);
        controls.append(this.status, resolutionLabel, this.stopButton);
        this.viewport.className = 'plypper-text-viewport';
        this.canvas.tabIndex = 0;
        this.canvas.hidden = true;
        this.canvas.setAttribute('aria-label', 'Clipper text screen');
        this.canvas.addEventListener('keydown', event => this.sendKey(event));
        this.viewport.append(this.canvas);
        this.content.append(controls, this.viewport);
        screens(screen => {
            if (this.running && !this.debug) {
                this.showScreen(screen);
            }
        });
        window.addEventListener('pagehide', () => {
            this.stop();
            this.outputWindow?.close();
        }, { once: true });
    }

    async run(projectUri: string): Promise<RunResult> {
        this.begin(key => this.toolchain.notifyKey(key), mode => this.toolchain.setTextMode(mode), () => this.toolchain.stop(), false);
        try {
            const result = await this.toolchain.run(projectUri);
            this.finish(result.stopped ? 'Stopped' : `Exit status ${result.exitCode}`);
            return result;
        } catch (error) {
            this.finish('Run failed');
            throw error;
        }
    }

    begin(input: (key: string) => Promise<unknown>, changeResolution: (mode: ClipperTextMode) => Promise<unknown>,
        cancel: () => Promise<unknown>, debug: boolean): void {
        if (this.running) {
            throw new Error('Stop the running Clipper program before starting another.');
        }
        this.openWindow();
        this.running = true;
        this.debug = debug;
        this.paused = false;
        this.input = input;
        this.changeResolution = changeResolution;
        this.cancel = cancel;
        this.screen = undefined;
        this.status.textContent = debug ? 'Debugging' : 'Running';
        this.stopButton.disabled = false;
        this.resolution.disabled = true;
        this.resolution.value = '';
        this.canvas.hidden = false;
        this.canvas.focus();
        this.update();
    }

    showScreen(screen: ClipperScreen): void {
        this.screen = screen;
        this.attributes = Uint8Array.from(atob(screen.attributes), byte => byte.charCodeAt(0));
        this.resolution.value = `${screen.columns}x${screen.lines.length}`;
        this.resolution.disabled = !this.running || this.paused || this.stopButton.disabled;
        this.update();
    }

    setPaused(paused: boolean): void {
        this.paused = paused;
        if (this.running && !this.stopButton.disabled) {
            this.status.textContent = paused ? 'Paused' : 'Debugging';
            this.resolution.disabled = paused || !this.screen;
        }
    }

    finish(status: string): void {
        this.running = false;
        this.input = undefined;
        this.changeResolution = undefined;
        this.cancel = undefined;
        this.status.textContent = status;
        this.stopButton.disabled = true;
        this.resolution.disabled = true;
        this.update();
    }

    private openWindow(): void {
        if (this.outputWindow && !this.outputWindow.closed) {
            window.electronTheiaCore.focusWindow(this.outputWindow.name);
            return;
        }
        const name = `plypper-text-${crypto.randomUUID()}`;
        // Theia's Electron main process allows the generated secondary window page.
        const output = window.open('secondary-window.html', name, 'popup=1,width=820,height=570');
        if (!output) {
            throw new Error('Could not open the Clipper output window.');
        }
        this.outputWindow = output;
        window.electronTheiaCore.setSecondaryWindowCloseRequestHandler(name, async () => {
            this.stop();
            return true;
        });
        output.addEventListener('load', () => {
            const doc = output.document;
            doc.title = 'Clipper Text';
            const css = doc.createElement('link');
            css.rel = 'stylesheet';
            css.href = './bundle.css';
            css.addEventListener('load', () => this.update(), { once: true });
            doc.head.append(css);
            doc.body.classList.add('plypper-text-window');
            doc.body.replaceChildren(this.content);
            window.electronTheiaCore.setMenuBarVisible(false, name);
            window.electronTheiaCore.focusWindow(name);
            this.canvas.focus();
            output.addEventListener('resize', () => this.update());
            const blinkTimer = output.setInterval(() => {
                this.blinkVisible = !this.blinkVisible;
                if (this.attributes.some(attribute => (attribute & 128) !== 0)) {
                    this.update();
                }
            }, 500);
            output.addEventListener('pagehide', () => {
                output.clearInterval(blinkTimer);
                if (this.outputWindow === output) {
                    this.outputWindow = undefined;
                    this.framePending = false;
                }
            }, { once: true });
            this.update();
        }, { once: true });
    }

    private update(): void {
        const output = this.outputWindow;
        if (!output || this.content.ownerDocument !== output.document || this.framePending) {
            return;
        }
        this.framePending = true;
        output.requestAnimationFrame(() => {
            this.framePending = false;
            this.draw(output.devicePixelRatio);
        });
    }

    private draw(scale: number): void {
        const ctx = this.canvas.getContext('2d');
        const screen = this.screen;
        if (!ctx || !this.viewport.clientWidth || !this.viewport.clientHeight) {
            return;
        }
        if (!screen) {
            ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
            return;
        }

        const cellWidth = Math.max(4, Math.floor(Math.min(
            this.viewport.clientWidth / screen.columns, this.viewport.clientHeight / (2 * screen.lines.length),
        )));
        const cellHeight = 2 * cellWidth;
        const width = cellWidth * screen.columns;
        const height = cellHeight * screen.lines.length;
        this.canvas.style.width = `${width}px`;
        this.canvas.style.height = `${height}px`;
        const pixelWidth = Math.round(width * scale);
        const pixelHeight = Math.round(height * scale);
        if (this.canvas.width !== pixelWidth || this.canvas.height !== pixelHeight) {
            this.canvas.width = pixelWidth;
            this.canvas.height = pixelHeight;
        }
        ctx.setTransform(this.canvas.width / width, 0, 0, this.canvas.height / height, 0, 0);
        ctx.font = `${cellHeight}px Consolas, 'DejaVu Sans Mono', monospace`;
        ctx.textBaseline = 'middle';
        ctx.textAlign = 'center';

        screen.lines.forEach((line, row) => {
            const y = row * cellHeight;
            Array.from(line).forEach((glyph, column) => {
                const attribute = this.attributes[row * screen.columns + column];
                const x = column * cellWidth;
                ctx.fillStyle = screen.palette[(attribute >> 4) & 7];
                ctx.fillRect(x, y, cellWidth, cellHeight);
                if (glyph > ' ' && glyph !== '\u007f' && glyph !== '\u00a0' && (!(attribute & 128) || this.blinkVisible)) {
                    ctx.fillStyle = screen.palette[attribute & 15];
                    ctx.fillText(glyph, x + cellWidth / 2, y + cellHeight / 2, cellWidth);
                }
            });
        });
        const cursor = screen.cursor;
        if (cursor && this.running) {
            const attribute = this.attributes[cursor.row * screen.columns + cursor.column];
            const cursorHeight = [0, Math.max(1, cellHeight / 8), cellHeight / 2, cellHeight, cellHeight / 2][cursor.style];
            const y = (cursor.row + 1) * cellHeight - (cursor.style === 4 ? cellHeight : cursorHeight);
            ctx.fillStyle = screen.palette[attribute & 15];
            ctx.fillRect(cursor.column * cellWidth, y, cellWidth, cursorHeight);
        }
    }

    private sendKey(event: KeyboardEvent): void {
        if (!this.input || this.paused || this.stopButton.disabled || event.isComposing || event.metaKey) {
            return;
        }
        let key: string | undefined;
        if ((event.ctrlKey || event.altKey) && !event.getModifierState('AltGraph')) {
            if (event.ctrlKey && !event.altKey && !event.shiftKey) {
                key = clipperControlKeys.get(event.key) ?? (/^[a-z]$/.test(event.key) ? `ctrl-${event.key}` : undefined);
            } else if (event.altKey && !event.ctrlKey && !event.shiftKey && /^[a-z]$/.test(event.key)) {
                key = `alt-${event.key}`;
            }
        } else {
            key = event.key === 'Tab' && event.shiftKey ? 'backtab'
                : clipperKeys.get(event.key) ?? (event.key.length === 1 ? event.key : undefined);
        }
        if (key !== undefined) {
            event.preventDefault();
            event.stopPropagation();
            void this.input(key).catch(() => { this.status.textContent = 'Keyboard disconnected'; });
        }
    }

    private stop(): void {
        if (this.cancel && !this.stopButton.disabled) {
            this.stopButton.disabled = true;
            this.resolution.disabled = true;
            this.status.textContent = 'Stopping…';
            void this.cancel().catch(() => { this.status.textContent = 'Stop failed'; });
        }
    }
}
