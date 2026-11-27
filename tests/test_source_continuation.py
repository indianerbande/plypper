"""Source continuation diagnostics observed in CA-Clipper 5.3."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from plypper.compiler import compile_module
from plypper.syntax import CompileError


class SourceContinuationTest(unittest.TestCase):
    def test_blank_or_comment_only_line_ends_continuation(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "GAP.PRG"
            for gap, line in (("", 3), ("   ", 3), ("// comment", 4),
                              ("&& comment", 4), ("/* comment */", 4),
                              ("/* comment\n   continued */", 4)):
                with self.subTest(gap=gap):
                    source.write_text(
                        "PROCEDURE Main\n"
                        "LOCAL b\n"
                        "b := {|x| ;\n"
                        f"{gap}\n"
                        "   x + 1 }\n"
                        "RETURN\n",
                        encoding="ascii",
                    )
                    with self.assertRaises(CompileError) as failure:
                        compile_module(source, [], [], warnings=True)
                    diagnostic = failure.exception.diagnostic
                    self.assertEqual((diagnostic.code, diagnostic.location.line), ("C2002", line))
