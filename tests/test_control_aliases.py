"""Test alternate spellings of Clipper control statements."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from plypper.compiler import compile_module


class ControlAliasesTest(unittest.TestCase):
    def test_while_and_end_match_the_long_forms(self):
        template = (
            "PROCEDURE Main\n"
            "LOCAL n := 0\n"
            "{loop} n < 3\n"
            "    DO CASE\n"
            "    CASE n == 1\n"
            "        IF n == 1\n"
            "            n := n + 2\n"
            "        {if_end}\n"
            "    OTHERWISE\n"
            "        n := n + 1\n"
            "    {case_end}\n"
            "{loop_end}\n"
            "RETURN\n"
        )
        with TemporaryDirectory() as directory:
            source = Path(directory) / "CHECK.PRG"
            source.write_text(template.format(loop="DO WHILE", case_end="ENDCASE", if_end="ENDIF", loop_end="ENDDO"),
                              encoding="ascii")
            expected = compile_module(source, [], [], warnings=True)
            source.write_text(template.format(loop="WHILE", case_end="END", if_end="END", loop_end="END"),
                              encoding="ascii")
            diagnostics = []
            actual = compile_module(source, [], diagnostics, warnings=True)
        self.assertEqual(diagnostics, [])
        self.assertEqual(actual, expected)

    def test_next_uses_the_counter_from_for(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "CHECK.PRG"
            body = "PROCEDURE Main\nLOCAL nI\nFOR nI := 1 TO 2\n"
            source.write_text(body + "NEXT\nRETURN\n", encoding="ascii")
            expected = compile_module(source, [], [], warnings=True)
            source.write_text(body + "NEXT I\nRETURN\n", encoding="ascii")
            actual = compile_module(source, [], [], warnings=True)
        self.assertEqual(actual, expected)
