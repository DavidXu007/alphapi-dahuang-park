"""游戏基地：开机后选择语文小径 / 数学山丘 / 喂大黄。

画面里的车、飞机启动时烘焙成小位图，每帧只做 blit，甩掉重绘图元的开销。
"""

import framebuf
import math
import sys
import time

for _path in ("/lib", "/apps"):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import _board as B
import _font7
import _ui as U
import _zh
import _cat_art as ART
import _brand as BRAND
import feed_data as FD
import quest_data as D

W = 160
H = 128

INK = B.rgb(8, 11, 18)
PANEL = B.rgb(20, 27, 39)
LINE = B.rgb(54, 66, 84)
MUTED = B.rgb(126, 141, 160)
WHITE = B.rgb(245, 248, 252)
YELLOW = B.rgb(255, 204, 74)
CAR_ACCENT = B.rgb(246, 178, 62)
AIR_ACCENT = B.rgb(255, 148, 72)
CAT_ACCENT = B.rgb(246, 160, 62)
RED = B.rgb(232, 76, 48)
ORANGE = B.rgb(255, 150, 66)
GLASS = B.rgb(150, 214, 238)
TIRE = B.rgb(28, 30, 36)
RIM = B.rgb(118, 126, 140)
HUB = B.rgb(168, 176, 188)
JET = B.rgb(220, 232, 242)
JET_D = B.rgb(120, 152, 180)
FUR = B.rgb(248, 158, 66)

SPR = {}


def bake(name, w, h, fn):
    sp = SPR.get(name)
    if sp is not None:
        return sp
    buf = bytearray(w * h * 2)
    fb = framebuf.FrameBuffer(buf, w, h, framebuf.RGB565)
    fb.fill(ART.KEY)
    fn(fb)
    SPR[name] = sp = fb
    return sp


def zt(fb, key, x, y, color, scale=1):
    _zh.draw(fb, D.Z[key], x, y, color, None, scale)


def small(fb, s, x, y, color):
    U.font_text(fb, _font7, s, x, y, color)


ICON_CAR = (
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "...................kkkkk........................",
    "..................kKKKKKk.......................",
    "..................kKccck........................",
    "..........kkk......kCKkk........................",
    "....k....kWNNk.....kCKkKk.......................",
    "..kkTkk..kWNNk.....kKCKKk.......................",
    ".kTTTTTk.kWNNk.....kKCKKk..................kkkkk",
    "kTTTTTTTkkWNNkkkkkkkkKKk..................kKDDDK",
    "kTTHHHTTkLWNNNNNNNNNLKKLkkkkkkkkkkkkkkkkkkkWWDDK",
    "TTTHtHTTTBBBBBBBBBBBBBBLLLLLLLLLLLLLLLLLLLLWWDDK",
    "kTTHHHTTkBBBBBBBWWWBBBBDDDDDDDDDDDDDDDDDDDDKDDDK",
    "kTTTTTTTkBBBBBWBBBBBBBBBBBBBBBBBBBBBBBBBBBBKDDDK",
    ".kTTTTTkDBBBBWWWBBBBBBBBBBBBBBBBBBBBBBBBBBBKDDDK",
    "..kkTkkLDLLLLLWLLLLLBBBBBBBLLLLLLLLLLLLLLLLKDDDK",
    "...kDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDKDDDK",
    "...kDDDDDDDDTDDDDDDKKKKKKKKKDDDDDDDTDDDDDDDKKKKK",
    "....kkkkkTTTtTTTkkkkkkkkkkkkkkkkTTTtTTTkkkkkkkkk",
    "........TtttTtttT..............TtttTtttT........",
    "........tTTTTTTTt..............tTTTTTTTt........",
    "........TTTHHHTTT..............TTTHHHTTT........",
    ".......TTTTHHHTTTT............TTTTHHHTTTT.......",
    "........TTTHHHTTT..............TTTHHHTTT........",
    "........tTTTTTTTt..............tTTTTTTTt........",
    "........TtttTtttT..............TtttTtttT........",
    ".........TTTtTTT................TTTtTTT.........",
    "............T......................T............",
)

ICON_JET = (
    "................................................",
    ".........kk.....................................",
    ".......kkDDk....................................",
    "......kDDBDLk...................................",
    ".....kkKBBBLk...................................",
    "....kKKKDBBDLk............kkkkkkkk..............",
    "...kKKKKDBBBLk..........kkKKKKKKKKk.............",
    "....kKKKKDBBDLk........kKKCcccccKKkk............",
    "....kKKKKDBBBLk.......kkKCCCCCCCCCKKk...........",
    ".....kKKKKBBBDLkkkkkkkKKCCCCCCCCCCKKk...........",
    "......kKKKDBBBBBBBBBBBBBBBBBBBBBBBBkkkkk........",
    ".....kkKKBBBBBBBBLLLLLLLLLLLLLBBBBBBBBBBkkkk....",
    "....kKKDDBBBBBBBBBBBBBBBBBBBBBKKKKKKKKLLLLLDkk..",
    "....kKKDDBBBGGGGGWWGGBBBBBBBBBKLLLLLLKBBGBBDLDkk",
    "....kKKDDBBBBBBBBBBBBBBBBBBBBBKDDDDDDKBBBBBDDLKK",
    "..kkKKKKKKkkkDDDDDDDDDDDDDDDDDDDDDDBDKDDDDDkkkkk",
    ".kKKDDDDDDDk.kkkKKKKDDDDDDDDDDDDDBLKKKkkkkk.....",
    "..kDLLLLLLLLkkKKKKKDDDDDDDDDDDDBLLkkkk..........",
    "...kkkkkkkkkkKKKKDDDDDDDDDDDDDLLkk..............",
    "...........kKKKKDDDDDDDDDDDDBLkk................",
    "............kWWWWWWWWWRDDDBLLk..................",
    "...........kDDDDDDDDDDDDBLLkk...................",
    "............kkkkkDDDDDDBLkk.....................",
    ".............kKKKKKKKKKKk.......................",
    "..............kkkkkkkkkk........................",
    "................................................",
    "................................................",
    "................................................",
)


def _icon_runs(rows):
    out = []
    for line in rows:
        spans = []
        i = 0
        n = len(line)
        while i < n:
            ch = line[i]
            j = i + 1
            while j < n and line[j] == ch:
                j += 1
            if ch != ".":
                spans.append((i, j - i, ch))
            i = j
        out.append(tuple(spans))
    return tuple(out)


ICON_CAR_RUNS = _icon_runs(ICON_CAR)
ICON_JET_RUNS = _icon_runs(ICON_JET)


def icon_blit(fb, runs, x, y, pal):
    for ry in range(len(runs)):
        for rx, rw, ch in runs[ry]:
            fb.fill_rect(x + rx, y + ry, rw, 1, pal[ch])


def draw_car(fb, x, y, phase=0):
    pal = {
        "B": B.rgb(104, 118, 80),
        "L": B.rgb(150, 164, 116),
        "D": B.rgb(74, 84, 58),
        "K": B.rgb(50, 58, 42),
        "k": B.rgb(26, 30, 24),
        "C": B.rgb(70, 108, 128),
        "c": B.rgb(190, 228, 244),
        "W": B.rgb(224, 230, 238),
        "T": TIRE,
        "t": B.rgb(58, 64, 74),
        "H": RIM,
        "N": B.rgb(122, 84, 52),
        "O": B.rgb(170, 178, 150),
        "Y": YELLOW,
        "R": RED,
    }
    icon_blit(fb, ICON_CAR_RUNS, x, y, pal)


def draw_jet(fb, x, y, t):
    y += int(math.sin(t / 260.0) * 1.5)
    flame = 6 if (t // 120) % 2 == 0 else 3
    U.polygon(fb, [(x + 6, y + 11), (x + 6, y + 17), (x + 6 - flame, y + 14)], ORANGE)
    U.polygon(fb, [(x + 6, y + 12), (x + 6, y + 16), (x + 4 - flame // 2, y + 14)], YELLOW)
    pal = {
        "B": JET,
        "L": B.rgb(240, 246, 252),
        "D": B.rgb(166, 184, 200),
        "K": B.rgb(118, 138, 156),
        "k": B.rgb(30, 36, 46),
        "C": B.rgb(74, 140, 176),
        "c": B.rgb(190, 234, 250),
        "G": B.rgb(96, 220, 255),
        "W": WHITE,
        "R": RED,
        "O": ORANGE,
    }
    icon_blit(fb, ICON_JET_RUNS, x, y, pal)



def draw_cat(fb, x, y, t):
    y += int(math.sin(t / 700.0) * 1.5)
    if ART.blit(fb, "cat_head", x, y):
        return
    U.circle(fb, x + 16, y + 19, 12, FUR)
    U.polygon(fb, [(x + 4, y + 12), (x + 5, y + 1), (x + 14, y + 8)], FUR)
    U.polygon(fb, [(x + 28, y + 12), (x + 27, y + 1), (x + 18, y + 8)], FUR)
    U.circle(fb, x + 11, y + 18, 2, INK)
    U.circle(fb, x + 21, y + 18, 2, INK)


def draw_card(fb, y, selected, accent, kind, title, sub, t):
    if selected:
        U.round_rect(fb, 4, y, 152, 34, 7, U.mix(PANEL, accent, 0.18), accent)
    else:
        U.round_rect(fb, 4, y, 152, 34, 7, PANEL)
    if kind == 0:
        bump = int(math.sin(t / 110.0) * 2.0) if selected else 0
        draw_car(fb, 6, y + 3 + bump)
    elif kind == 1:
        draw_jet(fb, 6, y + 4, t if selected else 0)
    else:
        draw_cat(fb, 12, y + 1, t if selected else 0)
    _zh.draw(fb, title, 60, y + 1, WHITE if selected else U.mix(WHITE, INK, 0.3))
    _zh.draw(fb, sub, 60, y + 17, U.mix(accent, WHITE, 0.35) if selected else MUTED)
    if selected:
        U.round_rect(fb, 136, y + 10, 14, 14, 4, accent)
        small(fb, "C", 139, y + 9, WHITE)


def draw(fb, sel, t):
    fb.fill(INK)
    U.vgrad(fb, 0, 0, W, 22, U.mix(INK, CAR_ACCENT, 0.12), INK, 6)
    zt(fb, "BRAND", 6, 0, WHITE)
    small(fb, "BY", 100, 3, MUTED)
    _zh.draw(fb, D.Z["BYNAME"], 116, 0, YELLOW)
    draw_card(fb, 18, sel == 0, CAR_ACCENT, 0, D.Z["TITLE"], D.Z["CN_SUB"], t)
    draw_card(fb, 54, sel == 1, AIR_ACCENT, 1, D.Z["AIR_TITLE"], D.Z["HUB_AIR_SUB"], t)
    draw_card(fb, 90, sel == 2, CAT_ACCENT, 2, FD.Z["NAME"], FD.Z["HUB_SUB"], t)


def wait_screen(disp):
    """首次进游戏时 compile 源码要一两秒，先给个反馈，别让画面像卡死。"""
    fb = disp.fb
    fb.fill(INK)
    tw = len(D.Z["WAIT"]) // 2 * 16
    _zh.draw(fb, D.Z["WAIT"], (W - tw) // 2, 56, MUTED)
    disp.show()



def cover_quest(fb, t):
    fb.fill(INK)
    U.vgrad(fb, 0, 0, W, 96, B.rgb(26, 52, 102), B.rgb(238, 158, 96), 10)
    U.circle(fb, 134, 24, 9, B.rgb(255, 208, 128))
    U.polygon(fb, [(0, 96), (44, 54), (92, 96)], B.rgb(52, 82, 96))
    U.polygon(fb, [(62, 96), (114, 46), (160, 96)], B.rgb(44, 70, 64))
    fb.fill_rect(0, 96, W, 32, B.rgb(92, 58, 38))
    fb.fill_rect(0, 96, W, 2, B.rgb(128, 92, 56))
    draw_car(fb, 34, 76, 0)
    _zh.draw(fb, D.Z["TITLE"], 17, 16, INK, None, 2)
    _zh.draw(fb, D.Z["TITLE"], 16, 14, WHITE, None, 2)
    _zh.draw(fb, D.Z["CN_SUB"], 48, 50, B.rgb(255, 226, 180))
    small(fb, "LOADING", 58, 114, B.rgb(196, 160, 124))


def cover_air(fb, t):
    fb.fill(INK)
    U.vgrad(fb, 0, 0, W, H, B.rgb(8, 14, 38), B.rgb(44, 92, 146), 10)
    for i in range(9):
        fb.fill_rect((i * 37 + 11) % 158, (i * 23 + 7) % 66, 1, 1, B.rgb(214, 232, 255))
    U.circle(fb, 126, 22, 8, B.rgb(240, 244, 210))
    U.circle(fb, 130, 20, 7, B.rgb(12, 20, 44))
    draw_jet(fb, 44, 68, 0)
    _zh.draw(fb, D.Z["AIR_TITLE"], 17, 16, B.rgb(10, 18, 40), None, 2)
    _zh.draw(fb, D.Z["AIR_TITLE"], 16, 14, WHITE, None, 2)
    _zh.draw(fb, D.Z["HUB_AIR_SUB"], 48, 50, B.rgb(180, 214, 246))
    small(fb, "LOADING", 58, 114, B.rgb(120, 152, 190))


def cover_feed(fb, t):
    fb.fill(INK)
    U.vgrad(fb, 0, 0, W, 92, B.rgb(252, 226, 196), B.rgb(240, 198, 158), 8)
    U.round_rect(fb, 118, 56, 34, 26, 3, B.rgb(255, 246, 230))
    fb.fill_rect(121, 59, 28, 19, B.rgb(150, 206, 236))
    fb.fill_rect(134, 59, 2, 19, B.rgb(255, 246, 230))
    fb.fill_rect(0, 92, W, 36, B.rgb(198, 142, 96))
    fb.fill_rect(0, 92, W, 2, B.rgb(232, 206, 176))
    U.round_rect(fb, 38, 98, 84, 14, 7, B.rgb(214, 168, 120))
    if not ART.blit(fb, "cat_head64", 48, 46):
        U.circle(fb, 80, 80, 22, FUR)
    _zh.draw(fb, FD.Z["NAME"], 33, 2, B.rgb(92, 40, 12), None, 2)
    _zh.draw(fb, FD.Z["NAME"], 32, 0, B.rgb(255, 252, 244), None, 2)
    small(fb, "LOADING", 6, 115, B.rgb(255, 240, 214))


def draw_cover(fb, sel, t):
    if sel == 0:
        cover_quest(fb, t)
    elif sel == 1:
        cover_air(fb, t)
    else:
        cover_feed(fb, t)


def run():
    disp = B.Display()
    keys = B.Keys()
    sel = 0
    d_at = 0
    start = time.ticks_ms()
    while True:
        t = time.ticks_diff(time.ticks_ms(), start)
        draw(disp.fb, sel, t)
        disp.show()
        hits = keys.poll()
        if hits:
            key = hits[0]
            if key == "D":
                d_at = time.ticks_ms()
            elif key == "A":
                sel = (sel - 1) % 3
            elif key == "B":
                sel = (sel + 1) % 3
            elif key == "C":
                try:
                    draw_cover(disp.fb, sel, time.ticks_ms())
                    disp.show()
                    if sel == 0:
                        import quest
                        quest.run(skip_title=True)
                    elif sel == 1:
                        import air
                        air.run()
                    else:
                        import feed
                        feed.run()
                except Exception as exc:
                    try:
                        with open("/home_error.txt", "w") as fh:
                            fh.write("%s: %s\n" % (type(exc).__name__, exc))
                            fh.flush()
                    except Exception:
                        pass
                start = time.ticks_ms()
        if d_at:
            if not keys.held("D"):
                d_at = 0
            elif getattr(BRAND, "DEBUG", 0) and time.ticks_diff(time.ticks_ms(), d_at) >= 1800:
                d_at = 0
                try:
                    import saylab
                    saylab.run()
                except Exception:
                    pass
                start = time.ticks_ms()
        time.sleep_ms(20)


def _preview_scenes():
    try:
        ART.ROOT = "build/cat/"
    except Exception:
        pass
    return [
        ("cover1", lambda fb: draw_cover(fb, 0, 0)),
        ("cover2", lambda fb: draw_cover(fb, 1, 0)),
        ("cover3", lambda fb: draw_cover(fb, 2, 0)),
        ("car", lambda fb: draw(fb, 0, 300)),
        ("air", lambda fb: draw(fb, 1, 300)),
        ("cat", lambda fb: draw(fb, 2, 300)),
    ]