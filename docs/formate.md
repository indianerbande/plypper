# Project files, bytecode, and database files

[Deutsch](formate.de.md)

## Project file

`plypper.project.json` is a UTF-8 JSON file. `compile --project` and `run --project` load the same file. All paths in it are absolute or relative to the project file's directory, even when `build.workingDirectory` or `run.workingDirectory` is set. [Example](../beispiele/einstieg/plypper.project.json)

| Field | Type | Meaning |
| --- | --- | --- |
| `version` | Integer | Required. Set it to `1`. |
| `sourceEncoding` | String | Encoding for PRG, PRC, and CH files. Defaults to `cp437`. |
| `build.sources` | List of paths | At least one Clipper source file, such as a `.PRG` or `.PRC`. The first source determines the entry point. |
| `build.clp` | Path | Alternative to `build.sources`. Reads source files in the order listed. |
| `build.output` | Path | Build output. For `build.clp`, it defaults to `build/<CLP-name>.ply` next to the CLP file. Required with `build.sources`. |
| `build.includeDirectories` | List of paths | Additional include directories in search order. Defaults to an empty list. |
| `build.workingDirectory` | Path | Compiler working directory. Defaults to the project directory. |
| `build.warnings` | Boolean | Enables compiler warnings. Defaults to `false`. |
| `run.workingDirectory` | Path | Runtime working directory. Defaults to the project directory. Relative paths to application data are resolved from this directory at startup. |
| `run.textMode` | String | Logical grid in columns × rows. Defaults to `80x25`. Other values are `80x43`, `80x50`, `132x25`, `132x43`, and `132x50`. |
| `run.arguments` | List of strings | Startup arguments for `DOSPARAM()`, for example `["/T:NO"]`. Defaults to an empty list. |

The `build` object is required. `run` is optional. [Project loader](../plypper/project.py)

## CLP compilation lists

A CP437-encoded `.CLP` file contains one source path per line. Relative paths are resolved from the directory containing the list. Plypper processes files in the order listed and uses that order to determine the entry point. It supports empty lines, DOS path separators, and the DOS end-of-file character.

```sh
python -m plypper compile --clp Altprojekt.CLP
python -m plypper run --clp Altprojekt.CLP
```

By default, the compiler writes `build/Altprojekt.ply` alongside the CLP file, and the program starts from the CLP directory. A `plypper.project.json` in that directory supplies additional include paths, warning settings, and working directories. If `build.clp` points to the same list, the project's `build.output` also applies. This gives each list its own default output when several CLP files share a directory.

## Print and text files

`SET DEVICE TO PRINTER` redirects positioned `@ … SAY` output to a CP437 file. The default destination is `<program-name>.PRN` in the working directory. Use `SET PRINTER TO` to set the path. Output preserves page breaks and control characters supplied by the program. `SET ALTERNATE TO` and `SET ALTERNATE ON` write `?` and `??` output to a text file, as Clipper programs might do when creating INI files.

## Compiled programs

The Explorer's **Run** command uses `python -m plypper run --artifact <file.ply>`. For the output of a project file, it uses that project's working directory, text mode, and program arguments. If a CLP list with the same base name sits next to the `build` directory, the settings for that CLP or the directory containing it apply. A standalone `.ply` file starts from its own directory.

A `.ply` file contains a JSON object. The compiler writes it in ASCII with JSON escapes for non-ASCII characters.

| Field | Meaning |
| --- | --- |
| `format` | The `plypper-bytecode` identifier. |
| `version` | Format version. The runtime reads versions 1 through 5. New builds using Class(y) use version 5. |
| `classy` | Identifies a program using the Class(y) profile from version 4 onward. |
| `entry` | Symbol for the entry routine. |
| `initializers` | Ordered list of symbols initialized at startup. |
| `routines` | Routines keyed by symbol. Each entry contains the parameters and the bytecode operations. |

To run a program, use the `.ply` file with the runtime and any application data it needs. Keep the PRG and CH sources to modify programs or rebuild them with a different version of the toolchain. [Linker and format identifier](../plypper/compiler.py) · [CLI bytecode output](../plypper/__main__.py)

## Compiler diagnostics

`compile --diagnostics-format json` writes exactly one UTF-8 JSON array to `stderr`. It writes `[]` when there are no diagnostics. Each entry contains `file`, `line`, `column`, `severity`, `code`, and `message`. Source paths are absolute, line numbers start at 1, and `column` is currently `null`. Errors without a source location use `null` for `file`, `line`, and `code`. The build exits with 0 on success, 2 on compiler errors, and 1 on project, link, or file errors. Clipper-compatible CP437 text remains the default.

## DBF, indexes, and memos

Plypper reads and writes OEM DBF tables with character (`C`), numeric (`N`), logical (`L`), date (`D`), and text memo (`M`) fields. Character fields and text memos use CP437. A DBF may have companion files for memos and indexes, depending on its driver.

| Driver | Memos | Indexes and verified profile |
| --- | --- | --- |
| `DBFNTX` | DBT with 512-byte blocks. | NTX with 1,024-byte pages. Covered variants include composite keys, duplicate keys, descending order, and unique indexes. [NTX interchange](../referenz/dos/fall02/README.md) · [Descending indexes](../referenz/dos/fall39/README.md) |
| `DBFCDX` | FPT text memos. | CDX with 512-byte pages. Covered variants include structural and separate CDX files, multiple tags, several key types, and unique, descending, and conditional tags. [FPT and CDX interchange](../referenz/dos/fall66/README.md) · [Separate CDX files](../referenz/dos/fall68/README.md) · [Conditional tags](../referenz/dos/fall69/README.md) |
| `DBFNDX` | DBT with 512-byte blocks. | Separate NDX files with 512-byte pages. Covered variants include duplicate and unique keys, expressions, indexed seeks, and DOS file exchange. [Driver and compatibility coverage](referenz/dbfndx.md) |
| `DBFMDX` | dBASE IV DBT with length-prefixed text memos. | Production and separate MDX files with named tags. Covered variants include sorting, seeks, conditional tags, and DOS file exchange. [Driver and compatibility coverage](referenz/dbfmdx.md) |
| `DBFMEMO` | FlexFile 3 text memos in DBV or FPT over DBFNTX. | NTX with DOS file exchange and `DbSeek()`. [Driver and compatibility coverage](referenz/dbfmemo.md) |
| `DBFBLOB` | Standalone FlexFile 3 store in DBV. | Direct BLOB blocks and root values. [BLOB functions and file exchange](referenz/dbfblob.md) |

When switching between Clipper and Plypper, close the table and copy the DBF, memo, and index files together. Local Plypper processes coordinate writes through `.<filename>.plypper-locks`. For recovery after a process exits abnormally, Plypper uses `.<filename>.plypper-journal`. Concurrent access by different runtimes or over a network share needs separate verification. [Locking test](../tests/test_shared_database.py) · [Recovery tests](../tests/test_database_commit.py)

### Import and export DBF records

```clipper
USE BESTAND
APPEND FROM ZUGANG FIELDS ARTNR, MENGE FOR MENGE > 0
COPY TO AUSZUG FIELDS ARTNR, MENGE FOR MENGE > 0
```

`APPEND FROM` reads the source in physical order and writes to the current work area. It matches fields by name. Fields with the same name must have the same data type. When widths differ, Plypper uses the destination table's layout. An import from the same file opened in shared mode is limited to the records present at the start of the command.

`COPY TO` follows the active index and the current work area's filter. A `FIELDS` list also determines the column order in the new table. The export copies records and memos. The source indexes stay with the source table. Plypper rejects an open destination or a destination with an existing CDX file of the same base name.

Both commands support record scopes through `FOR`, `WHILE`, `NEXT`, `RECORD`, `REST`, or `ALL`. File names can be literals or expressions in parentheses. The default extension is `.DBF`. With no `VIA` clause, the command uses the current work area's driver. When DBFMEMO is the active or default driver, the command uses the driver selected with `RddSetDefault()`. `VIA "DBFNTX"` and `VIA "DBFCDX"` allow transfers between DBT and FPT text memos. [DBFNTX and record scopes](../referenz/dos/fall97/README.md) · [DBFCDX, memo interchange, and error objects](../referenz/dos/fall98/README.md)
