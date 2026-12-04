# ObjectDB · Plypper profile and DOS reference

[Deutsch](README.de.md)

Set `PLYPPER_LIBRARY_PROFILE=objectdb` to enable the ObjectDB classes. `Db()`, `Table()` and `Column()` use Plypper's Class(y) runtime. The profile handles the archived `OBJECTDB.CH` and `DDL.CH` headers, NTX key declarations, and the data dictionary. The DDL test links the application's generated `ObjectDB()` routine as a separate module.

| Test | Coverage |
| --- | --- |
| [CHECK.PRG](CHECK.PRG) | `Db():Version()` returns `1.2j`. |
| [DDLMAIN.PRG](DDLMAIN.PRG) and [SCHEMA.PRG](SCHEMA.PRG) | Schema from the original headers, primary key, foreign key with a generated index, `SET TIMEOUT`, and `SET IMPLICIT TRANSACTIONS`. |
| [TRANSACT.PRG](TRANSACT.PRG) | Local test user, correct and incorrect passwords, connection, transaction state, savepoints, commit and rollback. |
| [DATA.PRG](DATA.PRG) | Creation and reopening of a DBF containing two records. The comparison includes DBF fields and record bytes. |
| [INDEX.PRG](INDEX.PRG) | Primary-key defaults, case sensitivity, uniqueness and index numbering. |
| [RULE.PRG](RULE.PRG) | Explicit and default foreign-key rules, with the original error for mismatched column widths. |
| [KEYFILES.PRG](KEYFILES.PRG) | Six NTX-format column orders for character, numeric, date, logical and mixed-direction keys, plus the internal `.K01` order for deleted records. The comparison checks the stored expressions, key bytes and record numbers, including duplicates. [READKEY.PRG](READKEY.PRG) checks file exchange in both directions. |
| [VLF.PRG](VLF.PRG) | VLF is declared as type `V` with width and decimals zero. With a primary key, DBFNTX stores it as an `M(10)` field in a DBT. [VLFREAD.PRG](VLFREAD.PRG) checks multi-block and empty text in both directions. |
| [BINARY.PRG](BINARY.PRG) | `D2Bin()` and `Bin2D()` using ODBMSC8 in DOS. |
| [CTXDOS.PRG](CTXDOS.PRG) | Both original archives report `DBFNTX/0/Operation not supported` when `Context():New()` runs under Clipper 5.3 and DBFNTX. |
| [LOGDOS.PRG](LOGDOS.PRG) | Both original archives leave a DBF-format `.LOG` and an empty `.ODB` in `LOG PATH` after an interrupted transaction with no record changes. |
| [LOGIMAGE.PRG](LOGIMAGE.PRG) | Both original TXLOG implementations write typed before and after images. Plypper reads strings, integers, floating-point numbers, dates, logical values and NIL, including entries with only one image. |
| [LOGCHECK.PRG](LOGCHECK.PRG), [LOGAPPLY.PRG](LOGAPPLY.PRG) and [LOGREAD.PRG](LOGREAD.PRG) | Both original archives produce a native log. Plypper validates and undoes updates, an insertion and a deletion. CA-Clipper reads the restored DBF, DBT and indexes. |
| [LOGLOGIN.PRG](LOGLOGIN.PRG) | Plypper logs in with the interrupted DOS user catalog from each archive and uses its log automatically. CA-Clipper then reads the restored records, memo and index order. |

Plypper supports natural and indexed contexts, field access, insertion, updates and deletion. An index can be selected by alias, number or declaration. `Seek()` accepts compound and partial keys. A [Plypper test](../../../tests/test_objectdb.py) checks cursor independence, uniqueness checks, an index opened after a savepoint, changes to a conditional index on deletion and rollback, persistence after commit, and writes to nontransactional tables. The original DBFNTX error blocks direct DOS comparison of those context operations.

Plypper applies `CASCADE`, `NULLIFY` and `RESTRICT` on parent updates and deletions. The host tests exercise composite foreign keys, cascading through multiple tables, and restoring an entire write when a dependent record rejects it. A regular key value of zero remains distinct from a null foreign key. Cascades across tables with different transaction modes run outside an open transaction.

For commits spanning multiple tables, Plypper saves an undo journal under the configured `LOG PATH` or, by default, the database directory. The next `Db():Open()` restores the DBFs and their companion files after a process abort in the middle of the commit. The host test interrupts a running process after its first DBF write, checks recovery byte for byte, and retries the commit. This uses the Plypper journal format.

Plypper sessions can read concurrently with a writer. Each database directory allows one writer at a time. Readers see committed DBF, DBT and index data during an open transaction. A second writer waits up to `nTimeout` seconds, or receives ObjectDB error 952 immediately when the timeout is zero. A buffered context whose record changed reports error 901. The two-process test covers commit, rollback, a waiting writer and recovery from a process abort while another session has the tables open. This coordination applies to Plypper sessions.

The profile maintains the tested column indexes and the internal deletion order with the DBF. Application-defined temporary, conditional and expression indexes use the host evaluator and remain in memory. The native `.LOG` contains `TABLE`, `RECORD`, `PREIMAGE` and `POSTIMAGE`. Image fields reference typed values in the companion `.ODB`. The tests use the original TXLOG writers directly. Normal DOS context creation still fails in the available runtime.

Inspect a native log as JSON with the command below. Both files are read without changing them. The output distinguishes an absent image, NIL in an image, and an empty date.

```sh
python3 -m plypper objectdb-log LOG/OD000000.LOG
```

Add `--dbf-dir` to check the DBFs against the log backwards, without writing files. `--table ALIAS=FILE` maps a log table name to a different DBF filename. The check reports matching images, gaps, and conflicting or incomplete images.

In Plypper, a connected ObjectDB application can explicitly call `Db():RecoverLog("LOG/OD000000.LOG")`. This requires declared writable transactional tables and no active transaction. Plypper validates complete image chains against the current records, rejects unknown indexes or inconsistent declarations, and writes the restored DBF, DBT and index data in one transaction. An inserted row is marked deleted and a deleted row can be recalled when the matching DBF slot still exists. The method returns the number of records changed and leaves the original log pair intact.

After verifying the password, `Db():LogOn()` uses the interrupted account's log name (field `F4` of `SYSUSERS.DBF`) when its transaction flag (`F5`) is set. Place the original `.LOG` and `.ODB` in the configured `LOG PATH`, or in the database directory when no log path is specified. Stop the DOS session and declare the corresponding tables and indexes before logging in. Plypper rolls back the logged changes and clears the flag before returning success. The application can then call `Db():Open()` as usual. An incomplete pair or a conflicting record produces error 913 and keeps the interrupted flag set for a retry.

Plypper leaves both original files intact and saves a receipt in `.plypper-objectdb-*.dos-logs` alongside them. The restored data and receipt are published together. A restart during publication can retry, and a restart after publication cannot apply the same unchanged log a second time. An existing pair belonging to an inactive account is left untouched. The DOS comparison uses each archive's original log writer and user catalog plus a DOS readback of the result. The automatic login step runs in Plypper.

`OBJECTDB.LIB` has 186 public symbols. `ODBMSC8.LIB` has 187, and the libraries share 53 names. `OBJECTDB.LIB` embeds Class(y) modules. The DOS test links `ODBMSC8.LIB` with the installed `CLASSY.LIB`. [OBJECTDB exports](erwartet/OBJECTDB.TXT) · [ODBMSC8 exports](erwartet/ODBMSC8.TXT)

Run `python3 referenz/objectdb.py` to compare Plypper with recorded DOS results. To run with `--dos`, set `OBJECTDB_ROOT` to the installation containing `LIB` and `INCLUDE`. This option also checks the export inventories, the original headers, and the Context error. `--inventory` verifies the archive exports alongside the recorded comparisons.
