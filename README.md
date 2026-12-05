<h1><img src="docs/assets/plypper-logo.png" alt="Plypper" width="600"></h1>

[Deutsch](README.de.md)

Plypper brings CA-Clipper 5.3 programs to modern computers. The compiler translates PRG source files into platform-independent bytecode. The runtime executes it, opens DBF files, and reproduces Clipper's text interfaces. The optional desktop IDE provides project builds, an output window, and a debugger.

The project is under active development. It supports documented parts of CA-Clipper 5.3, Clipper Tools 3, Class(y) 2.4b, SuperClass, and Flipper 5.0. If you're getting an old program running again, a small example of a missing command or a difference in behavior helps us improve compatibility. [Compatibility profiles](docs/clipper-syntax.md) · [MIT license](LICENSE)

[Documentation](docs/README.md) · [How-tos](#reference-and-how-tos) · [Contributing](CONTRIBUTING.md) · [Open an issue](https://github.com/reitboeck/plypper/issues/new/choose)

## Run your first project

You'll need Python 3.10 or later. Clone, build, and run the example from your terminal.

```sh
git clone https://github.com/reitboeck/plypper.git
cd plypper
python -m plypper compile --project beispiele/einstieg/plypper.project.json
python -m plypper run --project beispiele/einstieg/plypper.project.json
```

The program calculates the total for three items at 12.50 each. The terminal displays `Bestellwert: 37.50` (order total). The main procedure calls a function in a second PRG module. The project file specifies the source order and the path to the `einstieg.ply` output. [Main procedure](beispiele/einstieg/main.prg) · [Order function](beispiele/einstieg/bestellung.prg) · [Project file](beispiele/einstieg/plypper.project.json)

## Reference and how-tos

| Area | Reference | Example to try |
| --- | --- | --- |
| CA-Clipper 5.3 | [Commands](docs/referenz/clipper-befehle.md) · [Functions](docs/referenz/clipper-funktionen.md) | [Create, index, and export a DBF table](docs/howtos/clipper-dbf.md) |
| Clipper Tools 3 | [Commands and functions](docs/referenz/clipper-tools.md) | [Format a parts list](docs/howtos/tools-text.md) |
| TPC.LIB | [Runtime profile and functions](docs/referenz/tpc.md) | [Read an INI file and check a transfer packet](referenz/dos/fall144/README.md) |
| OOP.LIB | [OOP profile and 62 exports](docs/referenz/oop.md) | [Check input in the Plischka inventory filter](referenz/dos/fall148/README.md) |
| RCOOP.LIB | [RCOOP profile and 174 exports](docs/referenz/rcoop.md) | [Exchange a DBF and NTX index with DOS](referenz/dos/fall155/README.md) |
| REICOM.LIB | [REICOM profile and 44 exports](docs/referenz/reicom.md) | [Compare PopUp with both DOS libraries](referenz/dos/fall160/README.md) |
| DIO4CL53.LIB | [DIO profile and 153 entry points](docs/referenz/dio4cl53.md) | [Compare named windows with DOS](referenz/dos/fall164/README.md) |
| DIO4CL52.LIB | [DIO profile and 158 entry points](docs/referenz/dio4cl52.md) | [Compare named windows with DOS](referenz/dos/fall168/README.md) |
| DIOLIB52.LIB (WCL 3.0) | [DIO profile and 140 entry points](docs/referenz/diolib52.md) | [Compare named windows with DOS](referenz/dos/fall174/README.md) |
| DIOCLIP5.LIB (Fax/Telex) | [DIO profile and 140 entry points](docs/referenz/dioclip5.md) | [Compare the Fax/Telex menu with DOS](referenz/dos/fall183/README.md) |
| Flipper 5.0 | [VGA, palette, and input](docs/referenz/flipper.md) | [Draw a VGA pattern](docs/howtos/flipper-vga.md) |
| Class(y) 2.4b | [Classes and messages](docs/referenz/classy.md) | [Build a counter and a subclass](docs/howtos/classy-zaehler.md) |
| SuperClass | [Header commands and runtime](docs/referenz/superclass.md) | [Build an account and a bonus subclass](docs/howtos/superclass-konto.md) |
| BASECLS.LIB | [Classes and compatibility coverage](docs/referenz/basecls.md) | [Compare points and containers with DOS](referenz/dos/fall188/README.md) |
| DBFNDX.LIB | [Driver and compatibility coverage](docs/referenz/dbfndx.md) | [DOS comparison](referenz/dos/fall209/README.md) |
| DBFMDX.LIB | [Driver and compatibility coverage](docs/referenz/dbfmdx.md) | [DOS comparison](referenz/dos/fall211/README.md) |
| DBFMEMO.LIB | [Driver and compatibility coverage](docs/referenz/dbfmemo.md) | [DOS comparison](referenz/dos/fall213/README.md) |
| DBFBLOB.LIB | [BLOB functions and file exchange](docs/referenz/dbfblob.md) | [DOS comparison](referenz/dos/fall215/README.md) |
| DBXSTORE.LIB | [DBX files and compatibility coverage](docs/referenz/dbxstore.md) | [DOS comparison](referenz/dos/fall217/README.md) |
| CLIPPER.LIB / EXTEND.LIB | [Library functions and DOS coverage](docs/referenz/ca-clipper.md) | [DOS comparison](referenz/dos/fall219/README.md) |
| OBJECTDB.LIB | [Profile and compatibility](referenz/dos/objectdb/README.md) | [DOS comparisons](referenz/dos/objectdb/TRANSACT.PRG) |

## Install and use the toolchain

```sh
python -m pip install .
plypper compile -w -o einstieg.ply beispiele/einstieg/main.prg beispiele/einstieg/bestellung.prg
plypper run einstieg.ply
```

Installation makes the `plypper` command and the standard headers available. Use `python -m pip wheel --no-deps --wheel-dir dist .` to build a wheel for installation with Python on another computer.

`compile --project` and `run --project` look for `plypper.project.json` in the current directory. Pass a file path to load a project from another location. When building, `-o` overrides the project's output path, `-I` adds include directories, and `-w` enables warnings. Relative paths passed to these options are resolved from the directory in which you invoke the command. [Project files, bytecode, diagnostics, and DBF interchange](docs/formate.md)

## Desktop IDE

The Electron-based Theia application is in `ide/`. The Windows build uses Node.js 22.12 or later in the 22 series and the Visual Studio Build Tools with the Desktop development with C++ workload. When launched from the checkout, the IDE uses that checkout's toolchain. It starts `python` on Windows and `python3` on macOS and Linux. Set `PLYPPER_PYTHON` to use another interpreter.

```sh
cd ide
npm ci
npm run build
npm start
```

In the IDE, choose **File → Open Project Folder**, open `beispiele/einstieg`, and mark the folder as trusted. The IDE reads and saves `.PRG`, `.PRC`, `.CH`, and `.CLP` files in CP437, highlights Clipper and Class(y) syntax, and reports characters outside that code page.

- **Project → Build Project** (`F9`) saves and builds the project. Click an entry in **Project → Problems** to open the corresponding source line.
- **Project → Build and Run** (`Ctrl+F9`) builds the project and opens **Clipper Text**. The output remains visible after the program exits. Click **Stop** or close the window to end a running process.
- Right-click a `.CLP` file in the Explorer for **Compile** and **Compile and Run**. Both commands compile and link the sources in the order listed. **Compile and Run** starts the result in **Clipper Text** after linking succeeds. [CLP files and project settings](docs/formate.md#clp-compilation-lists)
- Right-click a `.ply` file and choose **Run** to start the selected bytecode directly in **Clipper Text**. [Working directory and program arguments](docs/formate.md#compiled-programs)
- Set a breakpoint on the assignment to `nSumme` and choose **Debug → Debug Project** (`F5`). Look under **Variables → Locals** for `nAnzahl` and `nPreis`. Press `F11` to step into `Bestellwert()`, `Shift+F11` to step out, and `F10` to step over to the next line. [Breakpoint in the example](beispiele/einstieg/main.prg#L6)

On Windows x64, run `npm run package:windows` after `npm ci` to build an unsigned installer in `ide/dist/`. It installs per user and includes the Python interpreter for the compiler, runtime, and debugger.

## Text window and standalone programs

```sh
plypper run --window --text-mode 132x50 einstieg.ply
```

The Tk text window requires Tkinter. It defaults to a grid of 80 × 25 characters. Both 80 and 132 columns are available with 25, 43, or 50 rows. Resizing the window changes the scale. `SETMODE(nRows, nColumns)` changes the program's logical grid. In the IDE, **Text resolution** changes the grid the next time the program waits for a key. [Text display and protocol](docs/textbildschirm.md)

```sh
python -m pip install ".[bundle]"
plypper bundle einstieg.ply --name MeinProgramm
```

The build produces an EXE on Windows or an app bundle on macOS under `dist/`. The bundle includes the bytecode, Python, and Plypper. Build it on the target operating system. On Windows it opens a console by default. `--window` uses a Tk window as the macOS app does. Code signing and notarization are separate steps for public distribution of a macOS app with Gatekeeper. [PyInstaller platform details](https://pyinstaller.org/en/stable/usage.html#building-macos-app-bundles)

Distribute DBF files and other application data separately. Relative paths are resolved from the startup directory. If macOS launches the app in the root directory, the app uses `~/Library/Application Support/MeinProgramm`.

## Run the tests locally

```sh
python referenz/plattform.py
python -m unittest discover -s tests -v
```

The first command compares results with recorded DOS expectations. Some host file systems return files in a different order in case 56. The second command covers concurrent access, crash recovery, the text window, debugging, and other features. On Linux, run the window test with `xvfb-run -a python -m unittest discover -s tests -v`.

Fresh comparisons with the original are optional and use separately installed local DOS tools. [DOS reference cases and setup](referenz/dos/README.md)

[Contributing to the toolchain, reference cases, and documentation](CONTRIBUTING.md)
