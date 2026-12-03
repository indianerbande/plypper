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

    def test_video_pages_and_picture_pc_exchange(self):
        frames = self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), f
   Flip_Init(6000)
   GraphMode(1)
   FScreen()
   FPSet(10,10,9)
   Video_Page(0,1)
   FPSet(10,10,4)
   Init_Video(2,0)
   Push_Pic(10,10,2,2)
   FPSet(10,10,8)
   Pop_Pic()
   FWrite(h,LTrim(Str(FPoint(10,10))) + "/")
   Copy_VPage(1,2)
   Key_Press()
   Video_Page(2,2)
   f := FPic_Creat("DATA.PIC",3)
   FWrite(h,LTrim(Str(FPic_Get(10,10,11,11,1,f))) + "/")
   FWrite(h,LTrim(Str(Pic_To_Pcx(f,1,"IMAGE.PCX",4,320,200))) + "/")
   FWrite(h,LTrim(Str(PCX_To_Pic(f,0,"IMAGE.PCX"))) + "/")
   FPic_Close(f)
   f := FPic_Open("DATA.PIC")
   FWrite(h,LTrim(Str(FPic_Put(30,40,2,f))) + "/" + LTrim(Str(FPoint(30,40))))
   FPic_Close(f)
   Key_Press()
   TextMode()
   FClose(h)
RETURN
""", ("a", "esc"))
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(), b"4/1/1/2/2/4")
        surfaces = [frame["graphics"] for frame in frames if "graphics" in frame]
        visible = [b64decode(surface["pixels"])[10 * 320 + 10] for surface in surfaces]
        self.assertIn(9, visible)
        self.assertEqual(visible[-1], 4)
        self.assertEqual(b64decode(surfaces[-1]["pixels"])[40 * 320 + 30], 4)
        self.assertTrue((self.work / "IMAGE.PCX").read_bytes().startswith(bytes([10, 5, 1, 1])))

    def test_bar_chart_manual_axes_and_pie(self):
        self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), x,y
   Flip_Init(6000)
   GraphMode(1)
   InitData(3)
   Store_Data(1,3,2)
   Store_Data(2,5,4)
   Store_Data(3,8,2)
   Set_Type(1,3)
   Set_Type(2,4)
   Set_Color(1,7)
   Set_Color(2,10)
   Set_XMan(1)
   Set_XMin(0)
   Set_XMax(4)
   Set_XInc(1)
   Set_YMan(1)
   Set_YMin(0)
   Set_YMax(10)
   Set_YInc(2)
   Set_Area(0,0,100,100)
   Set_Grid(0,1,2)
   Set_XGone(1)
   Set_YGone(1)
   Plot()
   x := ATX(2,1)
   y := ATY(3,1)
   FWrite(h,LTrim(Str(FPoint(x,y))) + "/")
   y := ATY(7,1)
   FWrite(h,LTrim(Str(FPoint(x,y))) + "/")
   FWrite(h,LTrim(Str(Ret_XStep())) + "/" + LTrim(Str(Ret_YStep())) + "/")
   CLS_Screen()
   InitData(3)
   Store_Data("North",1,9)
   Store_Data("South",1,12)
   Pie_Colors(2)
   Pie(1,50,50,20)
   FWrite(h,LTrim(Str(FPoint(160,75))) + "/" + LTrim(Str(FPoint(160,125))))
   TextMode()
   FClose(h)
RETURN
""")
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(), b"7/10/4/5/9/12")

    def test_regions_timer_and_menu_pointer(self):
        self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), n, m
   Flip_Init(6000)
   GraphMode(1)
   FScreen()
   MS_Reset()
   Regn_Init(2)
   Regn_Set(1,10,10,35,35,0,4)
   Regn_Set(2,40,10,75,35,0,8)
   n := Key_Press()
   Put(h,{n,KP_Scan(),KP_Ascii(),MS_Region(),MS_Mickey(),MS_Mickey()})
   n := Key_Press()
   Put(h,{n,KP_Scan(),KP_Ascii(),MS_Region(),KP_MState(1)})
   m := Menu_Open(1,2,0,0,1,3,1)
   Button_Add(m,40,10,75,35,97,0)
   Menu_Wake(m)
   n := Key_Press()
   Put(h,{n,KP_Menu(),KP_Item_No(),Button_Cur(m),KP_MState(2)})
   Menu_Sleep(m)
   Time_Set(0,0)
   n := Key_Press()
   Put(h,{n,KP_Scan(),IIf(KP_Ascii()==KP_Time(),1,0)})
   n := Key_Press()
   Put(h,{n,KP_Ascii()})
   TextMode()
   FClose(h)
RETURN
PROCEDURE Put(h,a)
   LOCAL n
   FOR n := 1 TO Len(a)
      FWrite(h,LTrim(Str(a[n])) + "/")
   NEXT
   FWrite(h,Chr(10))
RETURN
""", ({"pointer": {"x": 20, "y": 20, "buttons": 0}},
      {"pointer": {"x": 50, "y": 20, "buttons": 0}},
      {"pointer": {"x": 50, "y": 20, "buttons": 1}}, "esc"))
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(),
                         b"8/214/0/1/1/0/\n8/214/1/2/1/\n32/1/1/1/1/\n16/217/1/\n2/27/\n")

    def test_exclusive_menu_and_scrollbar(self):
        self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), m,n
   Flip_Init(6000)
   FScreen()
   MS_Reset()
   FPSet(50,20,11)
   m := Menu_Open(1,2,0,1,1,3,1)
   Menu_Item(m,2,5,97,0,"Alpha",1,0)
   Menu_Item(m,3,5,98,0,"Beta",1,0)
   n := Menu_Only(m)
   FWrite(h,LTrim(Str(n)) + "/" + LTrim(Str(Is_Menu_On(m))) + "/" + LTrim(Str(FPoint(50,20))) + "/")
   Scroll_Bar(0,20,120,70,7,1,11,1)
   n := Key_Press()
   FWrite(h,LTrim(Str(n)) + "/" + LTrim(Str(Scroll_Hot(0))) + "/")
   n := Key_Press()
   FWrite(h,LTrim(Str(Scroll_Hot(0))))
   TextMode()
   FClose(h)
RETURN
""", ("b", {"pointer": {"x": 70, "y": 70, "buttons": 1}},
      {"pointer": {"x": 70, "y": 70, "buttons": 0}}))
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(), b"2/0/11/4/6/0")

    def test_fmt_with_loaded_stroke_font(self):
        font = bytearray(90)
        pack_into("<H", font, 0, 0xF060)
        pack_into("<9H", font, 36, 65, 65, 8, 8, 4, 2, 1, 8, 8)
        pack_into("<IIIHH3H", font, 68, 84, 86, 90, 6, 10, 8, 0, 3)
        (self.work / "FONT.#").write_bytes(font + bytes([0, 0, 0, 0x84, 8, 0x84]))
        self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), f
   Flip_Init(6000)
   FScreen()
   f := Font_Open("FONT.#")
   FWrite(h,LTrim(Str(Fret_Type(f))) + "/")
   Say_Fmt("|(10,10)CF4KF12AT|A")
   FWrite(h,LTrim(Str(FPoint(10,10))) + "/" + LTrim(Str(FPoint(16,14))) + "/")
   FWrite(h,LTrim(Str(FPoint(12,13))))
   TextMode()
   FClose(h)
RETURN
""")
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(), b"1/12/12/0")

    def test_graphic_get_uses_picture_and_keeps_pixel_position(self):
        self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), s
   Flip_Init(6000)
   FScreen()
   Font_Align(1,0)
   Get_Color(7,0,15,0,0,7)
   FWrite(h,LTrim(Str(Get_Cursor())) + "/" + LTrim(Str(Get_Col())) + "/" + LTrim(Str(Get_Row())) + "/")
   Get_Say(40,40,"Q ")
   FWrite(h,LTrim(Str(Get_Col())) + "/" + LTrim(Str(Get_Row())) + "/")
   Get_Cursor(0)
   s := Get_Get(.F.,.F.,Space(3),"!99")
   FWrite(h,s + "/" + LTrim(Str(Get_Col())) + "/" + LTrim(Str(Get_Row())))
   TextMode()
   FClose(h)
RETURN
""", ("a", "x", "2", "enter"))
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(), b"1/0/0/56/40/A2 /80/40")

    def test_driver_routes_say_get_saved_cells_cursor_and_scroll(self):
        frames = self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), snapshot, value := Space(1)
   SET COLOR TO "W/B"
   @ 0,0 SAY " "
   snapshot := SaveScreen(0,0,24,79)
   Flip_Init(6000)
   DRV_Setup(5,12)
   FScreen()
   DRV_Write(snapshot)
   FWrite(h,LTrim(Str(FPoint(0,0))) + "/")
   DRV_Font(1)
   DRV_Size(0,0,3,9)
   FWrite(h,LTrim(Str(MaxRow())) + "/" + LTrim(Str(MaxCol())) + "/")
   SetColor("W/R")
   @ 1,1 SAY " "
   FWrite(h,LTrim(Str(FPoint(8,8))) + "/")
   @ 1,2 GET value PICT "!"
   READ
   FWrite(h,value + "/")
   Scroll(0,0,2,9,1,0)
   FWrite(h,LTrim(Str(FPoint(8,0))) + "/" + LTrim(Str(DRV_Scroll())) + "/" + LTrim(Str(DRV_Scroll())))
   DRV_Cursor(13,2)
   SET CURSOR ON
   SetPos(2,3)
   INKEY(0)
   TextMode()
   FWrite(h,"/" + LTrim(Str(MaxRow())) + "/" + LTrim(Str(MaxCol())))
   FClose(h)
RETURN
""", ("z", "enter", "esc"))
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(), b"1/3/9/4/Z/4/1/0/24/79")
        graphics = [f["graphics"] for f in frames if "graphics" in f]
        self.assertTrue(any(b64decode(frame["pixels"])[23 * frame["width"] + 24] == 13 for frame in graphics))
        self.assertNotIn("graphics", frames[-1])

    def test_absolute_relative_tablet_and_position_reference(self):
        frames = self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT")
   Flip_Init(6000)
   FScreen()
   MS_Reset()
   TAB_Mode(1,1)
   TAB_Resize(100,50,900,450)
   POS_Refer(60,40)
   POS_Abs(1)
   POS_Size(8,2)
   POS_Attr(0,0,1)
   POS_Color(7,3)
   POS_OnOff(1,0,0)
   FWrite(h,LTrim(Str(Key_Press())) + "/" + LTrim(Str(MS_Curr_X())) + "/" + LTrim(Str(MS_Curr_Y())) + "/")
   FWrite(h,LTrim(Str(POS_Horz(),8,1)) + "/" + LTrim(Str(POS_Vert(),8,1)) + "/")
   TAB_Mode(0,0)
   Key_Press()
   Key_Press()
   FWrite(h,LTrim(Str(MS_Curr_X())) + "/" + LTrim(Str(MS_Curr_Y())) + "/")
   FWrite(h,LTrim(Str(FPoint(0,0))) + "/" + LTrim(Str(POS_Wide())) + "/" + LTrim(Str(POS_Dec())))
   FClose(h)
   TextMode()
RETURN
""", tuple({"tablet": {"x": x, "y": y, "maxX": 1000, "maxY": 500, "buttons": b}}
           for x, y, b in ((300, 350, 1), (500, 300, 0), (600, 300, 0))))
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(), b"4/160/120/35.0/14.9/240/120/3/8/2")
        self.assertNotIn("graphics", frames[-1])

    def test_open_distributed_style_stroke_font_and_reject_truncated_vectors(self):
        font = bytearray(92)
        pack_into("<H", font, 0, 0xF060)
        pack_into("<9H", font, 36, 65, 65, 8, 8, 4, 2, 1, 8, 8)
        pack_into("<IIIHH4H", font, 68, 84, 88, 92, 6, 10, 8, 0, 0, 4)
        data = bytes(font) + bytes([0, 0, 0, 0x84, 8, 0x84])
        (self.work / "FONT.#").write_bytes(data)
        (self.work / "SHORT.#").write_bytes(data[:-2])
        self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT")
   FWrite(h,LTrim(Str(Font_Open("FONT.#"))) + "/" + LTrim(Str(Font_Open("SHORT.#"))))
   FClose(h)
RETURN
""")
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(), b"4/-1")

    def test_scratch_close_with_hidden_views_and_decimal_world_coordinates(self):
        self.run_program("""PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), v, n
   Flip_Init(6000)
   FScreen()
   Set_World(639.0,0,0,0,1,-1)
   FWrite(h,LTrim(Str(ATX(10.5,0))) + "/" + LTrim(Str(ATY(20.5,0))) + "/")
   VW_FlOpen("CACHE.VW")
   FPset(2,2,7)
   v:=View_Open(0,0,15,15,2,1)
   FPset(2,2,9)
   FOR n:=1 TO 8
      View_Swap(0,1)
      View_Swap(v,0)
   NEXT
   View_Swap(0,1)
   VW_FlClose()
   FWrite(h,LTrim(Str(FPoint(2,2))) + "/")
   View_Swap(v,0)
   FWrite(h,LTrim(Str(FPoint(2,2))) + "/")
   View_Close(v,1)
   FWrite(h,LTrim(Str(FPoint(2,2))))
   VW_FlOpen("EXIT.VW")
   TextMode()
   FClose(h)
RETURN
""")
        self.assertEqual((self.work / "RESULT.TXT").read_bytes(), b"11/458/7/9/7")
        self.assertFalse((self.work / "CACHE.VW").exists())
        self.assertFalse((self.work / "EXIT.VW").exists())
