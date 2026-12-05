from pathlib import Path
from subprocess import PIPE, Popen
import sys
from tempfile import TemporaryDirectory
import unittest

from plypper.database import Database, WorkAreas


HOLD_RECORD = """
import sys
from plypper.database import Database

area = Database()
area.use(sys.argv[1], sys.argv[2], 'ITEMS', False, shared=True)
area.set_index(sys.argv[3])
area.set_order(1)
assert area.lock_record()
print('locked', flush=True)
sys.stdin.readline()
area.field_put(1, 'DELTA')
area.close()
"""


class SharedDatabaseTest(unittest.TestCase):
    def test_dbfmemo_refresh_uses_the_memo_extension_selected_at_open(self):
        with TemporaryDirectory() as directory:
            dbf = Path(directory) / "items.dbf"
            index = dbf.with_suffix(".ntx")
            areas = WorkAreas()
            areas.set_default_driver("DBFMEMO")
            areas.set_memo_extension(".FPT")
            areas.create(dbf, [("KEY", "C", 8, 0), ("NOTE", "M", 10, 0)])
            areas.use(name=dbf)
            area = areas.current
            area.append()
            area.field_put(1, "ALFA")
            area.field_put(2, "Before")
            area.create_index(index, "KEY")
            areas.close_area()

            try:
                areas.use(name=dbf, alias="READER", shared=True, read_only=True)
                reader = areas.current
                reader.set_index(index)
                reader.set_order(1)
                areas.use(new_area=True, name=dbf, alias="WRITER", shared=True)
                writer = areas.current
                writer.set_index(index)
                writer.set_order(1)
                self.assertEqual(areas.set_memo_extension(""), ".FPT")
                self.assertTrue(writer.lock_record())
                writer.field_put(1, "ZEBRA")
                writer.field_put(2, "After" * 250)
                writer.unlock()
                self.assertTrue(reader.seek("ZEBRA", soft=False))
                self.assertEqual(reader.field_get(2), "After" * 250)
            finally:
                areas.close_all()

    def test_processes_respect_record_locks_and_see_index_updates(self):
        for driver, suffix in (("DBFNTX", ".ntx"), ("DBFNDX", ".ndx"), ("DBFMDX", ".mdx")):
            with self.subTest(driver=driver):
                self.check_shared_index(driver, suffix)

    def check_shared_index(self, driver, suffix):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            dbf, index = root / "items.dbf", root / ("items" + suffix)
            area = Database()
            area.create(dbf, [("KEY", "C", 8, 0)], driver)
            area.use(driver, dbf, "ITEMS", False)
            area.append()
            area.field_put(1, "ALFA")
            area.append()
            area.field_put(1, "BETA")
            if driver == "DBFMDX":
                area.create_tag("BYKEY", "KEY")
            else:
                area.create_index(index, "KEY")
            area.close()

            child = Popen([sys.executable, "-c", HOLD_RECORD, driver, dbf, index], stdin=PIPE, stdout=PIPE, stderr=PIPE,
                          text=True)
            try:
                self.assertEqual(child.stdout.readline().strip(), "locked")
                with self.assertRaisesRegex(ValueError, "DBF table is locked"):
                    area.use(driver, dbf, "ITEMS", False)
                area.use(driver, dbf, "ITEMS", False, shared=True)
                area.set_index(index)
                area.set_order(1)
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
