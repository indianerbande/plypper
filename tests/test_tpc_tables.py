from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plypper.compiler import FORMAT
from plypper.dbf import Table
from plypper.runtime import Runtime
from plypper.tpc_tables import add_field, net_append, net_use


def runtime():
    return Runtime({"format": FORMAT, "version": 1, "entry": "", "routines": {}})


class TPCTablesTest(unittest.TestCase):
    def test_schema_extension_preserves_memos_and_physical_records(self):
        with TemporaryDirectory() as directory:
            vm = runtime()
            path = Path(directory) / "ITEMS.DBF"
            areas = vm.work_areas
            self.addCleanup(areas.close_all)
            areas.create(str(path), [["NOTE", "M", 10, 0]])
            areas.use(name=str(path), shared=False)
            db = areas.current
            for value in ("first", "second"):
                db.append()
                db.field_put(1, value)
            db.delete()
            areas.close_area()
            original = path.read_bytes()
            self.assertEqual(add_field(vm, str(path), "AMOUNT", "N", 5, 1), 0)
            self.assertEqual(path.with_suffix(".DBK").read_bytes(), original)
            areas.use(name=str(path))
            self.assertEqual(db.lastrec(), 2)
            self.assertEqual(db.field_get(1), "first")
            db.skip()
            self.assertEqual(db.field_get(1), "second")
            self.assertEqual(db.field_get(2), 0)
            self.assertFalse(db.deleted())
            areas.close_all()

    def test_contended_table_retries_without_appending_an_extra_record(self):
        with TemporaryDirectory() as directory:
            owner, client = runtime(), runtime()
            path = Path(directory) / "ITEMS.DBF"
            Table.create(path, [("NAME", "C", 5, 0)]).write()
            try:
                self.assertTrue(net_use(owner, str(path), False))
                self.assertTrue(net_use(client, str(path), False))
                first, second = owner.work_areas.current, client.work_areas.current
                self.assertTrue(first.lock_table())
                with patch.object(client.terminal, "pause", side_effect=lambda ms: first.unlock()) as wait:
                    self.assertTrue(net_append(client, 1))
                wait.assert_called_once_with(500)
                self.assertEqual(second.lastrec(), 1)
                second.unlock()
                self.assertTrue(first.lock_table())
                with patch.object(client.terminal, "pause"), patch("plypper.tpc_tables.dialog") as message:
                    self.assertFalse(client.invoke("NETRLOCK", [0.5]))
                    self.assertFalse(client.invoke("NETFLOCK", [0.5]))
                self.assertEqual(message.call_count, 2)
                self.assertEqual(first.lastrec(), 1)
            finally:
                owner.work_areas.close_all()
                client.work_areas.close_all()


if __name__ == "__main__":
    unittest.main()
