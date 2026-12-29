# -*- coding: utf-8 -*-
"""生成通用版开机图 boot_splash.bin（160x128 RGB565，按面板大端）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import preview

preview._make_stubs()
sys.path.insert(0, "firmware/apps")
import _board
import _zh
import quest_data as D
import _ui as U
import _font7

_zh.HZK_PATH = "firmware/assets/fonts/HZK16"
home = preview.load_app("firmware/apps/home/main.py")
home.ART.ROOT = "firmware/build/cat2/"

W, H = 160, 128
disp = _board.Display(use_hw=False)
fb = disp.fb

TOP = _board.rgb(9, 13, 26)
MID = _board.rgb(20, 30, 56)
BOT = _board.rgb(34, 44, 74)
U.vgrad(fb, 0, 0, W, H, TOP, MID, 16)
U.vgrad(fb, 0, 84, W, 44, MID, BOT, 10)

seed = 20261106
for i in range(46):
    seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
    x = seed % W
    seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
    y = seed % 74
    seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
    c = 0.25 + (seed % 100) / 160.0
    fb.pixel(x, y, U.mix(MID, _board.rgb(240, 246, 255), c))

# 标题
tw = len(D.Z["BRAND"]) // 2 * 16 * 2
tx = (W - tw) // 2
_zh.draw(fb, D.Z["BRAND"], tx + 2, 12, _board.rgb(6, 9, 18), None, 2)
_zh.draw(fb, D.Z["BRAND"], tx, 10, _board.rgb(255, 214, 96), None, 2)

# 署名
bw = len(D.Z["BYNAME"]) // 2 * 16
bx = (W - (bw + 20)) // 2
U.font_text(fb, _font7, "BY", bx, 50, _board.rgb(150, 164, 190))
_zh.draw(fb, D.Z["BYNAME"], bx + 20, 45, _board.rgb(245, 248, 252))

# 地面阴影
fb.fill_rect(0, 112, W, 1, U.mix(MID, _board.rgb(0, 0, 0), 0.4))

home.draw_car(fb, 6, 80, 0)
home.draw_jet(fb, 64, 82, 0)
home.draw_cat(fb, 118, 78, 0)

out = "preview_out/splash"
if not os.path.isdir(out):
    os.makedirs(out, exist_ok=True)
preview.dump(disp, os.path.join(out, "splash.png"), 3)
with open(os.path.join(out, "boot_splash.bin"), "wb") as fh:
    fh.write(bytes(disp.buf))
if not os.path.isdir("firmware/assets"):
    os.makedirs("firmware/assets", exist_ok=True)
with open("firmware/assets/boot_splash_public.bin", "wb") as fh:
    fh.write(bytes(disp.buf))
print("bin", len(disp.buf))
