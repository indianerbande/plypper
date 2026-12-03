"""Check the Flipper features that run through the host text-panel protocol."""

from base64 import b64decode
import json
import os
from pathlib import Path
from struct import pack_into
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


def write_pcx(path, data):
    header = bytearray(128)
    pack_into("<4B6H", header, 0, 10, 5, 1, 1, 0, 0, 3, 1, 640, 480)
    header[65] = 4
    pack_into("<HH", header, 66, 2, 1)
    path.write_bytes(header + data)


class FlipperHostTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)

    def plypper(self, *args, input_bytes=None):
        result = subprocess.run(
            [sys.executable, "-m", "plypper", *args], cwd=self.work,
            env={**os.environ, "PYTHONPATH": str(ROOT)},
            input=input_bytes, capture_output=True, timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        return result.stdout

    def run_program(self, program, events=()):
        (self.work / "CHECK.PRG").write_text(program, encoding="ascii")
        self.plypper("compile", "CHECK.PRG", "-o", "check.ply")
        payload = "".join(json.dumps(event) + "\n" for event in events).encode()
        frames = self.plypper("run", "--text-panel", "check.ply", input_bytes=payload)
        return [json.loads(frame) for frame in frames.splitlines()]

    def test_pcx_header_blitting_and_malformed_file(self):
        rows = bytes([0x90, 0, 0x20, 0, 0x50, 0, 0x80, 0, 0x80, 0, 0x80, 0, 0xC4, 0])
        write_pcx(self.work / "Image.Pcx", rows)
        write_pcx(self.work / "BAD.PCX", rows[:-1])
        self.run_program("""PROCEDURE Main
   LOCAL a := Array(12), h := FCreate("RESULT.TXT"), n
   Flip_Init(6000)
   FScreen()
   PCX_Header("IMAGE.PCX",a)
   FOR n := 1 TO Len(a)
      FWrite(h,LTrim(Str(a[n])) + "/")
   NEXT
   FWrite(h,Chr(10))
   FWrite(h,LTrim(Str(FPCX_Put(30,31,"P","IMAGE.PCX"))) + "/")
   FWrite(h,LTrim(Str(FPCX_Put(30,31,"P","BAD.PCX"))) + "/")
   FWrite(h,LTrim(Str(FPCX_Put(31,32,"X","IMAGE.PCX"))) + "/")
   FWrite(h,LTrim(Str(FPoint(30,31))) + "/" + LTrim(Str(FPoint(30,32))) + "/")
   FWrite(h,LTrim(Str(FPoint(31,32))) + "/" + LTrim(Str(FPoint(33,31))))
   FClose(h)
   TextMode()
RETURN
""")
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(),
                         b"10/5/1/1/0/0/3/1/640/480/4/2/\n1/0/1/9/3/9/5")

    def test_chart_coordinates_and_pointer_events(self):
        frames = self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), n, x, y
   Flip_Init(6000)
   GraphMode(1)
   InitData(2)
   Store_Data(10,4)
   Store_Data(20,8)
   Set_Type(1,1)
   Set_Color(1,3)
   Plot()
   x := ATX(15,1)
   y := ATY(6,1)
   FWrite(h,LTrim(Str(FPoint(x,y))) + "/")
   MS_Reset()
   MS_Window(2,3,200,150)
   n := Key_Press()
   FWrite(h,LTrim(Str(n)) + "/" + LTrim(Str(KP_Abs_X())) + "/" + LTrim(Str(KP_Abs_Y())) + "/")
   FWrite(h,LTrim(Str(KP_Button(3))) + "/" + LTrim(Str(MS_Button())) + "/")
   n := Key_Press()
   FWrite(h,LTrim(Str(n)) + "/" + LTrim(Str(KP_Ascii())) + "/" + LTrim(Str(KP_Scan())) + "/")
   n := Key_Press()
   FWrite(h,LTrim(Str(n)) + "/" + LTrim(Str(KP_Ascii())) + "/" + LTrim(Str(KP_Scan())))
   MS_Halt()
   TextMode()
   FWrite(h,"/" + ValType(Free_Buf()) + "/" + LTrim(Str(Flip_Init(1000))))
   FClose(h)
RETURN
""", ({"pointer": {"x": 290, "y": 2, "buttons": 2}}, "a", "esc"))
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(), b"3/4/200/3/1/2/2/97/30/2/27/1/U/4")
        graphics = [frame["graphics"] for frame in frames if "graphics" in frame]
        self.assertTrue(graphics)
        for frame in graphics:
            self.assertEqual((frame["width"], frame["height"]), (320, 200))
            self.assertEqual(len(b64decode(frame["pixels"])), 320 * 200)
        self.assertNotIn("graphics", frames[-1])

    def test_print_pages_use_indexed_pixels_and_honor_target(self):
        self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT")
   Flip_Init(6000)
   GraphMode(1)
   FScreen()
   FPSet(0,0,4)
   FPSet(1,0,2)
   FPSet(0,1,1)
   FPSet(1,1,15)
   SET PRINTER TO "chart.ps"
   PRT_Scale(2)
   FWrite(h,LTrim(Str(PRT_Area(0,0,1,1,100,0,100,100))) + "/")
   FWrite(h,LTrim(Str(PRT_Stat(0))) + "/" + LTrim(Str(Ret_PrtDn())) + "/")
   PRT_Screen(200,100,0,0)
   FWrite(h,LTrim(Str(PRT_Area(500,500,700,600,100,100,0,0))) + "/")
   FWrite(h,LTrim(Str(PRT_Stat())) + "/" + LTrim(Str(Ret_PrtDn())))
   TextMode()
   FClose(h)
RETURN
""")
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(), b"1/0/100/0/2/0")
        postscript = (self.work / "chart.ps").read_bytes()
        self.assertTrue(postscript.startswith(b"%!PS-Adobe-3.0\n%%Pages: 2\n"))
        self.assertIn(b"72 698 translate\n72 72 scale\n", postscript)
        self.assertIn(b"aa000000aa000000aaffffff\n", postscript)
        self.assertEqual(postscript.count(b"showpage\n"), 2)
        self.assertFalse((self.work / "check.PRN").exists())
