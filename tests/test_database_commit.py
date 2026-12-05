from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plypper.database import Database, WorkAreas
from plypper.dbf import Table
from plypper.ntx import read_index
from plypper.storage import atomic_write, journal_path, recovery_marker


class IndexedCommitTest(unittest.TestCase):
    def test_retry_after_failed_dbf_write(self):
        with TemporaryDirectory() as directory:
            dbf = Path(directory).resolve() / "items.dbf"
            ntx = Path(directory) / "items.ntx"
            area = Database()
            area.create(dbf, [("KEY", "C", 8, 0)])
            area.use("DBFNTX", dbf, "ITEMS", False)
            area.append()
            area.field_put(1, "ALFA")
            area.create_index(ntx, "KEY")
            area.field_put(1, "ZEBRA")

            def fail_dbf_write(path, contents):
                if path == dbf:
                    raise OSError("DBF write failed")
                atomic_write(path, contents)

            with patch("plypper.storage.atomic_write", side_effect=fail_dbf_write):
                with self.assertRaisesRegex(OSError, "DBF write failed"):
                    area.flush()

            self.assertEqual(read_index(ntx, Table.read(dbf)).entries, [(b"ALFA    ", 1)])
            self.assertEqual(area.field_get(1), "ZEBRA   ")
            area.close()
            self.assertEqual(read_index(ntx, Table.read(dbf)).entries, [(b"ZEBRA   ", 1)])

    def test_open_recovers_an_interrupted_memo_and_index_commit(self):
        for driver in ("DBFNTX", "DBFCDX", "DBFNDX", "DBFMDX", "DBFMEMO"):
            with self.subTest(driver=driver):
                self.check_interrupted_commit(driver)

    def check_interrupted_commit(self, driver):
        cdx = driver == "DBFCDX"
        compound = cdx or driver == "DBFMDX"
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            left, right = root / "keys", root / "lookup"
            left.mkdir()
            right.mkdir()
            dbf = root / "items.dbf"
            suffix = {"DBFCDX": ".CDX", "DBFNTX": ".ntx", "DBFNDX": ".ndx",
                      "DBFMDX": ".MDX", "DBFMEMO": ".ntx"}[driver]
            first = (root if compound else left) / ("items" + suffix)
            second = right / ("lookup" + suffix)
            memo = dbf.with_suffix({"DBFCDX": ".FPT", "DBFMEMO": ".DBV"}.get(driver, ".DBT"))
            area = Database()
            area.create(dbf, [("KEY", "C", 8, 0), ("NOTE", "M", 10, 0)], driver)
            area.use(driver, dbf, "ITEMS", False)
            area.append()
            area.field_put(1, "ALFA")
            area.field_put(2, "Before the interrupted commit")
            if compound:
                area.create_tag("BYKEY", "KEY")
                area.create_tag("REVERSE", "KEY", descending=True, bag=second)
            else:
                area.create_index(first, "KEY")
                area.create_index(second, "KEY", descending=driver == "DBFNTX")
            area.close()
            files = (dbf, first, second, memo)
            original = {path: path.read_bytes() for path in files}
            script = """
import os
from pathlib import Path
import sys
from unittest.mock import patch
from plypper.database import Database
from plypper.storage import atomic_write

driver = sys.argv[1]
table, index, second = map(Path, sys.argv[2:])
area = Database()
area.use(driver, table, 'ITEMS', False)
area.set_indexes(index, second)
area.field_put(1, 'ZEBRA')
area.field_put(2, 'Interrupted replacement')

def stop_between_replacements(path, contents):
    if path == table:
        os._exit(91)
    atomic_write(path, contents)

with patch('plypper.storage.atomic_write', side_effect=stop_between_replacements):
    area.flush()
"""
            child = run([sys.executable, "-c", script, driver, dbf, first, second], capture_output=True, timeout=15)
            self.assertEqual(child.returncode, 91, child.stderr)
            self.assertTrue(journal_path(dbf).is_file())
            markers = [recovery_marker(dbf, path) for path in (first, second) if path.parent != dbf.parent]
            self.assertTrue(all(marker.is_file() for marker in markers))
            for path in (first, second, memo):
                self.assertNotEqual(path.read_bytes(), original[path])
            area.use(driver, dbf, "ITEMS", False)
            try:
                area.set_indexes(first, second)
                for order in (1, 2):
                    area.set_order(order)
                    self.assertTrue(area.seek("ALFA", soft=False))
                    self.assertEqual(area.field_get(2), "Before the interrupted commit")
                self.assertEqual({path: path.read_bytes() for path in files}, original)
                self.assertFalse(journal_path(dbf).exists())
                self.assertFalse(any(marker.exists() for marker in markers))
            finally:
                area.close()

    def test_create_preserves_an_open_table_in_another_area(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "items.dbf"
            structure = [("KEY", "C", 8, 0)]
            work = WorkAreas()
            work.create(path, structure)
            work.use(name=path)
            work.current.append()
            work.current.field_put(1, "ALFA")
            work.current.flush()

            work.select_area(2)
            with self.assertRaisesRegex(ValueError, "DBF table is already open"):
                work.create(path, structure)
            work.close_all()
            self.assertEqual(len(Table.read(path).records), 1)
