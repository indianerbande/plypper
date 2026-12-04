import json
import os
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
import tempfile
import time
import unittest

from plypper.dbf import Table
from plypper.ntx import HEADER, KEY_PREFIX, WORD, read_index
from plypper.objectdb_native_log import IMAGE_POINTER


ROOT = Path(__file__).resolve().parents[1]
PROGRAM = """
PROCEDURE Main()
LOCAL database := Db(), first, second, a, b
database:Define("Sample")
first := MakeTable(database,"FIRST")
second := MakeTable(database,"SECOND")
OdAddUser("FIXTURE","DEMO",0)
IF ! database:LogOn("FIXTURE","DEMO")
   ErrorLevel(1)
   RETURN
ENDIF
database:Open()
a := Context():New(first)
b := Context():New(second)

database:Begin()
InsertRecord(a,"A",7)
InsertRecord(b,"B",11)
database:Save("stable")
a:Flds:Qty:Value := 9
a:PutRec()
InsertRecord(b,"C",12)
database:Rollback("STABLE")
a:GoTop()
b:GoTop()
IF a:Flds:Qty:Value != 7 .OR. b:NumRecs() != 1
   ErrorLevel(2)
   RETURN
ENDIF
IF ! database:Commit()
   ErrorLevel(3)
   RETURN
ENDIF

database:Begin()
a:GoTop()
a:FldPut("QTY",101)
a:PutRec()
b:GoTop()
b:DelRec()
IF b:NumRecs() != 1
   ErrorLevel(4)
   RETURN
ENDIF
ErrorLevel(7)
RETURN

STATIC FUNCTION MakeTable(database,name)
LOCAL table := Table():New(database,name,name,"Fixture",.T.)
Column():New(table,"CODE","C",5)
Column():New(table,"QTY","N",5,0)
NtxIndex():New(table,"ID",{"CODE"},,.F.,.T.)
RETURN table

STATIC PROCEDURE InsertRecord(context,code,quantity)
context:NewRec()
context:Flds:Code:Value := code
context:FldPut("QTY",quantity)
context:AddRec()
RETURN
"""


INDEXED = """
PROCEDURE Main()
LOCAL database := Db(), table, natural, keyed, temporary, audit, rejected, filtered, expression
database:Define("Sample")
table := Table():New(database,"ITEMS","ITEMS","Fixture",.T.)
Column():New(table,"CODE","C",5)
Column():New(table,"QTY","N",5,0)
NtxIndex():New(table,"MIX",{"CODE","QTY"},{.F.,.T.})
NtxIndex():New(table,"TEMP",{"QTY"},,,,,,.T.)
NtxIndex():New(table,"QTY",{"QTY"},,,,.T.)
NtxIndex():New(table,"LIVE",{"CODE"},,,,,,.T.,"QTY>6 .AND. !DELETED()")
NtxIndex():New(table,"DOUBLE",,,,,,"QTY*2")
audit := Table():New(database,"AUDIT","AUDIT","Outside the transaction",.F.)
Column():New(audit,"CODE","C",5)
Column():New(audit,"QTY","N",5,0)
OdAddUser("FIXTURE","DEMO",0)
database:LogOn("FIXTURE","DEMO")
database:Open()
natural := Context():New(table)
InsertRecord(natural,"B",5)
InsertRecord(natural,"a",7)
InsertRecord(natural,"A",9)
keyed := Context():New(table,2)
IF keyed:RecNo != 3 .OR. keyed:Pos != 1
   ErrorLevel(1)
   RETURN
ENDIF
keyed:Skip(1)
IF keyed:RecNo != 2 .OR. ! keyed:Seek({"a"}) .OR. ! keyed:Found .OR. keyed:RecNo != 3
   ErrorLevel(2)
   RETURN
ENDIF
natural:GoTop()
IF natural:RecNo != 1 .OR. keyed:RecNo != 3 .OR. ! keyed:Seek({"a",7}) .OR. keyed:RecNo != 2
   ErrorLevel(3)
   RETURN
ENDIF
IF keyed:Seek({"az"},.T.) .OR. keyed:Eof() .OR. keyed:RecNo != 1
   ErrorLevel(4)
   RETURN
ENDIF
IF keyed:Seek({"ZZ"}) .OR. ! keyed:Eof()
   ErrorLevel(5)
   RETURN
ENDIF
InsertRecord(natural,"Y",1)
keyed:Skip(-1)
IF keyed:RecNo != 4 .OR. keyed:Eof()
   ErrorLevel(12)
   RETURN
ENDIF
ErrorBlock({|err| Break(err)})
BEGIN SEQUENCE
   InsertRecord(natural,"DUP",7)
RECOVER USING rejected
END SEQUENCE
IF ValType(rejected) != "O" .OR. rejected:SubCode != 926 .OR. table:NumRecs() != 4
   ErrorLevel(13)
   RETURN
ENDIF
keyed:GoTop()
keyed:Skip(-1)
IF ! keyed:Bof() .OR. keyed:Eof()
   ErrorLevel(6)
   RETURN
ENDIF

database:Begin()
natural:GoTop()
natural:FldPut("QTY",11)
natural:PutRec()
database:Save("stable")
natural:FldPut("QTY",77)
natural:PutRec()
temporary := Context():New(table,"temp")
IF ! temporary:Seek({77})
   ErrorLevel(8)
   RETURN
ENDIF
database:Rollback("STABLE")
IF temporary:Seek({77}) .OR. ! temporary:Seek({11}) .OR. temporary:RecNo != 1
   ErrorLevel(9)
   RETURN
ENDIF
keyed:SetIndex("mix")
IF ! keyed:Seek({"b",11}) .OR. keyed:Seek({"b",77}) .OR. ! database:Commit()
   ErrorLevel(10)
   RETURN
ENDIF
expression := Context():New(table,"DOUBLE")
IF ! expression:Seek({22}) .OR. expression:RecNo != 1
   ErrorLevel(17)
   RETURN
ENDIF
filtered := Context():New(table,"LIVE")
IF filtered:NumRecs() != 3 .OR. filtered:Seek({"y"})
   ErrorLevel(14)
   RETURN
ENDIF
database:Begin()
natural:GoTop()
natural:DelRec()
IF filtered:Seek({"b"}) .OR. filtered:NumRecs() != 2
   ErrorLevel(15)
   RETURN
ENDIF
database:Rollback()
IF ! filtered:Seek({"b"}) .OR. filtered:NumRecs() != 3
   ErrorLevel(16)
   RETURN
ENDIF
database:Begin()
natural:GoBottom()
natural:DelRec()
IF ! database:Commit()
   ErrorLevel(18)
   RETURN
ENDIF
database:Begin()
natural:GoTop()
natural:FldPut("CODE","Z")
natural:PutRec()
IF ! keyed:Seek({"z"})
   ErrorLevel(11)
   RETURN
ENDIF
InsertRecord(Context():New(audit),"DONE",42)
ErrorLevel(7)
RETURN

STATIC PROCEDURE InsertRecord(context,code,quantity)
context:NewRec()
context:FldPut("CODE",code)
context:FldPut("QTY",quantity)
context:AddRec()
RETURN
"""


FOREIGN_KEYS = """
PROCEDURE Main()
LOCAL database := Db(), parent, child, line, optional, guard, required
LOCAL cp, cc, cl, co, cg, cr
database:Define("Sample")
parent := MakeTable(database,"PARENT",.T.)
child := MakeTable(database,"CHILD",.T.)
line := MakeTable(database,"LINE",.F.)
optional := MakeTable(database,"OPTIONAL",.F.)
guard := MakeTable(database,"GUARD",.F.)
required := MakeTable(database,"REQUIRED",.F.,.T.)
Rule():New(parent,{"CODE","ID"},child,"CASCADE","CASCADE")
Rule():New(child,{"CODE","ID"},line,"CASCADE","CASCADE")
Rule():New(parent,{"CODE","ID"},optional,"NULLIFY","NULLIFY")
Rule():New(parent,{"CODE","ID"},guard,"RESTRICT","RESTRICT")
Rule():New(parent,{"CODE","ID"},required,"NULLIFY","NULLIFY")

OdAddUser("FIXTURE","DEMO",0)
database:LogOn("FIXTURE","DEMO")
database:Open()
cp := Context():New(parent)
cc := Context():New(child)
cl := Context():New(line)
co := Context():New(optional)
cg := Context():New(guard)
cr := Context():New(required)
ErrorBlock({|err| Break(err)})

IF ErrorCode({|| Insert(cc,"X",11)}) != 923 .OR. child:NumRecs() != 0
   ErrorLevel(1)
   RETURN
ENDIF
Insert(cp,"A",0)
Insert(cp,"B",7)
Insert(cc,"a",0)
Insert(cl,"A",0)
Insert(co,"A",0)
Insert(cg,"B",7)
Insert(cr,"A",0)
IF co:Flds:Id:IsNull .OR. co:FldGet("ID") != 0
   ErrorLevel(2)
   RETURN
ENDIF
IF ErrorCode({|| cp:DelRec()}) != 903
   ErrorLevel(3)
   RETURN
ENDIF
cp:GoTop()
IF ErrorCode({|| Change(cp,"C",9)}) != 925
   ErrorLevel(4)
   RETURN
ENDIF
cp:GoTop()
cc:GoTop()
cl:GoTop()
co:GoTop()
IF cp:FldGet("CODE") != "A" .OR. cc:FldGet("ID") != 0 .OR. cl:FldGet("ID") != 0 .OR. co:Flds:Id:IsNull
   ErrorLevel(5)
   RETURN
ENDIF
cr:DelRec()
database:Begin()
database:Save("base")
IF ! Change(cp,"C",9)
   ErrorLevel(6)
   RETURN
ENDIF
cc:GoTop()
cl:GoTop()
co:GoTop()
IF cc:FldGet("CODE") != "C" .OR. cc:FldGet("ID") != 9 .OR. cl:FldGet("ID") != 9 .OR. ! co:Flds:Id:IsNull
   ErrorLevel(8)
   RETURN
ENDIF
database:Rollback("BASE")
cp:GoTop()
cc:GoTop()
cl:GoTop()
co:GoTop()
IF cp:FldGet("CODE") != "A" .OR. cc:FldGet("ID") != 0 .OR. cl:FldGet("ID") != 0 .OR. co:Flds:Id:IsNull
   ErrorLevel(9)
   RETURN
ENDIF
IF ! cp:DelRec() .OR. ! database:Commit()
   ErrorLevel(10)
   RETURN
ENDIF
co:GoTop()
IF ! co:Flds:Id:IsNull
   ErrorLevel(11)
   RETURN
ENDIF
ErrorLevel(7)
RETURN

STATIC FUNCTION ErrorCode(operation)
LOCAL err, code := 0
BEGIN SEQUENCE
   Eval(operation)
RECOVER USING err
   code := err:SubCode
END SEQUENCE
RETURN code

STATIC FUNCTION Change(context,code,id)
context:FldPut("CODE",code)
context:FldPut("ID",id)
RETURN context:PutRec()

STATIC FUNCTION Insert(context,code,id)
context:NewRec()
context:FldPut("CODE",code)
context:FldPut("ID",id)
RETURN context:AddRec()

STATIC FUNCTION MakeTable(database,name,primary,required)
LOCAL table := Table():New(database,name,name,"Fixture",.T.)
Column():New(table,"CODE","C",4)
Column():New(table,"ID","N",5,0,,required)
IF primary
  NtxIndex():New(table,"MAIN",{"CODE","ID"},,,.T.)
ENDIF
RETURN table
"""

RECOVERY = """
PROCEDURE Main()
LOCAL database := Db(), first, second, a, b
database:Define("Sample",,"LOG")
first := MakeTable(database,"FIRST")
second := MakeTable(database,"SECOND")
OdAddUser("FIXTURE","DEMO",0)
IF ! database:LogOn("FIXTURE","DEMO")
   ErrorLevel(1)
   RETURN
ENDIF
database:Open()
a := Context():New(first,"MAIN")
b := Context():New(second,"MAIN")
IF first:NumRecs() == 0
   Insert(a,"A",Replicate("alpha",200))
   Insert(b,"B","beta")
ELSEIF File("UPDATE")
   database:Begin()
   a:FldPut("CODE","X")
   b:FldPut("CODE","Y")
   a:FldPut("NOTE",Replicate("changed",220))
   b:FldPut("NOTE","replacement")
   a:PutRec()
   b:PutRec()
   database:Commit()
ELSEIF ! a:Seek({"A"}) .OR. ! b:Seek({"B"}) .OR. ;
       ! (a:FldGet("NOTE") == Replicate("alpha",200)) .OR. ! (b:FldGet("NOTE") == "beta")
   ErrorLevel(2)
   RETURN
ENDIF
ErrorLevel(7)
RETURN

STATIC FUNCTION MakeTable(database,name)
LOCAL table := Table():New(database,name,name,"Fixture",.T.)
Column():New(table,"CODE","C",4)
Column():New(table,"NOTE","VLF")
NtxIndex():New(table,"MAIN",{"CODE"},,,.T.)
RETURN table

STATIC PROCEDURE Insert(context,code,note)
context:NewRec()
context:FldPut("CODE",code)
context:FldPut("NOTE",note)
context:AddRec()
RETURN
"""

MULTIUSER = """
PROCEDURE Main()
LOCAL db := Db(), first, second, a, b
db:Define("Sample")
first := MakeSharedTable(db,"FIRST")
second := MakeSharedTable(db,"SECOND")
IF ! File("WRITER") .AND. ! File("READER")
   OdAddUser("Writer","TEST",0)
   OdAddUser("Reader","TEST",0)
ENDIF
IF ! db:LogOn(IIf(File("READER"),"Reader","Writer"),"TEST")
   ErrorLevel(1)
   RETURN
ENDIF
db:Open()
a := Context():New(first,"MAIN")
b := Context():New(second,"MAIN")
IF File("READER")
   ReadTogether(db,a,b)
ELSEIF File("WRITER")
   WriteTogether(db,a,b)
ELSE
   Insert(a,"A","original a")
   Insert(a,"Z","other record")
   Insert(b,"B","original b")
ENDIF
ErrorLevel(7)
RETURN

STATIC PROCEDURE WriteTogether(db,a,b)
db:Begin()
a:FldPut("CODE","X")
a:FldPut("NOTE","changed by writer")
b:FldPut("NOTE","second memo")
IF ! a:PutRec() .OR. ! b:PutRec()
   ErrorLevel(2)
   QUIT
ENDIF
DbCommitAll()
SignalFile("WREADY")
WaitForFile("FINISH")
IF File("ROLLBACK")
   db:Rollback()
ELSE
   db:Commit()
ENDIF
RETURN

STATIC PROCEDURE ReadTogether(db,a,b)
LOCAL other := Context():New(db:Table("FIRST"),"MAIN")
IF ! other:Seek({"z"}) .OR. ! a:Seek({"a"}) .OR. ! b:Seek({"b"}) .OR. a:FldGet("NOTE") != "original a"
   ErrorLevel(3)
   QUIT
ENDIF
db:nTimeout := 0
ErrorBlock({|err| Break(err)})
a:FldPut("NOTE","reader edit")
b:FldPut("NOTE","reader b edit")
other:FldPut("NOTE","updated separately")
IF ErrorCode({|| db:Begin()}) != 952 .OR. db:Tx() .OR. ErrorCode({|| a:PutRec()}) != 952
   ErrorLevel(4)
   QUIT
ENDIF
SignalFile("RREADY")
IF File("ROLLBACK")
   db:nTimeout := 4
   SignalFile("TRYWAIT")
   IF ValType(db:Begin()) != "O"
      ErrorLevel(9)
      QUIT
   ENDIF
   SignalFile("ACQUIRED")
ENDIF
WaitForFile("AFTER")
IF ! File("ROLLBACK") .AND. ! File("CRASH")
   IF ErrorCode({|| a:PutRec()}) != 901 .OR. ErrorCode({|| b:PutRec()}) != 901 .OR. ;
      ! a:Seek({"x"}) .OR. ! b:Seek({"b"}) .OR. ;
      a:FldGet("NOTE") != "changed by writer" .OR. b:FldGet("NOTE") != "second memo"
      ErrorLevel(5)
      QUIT
   ENDIF
ELSEIF ! a:Seek({"a"}) .OR. ! b:Seek({"b"}) .OR. a:FldGet("NOTE") != "original a"
   ErrorLevel(6)
   QUIT
ENDIF
db:Begin()
a:FldPut("NOTE","second writer")
IF ! a:PutRec() .OR. ! other:PutRec() .OR. ! db:Commit()
   ErrorLevel(8)
   QUIT
ENDIF
RETURN

STATIC PROCEDURE SignalFile(name)
FClose(FCreate(name))
RETURN

STATIC PROCEDURE WaitForFile(name)
DO WHILE ! File(name)
   Inkey(.05)
ENDDO
RETURN

STATIC FUNCTION ErrorCode(operation)
LOCAL err, code := 0
BEGIN SEQUENCE
   Eval(operation)
RECOVER USING err
   code := err:SubCode
END SEQUENCE
RETURN code

STATIC FUNCTION MakeSharedTable(db,name)
LOCAL table := Table():New(db,name,name,"Fixture",.T.)
Column():New(table,"CODE","C",4)
Column():New(table,"NOTE","VLF")
NtxIndex():New(table,"MAIN",{"CODE"},,,.T.)
RETURN table

STATIC PROCEDURE Insert(context,code,note)
context:NewRec()
context:FldPut("CODE",code)
context:FldPut("NOTE",note)
context:AddRec()
RETURN
"""

CRASH_AT_FIRST_DBF = """
import json
import os
from pathlib import Path
from shutil import copyfile
from plypper import storage
from plypper.__main__ import main

original = storage.atomic_write

def interrupt(path, contents):
    original(path, contents)
    if path.name == "FIRST.DBF" and (any(Path().glob("*.journal")) or any(Path("LOG").glob("*.journal"))):
        os._exit(42)

storage.atomic_write = interrupt
raise SystemExit(main())
"""

RECOVER_NATIVE_LOG = """
PROCEDURE Main()
LOCAL database := Db(), table, ctx, error
database:Define("Sample")
table := Table():New(database,"ITEMS","IT","Fixture",.T.)
Column():New(table,"CODE","C",5)
NtxIndex():New(table,"CODE",{"CODE"},,,.T.)
OdAddUser("FIXTURE","DEMO",0)
IF ! database:LogOn("FIXTURE","DEMO")
   ErrorLevel(1)
   RETURN
ENDIF
database:Open()
ErrorBlock({|err| Break(err)})
IF File("REJECT")
   BEGIN SEQUENCE
      database:RecoverLog("OD000000.LOG")
   RECOVER USING error
   END SEQUENCE
   IF ValType(error) != "O" .OR. error:SubCode != 913 .OR. database:Tx()
      ErrorLevel(2)
      RETURN
   ENDIF
ELSE
   IF database:RecoverLog("OD000000.LOG") != 1
      ErrorLevel(3)
      RETURN
   ENDIF
   IF database:RecoverLog("OD000000.LOG") != 0 .OR. database:Tx()
      ErrorLevel(4)
      RETURN
   ENDIF
   ctx := Context():New(table,"CODE")
   IF ! ctx:Seek({"OLD"}) .OR. ctx:FldGet("CODE") != "OLD" .OR. ctx:Seek({"NEW"})
      ErrorLevel(5)
      RETURN
   ENDIF
ENDIF
ErrorLevel(7)
RETURN
"""


LOGIN_WITH_NATIVE_LOG = """
PROCEDURE Main()
LOCAL database := Db(), table, error, loggedOn
database:Define("Sample",,"LOG")
table := Table():New(database,"ITEMS","IT","Fixture",.T.)
Column():New(table,"CODE","C",5)
NtxIndex():New(table,"CODE",{"CODE"},,,.T.)
IF File("BADPASS")
   IF database:LogOn("FIXTURE","WRONG")
      ErrorLevel(1)
      RETURN
   ENDIF
ELSE
   ErrorBlock({|err| Break(err)})
   BEGIN SEQUENCE
      loggedOn := database:LogOn("FIXTURE","DEMO")
   RECOVER USING error
   END SEQUENCE
   IF File("REJECT")
      IF ValType(error) != "O" .OR. error:SubCode != 913
         ErrorLevel(2)
         RETURN
      ENDIF
      // A failure must release the user lock, allowing a retry in this process.
      BEGIN SEQUENCE
         database:LogOn("FIXTURE","DEMO")
      RECOVER USING error
      END SEQUENCE
      IF error:SubCode != 913
         ErrorLevel(3)
         RETURN
      ENDIF
   ELSEIF loggedOn != .T.
      ErrorLevel(4)
      RETURN
   ENDIF
   IF table:Status() .OR. database:Tx()
      ErrorLevel(5)
      RETURN
   ENDIF
   database:LogOff()
ENDIF
ErrorLevel(7)
RETURN
"""

CRASH_AFTER_DOS_RECEIPT = """
import os
from pathlib import Path
from plypper.objectdb_users import UserSession
from plypper.__main__ import main

original = UserSession.transaction_flag

def interrupt(session, active):
    if not active and any(Path("LOG").glob("*.dos-logs")) and not any(Path("LOG").glob("*.journal")):
        os._exit(43)
    original(session, active)

UserSession.transaction_flag = interrupt
raise SystemExit(main())
"""


class ObjectDbTests(unittest.TestCase):
    def run_program(self, work, program, *, bootstrap=None, status=7):
        environment = {**os.environ, "PYTHONPATH": str(ROOT), "PLYPPER_LIBRARY_PROFILE": "objectdb"}
        source = work / "context.prg"
        source.write_text(program)
        build = subprocess.run(
            [sys.executable, "-m", "plypper", "compile", "-o", "context.ply", source],
            cwd=work, env=environment, capture_output=True, timeout=30,
        )
        self.assertEqual(build.returncode, 0, build.stderr.decode())
        command = ["-m", "plypper"] if bootstrap is None else ["-c", bootstrap]
        run = subprocess.run(
            [sys.executable, *command, "run", "context.ply"],
            cwd=work, env=environment, capture_output=True, timeout=30,
        )
        self.assertEqual(run.returncode, status, run.stderr.decode())

    def test_context_updates_restore_savepoint_and_rollback_on_exit(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            self.run_program(work, PROGRAM)
            for name, code, number in (("FIRST.DBF", "A", 7), ("SECOND.DBF", "B", 11)):
                table = Table.read(work / name)
                self.assertEqual(len(table.records), 1)
                row = table.records[0]
                self.assertEqual(row[0], ord(" "))
                key, value, *_ = table.fields
                self.assertEqual(table.field_value(key, row[key.span]), code.ljust(5))
                self.assertEqual(table.field_value(value, row[value.span]), number)

    def test_indexed_contexts_share_updates_and_keep_independent_positions(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            unrelated = work / "AUDIT.K01"
            unrelated.write_bytes(b"existing file")
            self.run_program(work, INDEXED)
            self.assertEqual(unrelated.read_bytes(), b"existing file")
            table = Table.read(work / "ITEMS.DBF")
            self.assertFalse((work / "ITEMS.K03").exists())
            self.assertFalse((work / "ITEMS.K05").exists())
            self.assertFalse((work / "ITEMS.K06").exists())
            expected_keys = {1: ("B", 11), 2: ("A", 7), 3: ("A", 9), 4: ("Y", 1)}
            descending = bytes((-value) % 256 for value in range(256))

            def compile_key(_expression):
                def evaluate(_table, _record, recno):
                    code, quantity = expected_keys[recno]
                    encoded = f"{code:5}".encode("ascii") + f"{quantity:5}".encode("ascii").translate(descending)
                    return encoded.decode("cp437")
                return evaluate

            index = read_index(work / "ITEMS.K02", table, compile_key)
            self.assertEqual([recno for _, recno in index.entries], [3, 2, 1, 4])
            self.assertEqual(index.key.text, "UPPER(CODE)+DESCEND(STR(QTY,5,0))")
            first = table.records[0]
            self.assertEqual(table.field_value(table.field(1), first[table.field(1).span]), "B    ")
            self.assertEqual(table.field_value(table.field(2), first[table.field(2).span]), 11)
            audit = Table.read(work / "AUDIT.DBF")
            self.assertEqual(len(audit.records), 1)
            self.assertEqual(audit.field_value(audit.field(1), audit.records[0][audit.field(1).span]), "DONE ")

            deletion_index = (work / "ITEMS.K01").read_bytes()
            _, _, root, _, _, _, _, _, _ = HEADER.unpack_from(deletion_index)
            count, = WORD.unpack_from(deletion_index, root)
            offset, = WORD.unpack_from(deletion_index, root + WORD.size)
            self.assertEqual(count, 1)
            child, recno = KEY_PREFIX.unpack_from(deletion_index, root + offset)
            self.assertEqual((child, recno), (0, 4))

    def test_foreign_keys_cascade_nullify_restrict_and_rollback(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            self.run_program(work, FOREIGN_KEYS)
            for name in ("PARENT", "CHILD", "LINE"):
                table = Table.read(work / (name + ".DBF"))
                self.assertEqual(table.records[0][0], ord("*"))
            table = Table.read(work / "OPTIONAL.DBF")
            self.assertEqual(table.records[0][0], ord(" "))
            field = table.field(2)
            self.assertEqual(table.records[0][field.span], b" " * field.length)
            parent = Table.read(work / "PARENT.DBF")
            self.assertEqual(parent.records[1][0], ord(" "))

    def test_interrupted_multitable_commit_recovers_dbfs_and_indexes(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            log = work / "LOG"
            log.mkdir()
            self.run_program(work, RECOVERY)
            paths = [work / (name + extension) for name in ("FIRST", "SECOND")
                     for extension in (".DBF", ".DBT", ".K01", ".K02")]
            originals = {path: path.read_bytes() for path in paths}
            marker = work / "UPDATE"
            marker.touch()
            crashed = subprocess.run(
                [sys.executable, "-c", CRASH_AT_FIRST_DBF, "run", "context.ply"],
                cwd=work, env={**os.environ, "PYTHONPATH": str(ROOT), "PLYPPER_LIBRARY_PROFILE": "objectdb"},
                capture_output=True, timeout=30,
            )
            self.assertEqual(crashed.returncode, 42, crashed.stderr.decode())
            self.assertEqual(len(list(log.glob("*.journal"))), 1)
            for name in ("FIRST.DBF", "FIRST.DBT", "FIRST.K02"):
                path = work / name
                self.assertNotEqual(path.read_bytes(), originals[path])
            self.assertEqual((work / "SECOND.DBF").read_bytes(), originals[work / "SECOND.DBF"])

            marker.unlink()
            self.run_program(work, RECOVERY)
            self.assertEqual(list(log.glob("*.journal")), [])
            for path, previous in originals.items():
                self.assertEqual(path.read_bytes(), previous)
            catalog = Table.read(work / "SYSUSERS.DBF")
            self.assertEqual(catalog.records[0][catalog.field(5).span], b"F")
            marker.touch()
            self.run_program(work, RECOVERY)
            self.assertEqual(list(log.glob("*.journal")), [])
            for name, value, note in (("FIRST.DBF", "X", "changed" * 220), ("SECOND.DBF", "Y", "replacement")):
                table = Table.read(work / name)
                field = table.field(1)
                self.assertEqual(table.field_value(field, table.records[0][field.span]).strip(), value)
                memo = table.field(2)
                self.assertEqual(table.field_value(memo, table.records[0][memo.span]), note)

    def wait_for_marker(self, path, process):
        deadline = time.monotonic() + 8
        while not path.exists():
            if process.poll() is not None:
                _, errors = process.communicate()
                self.fail(f"Process exited with {process.returncode} before creating {path.name}: {errors.decode()}")
            if time.monotonic() >= deadline:
                self.fail(f"Process did not create {path.name}")
            time.sleep(0.02)

    def test_multiuser_readers_and_one_writer_across_commit_rollback_and_crash(self):
        for ending in ("COMMIT", "ROLLBACK", "CRASH"):
            with self.subTest(ending=ending), tempfile.TemporaryDirectory() as directory:
                self.exercise_concurrent_sessions(Path(directory), ending)

    def exercise_concurrent_sessions(self, work, ending):
        self.run_program(work, MULTIUSER)
        environment = {**os.environ, "PYTHONPATH": str(ROOT), "PLYPPER_LIBRARY_PROFILE": "objectdb"}
        normal = [sys.executable, "-m", "plypper", "run", "context.ply"]
        interrupted = [sys.executable, "-c", CRASH_AT_FIRST_DBF, "run", "context.ply"]
        (work / ending).touch()
        (work / "WRITER").touch()
        writer = subprocess.Popen(interrupted if ending == "CRASH" else normal, cwd=work, env=environment,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        reader = None
        try:
            self.wait_for_marker(work / "WREADY", writer)
            (work / "READER").touch()
            reader = subprocess.Popen(normal, cwd=work, env=environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.wait_for_marker(work / "RREADY", reader)
            if ending == "ROLLBACK":
                self.wait_for_marker(work / "TRYWAIT", reader)
                time.sleep(0.08)
                self.assertFalse((work / "ACQUIRED").exists())
            (work / "FINISH").touch()
            _, errors = writer.communicate(timeout=10)
            self.assertEqual(writer.returncode, 42 if ending == "CRASH" else 7, errors.decode())
            if ending == "ROLLBACK":
                self.wait_for_marker(work / "ACQUIRED", reader)
            (work / "AFTER").touch()
            _, errors = reader.communicate(timeout=10)
            self.assertEqual(reader.returncode, 7, errors.decode())
        finally:
            for process in (reader, writer):
                if process is not None:
                    if process.poll() is None:
                        process.kill()
                    process.communicate()
        self.assertFalse(list(work.glob("*.journal")))
        for name, old, updated in (("FIRST.DBF", "A", "X"), ("SECOND.DBF", "B", "B")):
            table = Table.read(work / name)
            row = table.records[0]
            key, note, *_ = table.fields
            self.assertEqual(table.field_value(key, row[key.span]).strip(), updated if ending == "COMMIT" else old)
            if name == "FIRST.DBF":
                self.assertEqual(table.field_value(note, row[note.span]), "second writer")
                self.assertEqual(table.field_value(note, table.records[1][note.span]), "updated separately")
            else:
                self.assertEqual(table.field_value(note, row[note.span]),
                                 "second memo" if ending == "COMMIT" else "original b")

    def test_native_log_inspection_reads_images_without_recovering_or_writing_files(self):
        fixture = ROOT / "referenz" / "dos" / "objectdb" / "erwartet" / "log-image"
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            log = work / "OD000000.LOG"
            data = work / "OD000000.ODB"
            copyfile(fixture / log.name, log)
            copyfile(fixture / data.name, data)
            marker = work / f".{log.name}.plypper-journal"
            marker.write_bytes(b"untouched")
            originals = {p: p.read_bytes() for p in (log, data, marker)}
            environment = {**os.environ, "PYTHONPATH": str(ROOT)}
            command = [sys.executable, "-m", "plypper", "objectdb-log", log.name]
            valid = subprocess.run(command, cwd=work, env=environment, capture_output=True, timeout=30)
            self.assertEqual(valid.returncode, 0, valid.stderr.decode())
            self.assertEqual(json.loads(valid.stdout), json.loads((fixture / "IMAGES.JSON").read_text()))
            self.assertEqual({p: p.read_bytes() for p in originals}, originals)

            table = Table.read(log, recover=False)
            corrupt = bytearray(originals[log])
            offset = len(table.header) + table.field(3).span.start
            IMAGE_POINTER.pack_into(corrupt, offset, len(originals[data]) - 1, 100, 1)
            log.write_bytes(corrupt)
            rejected = subprocess.run(command, cwd=work, env=environment, capture_output=True, timeout=30)
            self.assertEqual(rejected.returncode, 1)
            self.assertIn(b"outside its .ODB file", rejected.stderr)
            self.assertEqual(rejected.stdout, b"")
            self.assertEqual(log.read_bytes(), corrupt)
            self.assertEqual(data.read_bytes(), originals[data])

    def test_native_log_dbf_check_previews_the_chain_and_leaves_files_untouched(self):
        fixture = ROOT / "referenz" / "dos" / "objectdb" / "erwartet" / "log-check"
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            log = work / "OD000000.LOG"
            data = work / "OD000000.ODB"
            dbf = work / "ARCHIVE.DBF"
            copyfile(fixture / log.name, log)
            copyfile(fixture / data.name, data)
            copyfile(fixture / "ITEMS.DBF", dbf)
            environment = {**os.environ, "PYTHONPATH": str(ROOT)}
            command = [sys.executable, "-m", "plypper", "objectdb-log", log.name,
                       "--dbf-dir", str(work), "--table", "ITEMS=archive.dbf"]
            table = Table.read(dbf, recover=False)
            code = table.field(1)

            for value, expected in (
                ("NEW", ["matches_after", "matches_after", "incomplete_image"]),
                ("MID", ["matches_after", "matches_before", "incomplete_image"]),
                ("OTHER", ["blocked_by_later_entry", "conflict", "incomplete_image"]),
            ):
                with self.subTest(value=value):
                    table.records[0][code.span] = code.encode(value)
                    table.write()
                    originals = {path: path.read_bytes() for path in (log, data, dbf)}
                    result = subprocess.run(command, cwd=work, env=environment, capture_output=True, timeout=30)
                    self.assertEqual(result.returncode, 0, result.stderr.decode())
                    checks = [entry["check"] for entry in json.loads(result.stdout)]
                    self.assertEqual([check["status"] for check in checks], expected)
                    self.assertTrue(all(Path(check["dbf"]).samefile(dbf) for check in checks))
                    self.assertEqual({path: path.read_bytes() for path in originals}, originals)

            catalog = Table.read(log, recover=False)
            name = catalog.field(1)
            catalog.records[0][name.span] = name.encode("../ITEMS")
            catalog.write()
            rejected = subprocess.run(command, cwd=work, env=environment, capture_output=True, timeout=30)
            self.assertEqual(rejected.returncode, 1)
            self.assertIn(b"not a DBF basename", rejected.stderr)
            self.assertEqual(rejected.stdout, b"")

    def test_explicit_native_recovery_rejects_bad_plans_and_restores_complete_chain(self):
        fixture = ROOT / "referenz" / "dos" / "objectdb" / "erwartet" / "log-check"
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            log = work / "OD000000.LOG"
            data = work / "OD000000.ODB"
            dbf = work / "ITEMS.DBF"
            key = work / "ITEMS.K02"
            artifacts = (log, data, dbf, work / "ITEMS.K01", key)
            for path in artifacts:
                copyfile(fixture / path.name, path)
            originals = {path: path.read_bytes() for path in artifacts}
            (work / "REJECT").touch()
            self.run_program(work, RECOVER_NATIVE_LOG)
            self.assertEqual({path: path.read_bytes() for path in artifacts}, originals)

            # The original writer can mark a log row deleted. Keep the two
            # complete native images while omitting the intentionally partial row.
            native = Table.read(log, recover=False)
            native.records[2][0] = ord("*")
            native.write()
            originals[log] = log.read_bytes()
            unknown = work / "ITEMS.K03"
            unknown.write_bytes(b"unknown index")
            self.run_program(work, RECOVER_NATIVE_LOG)
            self.assertEqual({path: path.read_bytes() for path in artifacts}, originals)
            unknown.unlink()

            conflicting = Table.read(dbf, recover=False)
            code = conflicting.field(1)
            conflicting.records[1][code.span] = code.encode("OLD")
            conflicting.write()
            unchanged = {path: path.read_bytes() for path in artifacts}
            self.run_program(work, RECOVER_NATIVE_LOG)
            self.assertEqual({path: path.read_bytes() for path in artifacts}, unchanged)
            dbf.write_bytes(originals[dbf])

            (work / "REJECT").unlink()
            self.run_program(work, RECOVER_NATIVE_LOG)
            recovered = Table.read(dbf)
            code = recovered.field(1)
            self.assertEqual(recovered.field_value(code, recovered.records[0][code.span]), "OLD  ")
            self.assertEqual(recovered.field_value(code, recovered.records[1][code.span]), "OTHER")

            def compile_key(_expression):
                return lambda table, record, _recno: table.field_value(code, record[code.span]).upper()

            index = read_index(key, recovered, compile_key)
            self.assertEqual(index.entries, [(b"OLD  ", 1), (b"OTHER", 2)])
            self.assertEqual(log.read_bytes(), originals[log])
            self.assertEqual(data.read_bytes(), originals[data])

    def native_login_files(self, work):
        fixtures = ROOT / "referenz" / "dos" / "objectdb" / "erwartet"
        folder = work / "LOG"
        folder.mkdir()
        catalog = work / "SYSUSERS.DBF"
        copyfile(fixtures / "data" / catalog.name, catalog)
        log, data = folder / "OD000042.log", folder / "OD000042.odb"
        copyfile(fixtures / "log-check" / "OD000000.LOG", log)
        copyfile(fixtures / "log-check" / "OD000000.ODB", data)
        for name in ("ITEMS.DBF", "ITEMS.K01", "ITEMS.K02"):
            copyfile(fixtures / "log-check" / name, work / name)
        return log, data

    def native_login_flag(self, work, active):
        catalog = Table.read(work / "SYSUSERS.DBF", recover=False)
        log_name, flag = catalog.fields[3:]
        catalog.records[0][log_name.span] = b"OD000042"
        catalog.records[0][flag.span] = flag.encode(active)
        catalog.write()

    def current_code(self, work):
        table = Table.read(work / "ITEMS.DBF", recover=False)
        return table.field(1).decode(table.records[0][table.field(1).span])

    def complete_native_log(self, log):
        native = Table.read(log, recover=False)
        native.records[2][0] = ord("*")
        native.write()

    def test_native_login_validates_credentials_and_preserves_a_failed_recovery(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            log, data = self.native_login_files(work)
            self.native_login_flag(work, True)
            catalog = work / "SYSUSERS.DBF"
            dbf = work / "ITEMS.DBF"
            artifacts = (dbf, log, data, work / "ITEMS.K01", work / "ITEMS.K02")
            before = {path: path.read_bytes() for path in (*artifacts, catalog)}
            (work / "BADPASS").touch()
            self.run_program(work, LOGIN_WITH_NATIVE_LOG)
            self.assertEqual({path: path.read_bytes() for path in before}, before)
            (work / "BADPASS").unlink()

            (work / "REJECT").touch()
            self.run_program(work, LOGIN_WITH_NATIVE_LOG)
            self.assertEqual({path: path.read_bytes() for path in artifacts}, {path: before[path] for path in artifacts})
            self.assertEqual(catalog.read_bytes()[-2:-1], b"T")
            self.assertEqual(list(log.parent.glob("*.dos-logs")), [])

            self.complete_native_log(log)
            contents = data.read_bytes()
            data.unlink()
            self.run_program(work, LOGIN_WITH_NATIVE_LOG)
            self.assertEqual(self.current_code(work), "NEW  ")
            self.assertEqual(catalog.read_bytes()[-2:-1], b"T")
            self.assertEqual(list(log.parent.glob("*.dos-logs")), [])

            data.write_bytes(contents)
            (work / "REJECT").unlink()
            originals = log.read_bytes(), data.read_bytes()
            self.run_program(work, LOGIN_WITH_NATIVE_LOG)
            self.assertEqual(self.current_code(work), "OLD  ")
            self.assertEqual(catalog.read_bytes()[-2:-1], b"F")
            self.assertEqual((log.read_bytes(), data.read_bytes()), originals)

    def test_native_login_does_not_restore_a_dormant_log(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            log, _ = self.native_login_files(work)
            self.complete_native_log(log)
            self.native_login_flag(work, False)
            self.run_program(work, LOGIN_WITH_NATIVE_LOG)
            self.assertEqual(self.current_code(work), "NEW  ")
            self.native_login_flag(work, True)
            self.run_program(work, LOGIN_WITH_NATIVE_LOG)
            self.assertEqual(self.current_code(work), "NEW  ")

            # An original writer can reuse the same log name for a new transaction.
            new_log = log.with_name("new.log")
            copyfile(log, new_log)
            new_log.replace(log)
            self.native_login_flag(work, True)
            self.run_program(work, LOGIN_WITH_NATIVE_LOG)
            self.assertEqual(self.current_code(work), "OLD  ")

    def test_native_login_recovers_interrupted_publication_and_keeps_its_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            log, _ = self.native_login_files(work)
            self.complete_native_log(log)
            self.native_login_flag(work, True)
            files = [work / name for name in ("ITEMS.DBF", "ITEMS.K01", "ITEMS.K02")]
            before = {path: path.read_bytes() for path in files}
            interrupt = CRASH_AT_FIRST_DBF.replace("FIRST.DBF", "ITEMS.DBF")
            self.run_program(work, LOGIN_WITH_NATIVE_LOG, bootstrap=interrupt, status=42)
            self.assertTrue(any(log.parent.glob("*.journal")))
            self.assertFalse(any(log.parent.glob("*.dos-logs")))
            self.assertEqual(self.current_code(work), "OLD  ")

            self.run_program(work, LOGIN_WITH_NATIVE_LOG, bootstrap=CRASH_AFTER_DOS_RECEIPT, status=43)
            self.assertFalse(any(log.parent.glob("*.journal")))
            self.assertTrue(any(log.parent.glob("*.dos-logs")))
            self.assertEqual(self.current_code(work), "OLD  ")
            catalog = work / "SYSUSERS.DBF"
            self.assertEqual(catalog.read_bytes()[-2:-1], b"T")

            # A later commit may legitimately produce the same data as the old
            # DOS after-images. A restart must not undo those committed rows.
            for path, contents in before.items():
                path.write_bytes(contents)
            self.run_program(work, LOGIN_WITH_NATIVE_LOG)
            self.assertEqual({path: path.read_bytes() for path in files}, before)
            self.assertEqual(catalog.read_bytes()[-2:-1], b"F")
