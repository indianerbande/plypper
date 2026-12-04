"""Filesystem recovery and writer exclusion for OOP's schema-changing calls."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plypper.compiler import FORMAT
from plypper.dbf import Table
from plypper.locking import TableLockedError
from plypper.oop_data import add_fields, store_create
from plypper.runtime import Runtime
from plypper.storage import atomic_write, journal_path, recover_table, write_journal


class OopDataTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name).resolve() / "STOCK.DBF"
        self.vm = self.runtime()
        self.vm.work_areas.create(str(self.path), [["NOTE", "M", 10, 0]])
        self.vm.work_areas.use(name=str(self.path), shared=True)
        db = self.vm.work_areas.current
        db.append()
        db.field_put(1, "original")
        db.unlock()
        self.schema = [["QTY", "N", 4, 0]]

    def runtime(self):
        vm = Runtime({"format": FORMAT, "version": 1, "entry": "", "routines": {}})
        vm.library_profile = "oop"
        self.addCleanup(vm.work_areas.close_all)
        return vm

    def files(self):
        return {p.name: p.read_bytes() for p in self.path.parent.iterdir() if p.is_file()}

    def test_locked_or_readonly_area_preserves_files(self):
        other = self.runtime()
        other.work_areas.use(name=str(self.path), shared=True)
        before = self.files()
        self.assertTrue(other.work_areas.current.lock_record(1))
        with self.assertRaises(TableLockedError):
            add_fields(self.vm, self.schema)
        self.assertEqual(self.files(), before)
        other.work_areas.close_area()
        self.vm.work_areas.use(name=str(self.path), read_only=True, shared=True)
        with self.assertRaisesRegex(ValueError, "writable"):
            add_fields(self.vm, self.schema)
        self.assertEqual(self.files(), before)

    def test_migration_write_failure_restores_backups_and_memo(self):
        before = self.files()
        def fail_final(path, data):
            if path == self.path:
                raise OSError("fixture: failed table write")
            atomic_write(path, data)
        with patch("plypper.storage.atomic_write", side_effect=fail_final):
            with self.assertRaisesRegex(OSError, "failed table write"):
                add_fields(self.vm, self.schema)
        self.assertEqual(self.files(), before)
        self.assertEqual(self.vm.work_areas.current.field_get(1), "original")

    def test_interrupted_migration_recovers_backup_and_original_pair(self):
        self.vm.work_areas.close_area()
        before = self.files()
        backup = self.path.with_suffix(".~BF")
        memo_backup = self.path.with_suffix(".~BT")
        memo = self.path.with_suffix(".DBT")
        writes = [(backup, None), (memo_backup, None), (memo, memo.read_bytes()), (self.path, self.path.read_bytes())]
        write_journal(journal_path(self.path), writes)
        for path, _ in writes:
            path.write_bytes(b"partial")
        recover_table(self.path)
        self.assertEqual(self.files(), before)

    def test_resource_recreation_preserves_existing_file_on_failure(self):
        self.vm.work_areas.close_area()
        self.vm.work_areas.paths.default = str(self.path.parent)
        store = self.vm.invoke("RESOURCEFILE", [])
        store.values["FILENAME"] = "CUSTOM"
        store_create(self.vm, store)
        path = self.path.with_name("CUSTOM.DBR")
        old_backup = path.with_suffix(".~BR")
        old_backup.write_bytes(b"older backup")
        before = self.files()
        def fail_final(target, data):
            if target == path:
                raise OSError("fixture: failed resource write")
            atomic_write(target, data)
        with patch("plypper.storage.atomic_write", side_effect=fail_final):
            with self.assertRaisesRegex(OSError, "failed resource write"):
                store_create(self.vm, store)
        self.assertEqual(self.files(), before)
        self.assertEqual([f.name for f in Table.read(path).fields], ["TYPE", "ID", "NAME", "DATA"])
