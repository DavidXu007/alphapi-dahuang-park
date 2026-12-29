"""越野学堂：二年级语文 / 数学 / 英语的越野车答题游戏。

按键：A/B 选择（上下），C 确认，D 返回。
屏幕：160x128，ST7789；中文用 /HZK16，英文用 _font10，数字用 _fontbig。
"""

import gc
import math
import random
import sys
import time

import framebuf

for _path in ("/lib", "/apps"):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import _board as B
import _brand as BRAND
import _font12
import _font7
import _fontbig
import _ui as U
import _zh
import quest_data as D

try:
    import _thread
except Exception:
    _thread = None

try:
    import forTeach231128 as FT
except Exception:
    FT = None


W = 160
H = 128

INK = B.rgb(8, 11, 18)
PANEL = B.rgb(17, 23, 34)
CARD = B.rgb(27, 35, 49)
CARD2 = B.rgb(35, 45, 61)
LINE = B.rgb(55, 68, 86)
MUTED = B.rgb(128, 143, 162)
WHITE = B.rgb(245, 248, 252)
GLASS = B.rgb(150, 214, 238)
TIRE = B.rgb(28, 30, 36)
HUB = B.rgb(168, 176, 188)
LIGHT = B.rgb(255, 226, 130)
RED = B.rgb(238, 78, 78)
GREEN = B.rgb(74, 214, 128)
YELLOW = B.rgb(255, 204, 74)

SKY_TOP = B.rgb(36, 74, 128)
SKY_LOW = B.rgb(238, 172, 108)
SUN = B.rgb(255, 218, 128)
HILL_FAR = B.rgb(92, 118, 132)
HILL_NEAR = B.rgb(58, 96, 78)
GROUND = B.rgb(124, 84, 50)
GROUND_D = B.rgb(96, 63, 37)
DIRT = B.rgb(176, 128, 82)
GRASS = B.rgb(112, 142, 74)
DUST = B.rgb(210, 176, 128)

ACCENTS = (
    B.rgb(246, 178, 62),
    B.rgb(74, 198, 238),
    B.rgb(112, 214, 132),
    B.rgb(188, 142, 238),
)
CAR_COLORS = (
    B.rgb(104, 118, 80),
    B.rgb(255, 118, 26),
    B.rgb(250, 198, 42),
    B.rgb(44, 112, 222),
    B.rgb(238, 242, 248),
    B.rgb(30, 38, 54),
)
GOLD = B.rgb(255, 202, 62)
SILVER = B.rgb(206, 216, 228)
BRONZE = B.rgb(206, 138, 76)
STONE = B.rgb(96, 106, 122)
MEDALS = (
    (STONE, B.rgb(52, 58, 70), U.mix(STONE, WHITE, 0.30), B.rgb(66, 74, 88)),
    (BRONZE, B.rgb(96, 58, 30), BRONZE, B.rgb(140, 84, 42)),
    (SILVER, B.rgb(70, 78, 92), SILVER, B.rgb(120, 130, 146)),
    (GOLD, B.rgb(96, 66, 16), GOLD, B.rgb(180, 116, 28)),
)
CHEERS = ("CHEER0", "CHEER1", "CHEER2", "CHEER3")

UNLOCK_AT = (0, 0, 0, 0)

CARS = (
    ('CAR1', 'CAR1_SUB', 0, 0, 0, ('W_MOD1', 'W_MOD2', 'W_MOD3')),
    ('CAR2', 'CAR2_SUB', 200, 1, 1, ('B_MOD1', 'B_MOD2', 'B_MOD3')),
    ('CAR3', 'CAR3_SUB', 350, 2, 5, ('H_MOD1', 'H_MOD2', 'H_MOD3')),
)
MOD_PRICES = (50, 80, 120)
DEBUG_HOLD_MS = 2000


ROUTE_KEYS = ("HOME_CN", "HOME_MA", "HOME_EN")
ROUTE_SHORT = ("ROUTE_CN", "ROUTE_MA", "ROUTE_EN")

def sfx(name):
    try:
        gc.collect()
    except Exception:
        pass
    try:
        if FT is not None:
            FT.playSound(name)
    except Exception:
        pass


def shuffle(items):
    for i in range(len(items) - 1, 0, -1):
        j = random.randint(0, i)
        items[i], items[j] = items[j], items[i]


def clamp(v, lo, hi):
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def zt(fb, key, x, y, color, scale=1):
    _zh.draw(fb, D.Z[key], x, y, color, None, scale)


def ztc(fb, key, y, color, scale=1):
    width = len(D.Z[key]) // 2 * 16 * scale
    _zh.draw(fb, D.Z[key], (W - width) // 2, y, color, None, scale)


def small(fb, s, x, y, color):
    U.font_text(fb, _font7, s, x, y, color)


def small_center(fb, s, y, color):
    U.font_text(fb, _font7, s, (W - len(s) * _font7.CW) // 2, y, color)


def big_center(fb, s, y, color):
    U.font_text(fb, _fontbig, s, (W - len(s) * _fontbig.CW) // 2, y, color)


def mid_center(fb, s, y, color):
    U.font_text(fb, _font12, s, (W - len(s) * _font12.CW) // 2, y, color)


def draw_pill(fb, x, y, w, h, color, key, fg=INK):
    U.round_rect(fb, x, y, w, h, h // 2, color)
    tw = len(D.Z[key]) // 2 * 16
    _zh.draw(fb, D.Z[key], x + (w - tw) // 2, y + (h - 16) // 2, fg)


def draw_chip(fb, x, y, w, h, accent, letter, key):
    U.round_rect(fb, x, y, w, h, 4, accent, None)
    small(fb, letter, x + 6, y + (h - 13) // 2, INK)
    _zh.draw(fb, D.Z[key], x + 16, y + (h - 16) // 2, INK)


CAR_ART = (
    (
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
        "...kDDDDDDDDDDDDDDDKKKKKKKKKDDDDDDDDDDDDDDDKKKKK",
        "....kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
    ),
    (
        "................................................",
        "................................................",
        "......kkkkkkkkkkkkkkkkkkkkkkkkk.................",
        ".....kWWWWWWWWWWWWWWWWWWWWWWWWKk................",
        ".....kOOOOOOOOOOKOOOOOOOKOOOOOKk................",
        ".....kOOccccccccKcccccccKccccWKk................",
        ".....kOOCCCCCCCCKCCCCCCCKCCCCWKk................",
        ".....kOOCCCCCCCCKCCCCCCCKCCCCWKk................",
        ".....kOOCCCCCCCCKCCCCCCCKCCCCWKk..........kkkkk.",
        "....kkKKKKKKKKKKKKKKKKKKKKKKKKKkkkkkkkkkkkKKKKKk",
        "...kLLKKKKKKKKKKKKKKKKKKKKKKKKKLLLLLLLLLLLWWDDKk",
        "...kBBBBBBBBBBBBBBBBBDBBBBBBBDLLLLLLLLLLLLWWDDKk",
        "...kRBBBBBBBBBBBBBBBBDBWWWBBBDBBBKKKKKKKKBKDDDKk",
        "...kRBBBBBBBBBBBBBBBBDBBBBBBBDDDDDDDDDDDDDKDDDKk",
        "...kBBWWWWWWWWWWBBBBBDBBBBBBBBBBBBBBBBBBBBKDDDKk",
        "...kDDDDDDDDDDDDDDDBBDBBBBBBDDDDDDDDDDDDDDKDDDKk",
        "...kDDDDDDDDDDDDDDDBBDBBBBBBDDDDDDDDDDDDDDKDDDKk",
        "...kDDDDDDDDDDDDDDDBBDBBBBBBDDDDDDDDDDDDDDKKKKKk",
        "...kDDDDDDDDDDDDDDDBBDBBBBBBDDDDDDDDDDDDDDDDDkk.",
        "...kDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDk..",
        "...kKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKk..",
        "....kkkkkkkkkkkkkkKKKKKKKKKKkkkkkkkkkkkkkkkkk...",
        "..................kkkkkkkkkk....................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
    ),
    (
        "................................................",
        "................................................",
        ".......kkkkkkkkkkkkkkkkkkkkkkk..................",
        "......kKKKKKKKKKKKKKKKKKKKKKKKk.................",
        "......kKKkkkkkkkkkkkkkkkkkkkKKk.................",
        "......kKKk.................kKKk.................",
        "......kKKkkk.........kk....kKKk.................",
        "......kKKkDNk.......kDNk...kKKk.................",
        "......kKKkDNkkkkkkkkkDNkkkkkKKk...........kkkkk.",
        "....kkkKKkDNNNNNNNNNkDNNNNNkKKKkkkkkkkkkkkKKKKKk",
        "...kLLLLLLDNNNNNNNNNLDNNNNNLLKKLLLLLLLLLLLWWDDKk",
        "...kBBBBBBDNNNNNNNNNBDNNNNNBBDLLLLLLLLLLLLWWDDKk",
        "...kRBBBBBDNNNNNNNNNBDNNNNNBBDBBBKKKKKKKKBKDDDKk",
        "...kRBBBBBDNNNNNNNNNBDNNNNNBBDDDDDDDDDDDDDKDDDKk",
        "...kBBWWWWWWWWWWBBBBBDBBBBBBBBBBBBBBBBBBBBKDDDKk",
        "...kDDDDDDDDDDDDDDDBBDBBBBBBDDDDDDDDDDDDDDKDDDKk",
        "...kDDDDDDDDDDDDDDDBBDBBBBBBDDDDDDDDDDDDDDKDDDKk",
        "...kDDDDDDDDDDDDDDDBBDBBBBBBDDDDDDDDDDDDDDKKKKKk",
        "...kDDDDDDDDDDDDDDDBBDBBBBBBDDDDDDDDDDDDDDDDDkk.",
        "...kDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDk..",
        "...kKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKk..",
        "....kkkkkkkkkkkkkkKKKKKKKKKKkkkkkkkkkkkkkkkkk...",
        "..................kkkkkkkkkk....................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
    ),
    (
        "................................................",
        "................................................",
        "................................................",
        ".........kkkkkkkkkkkkkkkkkkkkkk.................",
        "........kWWWWWWWWWWWWWWWWWWWWWKk................",
        "........kWWWWWWWWKWWWWWWKWWWWKKk................",
        "........kWWccccccKCCCCCCKCCCCKKk.............k..",
        "........kWWCCCCCCKCCCCCCKCCCCKKk............kWk.",
        "........kWWCCCCCCKCCCCCCKCCCCKKk...........kWWkk",
        "..kkkkkkkWWWWWWWWKWWWWWWKWWWWKKkkkkkkkkkkkkKWWWK",
        ".kLLLLLLLDDDDDDDDDDDDDDDDDDDDDKWLLLLLLLLLLWWKWKK",
        ".kBBBBBBBBBBBBBBBDBBBBBBBDBBBBWWWWWWWWWWWWWWKWKK",
        ".kBBBWWWWWWWWWWWWDWWWWWWWDWWWWWWWWWWWWWWWWWWKWKK",
        ".kRRBBBBBBBBBBBBBDBWWWBBBDBWWWDDDDDDDDDDDDDKKWKK",
        ".kRRBBBBBBBBBBBBBDBBBBBBBDBBBBBBBBBBBBBBBBBKKWKK",
        ".kRRBBBBBBBBBBBBBDBBBBBBBDBBBBBBBBBBBBBBBBBKKWKK",
        ".kBBBBBBBBBBBBBBBDBBBBBBBDBBBBBBBBBBBBBBBBBKKWKK",
        ".kBBBBBBBBBBBBBBBDBBBBBBBDBBBBBBBBBBBBBBBBBKKWKK",
        ".kBBBBBBBBBBBBBBBDBBBBBBBDBBBBBBBBBBBBBBBBBKWWWK",
        ".kDWWWWWWWWWWWWWWDWWWWWWWDWWWWWWWWWWWWWWWWDKKKKK",
        ".kKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKkkk",
        "..kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk...",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
    ),
)


def _car_runs(rows):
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


CAR_RUNS = (_car_runs(CAR_ART[0]), _car_runs(CAR_ART[1]),
            _car_runs(CAR_ART[2]), _car_runs(CAR_ART[3]))


class Game:
    def __init__(self, use_hw=True):
        self.disp = B.Display(use_hw=use_hw)
        self.fb = self.disp.fb
        self.keys = B.Keys() if use_hw else None
        self.save = self.load_save()
        self.scene_fb = None
        self.lean = 0.0
        self.lean_at = 0
        self.marks = []
        self.lives = 3
        self.score = 0
        self.run_coins = 0

    # ---------- 存档 ----------
    def load_save(self):
        data = {'stars': 0, 'km': 0, 'best0': 0, 'best1': 0, 'best2': 0, 'color': 0,
                'coins': 0, 'car': 0, 'cars': 1, 'mods0': 0, 'mods1': 0, 'mods2': 0,
                'eq0': -1, 'eq1': -1, 'eq2': -1}
        try:
            with open('/quest_save.txt') as fh:
                for line in fh:
                    line = line.strip()
                    if '=' not in line:
                        continue
                    k, v = line.split('=', 1)
                    if k in data:
                        try:
                            data[k] = int(v)
                        except Exception:
                            pass
        except Exception:
            pass
        data['color'] = clamp(data['color'], 0, 5)
        data['car'] = clamp(data['car'], 0, 2)
        data['cars'] = clamp(data['cars'], 1, 7)
        for i in range(3):
            m = clamp(data['mods%d' % i], 0, 7)
            data['mods%d' % i] = m
            e = data['eq%d' % i]
            data['eq%d' % i] = m if e < 0 else (clamp(e, 0, 7) & m)
        if not ((data['cars'] >> data['car']) & 1):
            data['car'] = 0
        return data

    def save_now(self):
        keys = ('stars', 'km', 'best0', 'best1', 'best2', 'color',
                'coins', 'car', 'cars', 'mods0', 'mods1', 'mods2',
                'eq0', 'eq1', 'eq2')
        try:
            with open('/quest_save.txt', 'w') as fh:
                for k in keys:
                    fh.write('%s=%d' % (k, self.save[k]) + chr(10))
                fh.flush()
        except Exception:
            pass

    def car_owned(self, i):
        return (self.save['cars'] >> i) & 1

    def owned_cars(self):
        return ((self.save['cars'] >> 0) & 1) + ((self.save['cars'] >> 1) & 1) + ((self.save['cars'] >> 2) & 1)

    def car_mods(self, i=None):
        if i is None:
            i = self.save['car']
        return self.save['eq%d' % i]

    def car_owned_mods(self, i=None):
        if i is None:
            i = self.save['car']
        return self.save['mods%d' % i]

    def mod_count(self, i=None):
        m = self.car_mods(i)
        return (m & 1) + ((m >> 1) & 1) + ((m >> 2) & 1)

    def car_passive(self, i=None):
        if i is None:
            i = self.save['car']
        return CARS[i][3]

    def unlocked_colors(self):
        out = 0
        for i in range(4):
            if self.save["stars"] >= UNLOCK_AT[i]:
                out = i + 1
        return out

    def car_color(self, i):
        c = clamp(self.save["color"], 0, 5)
        if c == 0:
            c = CARS[i][4]
        return CAR_COLORS[c]

    def cur_color(self):
        return self.car_color(self.save["car"])

    # ---------- 通用图形 ----------
    def hill(self, fb, base, px, py, half, color):
        height = base - py
        if height <= 0:
            return
        for i in range(height):
            y = py + i
            hw = int(half * i / height) + 1
            fb.fill_rect(px - hw, y, hw * 2, 1, color)

    def cloud(self, fb, x, y, size):
        color = U.mix(WHITE, SKY_LOW, 0.35)
        r = 5 + size * 2
        U.circle(fb, x, y, r, color)
        U.circle(fb, x + r, y - 3, r + 1, color)
        U.circle(fb, x + r * 2, y, r, color)
        fb.fill_rect(x - r, y, r * 4, r, color)

    def icon(self, fb, kind, cx, cy, color):
        if kind == 0:
            fb.fill_rect(cx - 7, cy - 8, 2, 17, WHITE)
            fb.fill_rect(cx - 5, cy - 8, 14, 14, WHITE)
            for ry in range(3):
                for rx in range(3):
                    if (rx + ry) % 2 == 1:
                        fb.fill_rect(cx - 4 + rx * 4, cy - 7 + ry * 4, 4, 4, INK)
        elif kind == 1:
            fb.fill_rect(cx - 6, cy - 1, 13, 3, color)
            fb.fill_rect(cx - 1, cy - 6, 3, 13, color)
        elif kind == 2:
            U.round_rect(fb, cx - 8, cy - 6, 16, 12, 3, color)
            fb.fill_rect(cx + 1, cy + 5, 4, 3, color)
            fb.line(cx - 3, cy + 3, cx, cy - 3, INK)
            fb.line(cx, cy - 3, cx + 3, cy + 3, INK)
            fb.line(cx - 1, cy + 1, cx + 1, cy + 1, INK)
        else:
            U.polygon(fb, [(cx - 8, cy - 1), (cx, cy - 7), (cx + 8, cy - 1)], color)
            fb.fill_rect(cx - 7, cy - 1, 2, 10, color)
            fb.fill_rect(cx + 5, cy - 1, 2, 10, color)
            fb.fill_rect(cx - 7, cy + 7, 14, 2, color)
            fb.fill_rect(cx - 4, cy + 1, 8, 1, color)
            fb.fill_rect(cx - 4, cy + 3, 8, 1, color)
            fb.fill_rect(cx - 4, cy + 5, 8, 1, color)

    def _wheel(self, fb, cx, cy, r, phase, grip=False):
        U.circle(fb, cx, cy, r, TIRE)
        U.circle(fb, cx, cy, r - 2, U.mix(TIRE, WHITE, 0.16))
        U.circle(fb, cx, cy, max(1, r // 4), HUB)
        for k in range(6):
            a = phase + k * 1.0472
            fb.line(cx + int((r - 3) * math.cos(a)), cy + int((r - 3) * math.sin(a)),
                    cx + int((r - 1) * math.cos(a)), cy + int((r - 1) * math.sin(a)),
                    U.mix(TIRE, WHITE, 0.55))
        if grip:
            for k in range(8):
                a = k * 0.7854
                fb.fill_rect(cx + int((r - 1) * math.cos(a)) - 1,
                             cy + int((r - 1) * math.sin(a)) - 1, 2, 2, TIRE)

    def _fender(self, fb, cx, cy, r, color):
        for dy in range(-r, 1):
            hw = int(math.sqrt(max(0, r * r - dy * dy)))
            fb.fill_rect(cx - hw, cy + dy, hw * 2, 1, color)

    def _car_body(self, fb, x, y, s, index, color):
        pal = {
            "B": color,
            "L": U.mix(color, WHITE, 0.32),
            "D": U.mix(color, INK, 0.30),
            "K": U.mix(color, INK, 0.55),
            "k": U.mix(color, INK, 0.80),
            "C": U.mix(GLASS, INK, 0.22),
            "c": U.mix(WHITE, GLASS, 0.40),
            "W": U.mix(SILVER, WHITE, 0.35),
            "T": TIRE,
            "t": U.mix(TIRE, WHITE, 0.24),
            "H": HUB,
            "N": B.rgb(122, 84, 52),
            "O": U.mix(color, WHITE, 0.58),
            "Y": LIGHT,
            "R": RED,
        }
        runs = CAR_RUNS[index]
        for ry in range(len(runs)):
            for rx, rw, ch in runs[ry]:
                fb.fill_rect(x + rx * s, y + ry * s, rw * s, s, pal[ch])

    def _car_mods(self, fb, x, y, s, car, mods):
        chrome = U.mix(SILVER, WHITE, 0.35)

        def R(a, b, w, h, c):
            fb.fill_rect(x + a * s, y + b * s, w * s, h * s, c)

        if car == 0:
            if mods & 1:
                R(43, 18, 5, 1, chrome)
                R(44, 19, 3, 1, chrome)
                U.circle(fb, x + 45 * s, y + 17 * s, s, chrome)
                U.circle(fb, x + 45 * s, y + 17 * s, max(1, s - 1), U.mix(chrome, INK, 0.45))
            if mods & 2:
                R(19, 3, 6, 1, chrome)
                R(20, 1, 1, 2, LIGHT)
                R(23, 1, 1, 2, LIGHT)
        elif car == 1:
            if mods & 1:
                R(43, 11, 1, 9, chrome)
                R(43, 11, 4, 1, chrome)
                R(45, 11, 1, 3, chrome)
                R(43, 19, 2, 1, chrome)
            if mods & 2:
                R(29, 3, 1, 2, chrome)
        else:
            if mods & 1:
                R(43, 19, 4, 1, chrome)
                R(44, 20, 2, 1, chrome)
            if mods & 2:
                R(10, 2, 21, 1, chrome)
                R(10, 2, 1, 2, chrome)
                R(30, 2, 1, 2, chrome)
            if mods & 4:
                U.circle(fb, x + 11 * s, y + 24 * s, 3 * s, chrome)
                U.circle(fb, x + 35 * s, y + 24 * s, 3 * s, chrome)

    def draw_car(self, fb, x, y, color, phase=0.0, s=1, car=None, mods=None):
        if car is None:
            car = self.save['car']
        if mods is None:
            mods = self.car_mods(car)
        index = car if car < 2 else 3
        if car == 1 and (mods & 2):
            index = 2
        fb.fill_rect(x + 3 * s, y + 29 * s, 42 * s, s, U.mix(GROUND_D, INK, 0.30))
        self._car_body(fb, x, y, s, index, color)
        if car == 0:
            r = 6 if mods & 4 else 5
            spots = ((12, 24), (35, 24))
        elif car == 1:
            r = 7 if mods & 4 else 6
            spots = ((10, 24), (35, 24))
        else:
            r = 6
            spots = ((11, 24), (35, 24))
        for cx, cy in spots:
            self._wheel(fb, x + cx * s, y + cy * s, r * s, phase,
                        (mods & 4) and car < 2)
        self._car_mods(fb, x, y, s, car, mods)

    def draw_title(self, fb, t):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 100, SKY_TOP, SKY_LOW, 10)
        U.circle(fb, 132, 16, 12, U.mix(SUN, SKY_LOW, 0.45))
        U.circle(fb, 132, 16, 8, SUN)
        self.cloud(fb, int((t / 120) % 210) - 30, 18, 0)
        self.cloud(fb, int((t / 90) % 250) - 70, 34, 1)
        self.hill(fb, 100, 24, 58, 52, HILL_FAR)
        self.hill(fb, 100, 104, 52, 54, HILL_FAR)
        self.hill(fb, 100, 68, 68, 60, HILL_NEAR)
        fb.fill_rect(0, 96, W, 32, GROUND)
        fb.fill_rect(0, 96, W, 2, GRASS)
        off = int(t / 18) % 28
        for x in range(-off, W, 28):
            fb.fill_rect(x, 110, 14, 2, DIRT)
        car_x = -44 + int(min(1.0, t / 900.0) * 62)
        self.draw_car(fb, car_x, 71, self.cur_color(), t / 95.0, 1)
        _zh.draw(fb, D.Z["TITLE"], 19, 22, INK, None, 2)
        _zh.draw(fb, D.Z["TITLE"], 16, 19, WHITE, None, 2)
        ztc(fb, "TAGLINE", 53, INK)
        ztc(fb, "TAGLINE", 52, WHITE)
        if (t // 520) % 2 == 0:
            draw_chip(fb, 48, 104, 64, 19, ACCENTS[0], "C", "START")
        else:
            U.round_rect(fb, 48, 104, 64, 19, 4, CARD, LINE)
            small(fb, "C", 54, 107, MUTED)
            _zh.draw(fb, D.Z["START"], 64, 105, MUTED)
        small(fb, "D BACK", 4, 3, U.mix(WHITE, SKY_TOP, 0.40))

    # ---------- 首页 ----------
    def draw_home(self, fb, sel):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 40, U.mix(INK, ACCENTS[0], 0.14), INK, 8)
        zt(fb, "TITLE", 8, 3, WHITE)
        U.star(fb, 127, 11, 5, YELLOW)
        small(fb, str(self.save["stars"]), 136, 5, MUTED)
        for i in range(2):
            y = 30 + i * 50
            selected = i == sel
            accent = ACCENTS[0 if i == 0 else 3]
            if selected:
                U.round_rect(fb, 4, y, 152, 44, 7, U.mix(PANEL, accent, 0.20), accent)
            else:
                U.round_rect(fb, 4, y, 152, 44, 7, PANEL)
            icon_color = accent if selected else U.mix(accent, INK, 0.35)
            self.icon(fb, 0 if i == 0 else 3, 22, y + 22, icon_color)
            name_key = ("HOME_CN", "HOME_GARAGE")[i]
            sub_key = ("CN_SUB", "GARAGE_SUB")[i]
            _zh.draw(fb, D.Z[name_key], 42, y + 5, WHITE if selected else U.mix(WHITE, INK, 0.28))
            _zh.draw(fb, D.Z[sub_key], 42, y + 24, U.mix(accent, WHITE, 0.35) if selected else MUTED)
            if i == 1:
                small(fb, "%d/3" % self.owned_cars(), 121, y + 16, MUTED)
            if selected:
                U.round_rect(fb, 138, y + 15, 14, 14, 4, accent)
                small(fb, "C", 141, y + 14, WHITE)

    # ---------- 场景 ----------
    def build_scene(self):
        buf = bytearray(W * 46 * 2)
        fb = framebuf.FrameBuffer(buf, W, 46, framebuf.RGB565)
        U.vgrad(fb, 0, 0, W, 34, SKY_TOP, SKY_LOW, 9)
        U.circle(fb, 132, 8, 10, U.mix(SUN, SKY_LOW, 0.4))
        U.circle(fb, 132, 8, 6, SUN)
        self.hill(fb, 34, 22, 10, 34, HILL_FAR)
        self.hill(fb, 34, 78, 6, 40, HILL_FAR)
        self.hill(fb, 34, 56, 18, 32, HILL_NEAR)
        self.hill(fb, 34, 118, 16, 36, HILL_NEAR)
        self.scene_fb = fb

    def read_lean(self):
        try:
            ax, ay, az = B.accel()
            return clamp(ay / 900.0, -1.0, 1.0)
        except Exception:
            return 0.0

    def ground_y(self, x, scroll):
        """非铺装路面：长坡 + 短波 + 偶发坑洼。"""
        s = x + scroll
        y = 27 + int(4.2 * math.sin(s / 57.0) + 1.6 * math.sin(s / 17.0))
        d = s % 190
        if d < 26:
            k = d if d < 13 else 26 - d
            y += (k * 3) // 13
        if y < 21:
            return 21
        if y > 33:
            return 33
        return y

    def draw_scene(self, fb, t, speed=1.0, boost=0):
        if self.scene_fb is None:
            self.build_scene()
        fb.blit(self.scene_fb, 0, 16)
        scroll = int(t * speed / 4.0)
        pothole_col = U.mix(GROUND_D, INK, 0.45)
        for bx in range(0, W, 8):
            top = self.ground_y(bx + 4, scroll)
            fb.fill_rect(bx, 16 + top, 8, 46 - top, GROUND)
            fb.fill_rect(bx, 16 + top, 8, 1, GRASS)
            fb.fill_rect(bx, 16 + top + 4, 8, 46 - top - 4, GROUND_D)
            if (bx + 4 + scroll) % 190 < 26:
                fb.fill_rect(bx, 16 + top + 1, 8, 1, pothole_col)
        off = int(t * speed / 26) % 26
        for x in range(-off, W, 26):
            top = self.ground_y(x + 4, scroll)
            fb.fill_rect(x, 16 + top + 5, 12, 1, DIRT)
        for i in range(4):
            px = int((i * 53 + t * speed / 9.0) % 220) - 30
            top = self.ground_y(px + 4, scroll)
            fb.fill_rect(px, 16 + top + 2, 5, 2, U.mix(GROUND_D, INK, 0.45))
        car_x = 14 + int(self.lean * 5) + (3 if boost else 0)
        if speed <= 0.01:
            car_x += int(math.sin(t / 40.0) * 2)
        gy = self.ground_y(car_x + 20, scroll)
        bob = int(math.sin(t / 55.0) * (1.0 + min(1.5, speed)))
        if bob > 3:
            bob = 3
        elif bob < -3:
            bob = -3
        self.draw_car(fb, car_x, gy + bob, self.cur_color(), t / 95.0 * speed, 1)
        if speed > 0.5:
            n = 4 if speed < 1.5 else 7
            for i in range(n):
                dx = (int(t / 26) + i * 8) % 30
                px = car_x + 4 - dx
                py = 16 + gy + 4 + (i % 2)
                U.circle(fb, px, py, 1, U.mix(DUST, GROUND, i / 7.0))

    # ---------- 答题界面 ----------
    def draw_status(self, fb):
        accent = ACCENTS[self.route]
        fb.fill_rect(0, 0, W, 16, PANEL)
        fb.fill_rect(0, 0, 3, 16, accent)
        zt(fb, ROUTE_SHORT[self.route], 7, 0, WHITE)
        for i in range(3):
            color = RED if i < self.lives else U.mix(CARD, LINE, 0.65)
            U.heart(fb, 46 + i * 12, 8, 5, color)
        U.circle(fb, 86, 7, 3, GOLD)
        cs = "%d" % self.run_coins
        small(fb, cs, 91, 0, GOLD)
        score = "%d" % self.score
        small(fb, score, W - 6 - len(score) * 7, 0, WHITE)

    def draw_panel(self, fb, q, sel, state):
        accent = ACCENTS[self.route]
        fb.fill_rect(0, 62, W, 66, PANEL)
        fb.fill_rect(0, 62, W, 2, accent)
        kind = q["kind"]
        if state == 0:
            if kind == 0:
                tw = len(q["prompt"]) // 2 * 16
                _zh.draw(fb, q["prompt"], 80 - tw // 2, 64, WHITE)
            elif kind == 1:
                big_center(fb, q["prompt"], 64, WHITE)
            else:
                mid_center(fb, q["prompt"], 64, WHITE)
        if state == 1:
            draw_pill(fb, 48, 64, 64, 20, GREEN, "GREAT")
        elif state == 2:
            draw_pill(fb, 48, 64, 64, 20, RED, "THINK", WHITE)
        for i in range(3):
            x = 4 + i * 52
            y = 86
            fill = CARD
            border = LINE
            fg = WHITE
            if i == sel:
                fill = U.mix(PANEL, accent, 0.22)
                border = accent
            if state == 1 and i == sel:
                fill = U.mix(PANEL, GREEN, 0.32)
                border = GREEN
            elif state == 2 and i == sel:
                fill = U.mix(PANEL, RED, 0.38)
                border = RED
            elif state == 2 and i == q["ans"]:
                fill = U.mix(PANEL, GREEN, 0.32)
                border = GREEN
            U.round_rect(fb, x, y, 48, 24, 4, fill, border)
            opt = q["opts"][i]
            if kind == 1:
                text = opt
                tw = len(text) * _fontbig.CW
                U.font_text(fb, _fontbig, text, x + (48 - tw) // 2, y, fg)
            elif kind == 0:
                U.pinyin_small(fb, opt, x + 24, y + 2, fg)
            else:
                tw = len(opt) // 2 * 16
                _zh.draw(fb, opt, x + (48 - tw) // 2, y + 4, fg)
        small_center(fb, "A/B PICK   C OK", 113, MUTED)

    def draw_play(self, fb, q, sel, state, t, speed=1.0):
        self.draw_scene(fb, t, speed, 1 if speed > 1.4 else 0)
        self.draw_status(fb)
        self.draw_panel(fb, q, sel, state)

    # ---------- 出题 ----------
    def pinyin_bad(self, p):
        tone = int(p[-1])
        base = p[:-1]
        out = []
        initials = (("zh", "z"), ("ch", "c"), ("sh", "s"), ("n", "l"), ("h", "f"),
                    ("t", "d"), ("p", "b"), ("k", "g"), ("j", "q"), ("x", "j"), ("r", "l"))
        finals = (("ang", "an"), ("eng", "en"), ("ing", "in"), ("ui", "iu"),
                  ("ie", "ei"), ("uo", "ou"), ("ai", "ei"), ("ao", "ou"),
                  ("uan", "ian"), ("ue", "uo"), ("an", "ang"), ("en", "eng"), ("in", "ing"))
        for a, b in initials:
            if base.startswith(a):
                out.append(b + base[len(a):] + str(tone))
        for a, b in finals:
            if base.endswith(a):
                out.append(base[:-len(a)] + b + str(tone))
        for a, b in initials:
            if not base.startswith(a):
                continue
            rest = base[len(a):]
            for c, d in finals:
                if rest.endswith(c):
                    out.append(b + rest[:-len(c)] + d + str(tone))
        if "a" in base:
            out.append(base.replace("a", "e", 1) + str(tone))
        if "e" in base:
            out.append(base.replace("e", "a", 1) + str(tone))
        if "i" in base:
            out.append(base.replace("i", "u", 1) + str(tone))
        if "u" in base:
            out.append(base.replace("u", "i", 1) + str(tone))
        seen = []
        for v in out:
            if v[:-1] != base and v not in seen:
                seen.append(v)
        return seen

    def make_q(self, route):
        if route == 0:
            row = random.choice(D.CN)
            correct = row[0].decode()
            opts = [correct]
            pool = self.pinyin_bad(correct)
            if pool:
                opts.append(random.choice(pool))
            tries = 0
            while len(opts) < 3 and tries < 80:
                tries += 1
                cand = random.choice(D.CN)[0].decode()
                if cand not in opts and cand[:-1] != correct[:-1]:
                    opts.append(cand)
            shuffle(opts)
            return {"kind": 0, "prompt": row[1], "opts": opts, "ans": opts.index(correct)}
        if route == 2:
            row = random.choice(D.EN)
            opts = [row[1], row[2], row[3]]
            shuffle(opts)
            return {"kind": 2, "prompt": row[0].decode(), "opts": opts, "ans": opts.index(row[1])}
        if random.random() < 0.68:
            a = random.randint(2, 6)
            b = random.randint(2, 9)
            if a > b:
                a, b = b, a
            ans = a * b
            prompt = "%dx%d=" % (a, b)
        elif random.random() < 0.5:
            a = random.randint(11, 79)
            b = random.randint(2, 90 - a)
            ans = a + b
            prompt = "%d+%d=" % (a, b)
        else:
            a = random.randint(21, 99)
            b = random.randint(2, a - 1)
            ans = a - b
            prompt = "%d-%d=" % (a, b)
        vals = [ans]
        tries = 0
        while len(vals) < 3 and tries < 40:
            tries += 1
            v = ans + random.choice((-10, -2, -1, 1, 2, 10))
            if 0 <= v <= 110 and v not in vals:
                vals.append(v)
        while len(vals) < 3:
            vals.append(len(vals) + 100)
        opts = [str(v) for v in vals]
        shuffle(opts)
        return {"kind": 1, "prompt": prompt, "opts": opts, "ans": opts.index(str(ans))}

    # ---------- 答题流程 ----------
    def animate(self, t, speed=1.0, boost=0):
        now = time.ticks_ms()
        if time.ticks_diff(now, self.lean_at) > 120:
            self.lean = self.read_lean()
            self.lean_at = now
        self.draw_scene(self.fb, t, speed, boost)

    def play(self, route):
        self.route = route
        self.marks = []
        self.lives = 3
        self.score = 0
        self.run_coins = 0
        streak = 0
        best_streak = 0
        while self.lives > 0:
            q = self.make_q(route)
            sel = 0
            state = 0
            self.draw_play(self.fb, q, sel, state, time.ticks_ms())
            self.disp.show()
            start = time.ticks_ms()
            answered = False
            while not answered:
                t = time.ticks_diff(time.ticks_ms(), start)
                self.animate(t, 1.0)
                self.disp.show()
                hits = self.keys.poll()
                for key in hits:
                    if key == "A":
                        sel = (sel - 1) % 3
                        self.draw_status(self.fb)
                        self.draw_panel(self.fb, q, sel, 0)
                        self.disp.show()
                    elif key == "B":
                        sel = (sel + 1) % 3
                        self.draw_status(self.fb)
                        self.draw_panel(self.fb, q, sel, 0)
                        self.disp.show()
                    elif key == "C":
                        ok = sel == q["ans"]
                        state = 1 if ok else 2
                        self.draw_panel(self.fb, q, sel, state)
                        self.disp.show()
                        if ok:
                            self.score += 1
                            streak += 1
                            if streak > best_streak:
                                best_streak = streak
                            gain = 2 + self.mod_count()
                            if streak >= 8:
                                gain += 3
                            elif streak >= 5:
                                gain += 2
                            elif streak >= 3:
                                gain += 1
                            if self.car_passive() == 1 and streak >= 3:
                                gain += 1
                            self.run_coins += gain
                            sfx("right")
                        else:
                            self.lives -= 1
                            streak = 0
                            sfx("wrong")
                        self.draw_status(self.fb)
                        self.disp.show()
                        answered = True
                        break
                    elif key == "D":
                        return {"correct": self.score, "streak": best_streak,
                                "coins": self.run_coins, "quit": True}
                time.sleep_ms(20)
            self.marks.append(1 if state == 1 else 0)
            hold = 900 if state == 1 else 1500
            fstart = time.ticks_ms()
            while time.ticks_diff(time.ticks_ms(), fstart) < hold:
                t = time.ticks_diff(time.ticks_ms(), start)
                if state == 1:
                    self.animate(t, 3.6, 1)
                else:
                    self.animate(t, 0.0)
                self.disp.show()
                time.sleep_ms(20)
            if self.lives <= 0:
                break
        return {"correct": self.score, "streak": best_streak, "coins": self.run_coins}

    def wait_key(self):
        while True:
            hits = self.keys.poll()
            if hits:
                return hits[0]
            time.sleep_ms(15)

    def home_loop(self):
        sel = 0
        ab_at = 0
        while True:
            self.draw_home(self.fb, sel)
            self.disp.show()
            now = time.ticks_ms()
            if BRAND.DEBUG and self.keys.held('A') and self.keys.held('B'):
                if ab_at == 0:
                    ab_at = now
                elif time.ticks_diff(now, ab_at) >= DEBUG_HOLD_MS:
                    ab_at = 0
                    sfx('tech')
                    self.debug_loop()
                    while self.keys.held('A') or self.keys.held('B'):
                        self.keys.poll()
                        time.sleep_ms(20)
                    continue
            else:
                ab_at = 0
            hits = self.keys.poll()
            if hits:
                key = hits[0]
                if key == 'A':
                    sel = (sel - 1) % 2
                elif key == 'B':
                    sel = (sel + 1) % 2
                elif key == 'C':
                    sfx('tech')
                    if sel == 1:
                        self.garage_loop()
                    else:
                        res = self.play(0)
                        if res is not None:
                            self.finish(0, res)
                elif key == 'D':
                    return
            time.sleep_ms(20)

    def bank(self, route, res):
        """中途按 D 退出：把这一局已经挣到的金币和里程记进存档。"""
        self.save['coins'] += res['coins']
        self.save['stars'] += res['correct']
        self.save['km'] += res['correct']
        self.save_now()

    def quit_toast(self, res):
        if res['coins'] <= 0:
            return
        self.draw_home(self.fb, 0)
        U.round_rect(self.fb, 26, 50, 108, 28, 7, U.mix(PANEL, GOLD, 0.22), GOLD)
        small_center(self.fb, "SAVED", 54, MUTED)
        small_center(self.fb, "+%d" % res['coins'], 63, GOLD)
        self.disp.show()
        time.sleep_ms(900)

    def finish(self, route, res):
        while True:
            if res.get('quit'):
                self.bank(route, res)
                self.quit_toast(res)
                return
            correct = res['correct']
            before = (self.save['best0'], self.save['best1'], self.save['best2'])[route]
            newrec = correct > before
            if newrec:
                self.save['best%d' % route] = correct
            coins = res['coins']
            if correct >= 10:
                coins += 15
            if correct >= 20:
                coins += 40
            if correct >= 30:
                coins += 80
            if self.car_passive() == 2:
                coins = coins * 12 // 10
            self.save['coins'] += coins
            self.save['stars'] += correct
            self.save['km'] += correct
            self.save_now()
            start = time.ticks_ms()
            again = False
            while True:
                t = time.ticks_diff(time.ticks_ms(), start)
                self.draw_result(self.fb, correct, before, newrec, res['streak'], t,
                                 coins, self.save['coins'])
                self.disp.show()
                hits = self.keys.poll()
                if hits:
                    key = hits[0]
                    if key == 'C':
                        sfx("tech")
                        res = self.play(route)
                        if res is None:
                            return
                        again = True
                        break
                    if key == 'D':
                        return
                time.sleep_ms(20)
            if not again:
                return

    def draw_result(self, fb, correct, best_before, newrec, best_streak, t=0, coins=0, balance=0):
        accent = ACCENTS[self.route]
        tier = 3 if correct >= 20 else 2 if correct >= 10 else 1 if correct >= 5 else 0
        ring, face, mark, ribbon = MEDALS[tier]
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 16, U.mix(INK, accent, 0.45), U.mix(INK, accent, 0.10), 6)
        zt(fb, 'CAR_OVER', 7, 0, WHITE)
        if newrec:
            zt(fb, 'NEWREC', 104, 0, GOLD)
        cx = 28
        cy = 46
        U.burst(fb, cx, cy, 17, 22 + int(math.sin(t / 240.0) * 4), U.mix(INK, ring, 0.55))
        U.medal(fb, cx, cy, 16, ring, face, mark, ribbon)
        if tier == 3:
            U.sparkles(fb, t, GOLD)
        zt(fb, 'SCORE', 62, 14, MUTED)
        big = '%d' % correct
        U.font_text(fb, _fontbig, big, 122 - len(big) * _fontbig.CW // 2, 28, WHITE)
        zt(fb, 'BEST', 62, 52, MUTED)
        small(fb, '%d' % best_before, 104, 52, WHITE)
        zt(fb, 'EARN', 4, 70, GOLD)
        small(fb, '+%d' % coins, 74, 73, GOLD)
        B.text(fb, 'TOT %d' % balance, 104, 76, MUTED)
        ztc(fb, CHEERS[tier], 90, GOLD if tier == 3 else accent)
        draw_chip(fb, 2, 108, 84, 18, accent, 'C', 'AGAIN')
        U.round_rect(fb, 90, 108, 66, 18, 4, CARD, LINE)
        small(fb, 'D', 96, 110, MUTED)
        _zh.draw(fb, D.Z['BACK'], 105, 108, WHITE)

    # ---------- 车库 ----------
    def draw_car_list(self, fb, sel, t):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 14, U.mix(INK, ACCENTS[3], 0.24), INK, 6)
        zt(fb, 'HOME_GARAGE', 6, 0, WHITE)
        U.circle(fb, 120, 7, 4, GOLD)
        small(fb, '%d' % self.save['coins'], 126, 0, GOLD)
        for i in range(3):
            y = 16 + i * 36
            if i == sel:
                U.round_rect(fb, 2, y, 156, 34, 5, U.mix(PANEL, ACCENTS[3], 0.26), ACCENTS[3])
            else:
                U.round_rect(fb, 2, y, 156, 34, 5, PANEL)
            self.draw_car(fb, 5, y + 1, self.car_color(i), t / 260.0, 1, i, self.car_mods(i))
            _zh.draw(fb, D.Z[CARS[i][0]], 54, y, WHITE)
            if self.car_owned(i):
                _zh.draw(fb, D.Z['OWNED'], 56, y + 17, GREEN)
            else:
                U.circle(fb, 56, y + 25, 4, GOLD)
                small(fb, '%d' % CARS[i][2], 62, y + 18, GOLD)


    def draw_garage(self, fb, car, focus, t):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 14, U.mix(INK, ACCENTS[3], 0.24), INK, 6)
        _zh.draw(fb, D.Z[CARS[car][0]], 6, 0, WHITE)
        U.circle(fb, 116, 7, 4, GOLD)
        small(fb, '%d' % self.save['coins'], 122, 0, GOLD)
        if self.car_owned(car):
            _zh.draw(fb, D.Z['OWNED'], 6, 16, GREEN)
        else:
            _zh.draw(fb, D.Z['BUY'], 6, 16, GOLD)
            U.circle(fb, 46, 24, 4, GOLD)
            small(fb, '%d' % CARS[car][2], 52, 17, GOLD)
        self.draw_car(fb, 34, 28, self.car_color(car), t / 260.0, 2, car, self.car_mods(car))
        m = self.car_mods(car)
        mo = self.car_owned_mods(car)
        for k in range(4):
            cx = 2 + (k % 2) * 80
            cy = 90 + (k // 2) * 18
            sel = k == focus
            got = 0
            if k < 3:
                got = (m >> k) & 1
                own = (mo >> k) & 1
                key = CARS[car][5][k]
                price = MOD_PRICES[k]
                name_col = GREEN if got else (WHITE if sel else MUTED)
            else:
                key = 'PAINT'
                price = 0
                name_col = WHITE if sel else MUTED
            if sel:
                U.round_rect(fb, cx, cy, 76, 17, 4, U.mix(PANEL, ACCENTS[0], 0.24), ACCENTS[0])
            else:
                U.round_rect(fb, cx, cy, 76, 17, 4, PANEL, LINE)
            _zh.draw(fb, D.Z[key], cx + 3, cy + 0, name_col)
            if k < 3:
                if got:
                    small(fb, 'ON', cx + 61, cy + 2, GREEN)
                elif own:
                    small(fb, 'OFF', cx + 54, cy + 2, MUTED)
                else:
                    txt = '%d' % price
                    small(fb, txt, cx + 72 - len(txt) * 7, cy + 2, GOLD)
            else:
                fb.fill_rect(cx + 64, cy + 4, 8, 8, self.car_color(car))
                fb.rect(cx + 64, cy + 4, 8, 8, WHITE)


    def garage_loop(self):
        page = 0
        car = clamp(self.save['car'], 0, 2)
        focus = 0
        start = time.ticks_ms()
        ab_at = 0
        while True:
            t = time.ticks_diff(time.ticks_ms(), start)
            if page == 0:
                self.draw_car_list(self.fb, car, t)
            else:
                self.draw_garage(self.fb, car, focus, t)
            self.disp.show()
            now = time.ticks_ms()
            if BRAND.DEBUG and self.keys.held('A') and self.keys.held('B'):
                if ab_at == 0:
                    ab_at = now
                elif time.ticks_diff(now, ab_at) >= DEBUG_HOLD_MS:
                    ab_at = 0
                    sfx('tech')
                    self.debug_loop()
                    while self.keys.held('A') or self.keys.held('B'):
                        self.keys.poll()
                        time.sleep_ms(20)
                    continue
            else:
                ab_at = 0
            hits = self.keys.poll()
            if not hits:
                time.sleep_ms(20)
                continue
            key = hits[0]
            if page == 0:
                if key == 'A':
                    car = (car - 1) % 3
                    self.save['car'] = car
                    self.save_now()
                elif key == 'B':
                    car = (car + 1) % 3
                    self.save['car'] = car
                    self.save_now()
                elif key == 'C':
                    focus = 0
                    page = 1
                    sfx('tech')
                elif key == 'D':
                    self.save['car'] = car
                    self.save_now()
                    return
            else:
                owned = self.car_owned(car)
                if key == 'A':
                    focus = (focus - 1) % 4
                elif key == 'B':
                    focus = (focus + 1) % 4
                elif key == 'C':
                    if not owned:
                        price = CARS[car][2]
                        if self.save['coins'] >= price:
                            self.save['coins'] -= price
                            self.save['cars'] |= (1 << car)
                            self.save_now()
                            sfx('right')
                        else:
                            sfx('wrong')
                    elif focus < 3:
                        bit = 1 << focus
                        owned_m = self.car_owned_mods(car)
                        eq = self.car_mods(car)
                        if not (owned_m & bit):
                            price = MOD_PRICES[focus]
                            if self.save['coins'] >= price:
                                self.save['coins'] -= price
                                self.save['mods%d' % car] = owned_m | bit
                                self.save['eq%d' % car] = eq | bit
                                self.save_now()
                                sfx('right')
                            else:
                                sfx('wrong')
                        elif eq & bit:
                            self.save['eq%d' % car] = eq & ~bit
                            self.save_now()
                            sfx('tech')
                        else:
                            self.save['eq%d' % car] = eq | bit
                            self.save_now()
                            sfx('right')
                    else:
                        self.save['color'] = (self.save['color'] + 1) % 6
                        self.save_now()
                        sfx('right')
                elif key == 'D':
                    page = 0
                    start = time.ticks_ms()
            time.sleep_ms(20)

    def add_coins(self, n):
        self.save['coins'] += n
        self.save_now()

    def unlock_all(self):
        self.save['cars'] = 7
        self.save_now()

    def full_mods(self):
        for i in range(3):
            self.save['mods%d' % i] = 7
            self.save['eq%d' % i] = 7
        self.save_now()

    def stock_all(self):
        for i in range(3):
            self.save['mods%d' % i] = 0
            self.save['eq%d' % i] = 0
        self.save_now()

    def zero_coins(self):
        self.save['coins'] = 0
        self.save_now()

    def reset_all(self):
        self.save = self.load_save()
        self.save = {'stars': 0, 'km': 0, 'best0': 0, 'best1': 0, 'best2': 0, 'color': 0,
                     'coins': 0, 'car': 0, 'cars': 1, 'mods0': 0, 'mods1': 0, 'mods2': 0,
                     'eq0': 0, 'eq1': 0, 'eq2': 0}
        self.save_now()

    def demo_fx(self, ok):
        self.route = 0
        q = self.make_q(0)
        for k in range(34):
            if ok:
                self.animate(k * 40, 3.6, 1)
            else:
                self.animate(k * 40, 0.0, 0)
            self.disp.show()
            time.sleep_ms(26)

    def debug_loop(self):
        items = [
            ('COINS +100', lambda: self.add_coins(100)),
            ('COINS +500', lambda: self.add_coins(500)),
            ('UNLOCK CARS', self.unlock_all),
            ('FULL MODS', self.full_mods),
            ('STOCK ALL', self.stock_all),
            ('COINS = 0', self.zero_coins),
            ('RESET ALL', self.reset_all),
            ('FX RIGHT', lambda: self.demo_fx(True)),
            ('FX WRONG', lambda: self.demo_fx(False)),
            ('RESULT 12', lambda: self.finish(0, {'correct': 12, 'streak': 6, 'coins': 46})),
            ('RESULT 24', lambda: self.finish(0, {'correct': 24, 'streak': 11, 'coins': 88})),
            ('EXIT', None),
        ]
        sel = 0
        while True:
            self.draw_debug(self.fb, items, sel)
            self.disp.show()
            key = self.wait_key()
            if key == 'A':
                sel = (sel - 1) % len(items)
            elif key == 'B':
                sel = (sel + 1) % len(items)
            elif key == 'C':
                fn = items[sel][1]
                if fn is None:
                    return
                try:
                    fn()
                except Exception:
                    pass
            elif key == 'D':
                return

    def draw_debug(self, fb, items, sel):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 16, U.mix(INK, RED, 0.40), INK, 6)
        zt(fb, 'DEBUG', 6, 0, WHITE)
        small(fb, '%d/%d' % (sel + 1, len(items)), 118, 3, MUTED)
        top = sel - 2
        if top < 0:
            top = 0
        if top > len(items) - 4:
            top = max(0, len(items) - 4)
        for row in range(4):
            idx = top + row
            if idx >= len(items):
                break
            y = 20 + row * 24
            if idx == sel:
                U.round_rect(fb, 2, y, 156, 22, 4, U.mix(PANEL, RED, 0.22), RED)
            B.text(fb, items[idx][0], 8, y + 5, WHITE if idx == sel else MUTED)
        B.text(fb, 'A/B MOVE   C RUN   D EXIT', 4, 116, MUTED)

    def run(self, skip_title=False):
        try:
            FT.setVolume(20)
        except Exception:
            pass
        random.seed(time.ticks_ms())
        if not skip_title:
            self.title_loop()
        self.home_loop()


def run(skip_title=False):
    Game(True).run(skip_title)


def _preview_scenes():
    g = Game(False)

    def shot(fb, car, mods):
        g.save['car'] = car
        g.save['mods%d' % car] = mods
        g.save['eq%d' % car] = mods
        g.draw_garage(fb, car, 0, 300)

    g.route = 0
    g.marks = [1, 1, 0, 1, 1, 1]
    sample_cn = {
        "kind": 0,
        "prompt": D.CN[0][1],
        "opts": [D.CN[0][0].decode(), "tan2", "dang1"],
        "ans": 0,
    }
    sample_en = {
        "kind": 2,
        "prompt": D.EN[13][0].decode(),
        "opts": [D.EN[13][1], D.EN[13][2], D.EN[13][3]],
        "ans": 0,
    }
    sample_ma = {"kind": 1, "prompt": "6x7=", "opts": ["42", "36", "48"], "ans": 0}
    return [
        ("title", lambda fb: g.draw_title(fb, 1200)),
        ("home", lambda fb: g.draw_home(fb, 0)),
        ("play_cn", lambda fb: g.draw_play(fb, sample_cn, 1, 0, 400)),
        ("play_math", lambda fb: g.draw_play(fb, sample_ma, 0, 0, 400)),
        ("play_en", lambda fb: g.draw_play(fb, sample_en, 2, 0, 400)),
        ("ok", lambda fb: g.draw_play(fb, sample_cn, 1, 1, 400, 3.6)),
        ("bad", lambda fb: g.draw_play(fb, sample_cn, 1, 2, 400, 0.0)),
        ("result_gold", lambda fb: g.draw_result(fb, 26, 18, True, 7, 800, 87, 342)),
        ("result_silver", lambda fb: g.draw_result(fb, 13, 18, False, 4, 800)),
        ("result_none", lambda fb: g.draw_result(fb, 2, 6, False, 1, 800)),
        ("garage", lambda fb: g.draw_car_list(fb, 0, 300)),
        ("garage_detail", lambda fb: g.draw_garage(fb, 0, 0, 300)),
        ("garage_car2", lambda fb: shot(fb, 1, 0)),
        ("garage_car2_mods", lambda fb: shot(fb, 1, 7)),
        ("garage_car3_mods", lambda fb: shot(fb, 2, 7)),
    ]


if __name__ == "__main__":
    run()
