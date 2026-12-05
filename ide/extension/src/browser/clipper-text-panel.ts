import { Event } from '@theia/core/lib/common/event.js';
import { inject, injectable } from '@theia/core/shared/inversify/index.js';
import { ClipperGraphics, ClipperPointer, ClipperScreen, ClipperTextMode, PlypperToolchain, RunResult, clipperTextModes } from '../common/plypper-toolchain.js';
import '../../style/clipper-text-panel.css';

export const onClipperScreen = Symbol('onClipperScreen');

const clipperKeys = new Map([
    ['Enter', 'enter'], ['Escape', 'esc'], ['Backspace', 'backspace'], ['Delete', 'delete'], ['Tab', 'tab'],
    ['CapsLock', 'caps-lock'], ['NumLock', 'num-lock'], ['ScrollLock', 'scroll-lock'], ['ArrowLeft', 'left'], ['ArrowRight', 'right'], ['ArrowUp', 'up'], ['ArrowDown', 'down'],
    ['Home', 'home'], ['End', 'end'], ['PageUp', 'pageup'], ['PageDown', 'pagedown'], ['Insert', 'insert'],
    ...Array.from({ length: 12 }, (_, index) => [`F${index + 1}`, `f${index + 1}`] as const),
]);

const clipperControlKeys = new Map([
    ['Home', 'ctrl-home'], ['End', 'ctrl-end'], ['PageUp', 'ctrl-pageup'], ['PageDown', 'ctrl-pagedown'],
    ['ArrowLeft', 'ctrl-left'], ['ArrowRight', 'ctrl-right'],
]);

interface ClipperTextView {
    readonly viewport: HTMLDivElement;
    readonly canvas: HTMLCanvasElement;
    readonly status: HTMLSpanElement;
    readonly stopButton: HTMLButtonElement;
    readonly resolution: HTMLSelectElement;
}

@injectable()
export class ClipperTextPanel {
    private outputWindow?: Window;
    private view?: ClipperTextView;
    private statusText = '';
    private framePending = false;
    private screen?: ClipperScreen;
    private attributes = new Uint8Array();
    private fontBanks?: readonly [string, string];
    private running = false;
    private stopping = false;
    private debug = false;
    private paused = false;
    private input?: (key: string) => Promise<unknown>;
    private pointer?: (position: ClipperPointer) => Promise<unknown>;
    private changeResolution?: (mode: ClipperTextMode) => Promise<unknown>;
    private cancel?: () => Promise<unknown>;
    private blinkVisible = true;

    constructor(
        @inject(PlypperToolchain) private readonly toolchain: PlypperToolchain,
        @inject(onClipperScreen) screens: Event<ClipperScreen>,
    ) {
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
        this.begin(key => this.toolchain.notifyKey(key), mode => this.toolchain.setTextMode(mode),
            () => this.toolchain.stop(), false, position => this.toolchain.notifyPointer(position));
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
        cancel: () => Promise<unknown>, debug: boolean, pointer?: (position: ClipperPointer) => Promise<unknown>): void {
        if (this.running) {
            throw new Error('Stop the running Clipper program before starting another.');
        }
        this.openWindow();
        this.running = true;
        this.stopping = false;
        this.debug = debug;
        this.paused = false;
        this.input = input;
        this.pointer = pointer;
        this.changeResolution = changeResolution;
        this.cancel = cancel;
        this.screen = undefined;
        this.setStatus(debug ? 'Debugging' : 'Running');
        this.view?.canvas.focus();
        this.update();
    }

    showScreen(screen: ClipperScreen): void {
        this.screen = screen;
        this.fontBanks = screen.font ? [atob(screen.font.normal), atob(screen.font.bright)] : undefined;
        this.attributes = screen.graphics && !screen.graphics.showText
            ? new Uint8Array() : Uint8Array.from(atob(screen.attributes), byte => byte.charCodeAt(0));
        this.updateControls();
        this.update();
    }

    setPaused(paused: boolean): void {
        this.paused = paused;
        if (this.running && !this.stopping) {
            this.setStatus(paused ? 'Paused' : 'Debugging');
        }
    }

    finish(status: string): void {
        this.running = false;
        this.stopping = false;
        this.input = undefined;
        this.pointer = undefined;
        this.changeResolution = undefined;
        this.cancel = undefined;
        this.setStatus(status);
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
            if (this.outputWindow !== output) {
                return;
            }
            const doc = output.document;
            doc.title = 'Clipper Text';
            const css = doc.createElement('link');
            css.rel = 'stylesheet';
            css.href = './bundle.css';
            css.addEventListener('load', () => this.update(), { once: true });
            doc.head.append(css);
            doc.body.classList.add('plypper-text-window');
            this.view = this.createView(doc);
            this.updateControls();
            window.electronTheiaCore.setMenuBarVisible(false, name);
            window.electronTheiaCore.focusWindow(name);
            this.view.canvas.focus();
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
                    this.view = undefined;
                    this.framePending = false;
                }
            }, { once: true });
            this.update();
        }, { once: true });
    }

    private createView(doc: Document): ClipperTextView {
        // The secondary document owns its drawing context and DOM event listeners.
        const content = doc.createElement('div');
        content.className = 'plypper-text-panel';
        const controls = doc.createElement('div');
        controls.className = 'plypper-text-controls';
        const status = doc.createElement('span');
        status.setAttribute('role', 'status');
        const stopButton = doc.createElement('button');
        stopButton.textContent = 'Stop';
        stopButton.addEventListener('click', () => this.stop());
        const resolutionLabel = doc.createElement('label');
        resolutionLabel.textContent = 'Text resolution ';
        const resolution = doc.createElement('select');
        for (const mode of ['', ...clipperTextModes]) {
            const option = doc.createElement('option');
            option.value = mode;
            option.textContent = mode ? mode.replace('x', ' × ') : 'Project default';
            resolution.append(option);
        }
        resolutionLabel.append(resolution);
        controls.append(status, resolutionLabel, stopButton);

        const viewport = doc.createElement('div');
        viewport.className = 'plypper-text-viewport';
        const canvas = doc.createElement('canvas');
        canvas.tabIndex = 0;
        canvas.setAttribute('aria-label', 'Clipper screen');
        canvas.addEventListener('keydown', event => this.sendKey(event));
        canvas.addEventListener('pointermove', event => this.sendPointer(event));
        canvas.addEventListener('pointerdown', event => this.sendPointer(event));
        canvas.addEventListener('pointerup', event => this.sendPointer(event));
        canvas.addEventListener('contextmenu', event => {
            if (this.screen?.graphics?.mouse) {
                event.preventDefault();
            }
        });
        canvas.addEventListener('contextrestored', () => this.update());
        resolution.addEventListener('change', () => {
            const mode = clipperTextModes.find(candidate => candidate === resolution.value);
            if (mode && this.changeResolution) {
                void this.changeResolution(mode).catch(() => this.setStatus('Text resolution could not be changed'));
                canvas.focus();
            }
        });
        viewport.append(canvas);
        content.append(controls, viewport);
        doc.body.replaceChildren(content);
        return { viewport, canvas, status, stopButton, resolution };
    }

    private setStatus(status: string): void {
        this.statusText = status;
        this.updateControls();
    }

    private updateControls(): void {
        if (!this.view) {
            return;
        }
        const { status, stopButton, resolution } = this.view;
        status.textContent = this.statusText;
        stopButton.disabled = !this.running || this.stopping;
        resolution.disabled = stopButton.disabled || this.paused || !this.screen || !!this.screen.graphics;
        resolution.value = this.screen ? `${this.screen.columns}x${this.screen.lines.length}` : '';
    }

    private update(): void {
        const output = this.outputWindow;
        if (!output || this.view?.canvas.ownerDocument !== output.document || this.framePending) {
            return;
        }
        this.framePending = true;
        output.requestAnimationFrame(() => {
            if (this.outputWindow !== output) {
                return;
            }
            this.framePending = false;
            this.draw(output.devicePixelRatio);
        });
    }

    private draw(scale: number): void {
        const view = this.view;
        if (!view) {
            return;
        }
        const { canvas, viewport } = view;
        const ctx = canvas.getContext('2d');
        const screen = this.screen;
        if (!ctx || ctx.isContextLost() || !viewport.clientWidth || !viewport.clientHeight) {
            return;
        }
        if (!screen) {
            canvas.style.cursor = '';
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            return;
        }
        if (screen.graphics && !screen.graphics.showText) {
            this.drawGraphics(view, ctx, screen.graphics);
            return;
        }
        canvas.style.cursor = '';
        canvas.style.imageRendering = '';

        const cellWidth = Math.max(4, Math.floor(Math.min(
            viewport.clientWidth / screen.columns, viewport.clientHeight / (2 * screen.lines.length),
        )));
        const cellHeight = 2 * cellWidth;
        const width = cellWidth * screen.columns;
        const height = cellHeight * screen.lines.length;
        canvas.style.width = `${width}px`;
        canvas.style.height = `${height}px`;
        const pixelWidth = Math.round(width * scale);
        const pixelHeight = Math.round(height * scale);
        if (canvas.width !== pixelWidth || canvas.height !== pixelHeight) {
            canvas.width = pixelWidth;
            canvas.height = pixelHeight;
        }
        ctx.setTransform(canvas.width / width, 0, 0, canvas.height / height, 0, 0);
        ctx.font = `${cellHeight}px Consolas, 'DejaVu Sans Mono', monospace`;
        ctx.textBaseline = 'middle';
        ctx.textAlign = 'center';

        const blinkEnabled = screen.blink !== false;
        const backgroundMask = blinkEnabled ? 7 : 15;
        screen.lines.forEach((line, row) => {
            const y = row * cellHeight;
            Array.from(line).forEach((glyph, column) => {
                const attribute = this.attributes[row * screen.columns + column];
                const x = column * cellWidth;
                ctx.fillStyle = screen.palette[(attribute >> 4) & backgroundMask];
                ctx.fillRect(x, y, cellWidth, cellHeight);
                if (blinkEnabled && (attribute & 128) && !this.blinkVisible) {
                    return;
                }
                ctx.fillStyle = screen.palette[attribute & 15];
                if (screen.font && this.fontBanks) {
                    const font = this.fontBanks[(attribute >> 3) & 1];
                    const start = screen.font.characters.indexOf(glyph) * screen.font.height;
                    for (let row = 0; row < screen.font.height; row++) {
                        const bits = font.charCodeAt(start + row);
                        for (let bit = 0; bit < 8; bit++) {
                            if (bits & (128 >> bit)) {
                                ctx.fillRect(x + bit * cellWidth / 8, y + row * cellHeight / screen.font.height,
                                    cellWidth / 8, cellHeight / screen.font.height);
                            }
                        }
                    }
                } else if (glyph > ' ' && glyph !== '\u007f' && glyph !== '\u00a0') {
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

    private drawGraphics(view: ClipperTextView, ctx: CanvasRenderingContext2D, screen: ClipperGraphics): void {
        const { width, height, pixels, palette } = screen;
        const { canvas, viewport } = view;
        const scale = Math.min(viewport.clientWidth / width, viewport.clientHeight / height);
        canvas.style.width = `${Math.floor(width * scale)}px`;
        canvas.style.height = `${Math.floor(height * scale)}px`;
        canvas.style.imageRendering = 'pixelated';
        canvas.style.cursor = screen.cursorVisible && this.running ? 'none' : '';
        if (canvas.width !== width || canvas.height !== height) {
            canvas.width = width;
            canvas.height = height;
        }
        const image = ctx.createImageData(width, height);
        const indexed = atob(pixels);
        const colors = palette.map(color => Number.parseInt(color.slice(1), 16));
        for (let pixel = 0, offset = 0; pixel < indexed.length; pixel++, offset += 4) {
            const color = colors[indexed.charCodeAt(pixel)];
            image.data[offset] = color >>> 16;
            image.data[offset + 1] = (color >>> 8) & 255;
            image.data[offset + 2] = color & 255;
            image.data[offset + 3] = 255;
        }
        ctx.putImageData(image, 0, 0);
    }

    private sendPointer(event: PointerEvent): void {
        const graphics = this.screen?.graphics;
        const canvas = this.view?.canvas;
        if (!canvas || !graphics?.mouse || !this.pointer || this.paused || this.stopping) {
            return;
        }
        const rect = canvas.getBoundingClientRect();
        if (!rect.width || !rect.height) {
            return;
        }
        const x = Math.floor((event.clientX - rect.left) * graphics.width / rect.width);
        const y = Math.floor((event.clientY - rect.top) * graphics.height / rect.height);
        if (x >= 0 && x < graphics.width && y >= 0 && y < graphics.height) {
            if (event.type === 'pointerdown') {
                canvas.focus();
            }
            void this.pointer({ x, y, buttons: event.buttons & 7 })
                .catch(() => this.setStatus('Mouse disconnected'));
        }
    }

    private sendKey(event: KeyboardEvent): void {
        if (!this.input || this.paused || this.stopping || event.isComposing || event.metaKey) {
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
            key = event.code === 'NumpadAdd' ? 'keypad-plus'
                : event.key === 'Tab' && event.shiftKey ? 'backtab'
                : clipperKeys.get(event.key) ?? (event.key.length === 1 ? event.key : undefined);
        }
        if (key !== undefined) {
            event.preventDefault();
            event.stopPropagation();
            void this.input(key).catch(() => this.setStatus('Keyboard disconnected'));
        }
    }

    private stop(): void {
        if (this.cancel && !this.stopping) {
            this.stopping = true;
            this.setStatus('Stopping…');
            void this.cancel().catch(() => this.setStatus('Stop failed'));
        }
    }
}
