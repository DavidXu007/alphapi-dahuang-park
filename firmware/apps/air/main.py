"""空战数学：乘法口诀 + 空战小游戏。

A/B 选项，C 开火，D 返回。屏幕 160x128。
"""

import gc
import math
import random
import sys
import time

for _path in ("/lib", "/apps"):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import _board as B
import _brand as BRAND
import _font7
import _font12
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

INK = B.rgb(7, 10, 17)
PANEL = B.rgb(16, 22, 34)
CARD = B.rgb(27, 35, 49)
LINE = B.rgb(55, 68, 86)
MUTED = B.rgb(128, 143, 162)
WHITE = B.rgb(245, 248, 252)
RED = B.rgb(238, 78, 78)
GREEN = B.rgb(74, 214, 128)
YELLOW = B.rgb(255, 204, 74)
ORANGE = B.rgb(255, 150, 66)

SKY_TOP = B.rgb(14, 30, 58)
SKY_MID = B.rgb(52, 96, 148)
SKY_LOW = B.rgb(238, 176, 118)
SUN = B.rgb(255, 216, 132)
JET = B.rgb(220, 232, 242)
JET_D = B.rgb(120, 152, 180)
ENEMY = B.rgb(212, 82, 82)
ENEMY_D = B.rgb(118, 38, 48)
GLASS = B.rgb(150, 214, 238)
BOOM1 = B.rgb(255, 236, 160)
BOOM2 = B.rgb(255, 150, 60)

ACCENT = B.rgb(255, 148, 72)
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

PLANES = (
    ('PLANE1', 0, 0),
    ('PLANE2', 250, 1),
    ('PLANE3', 600, 2),
)
PLANE_COLORS = (JET, B.rgb(150, 160, 178), B.rgb(246, 120, 58))
PLANE_TRAIT = (b'\xc8\xfd\xc1\xac', b'\xb6\xfe\xc1\xac', b'\xbb\xa4\xbc\xd7')
PLANE_ARMOR = (0, 0, 1)
AIR_MOD_PRICES = (100, 160)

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


def draw_pill(fb, x, y, w, h, color, key, fg=INK):
    U.round_rect(fb, x, y, w, h, h // 2, color)
    tw = len(D.Z[key]) // 2 * 16
    _zh.draw(fb, D.Z[key], x + (w - tw) // 2, y + (h - 16) // 2, fg)


def draw_chip(fb, x, y, w, h, color, letter, key):
    U.round_rect(fb, x, y, w, h, 4, color)
    small(fb, letter, x + 5, y + (h - 16) // 2 + 1, INK)
    _zh.draw(fb, D.Z[key], x + 14, y + (h - 16) // 2, INK)


JET_ART = (
    (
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
    ),
    (
        "................................................",
        "............k...................................",
        "..........kkDk..................................",
        ".........kDDLDk.................................",
        ".......kkKDBBLk.................................",
        "......kKKKKDBLDk............kkkk................",
        ".....kKKKKKDBBLDk.........kkKKKKkkkk............",
        "......kKKKKKBBBLk........kKKCccCKKKKk...........",
        "......kKKKKKBBBLDkkkkkk.kkKCCCccCCKKkk..........",
        ".......kKKKKDBDDDDDDDDDkKKCCCCCCCCCCKKk.........",
        "........kKKDDDDDDDDDDDDDDDDDDDDDkkkkkk..........",
        ".......kkBBBDDDDDDDDDDDDDDDDDDDDDDDDDDkkkk..k...",
        "......kKKDDDDBBBBGGGGGGGGGGGGGGGGGGGGGGGGGkkKk..",
        "......kKKDDOOBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBKLk.",
        "......kKKDDOOBBBBBBBLLLLLLLLLLLLLLLLLLLLLLLLKKLk",
        "......kKKDDDDkBBBBBBBKKKKKKKKKKKKDDDBBBBBBkkKkk.",
        "......kKKKKKKkKKKKKKDDDDDDDDDDDDDDDBLkkkkk..k...",
        ".......kkkkkkKKKKKDDDDDDDDDDDDDDDBLLk...........",
        "..........kKKKKKDDDDDDDDDDDDDDDDLLkk............",
        ".........kKKKKKDDDDDDDDDDDDDDDBLkk..............",
        "..........kkkDDDDDDDDDDDDDDDBLLk................",
        "...........kDDDDDDDDDDDDDDBLLkk.................",
        "............kkkkkkDDDDDDDBLkk...................",
        "..............kGGGGGGGGGGGk.....................",
        "...............kkkkkkkkkkk......................",
        "................................................",
        "................................................",
        "................................................",
    ),
    (
        "................................................",
        "..........kk....................................",
        "........kkDDk...................................",
        ".......kDDBDLk..................................",
        "......kKkBBBDLk...........kkkkkkkk..............",
        ".....kKKKDBBDLk..........kKKKKKKKKkk............",
        "....kKKKKKBBBDLk........kKKKccccCCKKk...........",
        "...kKKKKKKDBBBLk.......kKKCCCCCCCCKKkk.....k....",
        "....kKKKKKDBBBDLkkkkkkkKKKCCCCCCCCCCKKk..kkDk...",
        ".....kKKKKKDBBBBBBBBBBKKCCCCCCCCCCCCKKkkkDGGk...",
        ".....kKKKKBBBBBBLLLLLLLBBBBBBBBBBBkkkkkDGGkk....",
        "......kKBBBBBBBBBBBBBBBLLLLLLLLLLLLLBBGGkkkk....",
        ".....kKKDDDDBBBBBBBBBBBBBBBBBBBBBBBBLLLLLLLDkk..",
        ".....kKKDDOOBGGGGGGGGGGBBBBBBBBBBBBBBBBBGBBDDDk.",
        ".....kKKDDOOBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBDDk..",
        ".....kKKKKKKDDDDDDDDDDDDDDBDDDDDDDDDDDDDDkkkk...",
        "......kkkkkkkkkkkkkkkDDDDDkLBkkkkkkkkkkkk.......",
        ".............kkk.....kkkDDkkLLkk................",
        "............kKKKk......kKKDkkkLBkk..............",
        "............kKKKkkkkk..kKKKDDDkLLBk.............",
        "...........kWWWWWWWWWk.kKKKDDDDDDLLkk...........",
        "............kkkkkkkkk..kKKKDDDDDDDDLBk..........",
        "........................kkkDDDDDkkGGGGk.........",
        "...........................kkGGGGGkkkk..........",
        ".............................kkkkk..............",
        "................................................",
        "................................................",
        "................................................",
    ),
)


def _sprite_runs(rows):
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


JET_RUNS = (_sprite_runs(JET_ART[0]), _sprite_runs(JET_ART[1]),
            _sprite_runs(JET_ART[2]))
JET_GLOW = (B.rgb(96, 220, 255), B.rgb(198, 128, 255), B.rgb(255, 198, 88))


def draw_jet(fb, x, y, body, facing=1, flame=0, s=1, style=0, glow=None):
    """48x28 sprite fighter. style 0 twin-tail, 1 stealth, 2 forward-swept."""
    if glow is None:
        glow = JET_GLOW[style]
    pal = {
        "B": body,
        "L": U.mix(body, WHITE, 0.46),
        "D": U.mix(body, INK, 0.22),
        "K": U.mix(body, INK, 0.44),
        "k": U.mix(body, INK, 0.74),
        "C": U.mix(GLASS, body, 0.22),
        "c": U.mix(WHITE, GLASS, 0.30),
        "G": glow,
        "W": WHITE,
        "R": RED,
        "O": ORANGE,
    }
    if flame:
        ln = flame * 2 + 2
        if facing > 0:
            U.polygon(fb, ((x + 6 * s, y + 11 * s), (x + 6 * s, y + 17 * s),
                           (x + (6 - ln) * s, y + 14 * s)), ORANGE)
            U.polygon(fb, ((x + 6 * s, y + 12 * s), (x + 6 * s, y + 16 * s),
                           (x + (6 - ln // 2) * s, y + 14 * s)), YELLOW)
        else:
            U.polygon(fb, ((x + 42 * s, y + 11 * s), (x + 42 * s, y + 17 * s),
                           (x + (42 + ln) * s, y + 14 * s)), ORANGE)
            U.polygon(fb, ((x + 42 * s, y + 12 * s), (x + 42 * s, y + 16 * s),
                           (x + (42 + ln // 2) * s, y + 14 * s)), YELLOW)
    for ry in range(28):
        for rx, rw, ch in JET_RUNS[style][ry]:
            if facing > 0:
                px = x + rx * s
            else:
                px = x + (48 - rx - rw) * s
            fb.fill_rect(px, y + ry * s, rw * s, s, pal[ch])



def ring_fast(fb, cx, cy, r, color):
    if r < 2:
        return
    x = r
    y = 0
    err = 1 - r
    while x >= y:
        fb.pixel(cx + x, cy + y, color)
        fb.pixel(cx + y, cy + x, color)
        fb.pixel(cx - y, cy + x, color)
        fb.pixel(cx - x, cy + y, color)
        fb.pixel(cx - x, cy - y, color)
        fb.pixel(cx - y, cy - x, color)
        fb.pixel(cx + y, cy - x, color)
        fb.pixel(cx + x, cy - y, color)
        y += 1
        if err < 0:
            err += 2 * y + 1
        else:
            x -= 1
            err += 2 * (y - x) + 1


class Air:
    def __init__(self):
        self.disp = B.Display()
        self.fb = self.disp.fb
        self.keys = B.Keys()
        self.best, self.total = self.load()
        self.marks = []
        self.enemy_x = 112
        self.enemies = []
        self.lives = 3
        self.score = 0
        self.wave = 0
        self.charge = 0
        self.run_coins = 0
        self.queue = 0
        self.max_lives = 3

    def load(self):
        data = {"best": 0, "total": 0, "coins": 0, "plane": 0,
                "planes": 1, "mods0": 0, "mods1": 0, "mods2": 0,
                "eq0": -1, "eq1": -1, "eq2": -1}
        try:
            with open("/air_save.txt") as fh:
                for line in fh:
                    line = line.strip()
                    if "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    if k in data:
                        try:
                            data[k] = int(v)
                        except Exception:
                            pass
        except Exception:
            pass
        data["plane"] = clamp(data["plane"], 0, 2)
        data["planes"] = clamp(data["planes"], 1, 7)
        for i in range(3):
            m = clamp(data["mods%d" % i], 0, 3)
            data["mods%d" % i] = m
            e = data["eq%d" % i]
            data["eq%d" % i] = m if e < 0 else (clamp(e, 0, 3) & m)
        if not ((data["planes"] >> data["plane"]) & 1):
            data["plane"] = 0
        self.data = data
        return data["best"], data["total"]

    def save(self):
        try:
            with open("/air_save.txt", "w") as fh:
                for k in ("best", "total", "coins", "plane", "planes",
                          "mods0", "mods1", "mods2", "eq0", "eq1", "eq2"):
                    fh.write("%s=%d" % (k, self.data[k]) + chr(10))
                fh.flush()
        except Exception:
            pass

    def plane_owned(self, i):
        return (self.data["planes"] >> i) & 1

    def plane_mods(self, i=None):
        if i is None:
            i = self.data["plane"]
        return self.data["eq%d" % i]

    def plane_owned_mods(self, i=None):
        if i is None:
            i = self.data["plane"]
        return self.data["mods%d" % i]

    def plane_color(self):
        return PLANE_COLORS[self.data["plane"]]

    def make_q(self, wave=1):
        easy = 0.72 - min(0.42, (wave - 1) * 0.06)
        if random.random() < easy:
            a = random.randint(2, 6)
        else:
            a = random.randint(7, 9)
        b = random.randint(2, 9)
        if a > b and random.random() < 0.5:
            a, b = b, a
        ans = a * b
        vals = [ans]
        tries = 0
        while len(vals) < 3 and tries < 40:
            tries += 1
            v = ans + random.choice((-9, -2, -1, 1, 2, 9))
            if v > 0 and v not in vals:
                vals.append(v)
        while len(vals) < 3:
            vals.append(100 + len(vals))
        opts = [str(v) for v in vals]
        shuffle(opts)
        return {"prompt": "%dx%d=" % (a, b), "opts": opts, "ans": opts.index(str(ans))}

    # ---------- 绘制 ----------
    def clouds(self, fb, t):
        for i in range(3):
            cx = W + 30 - int((t / (70 + i * 18) + i * 80) % 230)
            cy = 22 + i * 9
            color = U.mix(WHITE, SKY_MID, 0.42 + i * 0.12)
            r = 5 + i
            U.circle(fb, cx, cy, r, color)
            U.circle(fb, cx + r, cy - 2, r + 1, color)
            U.circle(fb, cx + r * 2, cy, r, color)
            fb.fill_rect(cx - r, cy, r * 4, r, color)

    def draw_scene(self, fb, t, missile=None, boom=0, boom_x=None, shake=0,
                   shield=None):
        U.vgrad(fb, 0, 16, W, 46, SKY_TOP, SKY_LOW, 7)
        self.clouds(fb, t)
        py = 34 + int(math.sin(t / 170.0) * 1.6) + int(shake)
        flame = 5 if (t // 70) % 2 == 0 else 3
        draw_jet(fb, 8, py, self.plane_color(), 1, flame, 1, self.data["plane"])
        if shield:
            ring_fast(fb, 32, py + 13, 11 + int(shield * 5),
                      U.mix(GLASS, WHITE, 0.25))
        for i in range(len(self.enemies)):
            ex = self.enemies[i]
            ey = 17 + int(math.sin(t / 140.0 + i * 0.9) * 2.2)
            draw_jet(fb, ex, ey, ENEMY, -1, 4 if (t // 90) % 2 == 0 else 2, 1, 1,
                     B.rgb(255, 96, 72))
        if missile is not None and self.enemies:
            tx = self.enemies[-1] + 20
            ty = 32
            sx = 54
            sy = py + 11
            mx = int(sx + (tx - sx) * missile)
            my = int(sy + (ty - sy) * missile)
            fb.line(mx - 9, my + 1, mx, my, ORANGE)
            fb.fill_rect(mx - 1, my - 1, 3, 3, WHITE)
            if self.plane_mods() & 1:
                fb.line(mx - 9, my - 3, mx, my - 3, GOLD)
                fb.line(mx - 9, my + 5, mx, my + 5, GOLD)
        if boom:
            bx = boom_x if boom_x is not None else 120
            by = 32
            r = int(boom)
            U.circle(fb, bx, by, r, U.mix(BOOM1, BOOM2, 0.3))
            U.circle(fb, bx, by, max(1, r - 3), BOOM2)
            for k in range(6):
                a = k * 1.047 + boom * 0.04
                fb.line(bx, by, bx + int((r + 3) * math.cos(a)),
                        by + int((r + 3) * math.sin(a)), BOOM1)
        if shake:
            fb.fill_rect(0, 16, W, 1, RED)
            fb.fill_rect(0, 61, W, 1, RED)
        need = 2 if self.data["plane"] == 1 else 3
        for k in range(need):
            if self.charge >= need:
                col = WHITE if (t // 90) % 2 == 0 else GOLD
            elif k < self.charge:
                col = GOLD
            else:
                col = U.mix(PANEL, LINE, 0.55)
            fb.fill_rect(126 + k * 9, 18, 7, 4, col)

    def draw_status(self, fb):
        fb.fill_rect(0, 0, W, 16, PANEL)
        fb.fill_rect(0, 0, 3, 16, ACCENT)
        zt(fb, "AIR_SHORT", 7, 0, WHITE)
        step = 9 if self.max_lives > 4 else 11
        for i in range(self.max_lives):
            if i < self.lives:
                color = U.mix(GLASS, WHITE, 0.2) if i == 3 else RED
            else:
                color = U.mix(CARD, LINE, 0.65)
            U.heart(fb, 45 + i * step, 8, 4, color)
        U.circle(fb, 92, 7, 3, GOLD)
        small(fb, "%d" % self.run_coins, 97, 0, GOLD)
        score = "%d" % self.score
        small(fb, score, W - 6 - len(score) * 7, 0, WHITE)

    def draw_panel(self, fb, q, sel, state):
        fb.fill_rect(0, 62, W, 66, PANEL)
        fb.fill_rect(0, 62, W, 2, ACCENT)
        if state == 0:
            U.font_text(fb, _fontbig, q["prompt"], (W - len(q["prompt"]) * _fontbig.CW) // 2, 64, WHITE)
        elif state == 1:
            draw_pill(fb, 54, 64, 52, 20, GREEN, "AIR_HIT")
        else:
            draw_pill(fb, 48, 64, 64, 20, RED, "THINK", WHITE)
        for i in range(3):
            x = 4 + i * 52
            y = 86
            fill = CARD
            border = LINE
            if i == sel:
                fill = U.mix(PANEL, ACCENT, 0.22)
                border = ACCENT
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
            text = q["opts"][i]
            tw = len(text) * _fontbig.CW
            U.font_text(fb, _fontbig, text, x + (48 - tw) // 2, y, WHITE)
        small_center(fb, "A/B PICK   C FIRE", 113, MUTED)

    def draw_play(self, fb, q, sel, state, t=0):
        self.draw_scene(fb, t)
        self.draw_status(fb)
        self.draw_panel(fb, q, sel, state)

    def draw_result(self, fb, correct, best_before, newrec, t=0, coins=0, balance=0):
        tier = 3 if correct >= 24 else 2 if correct >= 12 else 1 if correct >= 6 else 0
        ring, face, mark, ribbon = MEDALS[tier]
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 16, U.mix(INK, ACCENT, 0.45), U.mix(INK, ACCENT, 0.10), 6)
        zt(fb, "AIR_OVER", 7, 0, WHITE)
        if newrec:
            zt(fb, "NEWREC", 104, 0, GOLD)
        cx = 28
        cy = 46
        U.burst(fb, cx, cy, 17, 22 + int(math.sin(t / 240.0) * 4), U.mix(INK, ring, 0.55))
        U.medal(fb, cx, cy, 16, ring, face, mark, ribbon)
        if tier == 3:
            U.sparkles(fb, t, GOLD)
        zt(fb, "SCORE", 62, 14, MUTED)
        big = "%d" % correct
        U.font_text(fb, _fontbig, big, 122 - len(big) * _fontbig.CW // 2, 28, WHITE)
        zt(fb, "BEST", 62, 52, MUTED)
        small(fb, "%d" % best_before, 104, 52, WHITE)
        zt(fb, "EARN", 4, 70, GOLD)
        small(fb, "+%d" % coins, 74, 73, GOLD)
        B.text(fb, "TOT %d" % balance, 104, 76, MUTED)
        ztc(fb, CHEERS[tier], 90, GOLD if tier == 3 else ACCENT)
        draw_chip(fb, 2, 108, 72, 18, ACCENT, "C", "AIR_AGAIN")
        U.round_rect(fb, 80, 108, 76, 18, 4, CARD, LINE)
        small(fb, "D", 86, 110, MUTED)
        _zh.draw(fb, D.Z["AIR_BACK"], 95, 108, WHITE)

    def animate(self, t):
        self.draw_scene(self.fb, t)

    def missile_fx(self, target_x):
        for k in range(6):
            self.draw_scene(self.fb, k * 40, missile=k / 5.0)
            self.draw_status(self.fb)
            self.disp.show()
            time.sleep_ms(16)
        for k in range(5):
            self.draw_scene(self.fb, k * 60, boom=(k + 1) * 3 + 4,
                            boom_x=target_x + 24)
            if k > 1:
                small(self.fb, "+2", target_x + 22, 20 + k * 3, GOLD)
            self.draw_status(self.fb)
            self.disp.show()
            time.sleep_ms(24)

    def hit_fx(self, armor=0, q=None, sel=0):
        for k in range(6):
            self.draw_scene(self.fb, k * 45, shake=2 if k % 2 else -2,
                            shield=(1.0 - k / 6.0) if armor else 0)
            self.draw_status(self.fb)
            if q is not None:
                self.draw_panel(self.fb, q, sel, 2)
            if armor and k < 4:
                ring_fast(self.fb, 32, 47, 12 + k * 4,
                          U.mix(GLASS, WHITE, 0.45))
            self.disp.show()
            time.sleep_ms(20)

    def wave_fx(self):
        for k in range(8):
            self.draw_scene(self.fb, k * 40)
            self.draw_status(self.fb)
            small_center(self.fb, "WAVE CLEAR", 30, GREEN)
            self.disp.show()
            time.sleep_ms(38)

    def super_fx(self):
        for k in range(2):
            self.fb.fill(WHITE)
            self.disp.show()
            time.sleep_ms(26)
        n = len(self.enemies)
        for k in range(14):
            self.draw_scene(self.fb, k * 45, shake=3 if k % 2 else -3)
            for i in range(n):
                bx = self.enemies[i] + 24
                r = 3 + (k + i * 4) % 11
                U.circle(self.fb, bx, 30, r, U.mix(BOOM1, BOOM2, 0.28))
                U.circle(self.fb, bx, 30, max(1, r - 3), BOOM2)
                for j in range(4):
                    a = j * 1.5708 + k * 0.22
                    self.fb.line(bx, 30,
                            bx + int((r + 4) * math.cos(a)),
                            30 + int((r + 4) * math.sin(a)), BOOM1)
            self.draw_status(self.fb)
            if k > 7:
                U.font_text(self.fb, _fontbig, "SUPER!", 32, 22,
                            GOLD if (k // 2) % 2 == 0 else WHITE)
            self.disp.show()
            time.sleep_ms(26)
        self.enemies = []
        self.queue = 0
        for k in range(8):
            self.draw_scene(self.fb, 900 + k * 30)
            self.draw_status(self.fb)
            small_center(self.fb, "+10 COIN", 34, GOLD)
            self.disp.show()
            time.sleep_ms(34)

    def refill(self):
        for sx in (56, 108):
            if self.queue <= 0:
                break
            if sx not in self.enemies:
                self.enemies.append(sx)
                self.queue -= 1
        self.enemies.sort()

    def start_wave_fx(self, armor):
        for k in range(6):
            t = k * 40
            self.draw_scene(self.fb, t, shield=0.2 + k * 0.1 if armor else 0)
            self.draw_status(self.fb)
            self.fb.fill_rect(0, 62, W, 66, PANEL)
            self.fb.fill_rect(0, 62, W, 2, ACCENT)
            if k < 7:
                small_center(self.fb, "WAVE %d" % self.wave, 26, GOLD)
            self.disp.show()
            time.sleep_ms(22)

    def heal_fx(self):
        for k in range(8):
            self.draw_scene(self.fb, k * 40, shield=1.0 - k / 14.0)
            self.draw_status(self.fb)
            r = 7 + k * 2
            ring_fast(self.fb, 76, 36, r, U.mix(GLASS, WHITE, 0.5 - k * 0.05))
            if k > 3:
                small(self.fb, "+1", 70, 24 - k // 3, U.mix(GLASS, WHITE, 0.4))
            self.disp.show()
            time.sleep_ms(26)

    def quit_toast(self, coins):
        """中途退出：告诉玩家这一局的金币已经存下了。"""
        if coins <= 0:
            return
        self.fb.fill(INK)
        U.vgrad(self.fb, 0, 0, W, H, U.mix(INK, GOLD, 0.10), INK, 10)
        small_center(self.fb, "SAVED", 46, MUTED)
        small_center(self.fb, "+%d COIN" % coins, 58, GOLD)
        self.disp.show()
        time.sleep_ms(900)

    def play(self):
        self.marks = []
        gun = 1 if (self.plane_mods() & 1) else 0
        armor_n = PLANE_ARMOR[self.data["plane"]] + (1 if (self.plane_mods() & 2) else 0)
        armor = 1 if armor_n else 0
        self.max_lives = 3 + armor_n
        self.lives = self.max_lives
        self.score = 0
        self.run_coins = 0
        self.wave = 0
        self.charge = 0
        self.queue = 0
        self.enemies = []
        streak = 0
        best_streak = 0
        while self.lives > 0:
            self.wave += 1
            total = 2 + self.wave // 2
            if total > 5:
                total = 5
            self.wave_total = total
            self.queue = total
            self.enemies = []
            self.refill()
            self.start_wave_fx(armor)
            while self.queue > 0 or self.enemies:
                q = self.make_q(self.wave)
                sel = 0
                state = 0
                self.draw_play(self.fb, q, sel, 0, 0)
                self.disp.show()
                enter = time.ticks_ms()
                while time.ticks_diff(time.ticks_ms(), enter) < 260:
                    self.draw_play(self.fb, q, 0, 0, time.ticks_diff(time.ticks_ms(), enter))
                    self.disp.show()
                    time.sleep_ms(16)
                answered = False
                while not answered:
                    t = time.ticks_diff(time.ticks_ms(), enter)
                    self.draw_play(self.fb, q, sel, 0, t)
                    self.disp.show()
                    for key in self.keys.poll():
                        if key == "A":
                            sel = (sel - 1) % 3
                        elif key == "B":
                            sel = (sel + 1) % 3
                        elif key == "C":
                            ok = sel == q["ans"]
                            state = 1 if ok else 2
                            self.draw_panel(self.fb, q, sel, state)
                            self.disp.show()
                            if ok:
                                streak += 1
                                if streak > best_streak:
                                    best_streak = streak
                                gain = 2
                                if streak >= 8:
                                    gain += 3
                                elif streak >= 5:
                                    gain += 2
                                elif streak >= 3:
                                    gain += 1
                                self.run_coins += gain
                                self.charge += 1
                                sfx("right")
                            else:
                                self.lives -= 1
                                streak = 0
                                self.charge //= 2
                                sfx("wrong")
                            answered = True
                            break
                        elif key == "D":
                            return {"correct": self.score, "streak": best_streak,
                                    "coins": self.run_coins, "quit": True}
                    time.sleep_ms(20)
                if state == 1:
                    kills = 2 if gun else 1
                    for _ in range(kills):
                        if not self.enemies:
                            break
                        target = self.enemies[-1]
                        self.missile_fx(target)
                        self.enemies.pop()
                        self.score += 1
                        self.run_coins += 2
                    self.refill()
                    need = 2 if self.data["plane"] == 1 else 3
                    if self.charge >= need and (self.enemies or self.queue):
                        self.super_fx()
                        self.run_coins += 10
                        self.charge = 0
                else:
                    self.hit_fx(armor, q, sel)
            if self.lives > 0:
                self.run_coins += 5 + total
                self.wave_fx()
                if self.wave % 2 == 0 and self.lives < self.max_lives:
                    self.lives += 1
                    self.heal_fx()
        return {"correct": self.score, "streak": best_streak, "coins": self.run_coins}

    def draw_plane_list(self, fb, sel, t):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 14, U.mix(INK, ACCENT, 0.24), INK, 6)
        zt(fb, "HANGAR", 6, 0, WHITE)
        U.circle(fb, 120, 7, 4, GOLD)
        small(fb, "%d" % self.data["coins"], 126, 0, GOLD)
        for i in range(3):
            y = 16 + i * 33
            if i == sel:
                U.round_rect(fb, 2, y, 156, 31, 5, U.mix(PANEL, ACCENT, 0.26), ACCENT)
            else:
                U.round_rect(fb, 2, y, 156, 31, 5, PANEL)
            draw_jet(fb, 4, y + 2, PLANE_COLORS[i], 1, 4 if (t // 90) % 2 else 2, 1, i)
            _zh.draw(fb, D.Z[PLANES[i][0]], 56, y + 0, WHITE)
            _zh.draw(fb, PLANE_TRAIT[i], 120, y + 0, U.mix(ACCENT, WHITE, 0.35))
            if self.plane_owned(i):
                _zh.draw(fb, D.Z["OWNED"], 58, y + 14, GREEN)
            else:
                U.circle(fb, 58, y + 23, 4, GOLD)
                small(fb, "%d" % PLANES[i][1], 64, y + 16, GOLD)
        B.text(fb, "A/B NEXT  C OPEN", 4, 116, MUTED)
        B.text(fb, "D BACK", 124, 116, MUTED)

    def draw_hangar(self, fb, focus, t):
        plane = self.data["plane"]
        owned = self.plane_owned(plane)
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 16, U.mix(INK, ACCENT, 0.28), INK, 6)
        _zh.draw(fb, D.Z[PLANES[plane][0]], 6, 0, WHITE)
        _zh.draw(fb, PLANE_TRAIT[plane], 44, 0, ACCENT)
        U.circle(fb, 112, 8, 4, GOLD)
        small(fb, "%d" % self.data["coins"], 118, 1, GOLD)
        if owned:
            _zh.draw(fb, D.Z["OWNED"], 6, 16, GREEN)
        else:
            _zh.draw(fb, D.Z["BUY"], 6, 16, GOLD)
            U.circle(fb, 46, 24, 4, GOLD)
            small(fb, "%d" % PLANES[plane][1], 52, 17, GOLD)
        draw_jet(fb, 32, 34, self.plane_color(), 1,
                 5 if (t // 90) % 2 else 3, 2, plane)
        # fly / buy row
        cw = 100
        if focus == 0:
            U.round_rect(fb, 2, 90, cw, 18, 4, U.mix(PANEL, ACCENT, 0.24), ACCENT)
        else:
            U.round_rect(fb, 2, 90, cw, 18, 4, PANEL, LINE)
        small(fb, "C", 8, 92, MUTED if focus else ACCENT)
        if owned:
            _zh.draw(fb, D.Z["AIR_READY"], 18, 90, WHITE if focus == 0 else MUTED)
        else:
            _zh.draw(fb, D.Z["BUY"], 18, 90, GOLD if focus == 0 else MUTED)
            U.circle(fb, 46, 99, 4, GOLD)
            small(fb, "%d" % PLANES[plane][1], 53, 92, GOLD)
        B.text(fb, "D BACK", 108, 94, MUTED)
        # two mod chips
        mo = self.plane_owned_mods()
        m = self.plane_mods()
        for k in range(2):
            cx = 2 + k * 80
            cy = 110
            if focus == k + 1:
                U.round_rect(fb, cx, cy, 76, 16, 4, U.mix(PANEL, ACCENT, 0.24), ACCENT)
            else:
                U.round_rect(fb, cx, cy, 76, 16, 4, PANEL, LINE)
            _zh.draw(fb, D.Z["GUN" if k == 0 else "ARMOR"], cx + 3, cy, WHITE)
            if (m >> k) & 1:
                small(fb, "ON", cx + 61, cy + 2, GREEN)
            elif (mo >> k) & 1:
                small(fb, "OFF", cx + 56, cy + 2, MUTED)
            else:
                txt = "%d" % AIR_MOD_PRICES[k]
                small(fb, txt, cx + 72 - len(txt) * 7, cy + 2, GOLD)

    def draw_debug(self, fb, items, sel):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 16, U.mix(INK, RED, 0.40), INK, 6)
        zt(fb, "DEBUG", 6, 0, WHITE)
        small(fb, "%d/%d" % (sel + 1, len(items)), 118, 3, MUTED)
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
        B.text(fb, "A/B MOVE   C RUN   D EXIT", 4, 116, MUTED)

    def debug_loop(self):
        items = [
            ("COINS +100", lambda: self.add_coins(100)),
            ("COINS +500", lambda: self.add_coins(500)),
            ("UNLOCK PLANES", self.unlock_planes),
            ("FULL MODS", self.full_mods),
            ("STOCK ALL", self.stock_all),
            ("COINS = 0", self.zero_coins),
            ("RESET ALL", self.reset_all),
            ("FX WIN", lambda: self.demo_win()),
            ("FX LOSE", lambda: self.hit_fx()),
            ("RESULT 12", lambda: self.finish(12, 40)),
            ("RESULT 24", lambda: self.finish(24, 88)),
            ("EXIT", None),
        ]
        sel = 0
        while True:
            self.draw_debug(self.fb, items, sel)
            self.disp.show()
            key = self.wait_key()
            if key == "A":
                sel = (sel - 1) % len(items)
            elif key == "B":
                sel = (sel + 1) % len(items)
            elif key == "C":
                fn = items[sel][1]
                if fn is None:
                    return
                try:
                    fn()
                except Exception:
                    pass
            elif key == "D":
                return

    def add_coins(self, n):
        self.data["coins"] += n
        self.save()

    def unlock_planes(self):
        self.data["planes"] = 7
        self.save()

    def full_mods(self):
        for i in range(3):
            self.data["mods%d" % i] = 3
            self.data["eq%d" % i] = 3
        self.save()

    def stock_all(self):
        for i in range(3):
            self.data["mods%d" % i] = 0
            self.data["eq%d" % i] = 0
        self.save()

    def zero_coins(self):
        self.data["coins"] = 0
        self.save()

    def reset_all(self):
        self.data = {"best": 0, "total": 0, "coins": 0, "plane": 0,
                     "planes": 1, "mods0": 0, "mods1": 0, "mods2": 0,
                     "eq0": 0, "eq1": 0, "eq2": 0}
        self.best = 0
        self.total = 0
        self.save()

    def demo_win(self):
        self.enemies = [70, 110]
        self.missile_fx(110)
        self.enemies = []

    def finish(self, correct, coins):
        self.data["coins"] += coins
        self.save()
        before = self.best
        newrec = correct > before
        if newrec:
            self.best = correct
            self.data["best"] = correct
        self.data["total"] += correct
        self.save()
        start = time.ticks_ms()
        while True:
            t = time.ticks_diff(time.ticks_ms(), start)
            self.draw_result(self.fb, correct, before, newrec, t, coins, self.data["coins"])
            self.disp.show()
            key = self.wait_key()
            if key == "C":
                return
            if key == "D":
                return

    def wait_key(self):
        while True:
            hits = self.keys.poll()
            if hits:
                return hits[0]
            time.sleep_ms(15)

    def hangar(self):
        page = 0
        sel = clamp(self.data["plane"], 0, 2)
        focus = 0
        ab_at = 0
        start = time.ticks_ms()
        while True:
            t = time.ticks_diff(time.ticks_ms(), start)
            if page == 0:
                self.draw_plane_list(self.fb, sel, t)
            else:
                self.draw_hangar(self.fb, focus, t)
            self.disp.show()
            now = time.ticks_ms()
            if BRAND.DEBUG and self.keys.held("A") and self.keys.held("B"):
                if ab_at == 0:
                    ab_at = now
                elif time.ticks_diff(now, ab_at) >= 2000:
                    ab_at = 0
                    sfx("tech")
                    self.debug_loop()
                    while self.keys.held("A") or self.keys.held("B"):
                        self.keys.poll()
                        time.sleep_ms(20)
                    continue
            else:
                ab_at = 0
            hits = self.keys.poll()
            if hits:
                key = hits[0]
                if page == 0:
                    if key == "A":
                        sel = (sel - 1) % 3
                        self.data["plane"] = sel
                        self.save()
                    elif key == "B":
                        sel = (sel + 1) % 3
                        self.data["plane"] = sel
                        self.save()
                    elif key == "C":
                        focus = 0
                        page = 1
                        sfx("tech")
                    elif key == "D":
                        return False
                else:
                    plane = self.data["plane"]
                    if key == "A":
                        focus = (focus - 1) % 3
                    elif key == "B":
                        focus = (focus + 1) % 3
                    elif key == "C":
                        if focus == 0:
                            if self.plane_owned(plane):
                                return True
                            price = PLANES[plane][1]
                            if self.data["coins"] >= price:
                                self.data["coins"] -= price
                                self.data["planes"] |= (1 << plane)
                                self.save()
                                sfx("right")
                            else:
                                sfx("wrong")
                        else:
                            mk = focus - 1
                            bit = 1 << mk
                            mo = self.plane_owned_mods(plane)
                            eq = self.plane_mods(plane)
                            if not (mo & bit):
                                price = AIR_MOD_PRICES[mk]
                                if self.data["coins"] >= price:
                                    self.data["coins"] -= price
                                    self.data["mods%d" % plane] = mo | bit
                                    self.data["eq%d" % plane] = eq | bit
                                    self.save()
                                    sfx("right")
                                else:
                                    sfx("wrong")
                            elif eq & bit:
                                self.data["eq%d" % plane] = eq & ~bit
                                self.save()
                                sfx("tech")
                            else:
                                self.data["eq%d" % plane] = eq | bit
                                self.save()
                                sfx("right")
                    elif key == "D":
                        page = 0
                        start = time.ticks_ms()
            time.sleep_ms(20)

    def run(self):
        while True:
            if not self.hangar():
                return
            while True:
                res = self.play()
                if res is None:
                    break
                correct = res["correct"]
                if res.get("quit"):
                    self.data["coins"] += res["coins"]
                    self.data["total"] += correct
                    self.save()
                    self.quit_toast(res["coins"])
                    break
                before = self.best
                newrec = correct > before
                if newrec:
                    self.best = correct
                self.total += correct
                coins = res["coins"]
                if correct >= 10:
                    coins += 15
                if correct >= 20:
                    coins += 40
                if correct >= 30:
                    coins += 80
                self.data["coins"] += coins
                self.data["best"] = self.best
                self.data["total"] = self.total
                self.save()
                rstart = time.ticks_ms()
                again = False
                while True:
                    self.draw_result(self.fb, correct, before, newrec,
                                     time.ticks_diff(time.ticks_ms(), rstart),
                                     coins, self.data["coins"])
                    self.disp.show()
                    key = None
                    hits = self.keys.poll()
                    if hits:
                        key = hits[0]
                    if key == "C":
                        sfx("tech")
                        again = True
                        break
                    if key == "D":
                        break
                    time.sleep_ms(20)
                if not again:
                    break

def run():
    try:
        FT.setVolume(20)
    except Exception:
        pass
    random.seed(time.ticks_ms())
    Air().run()


def _preview_scenes():
    a = Air.__new__(Air)
    a.marks = [1, 1, 0, 1, 1, 1]
    a.data = {"best": 20, "total": 40, "coins": 342, "plane": 0,
              "planes": 1, "mods0": 0, "mods1": 0, "mods2": 0,
              "eq0": 0, "eq1": 0, "eq2": 0}
    a.enemies = [56, 108]
    a.wave = 3
    a.charge = 2
    a.lives = 2
    a.max_lives = 4
    a.queue = 3
    a.score = 12
    a.run_coins = 34
    q = {"prompt": "6x7=", "opts": ["42", "36", "48"], "ans": 0}

    def mods_on(fb):
        a.data["plane"] = 0
        a.data["planes"] = 7
        a.data["mods0"] = 3
        a.data["eq0"] = 3
        a.draw_hangar(fb, 1, 300)

    def armor_on(fb):
        a.data["plane"] = 0
        a.data["mods0"] = 3
        a.data["eq0"] = 3
        a.lives = 4
        a.draw_play(fb, q, 1, 0, 400)

    def hangar(fb, plane):
        a.data["plane"] = plane
        a.data["planes"] = 7
        a.draw_hangar(fb, 0, 300)

    return [
        ("play", lambda fb: a.draw_play(fb, q, 1, 0, 400)),
        ("hit", lambda fb: a.draw_play(fb, q, 1, 1, 400)),
        ("boom", lambda fb: a.draw_scene(fb, 400, boom=10, boom_x=108)),
        ("bad", lambda fb: a.draw_play(fb, q, 1, 2, 400)),
        ("planes", lambda fb: a.draw_plane_list(fb, 0, 300)),
        ("hangar", lambda fb: hangar(fb, 0)),
        ("hangar2", lambda fb: hangar(fb, 1)),
        ("hangar3", lambda fb: hangar(fb, 2)),
        ("hangar_mods", lambda fb: mods_on(fb)),
        ("play_armor", lambda fb: armor_on(fb)),
        ("result_gold", lambda fb: a.draw_result(fb, 24, 12, True, 800, 87, 342)),
        ("result_none", lambda fb: a.draw_result(fb, 1, 6, False, 800, 12, 100)),
    ]
