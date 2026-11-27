from pathlib import Path
from subprocess import PIPE, Popen
import sys
from tempfile import TemporaryDirectory
import unittest

from plypper.database import Database


HOLD_RECORD = """
import sys
from plypper.database import Database

area = Database()
area.use('DBFNTX', sys.argv[1], 'ITEMS', False, shared=True)
area.set_index(sys.argv[2])
assert area.lock_record()
print('locked', flush=True)
sys.stdin.readline()
area.field_put(1, 'DELTA')
area.close()
"""


class SharedDatabaseTest(unittest.TestCase):
    def test_processes_respect_record_locks_and_see_index_updates(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            dbf, ntx = root / "items.dbf", root / "items.ntx"
            area = Database()
            area.create(dbf, [("KEY", "C", 8, 0)])
            area.use("DBFNTX", dbf, "ITEMS", False)
            area.append()
            area.field_put(1, "ALFA")
            area.append()
            area.field_put(1, "BETA")
            area.create_index(ntx, "KEY")
            area.close()

            child = Popen([sys.executable, "-c", HOLD_RECORD, dbf, ntx], stdin=PIPE, stdout=PIPE, stderr=PIPE,
                          text=True)
            try:
                self.assertEqual(child.stdout.readline().strip(), "locked")
                with self.assertRaisesRegex(ValueError, "DBF table is locked"):
                    area.use("DBFNTX", dbf, "ITEMS", False)
                area.use("DBFNTX", dbf, "ITEMS", False, shared=True)
                area.set_index(ntx)
                self.assertFalse(area.lock_record())
                self.assertFalse(area.lock_table())
                with self.assertRaisesRegex(ValueError, "record 1 must be locked"):
                    area.field_put(1, "CANNOT")
                area.go_to(2)
                self.assertTrue(area.lock_record())
                area.field_put(1, "GAMMA")
                area.unlock()
                _, errors = child.communicate("update\n", timeout=15)
                self.assertEqual(child.returncode, 0, errors)
                self.assertTrue(area.seek("DELTA", soft=False))
                self.assertEqual(area.recno(), 1)
                self.assertTrue(area.seek("GAMMA", soft=False))
                self.assertEqual(area.recno(), 2)
                self.assertTrue(area.lock_table())
                area.field_put(1, "ZULU")
            finally:
                if child.poll() is None:
                    child.kill()
                child.communicate(timeout=15)
                area.close()
