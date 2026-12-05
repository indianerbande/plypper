from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from plypper.compiler import FORMAT
from plypper.runtime import Block, Runtime


class BlobTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.vm = Runtime({"format": FORMAT, "version": 1, "entry": "", "routines": {}})
        self.areas = self.vm.work_areas
        self.addCleanup(self.areas.close_all)

    def invoke(self, name, *args):
        return self.vm.invoke(name, args)

    def test_defaulting_failed_field_import_preserves_binary_data(self):
        table = self.root / "items"
        source = self.root / "source"
        target = self.root / "target"
        data = bytes(range(256)) + b"\x00\x1a"
        source.write_bytes(data)
        self.areas.create(table, [("PAYLOAD", "M", 10, 0)], "DBFMEMO")
        self.areas.use(name=table, driver="DBFMEMO")
        self.areas.current.append()
        self.assertTrue(self.invoke("BLOBIMPORT", 1, str(source)))
        self.vm.error_handler = Block(["ERROR"], [["CONST", False], ["RETURN"]], {})
        self.assertTrue(self.invoke("BLOBIMPORT", 1, str(self.root / "absent")))
        self.assertTrue(self.invoke("BLOBEXPORT", 1, str(target)))
        self.assertEqual(target.read_bytes(), data)

    def test_shared_blob_root_lock_and_reload(self):
        store = self.root / "data"
        self.areas.create(store, [], "DBFBLOB")
        self.areas.use(name=store, driver="DBFBLOB", alias="FIRST", shared=True)
        self.assertTrue(self.invoke("BLOBROOTLOCK"))
        self.assertTrue(self.invoke("BLOBROOTPUT", ["before"]))
        self.areas.use(new_area=True, name=store, driver="DBFBLOB", alias="SECOND", shared=True)
        self.assertFalse(self.invoke("BLOBROOTLOCK"))
        self.assertFalse(self.invoke("BLOBROOTPUT", ["blocked"]))
        self.assertEqual(self.invoke("BLOBROOTGET"), ["before"])

        self.areas.select_area("FIRST")
        self.assertTrue(self.invoke("BLOBROOTUNLOCK"))
        self.areas.select_area("SECOND")
        self.assertTrue(self.invoke("BLOBROOTPUT", ["after", [False, 29]]))
        self.areas.select_area("FIRST")
        self.assertEqual(self.invoke("BLOBROOTGET"), ["after", [False, 29]])
        self.assertTrue(self.invoke("BLOBROOTDELETE"))
        self.areas.select_area("SECOND")
        self.assertIsNone(self.invoke("BLOBROOTGET"))
        self.assertFalse(store.with_suffix(".DBF").exists())
