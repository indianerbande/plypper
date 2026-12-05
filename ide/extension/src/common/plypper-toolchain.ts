export const projectFileName = 'plypper.project.json';
export const plypperDebugType = 'plypper';
export const plypperToolchainPath = '/services/plypper-toolchain';
export const PlypperToolchain = Symbol('PlypperToolchain');
export const clipperTextModes = ['80x25', '80x43', '80x50', '132x25', '132x43', '132x50'] as const;
export type ClipperTextMode = typeof clipperTextModes[number];

export interface BuildDiagnostic {
    readonly uri: string | null;
    readonly line: number | null;
    readonly column: number | null;
    readonly severity: 'error' | 'warning';
    readonly code: string | null;
    readonly message: string;
}

export interface BuildResult {
    readonly exitCode: number;
    readonly diagnostics: BuildDiagnostic[];
}

export interface RunResult {
    readonly exitCode: number;
    readonly stderr: string;
    readonly stopped?: boolean;
}

export interface ClipperScreen {
    readonly columns: number;
    readonly font?: { readonly characters: string; readonly height: number; readonly normal: string; readonly bright: string };
    readonly lines: readonly string[];
    readonly attributes: string;
    readonly blink?: boolean;
    readonly palette: readonly string[];
    readonly cursor: { readonly row: number; readonly column: number; readonly style: number } | null;
    readonly graphics?: ClipperGraphics;
}

export interface ClipperGraphics {
    readonly width: number;
    readonly height: number;
    readonly pixels: string;
    readonly palette: readonly string[];
    readonly mouse: boolean;
    readonly cursorVisible: boolean;
    readonly showText?: boolean;
}

export interface ClipperPointer {
    readonly x: number;
    readonly y: number;
    readonly buttons: number;
}

export interface PlypperToolchainClient {
    onScreen(screen: ClipperScreen): Promise<void>;
}

export interface PlypperToolchain {
    build(projectUri: string): Promise<BuildResult>;
    run(projectUri: string): Promise<RunResult>;
    notifyKey(key: string): Promise<void>;
    notifyPointer(pointer: ClipperPointer): Promise<void>;
    setTextMode(mode: ClipperTextMode): Promise<void>;
    stop(): Promise<void>;
}
