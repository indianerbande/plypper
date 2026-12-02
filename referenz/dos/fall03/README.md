# Case 03 — GET and READ

[Deutsch](README.de.md)

Measured on November 21, 2026 with CA-Clipper 5.3 Intl. and its bundled Blinker in DOSBox-X. [MASK.PRG](MASK.PRG) shows an item form with a six-character name (`PICTURE "@!"`) and a two-digit code (`PICTURE "99"`, default `12`). `VALID` requires a name and a code greater than ten. `SET CONFIRM ON` makes a filled field wait for confirmation.

| Key sequence | Observation in Clipper and Plypper |
| --- | --- |
| `l e x`, Backspace, `o`, Enter, `4 2`, Enter | Accepts `LEO` and `42`. |
| `l e x`, Left, `o`, Enter, `4 2`, Enter | The cursor puts `o` in place of `x`. The result is again `LEO` and `42`. |
| Enter, `a d a`, Tab, `0 5`, Enter, `2 7`, Enter | `VALID` rejects the empty name and code `5`. Input stays in the same field on each rejection. Tab accepts `ADA`, and the repeated code entry accepts `27`. |
| `z o`, Escape | The name remains empty and the code remains `12`. `VALID` is skipped. `UPDATED()` is false. |
| `a d a`, Enter, `4`, Escape | The confirmed name `ADA` is retained. The active code reverts to `12`. `UPDATED()` is true. |
| `a d a`, Enter, `0 5`, Enter, Escape | `VALID` rejects `5`. Escape restores code `12` and keeps `ADA`. |

After exiting with Enter, `LASTKEY()` reports `13`. After Escape it reports `27`. When leaving the name field with Tab, the validator sees `9`.

## Verification

Run this from the repository root.

```sh
python3 referenz/fall03.py
```

The test rebuilds the form under DOS and in Plypper. The six sequences from [tasten.json](tasten.json) go to the BIOS key buffer in DOS and to standard input in Plypper. The DOS run uses a small COM helper generated for the test with BIOS function `INT 16h/AH=05h`. Each runtime's `READ` then processes the same keys.

All six result files match byte for byte. They contain the order of validator calls, candidate values and returns, `LASTKEY()`, `UPDATED()`, final values, and three screen text lines before and after input. The [DOS recordings](erwartet) preserve line endings and field padding.

## Run interactively

Run this in a macOS or Linux terminal from the repository root.

```sh
projekt="$PWD"
lauf=$(mktemp -d)
python3 -m plypper compile -o "$lauf/MASK.ply" referenz/dos/fall03/MASK.PRG
(cd "$lauf" && PYTHONPATH="$projekt" python3 -m plypper run MASK.ply)
```

The form appears at its specified row and column positions. The run writes `RESULT.TXT` in the working directory.
