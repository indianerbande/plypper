"""Link-order compatibility for application, Clipper and TPC procedures."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plypper.compiler import compile_module, link
from plypper.runtime import BUILTIN_NAMES, Runtime


class TPCProfileTest(unittest.TestCase):
    def test_same_bytecode_resolves_get_using_runtime_profile(self):
        with TemporaryDirectory() as work:
            source = Path(work) / "CHECK.PRG"
            source.write_text('PROCEDURE Main\nRETURN\nFUNCTION Tools\nRETURN "application"\n', encoding="ascii")
            program = link(compile_module(source, [], [], warnings=True), BUILTIN_NAMES)
            for profile in ("", "tpc"):
                with self.subTest(profile=profile), patch.dict(os.environ, {"PLYPPER_LIBRARY_PROFILE": profile}):
                    vm = Runtime(program)
                    try:
                        self.assertEqual(vm.invoke("TOOLS", []), "application")
                        value = vm.invoke("GET", [])
                        if profile:
                            self.assertIsNone(value)
                        else:
                            self.assertIs(value, vm.native_classes["GET"])
                    finally:
                        vm.run()
