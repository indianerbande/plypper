from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from plypper.dbxstore import DbxStores, key_value


class DbxStoreTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.stores = DbxStores()
        self.addCleanup(self.stores.close_all)

    def test_explicit_lock_protects_shared_updates(self):
        path = self.root / "shared.dbx"
        a = self.stores.invoke("DBXCREATE", str(path), 2)
        b = self.stores.invoke("DBXOPEN", str(path), 2)
        self.assertEqual((a, b), (0, 1))
        self.assertEqual(self.stores.invoke("DBX_LOCK", a), 0)
        self.assertEqual(self.stores.invoke("DBXADD", b, "blocked"), -5)
        self.assertEqual(self.stores.invoke("DBXERROR", b), -5)
        self.assertEqual(self.stores.invoke("DBXMAXNUMB", a), 0)
        self.assertEqual(self.stores.invoke("DBX_UNLOCK", a), 0)
        payload = "\x00\x1a" + bytes(range(256)).decode("cp437")
        key = self.stores.invoke("DBXRAWADD", b, payload)
        self.assertEqual(key, key_value(1))
        self.assertEqual(self.stores.invoke("DBXRAWGET", a, key), payload)

    def test_invalid_store_or_value_leaves_file_intact(self):
        path = self.root / "values"
        self.assertEqual(self.stores.invoke("DBXCREATE", str(path)), -128)
        self.assertFalse(path.exists())
        handle = self.stores.invoke("DBXCREATE", str(path), 2)
        self.assertEqual(handle, 0)
        before = path.read_bytes()
        self.assertEqual(self.stores.invoke("DBXRAWADD", handle, ["invalid"]), -122)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(self.stores.invoke("DBXCLOSE", handle), 0)

        bad = self.root / "bad.dbx"
        bad.write_bytes(before[:30])
        self.assertEqual(self.stores.invoke("DBXOPEN", str(bad), 2), -122)
        self.assertEqual(bad.read_bytes(), before[:30])
