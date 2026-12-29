# -*- coding: utf-8 -*-
"""喂大黄 v2.1：猫窝养成 + 12 关单词闯关，两条通路。

猫窝：A 摸摸涨亲密，B 喂小鱼干，C 出门闯关，D 图鉴（长按 D 退出）。
闯关：12 关 x 10 词，每关 4 颗心；形态给护盾/复活，过关评 1-3 星并给小鱼干。
成长：熟练星（每词 0-3）30/70/200 星进化；亲密度满 100 得 1 颗猫心，
      猫心进关 +1 颗心，最多存 3 颗；亲密度里程碑解锁房间装饰。
存档：/feed_save.txt + /feed_words.bin + /feed_levels.bin
"""

import framebuf
import gc
import math
import os
import random
import sys
import time

for _path in ("/lib", "/apps"):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import _board as B
import _brand as BRAND
import _font7
import _font10
import _font12
import _font6x12
import _fp10
import _fp12
import _ui as U
import _zh
import feed_data as D
import _cat_art as ART

try:
    import forTeach231128 as FT
except Exception:
    FT = None


W = 160
H = 128

INK = B.rgb(8, 11, 18)
PANEL = B.rgb(22, 28, 40)
PANEL2 = B.rgb(30, 38, 52)
LINE = B.rgb(52, 62, 78)
MUTED = B.rgb(126, 141, 160)
WHITE = B.rgb(245, 248, 252)
ORANGE = B.rgb(246, 160, 62)
ORANGE_D = B.rgb(190, 100, 30)
CREAM = B.rgb(255, 232, 198)
GREEN = B.rgb(74, 214, 128)
RED = B.rgb(238, 78, 78)
GOLD = B.rgb(255, 202, 62)
PINK = B.rgb(246, 150, 168)
CYAN = B.rgb(92, 198, 242)

SAVE_PATH = "/feed_save.txt"
WORD_PATH = "/feed_words.bin"
LEVEL_PATH = "/feed_levels.bin"

LEVELS = 12
LEVEL_LEN = 10
HEARTS = 4
FORM_STAR = (0, 30, 70, 200)
HOLD_DEBUG_MS = 2000
FEED_MS = 2000
WRONG_MS = 1900
STINK_MS = 2500
REVIVE_MS = 1700
BOND_FEED = 8
BOND_PET = 1
BOND_MAX = 100
CHEART_MAX = 3
PET_CD = 280
HOLD_EXIT_MS = 1200

ST_MAP = 0
ST_QUIZ = 1
ST_FEED = 2
ST_WRONG = 3
ST_STINK = 4
ST_CLEAR = 5
ST_DEX = 6
ST_DEBUG = 7
ST_REVIVE = 8
ST_HOME = 9

N = len(D.WORDS)
ENS = tuple(w[0].decode() for w in D.WORDS)
GZS = tuple(w[1] for w in D.WORDS)

THEME_IDX = []
for _t in range(6):
    THEME_IDX.append(tuple(i for i in range(N) if D.WORDS[i][2] == _t))

SAVE_KEYS = ("answered", "correct", "best_streak", "level",
             "form_floor", "ver", "bond", "fish", "catheart", "bond_mile")

SOUNDS = ("right", "wrong", "tech")

DBG_ROWS = (
    ("act_home", "> CAT HOME", 0),
    ("act_pet", "> PET CAT", 0),
    ("act_fish", "> FISH +1", 0),
    ("act_catheart", "> CAT HEART +1", 0),
    ("act_bondfull", "> BOND FULL", 0),
    ("act_room", "> ROOM LVL +1", 0),
    ("act_map", "> LEVEL MAP", 0),
    ("act_quiz_cn", "> QUIZ CN-EN", 0),
    ("act_quiz_en", "> QUIZ EN-CN", 0),
    ("act_voice", "> HEAR WORD", 0),
    ("act_feed", "> EAT OK", 0),
    ("act_shield", "> SHIELD BLOCK", 0),
    ("act_wrong", "> WRONG", 0),
    ("act_stink", "> STINK", 0),
    ("act_clear1", "> CLEAR 1 STAR", 0),
    ("act_clear2", "> CLEAR 2 STAR", 0),
    ("act_clear3", "> CLEAR 3 STAR", 0),
    ("act_fail", "> LEVEL FAIL", 0),
    ("act_form", "> FORM EVOLVE", 0),
    ("act_revive", "> REVIVE", 0),
    ("act_dex", "> DEX LIST", 0),
    ("act_dex_theme", "> DEX THEME", 0),
    ("act_dex_form", "> DEX FORM", 0),
    ("act_wipe", "> WIPE SAVE", 0),
    ("form", "FORM", 1),
    ("answered", "ANSWERED", 10),
    ("correct", "CORRECT", 10),
    ("best_streak", "STREAK", 1),
    ("mastery", "MASTERY", 0),
    ("bond", "BOND", 5),
    ("fish", "FISH", 1),
    ("catheart", "CATHEART", 1),
    ("sfx", "SOUND", 1),
    ("back", "BACK TO MAP", 0),
)

_PEND = [None, 0]


def sfx(name, delay=0):
    if FT is None:
        return
    _PEND[0] = name
    _PEND[1] = time.ticks_ms() + delay


def flush_sfx(now):
    name = _PEND[0]
    if name is None:
        return
    if time.ticks_diff(now, _PEND[1]) < 0:
        return
    _PEND[0] = None
    try:
        gc.collect()
        FT.playSound(name)
    except Exception:
        pass


VOICE_SLOT = "/v/tech.dat"
VOICE_CUR = [-1]


def voice_recover():
    """上次播到一半断电的话，把槽里的词放回 /w。"""
    try:
        os.stat(VOICE_SLOT)
    except Exception:
        return
    for i in range(N):
        try:
            os.stat("/w/%03d.dat" % i)
        except Exception:
            try:
                os.rename(VOICE_SLOT, "/w/%03d.dat" % i)
            except Exception:
                pass
            return


def play_word(idx):
    """播单词：把 /w/<idx>.dat 换进 /v/tech.dat 再 playSound("tech")。
    playSound 只认 right/wrong/tech 三个固定文件名，靠切工作目录让它读到词音频。"""
    if FT is None or idx < 0 or idx >= N:
        return
    ok = 1
    try:
        if VOICE_CUR[0] != idx:
            if VOICE_CUR[0] >= 0:
                os.rename(VOICE_SLOT, "/w/%03d.dat" % VOICE_CUR[0])
                VOICE_CUR[0] = -1
            os.rename("/w/%03d.dat" % idx, VOICE_SLOT)
            VOICE_CUR[0] = idx
    except Exception:
        ok = 0
        VOICE_CUR[0] = -1
    try:
        if ok:
            os.chdir("/v")
            FT.playSound("tech")
    except Exception:
        pass
    try:
        os.chdir("/")
    except Exception:
        pass


def clamp(v, lo, hi):
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def shuffle(lst):
    for i in range(len(lst) - 1, 0, -1):
        j = random.randint(0, i)
        lst[i], lst[j] = lst[j], lst[i]


def zt(fb, key, x, y, color, scale=1):
    _zh.draw(fb, D.Z[key], x, y, color, None, scale)


def small(fb, s, x, y, color):
    U.font_text(fb, _font7, s, x, y, color)


def tiny(fb, s, x, y, color):
    U.font_text(fb, _font6x12, s, x, y, color)


def small_c(fb, s, y, color):
    U.font_text(fb, _font7, s, (W - len(s) * _font7.CW) // 2, y, color)


def mid_c(fb, s, y, color):
    U.font_text(fb, _font10, s, (W - len(s) * _font10.CW) // 2, y, color)


def big_c(fb, s, y, color):
    U.font_text(fb, _font12, s, (W - len(s) * _font12.CW) // 2, y, color)


def zc(fb, codes, y, color, scale=1):
    _zh.draw(fb, codes, (W - _zh.width(codes, scale)) // 2, y, color, None, scale)


def word_c(fb, s, x, w, y, color):
    for F in (_fp12, _fp10):
        tw = U.pwidth(F, s)
        if tw <= w:
            U.ptext(fb, F, s, x + (w - tw) // 2, y, color)
            return
    U.ptext(fb, _fp10, s, x, y, color)


def draw_bar(fb, x, y, w, h, frac, color, back=LINE):
    U.round_rect(fb, x, y, w, h, h // 2, back)
    fw = int(w * frac)
    if fw >= 2:
        U.round_rect(fb, x, y, fw, h, h // 2, color)


def draw_shield(fb, cx, cy, s, color):
    U.polygon(fb, [(cx, cy - s), (cx + s, cy - s // 2),
                   (cx + s, cy + s // 3), (cx, cy + s),
                   (cx - s, cy + s // 3), (cx - s, cy - s // 2)], color)


def draw_lock(fb, cx, cy, color):
    U.ring(fb, cx, cy - 3, 3, color)
    fb.fill_rect(cx - 4, cy - 2, 9, 7, color)
    fb.fill_rect(cx, cy, 1, 2, INK)


class Game:
    def __init__(self, use_hw=True):
        self.disp = B.Display(use_hw=use_hw)
        self.fb = self.disp.fb
        self.keys = B.Keys() if use_hw else None

        self.answered = 0
        self.correct = 0
        self.best_streak = 0
        self.level = 0
        self.form_floor = 0
        self.ver = 0

        self.hearts = HEARTS
        self.shield = 0
        self.revive = 0
        self.streak = 0
        self.wrong_streak = 0
        self.run_correct = 0
        self.q_index = 0
        self.plan = []
        self.cur = 0
        self.qtype = 0
        self.opts = (0, 0, 0)
        self.ans = 0
        self.sel = 1

        self.won = 0
        self.earned = 0
        self.best_before = 0
        self.new_best = 0
        self.new_form = 0
        self.form_before = 0
        self.shield_hit = 0
        self.revive_used = 0

        self.words = bytearray(N)
        self.levels = bytearray(LEVELS)

        self.bond = 0
        self.fish = 0
        self.catheart = 0
        self.bond_mile = 0
        self.used_heart = 0
        self.pet_at = -9000
        self.feed_at = -9000
        self.bond_at = -9000
        self.voice_at = -1
        self.voice_idx = -1
        self.fish_gain = 0
        self.d_at = -1
        self.exit_now = 0
        self.home_bg = None
        self.home_buf = None
        self.home_key = None

        self.state = ST_HOME
        self.state_at = 0
        self.map_bg = None
        self.map_buf = None
        self.map_dirty = 1
        self.msg = None
        self.msg_at = -4000
        self.msg_len = 1500
        self.hold_ad = -1
        self.hold_until = 0
        self.rep_key = None
        self.rep_at = 0

        self.dex_sub = 0
        self.dex_sel = 0
        self.dex_theme = 0
        self.dex_form = 0
        self.dex_page = 0
        self.debug_sel = 0
        self.sfx_idx = 0
        self.demo = 0
        self.form_ov = -1
        self.wipe_at = -9999

        self.load()

    # ---------- 存档 ----------
    def load(self):
        levels_loaded = 0
        try:
            with open(SAVE_PATH) as fh:
                for line in fh:
                    line = line.strip()
                    if "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    if k in SAVE_KEYS:
                        try:
                            setattr(self, k, int(v))
                        except Exception:
                            pass
        except Exception:
            pass
        try:
            with open(WORD_PATH, "rb") as fh:
                data = fh.read()
            for i in range(min(len(data), N)):
                self.words[i] = data[i]
        except Exception:
            pass
        try:
            with open(LEVEL_PATH, "rb") as fh:
                data = fh.read()
            for i in range(min(len(data), LEVELS)):
                self.levels[i] = data[i]
            levels_loaded = 1
        except Exception:
            pass

        self.answered = clamp(self.answered, 0, 99999)
        self.correct = clamp(self.correct, 0, 99999)
        self.form_floor = clamp(self.form_floor, 0, 3)
        self.level = clamp(self.level, 0, LEVELS - 1)
        for i in range(LEVELS):
            self.levels[i] = clamp(self.levels[i], 0, 3)

        self.bond = clamp(self.bond, 0, BOND_MAX - 1)
        self.fish = clamp(self.fish, 0, 999)
        self.catheart = clamp(self.catheart, 0, CHEART_MAX)
        self.bond_mile = clamp(self.bond_mile, 0, 3)

        need_save = 0
        if self.ver < 4:
            if not levels_loaded:
                for k in range(LEVELS):
                    base = k * LEVEL_LEN
                    for i in range(base, base + LEVEL_LEN):
                        if (self.words[i] & 3) > 0:
                            self.levels[k] = 1
                            break
            self.ver = 4
            need_save = 1

        if self.ver < 5:
            self.fish = clamp(self.total_stars() // 2, 0, 60)
            self.ver = 5
            need_save = 1

        natural = self.natural_form()
        if natural > self.form_floor:
            self.form_floor = natural
            need_save = 1

        if need_save:
            self.save_meta()
            self.save_levels()

    def save_meta(self):
        try:
            with open(SAVE_PATH, "w") as fh:
                for k in SAVE_KEYS:
                    fh.write("%s=%d\n" % (k, getattr(self, k)))
                fh.flush()
        except Exception:
            pass

    def save_words(self):
        try:
            with open(WORD_PATH, "wb") as fh:
                fh.write(self.words)
        except Exception:
            pass

    def save_levels(self):
        try:
            with open(LEVEL_PATH, "wb") as fh:
                fh.write(self.levels)
        except Exception:
            pass

    # ---------- 成长 ----------
    def total_stars(self):
        s = 0
        for i in range(N):
            s += self.words[i] & 3
        return s

    def natural_form(self):
        t = self.total_stars()
        if t >= FORM_STAR[3]:
            return 3
        if t >= FORM_STAR[2]:
            return 2
        if t >= FORM_STAR[1]:
            return 1
        return 0

    def sync_form(self):
        f = self.natural_form()
        if f > self.form_floor:
            self.form_floor = f
            self.save_meta()

    def form(self):
        f = self.natural_form()
        if self.form_floor > f:
            f = self.form_floor
        if self.form_ov >= 0:
            f = self.form_ov
        return "cat_%d" % (f + 1), f

    def best_stars(self, k):
        if k < 0 or k >= LEVELS:
            return 0
        return self.levels[k]

    def unlocked(self, k):
        if k <= 0:
            return True
        return self.levels[k - 1] > 0

    def set_state(self, st, now):
        self.state = st
        self.state_at = now
        self.d_at = -1

    def say(self, key, now, ms=1500):
        self.msg = key
        self.msg_at = now
        self.msg_len = ms

    def room_level(self):
        return clamp(self.bond_mile, 0, 3)

    def pet_cat(self, now):
        dt = time.ticks_diff(now, self.pet_at)
        if dt < PET_CD:
            return 0
        self.pet_at = now
        self.bond += BOND_PET
        if self.bond >= BOND_MAX:
            self.bond_cat(now)
        return 1

    def bond_cat(self, now):
        if self.catheart >= CHEART_MAX:
            self.bond = BOND_MAX - 1
            return
        self.bond = 0
        self.catheart = clamp(self.catheart + 1, 0, CHEART_MAX)
        if self.bond_mile < 3:
            self.bond_mile += 1
        self.bond_at = now
        self.save_meta()
        sfx("right", 120)

    def feed_cat(self, now):
        if self.fish <= 0:
            self.say("NOCHEART", now, 900)
            sfx("wrong", 0)
            return
        self.fish -= 1
        self.feed_at = now
        self.bond += BOND_FEED
        if self.bond >= BOND_MAX:
            self.bond_cat(now)
        else:
            sfx("tech", 260)
        self.save_meta()

    def theme_stat(self, t):
        tot = 0
        got = 0
        for i in THEME_IDX[t]:
            tot += 1
            if (self.words[i] & 3) >= 1:
                got += 1
        return tot, got

    def dex_total(self):
        got = 0
        for i in range(N):
            if (self.words[i] & 3) >= 1:
                got += 1
        return got

    # ---------- 猫窝 ----------
    def bond_frac(self):
        return self.bond / float(BOND_MAX)

    def star_frac(self):
        t = self.total_stars()
        fi = self.form()[1]
        if fi >= 3:
            return 1.0
        lo = FORM_STAR[fi]
        hi = FORM_STAR[fi + 1]
        return clamp((t - lo) / float(hi - lo), 0.0, 1.0)

    def draw_fish_icon(self, fb, x, y, color):
        U.polygon(fb, [(x, y + 3), (x + 3, y), (x + 3, y + 6)], color)
        fb.fill_rect(x + 3, y + 1, 6, 5, color)
        fb.fill_rect(x + 6, y + 2, 1, 1, INK)

    def draw_room(self, fb, now):
        U.vgrad(fb, 0, 13, W, 62, B.rgb(252, 232, 206), B.rgb(238, 197, 158), 10)
        for x in range(5, W, 26):
            fb.fill_rect(x, 13, 1, 62, B.rgb(231, 187, 148))

        U.round_rect(fb, 6, 17, 36, 31, 3, B.rgb(255, 251, 242),
                     B.rgb(186, 134, 94))
        fb.fill_rect(8, 19, 32, 27, B.rgb(146, 208, 238))
        fb.fill_rect(24, 19, 1, 27, B.rgb(255, 251, 242))
        fb.fill_rect(8, 32, 32, 1, B.rgb(255, 251, 242))
        U.circle(fb, 15, 25, 3, U.mix(GOLD, WHITE, 0.30))
        U.circle(fb, 33, 40, 2, U.mix(WHITE, CYAN, 0.30))
        U.polygon(fb, [(2, 14), (9, 14), (6, 53), (2, 53)], B.rgb(206, 110, 92))
        U.polygon(fb, [(46, 14), (39, 14), (42, 53), (46, 53)], B.rgb(206, 110, 92))

        fb.fill_rect(0, 74, W, 4, B.rgb(176, 122, 78))
        fb.fill_rect(0, 74, W, 1, B.rgb(198, 146, 102))
        U.vgrad(fb, 0, 78, W, 34, B.rgb(196, 140, 94), B.rgb(150, 100, 60), 7)
        for i in range(3):
            fb.fill_rect(0, 88 + i * 8, W, 1, B.rgb(166, 112, 70))

        rl = self.room_level()
        if rl >= 3:
            fb.fill_rect(136, 58, 22, 8, B.rgb(206, 150, 102))
            fb.fill_rect(145, 66, 4, 26, B.rgb(176, 122, 78))
            fb.fill_rect(136, 92, 22, 4, B.rgb(176, 122, 78))
            U.circle(fb, 147, 82, 4, U.mix(ORANGE, WHITE, 0.25))
        if rl >= 1:
            U.circle(fb, 150, 103, 6, U.mix(PINK, INK, 0.15))
            U.ring(fb, 150, 103, 6, U.mix(PINK, WHITE, 0.25))
            fb.line(150, 97, 156, 91, U.mix(PINK, INK, 0.20))
        if rl >= 2:
            U.round_rect(fb, 130, 34, 26, 20, 2, U.mix(WHITE, CREAM, 0.45),
                         B.rgb(198, 146, 102))
            U.heart(fb, 143, 44, 6, U.mix(PINK, RED, 0.25))

        U.round_rect(fb, 20, 80, 122, 28, 13, B.rgb(120, 78, 48))
        U.round_rect(fb, 24, 82, 114, 23, 11, B.rgb(206, 158, 108))
        U.round_rect(fb, 29, 84, 104, 18, 9, B.rgb(247, 222, 190))
        ART.blit(fb, "prop_bowl", 0, 80)

    def say_bubble(self, fb, key, x, y):
        codes = D.Z[key]
        w = _zh.width(codes) + 8
        bg = U.mix(WHITE, CREAM, 0.55)
        U.round_rect(fb, x, y, w, 20, 5, bg, U.mix(LINE, WHITE, 0.35))
        U.polygon(fb, [(x + 4, y + 19), (x + 10, y + 19), (x + 3, y + 25)], bg)
        _zh.draw(fb, codes, x + 4, y + 2, U.mix(ORANGE_D, INK, 0.25))

    def home_key_val(self):
        return (self.bond, self.fish, self.catheart, self.total_stars(),
                self.bond_mile, self.form()[1])

    def draw_home_chrome(self, fb, now):
        fb.fill(INK)
        self.draw_room(fb, now)
        fi = self.form()[1]
        fb.fill_rect(0, 0, W, 13, U.mix(INK, PANEL, 0.55))
        U.heart(fb, 8, 7, 4, PINK if self.bond > 0 else U.mix(LINE, INK, 0.3))
        draw_bar(fb, 14, 4, 56, 5, self.bond_frac(), PINK)
        self.draw_fish_icon(fb, 74, 1, CYAN)
        small(fb, "%d" % self.fish, 86, 1, WHITE)
        U.heart(fb, 108, 7, 4, RED if self.catheart > 0 else U.mix(LINE, INK, 0.3))
        small(fb, "%d" % self.catheart, 116, 1, WHITE)
        U.star(fb, 130, 7, 4, GOLD)
        small(fb, "%d" % self.total_stars(), 136, 1, WHITE)
        draw_bar(fb, 0, 12, W, 2, self.star_frac(), GOLD,
                 U.mix(INK, LINE, 0.40))

        fb.fill_rect(0, 110, W, 18, U.mix(INK, PANEL, 0.85))
        chips = (("A", "PET1", ORANGE), ("B", "FEED", CYAN),
                 ("C", "GO1", GREEN), ("D", "TU", GOLD))
        for i in range(4):
            k, z, c = chips[i]
            x = 2 + i * 39
            dim = (i == 1 and self.fish <= 0)
            U.round_rect(fb, x, 110, 36, 18, 4,
                         U.mix(INK, PANEL, 0.20) if dim else U.mix(INK, c, 0.18),
                         U.mix(LINE, INK, 0.30) if dim else c)
            small(fb, k, x + 3, 114, U.mix(MUTED, INK, 0.20) if dim else c)
            _zh.draw(fb, D.Z[z], x + 13, 111, MUTED if dim else WHITE)

    def draw_home(self, fb, now):
        k = self.home_key_val()
        if self.home_key != k:
            if self.home_bg is None:
                self.home_buf = bytearray(W * H * 2)
                self.home_bg = framebuf.FrameBuffer(self.home_buf, W, H,
                                                   framebuf.RGB565)
            self.draw_home_chrome(self.home_bg, now)
            self.home_key = k
        fb.blit(self.home_bg, 0, 0)

        fi = self.form()[1]
        name = "cat_%d" % (fi + 1)
        dt_pet = time.ticks_diff(now, self.pet_at)
        dt_eat = time.ticks_diff(now, self.feed_at)
        bob = int(math.sin(now / 640.0) * 1.0)
        squash = 0
        if 0 <= dt_pet < 200:
            squash = 2
        elif 0 <= dt_pet < 320:
            squash = 1
        elif 0 <= dt_eat < 760:
            squash = 1 if ((dt_eat // 130) % 2) else 0
        if not ART.blit(fb, name, 32, 14 + bob + squash):
            U.circle(fb, 80, 74, 26, ORANGE)

        if self.bond < 25 and dt_pet > 4200:
            small(fb, "z z", 112, 26, U.mix(WHITE, INK, 0.35))
        if 0 <= dt_pet < 760:
            self.say_bubble(fb, "MEOW", 100, 24)
        elif 0 <= dt_eat < 900:
            self.say_bubble(fb, "TASTY", 96, 24)

        if 0 <= dt_eat < 520:
            p = dt_eat / 520.0
            fx = 8 + int(58 * p)
            fy = 96 - int(34 * p) - int(math.sin(p * 3.14159) * 6)
            ART.blit(fb, "prop_fish", fx, fy)
        elif 520 <= dt_eat < 1500:
            for i in range(2):
                hy = 50 - int((dt_eat - 520) / 26.0) - i * 10
                if hy > 14:
                    U.heart(fb, 74 + i * 13, hy, 5, GOLD)
        if 0 <= dt_eat < 900:
            small(fb, "+%d" % BOND_FEED, 6, 74 - int(dt_eat / 90.0), GOLD)

        if 0 <= dt_pet < 900:
            for i in range(3):
                hy = 46 - int(dt_pet / 24.0) - i * 9
                if hy > 14:
                    U.heart(fb, 60 + i * 16, hy, 4 + (i % 2),
                            U.mix(PINK, WHITE, 0.25))

        dt_b = time.ticks_diff(now, self.bond_at)
        if 0 <= dt_b < 1500:
            U.round_rect(fb, 12, 18, 136, 86, 8, U.mix(INK, PANEL, 0.10), GOLD)
            U.heart(fb, 26, 30, 3, GOLD)
            U.heart(fb, 134, 30, 3, GOLD)
            _zh.draw(fb, D.Z["BONDUP"], 57, 26, GOLD)
            ART.blit(fb, "cat_head", 20, 48)
            U.heart(fb, 66, 56, 6, PINK)
            _zh.draw(fb, D.Z["CHEART"], 76, 52, WHITE)
            small(fb, "+1", 112, 52, GOLD)
            for i in range(3):
                on = i < self.catheart
                U.heart(fb, 74 + i * 16, 78, 5,
                        PINK if on else U.mix(LINE, INK, 0.35))

        if self.d_at >= 0:
            frac = time.ticks_diff(now, self.d_at) / float(HOLD_EXIT_MS)
            frac = clamp(frac, 0.0, 1.0)
            U.round_rect(fb, 119, 110, 36, 18, 4, U.mix(INK, RED, 0.25), RED)
            fb.fill_rect(120, 125, int(34 * frac), 2, RED)
        self.draw_toast(fb, now)

    # ---------- 关卡 ----------
    def grant_skills(self):
        f = self.form()[1]
        if f >= 3:
            self.shield = 2
            self.revive = 1
        elif f >= 2:
            self.shield = 2
            self.revive = 0
        elif f >= 1:
            self.shield = 1
            self.revive = 0
        else:
            self.shield = 0
            self.revive = 0

    def make_plan(self):
        base = self.level * LEVEL_LEN
        plan = []
        for i in range(base, base + LEVEL_LEN):
            plan.append(i)
        shuffle(plan)
        self.plan = plan

    def begin_level(self, now, demo=0):
        self.q_index = 0
        self.run_correct = 0
        self.streak = 0
        self.wrong_streak = 0
        self.used_heart = 0
        if not demo and self.catheart > 0:
            self.catheart -= 1
            self.used_heart = 1
            self.hearts = HEARTS + 1
            self.save_meta()
        else:
            self.hearts = HEARTS
        self.shield_hit = 0
        self.revive_used = 0
        self.won = 0
        self.earned = 0
        self.new_best = 0
        self.new_form = 0
        self.best_before = self.levels[self.level]
        self.form_before = self.form()[1]
        self.demo = demo
        self.grant_skills()
        self.make_plan()
        self.make_question()
        self.set_state(ST_QUIZ, now)

    def make_question(self):
        if self.q_index >= len(self.plan):
            idx = random.randint(0, N - 1)
        else:
            idx = self.plan[self.q_index]
        self.cur = idx
        self.qtype = 0 if random.random() < 0.6 else 1
        theme = D.WORDS[idx][2]
        same = []
        others = []
        for i in range(N):
            if i == idx:
                continue
            if D.WORDS[i][2] == theme:
                same.append(i)
            else:
                others.append(i)
        pool = same if len(same) >= 2 else same + others
        picks = []
        guard = 0
        while len(picks) < 2 and guard < 400:
            guard += 1
            j = pool[random.randint(0, len(pool) - 1)]
            if j == idx or j in picks:
                continue
            picks.append(j)
        while len(picks) < 2:
            picks.append(random.randint(0, N - 1))
        opts = [idx, picks[0], picks[1]]
        for k in range(2, 0, -1):
            m = random.randint(0, k)
            opts[k], opts[m] = opts[m], opts[k]
        self.opts = (opts[0], opts[1], opts[2])
        self.ans = opts.index(idx)
        self.sel = 1

    def answer(self, pos, now):
        if self.state != ST_QUIZ:
            return
        idx = self.cur
        if pos == self.ans:
            if not self.demo:
                self.answered += 1
                self.correct += 1
                w = self.words[idx]
                m = w & 3
                if m < 3:
                    m += 1
                self.words[idx] = m
                self.sync_form()
            self.run_correct += 1
            self.streak += 1
            self.wrong_streak = 0
            if not self.demo and self.streak > self.best_streak:
                self.best_streak = self.streak
            self.shield_hit = 0
            if not self.demo:
                self.save_words()
                self.save_meta()
            sfx("right", 900)
            self.set_state(ST_FEED, now)
        else:
            if not self.demo:
                self.answered += 1
                w = self.words[idx]
                m = w & 3
                if m > 0:
                    m -= 1
                self.words[idx] = m | 4
            if self.shield > 0:
                self.shield -= 1
                self.shield_hit = 1
                sfx("tech", 700)
                self.set_state(ST_WRONG, now)
            else:
                self.streak = 0
                self.wrong_streak += 1
                self.hearts -= 1
                sfx("wrong", 700)
                if self.wrong_streak % 3 == 0:
                    self.set_state(ST_STINK, now)
                else:
                    self.set_state(ST_WRONG, now)
            if not self.demo:
                self.save_words()
                self.save_meta()
        if not self.demo:
            self.voice_idx = idx
            self.voice_at = now + 150

    def advance(self, now):
        if self.hearts <= 0:
            if self.revive > 0:
                self.revive -= 1
                self.revive_used = 1
                self.hearts = HEARTS
                sfx("tech", 200)
                self.set_state(ST_REVIVE, now)
                return
            self.finish_level(0, now)
            return
        self.q_index += 1
        if self.q_index >= LEVEL_LEN:
            self.finish_level(1, now)
            return
        self.shield_hit = 0
        self.make_question()
        self.set_state(ST_QUIZ, now)

    def finish_level(self, won, now):
        self.won = 1 if won else 0
        self.earned = 0
        self.new_best = 0
        self.new_form = 0
        self.best_before = self.levels[self.level]

        if won:
            if self.run_correct >= LEVEL_LEN and not self.revive_used:
                self.earned = 3
            elif self.run_correct >= LEVEL_LEN - 1:
                self.earned = 2
            else:
                self.earned = 1
            if self.earned > self.levels[self.level]:
                self.levels[self.level] = self.earned
                self.map_dirty = 1
                self.new_best = 1
        if self.form()[1] > self.form_before:
            self.new_form = 1

        self.fish_gain = (2 + self.earned) if won else 1
        if not self.demo:
            self.fish = clamp(self.fish + self.fish_gain, 0, 999)

        if not self.demo:
            self.save_words()
            self.save_meta()
            self.save_levels()

        if self.new_form:
            sfx("tech", 260)
        elif won:
            sfx("right", 260)
        else:
            sfx("wrong", 260)
        self.set_state(ST_CLEAR, now)
    # ---------- 地图 ----------
    def node_pos(self, i):
        row = i // 4
        col = i % 4
        if row % 2:
            col = 3 - col
        return 22 + col * 40, 31 + row * 31

    def build_map_bg(self):
        h = 92
        buf = bytearray(W * h * 2)
        fbf = framebuf.FrameBuffer(buf, W, h, framebuf.RGB565)
        fbf.fill(INK)
        U.vgrad(fbf, 0, 0, W, h, U.mix(INK, ORANGE, 0.05), INK, 6)
        for i in range(LEVELS - 1):
            x1, y1 = self.node_pos(i)
            x2, y2 = self.node_pos(i + 1)
            y1 -= 18
            y2 -= 18
            c = GOLD if self.levels[i] > 0 else U.mix(LINE, INK, 0.35)
            fbf.line(x1, y1, x2, y2, c)
            fbf.line(x1, y1 + 1, x2, y2 + 1, c)
        for i in range(LEVELS):
            x, y = self.node_pos(i)
            y -= 18
            locked = not self.unlocked(i)
            cleared = self.levels[i] > 0
            if locked:
                fill = U.mix(PANEL, INK, 0.35)
                border = U.mix(LINE, INK, 0.35)
            elif cleared:
                fill = U.mix(PANEL, GOLD, 0.18)
                border = GOLD
            else:
                fill = PANEL2
                border = ORANGE
            U.circle(fbf, x, y, 9, fill)
            U.ring(fbf, x, y, 9, border)
            if locked:
                draw_lock(fbf, x, y, U.mix(MUTED, INK, 0.35))
            else:
                s = "%d" % (i + 1)
                tw = U.pwidth(_fp10, s)
                U.ptext(fbf, _fp10, s, x - tw // 2, y - 6,
                        U.mix(WHITE, MUTED, 0.15))
            for j in range(3):
                on = self.levels[i] > j
                U.star(fbf, x - 8 + j * 8, y + 12, 3,
                       GOLD if on else U.mix(LINE, INK, 0.35))
        self.map_buf = buf
        self.map_bg = fbf
        self.map_dirty = 0

    def draw_map(self, fb, now):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 24, U.mix(INK, ORANGE, 0.10), INK, 6)
        fb.fill_rect(0, 0, W, 17, U.mix(INK, PANEL, 0.55))
        fi = self.form()[1]
        _zh.draw(fb, D.Z["F%d" % fi], 3, 0, GOLD)
        _zh.draw(fb, D.Z["MAP"], 48, 0, WHITE)
        fb.fill_rect(40, 3, 1, 12, LINE)
        U.star(fb, 108, 8, 4, GOLD)
        U.ptext(fb, _fp10, "%d" % self.total_stars(), 117, 0, WHITE)

        t = self.total_stars()
        if fi < 3:
            lo = FORM_STAR[fi]
            hi = FORM_STAR[fi + 1]
            frac = (t - lo) / float(hi - lo)
        else:
            frac = 1.0
        frac = clamp(frac, 0.0, 1.0)
        draw_bar(fb, 0, 16, W, 2, frac, GOLD, U.mix(INK, LINE, 0.45))

        if self.map_dirty or self.map_bg is None:
            self.build_map_bg()
        fb.blit(self.map_bg, 0, 18)
        x, y = self.node_pos(self.level)
        rr = 12 + int(math.sin(now / 240.0) * 1.5)
        U.ring(fb, x, y, rr, U.mix(ORANGE, WHITE, 0.25))

        fb.fill_rect(0, 110, W, 18, U.mix(INK, PANEL, 0.55))
        small(fb, "LV%d" % (self.level + 1), 2, 113, ORANGE)
        if not self.unlocked(self.level):
            _zh.draw(fb, D.Z["LOCK"], 29, 111, U.mix(MUTED, INK, 0.15))
        else:
            theme = D.WORDS[self.level * LEVEL_LEN][2]
            _zh.draw(fb, D.Z["TH%d" % theme], 29, 111, WHITE)
            for j in range(3):
                U.star(fb, 97 + j * 8, 119, 3,
                       GOLD if j < self.levels[self.level]
                       else U.mix(LINE, INK, 0.35))
        U.round_rect(fb, 118, 110, 40, 17, 5, U.mix(INK, GREEN, 0.22), GREEN)
        small(fb, "C", 122, 113, GREEN)
        small(fb, "GO", 132, 113, WHITE)
        self.draw_toast(fb, now)

    def draw_toast(self, fb, now):
        if self.msg is None:
            return
        dt = time.ticks_diff(now, self.msg_at)
        if dt < 0 or dt > self.msg_len:
            return
        codes = D.Z[self.msg]
        w = _zh.width(codes) + 12
        U.round_rect(fb, (W - w) // 2, 84, w, 18, 6,
                     U.mix(INK, PANEL, 0.30), GOLD)
        _zh.draw(fb, codes, (W - _zh.width(codes)) // 2, 85, GOLD)

    # ---------- 答题 ----------
    def draw_quiz(self, fb, now, mark=0):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, 19, U.mix(INK, ORANGE, 0.12), INK, 5)
        small(fb, "LV%d" % (self.level + 1), 3, 0, ORANGE)
        for i in range(max(HEARTS, self.hearts)):
            U.heart(fb, 40 + i * 10, 8, 4,
                    PINK if i < self.hearts else U.mix(RED, INK, 0.22))
        if self.shield > 0:
            draw_shield(fb, 92, 8, 5, CYAN)
            small(fb, "x%d" % self.shield, 99, 1, CYAN)
        if self.streak > 0:
            small(fb, "x%d" % self.streak, 136, 0, GOLD)
        frac = self.q_index / float(LEVEL_LEN)
        draw_bar(fb, 0, 16, W, 2, frac, ORANGE, U.mix(INK, LINE, 0.45))

        if self.qtype == 0:
            zc(fb, GZS[self.cur], 19, WHITE, 2)
        else:
            word_c(fb, ENS[self.cur], 4, 152, 22, WHITE)

        for i in range(3):
            y = 51 + i * 24
            sel = i == self.sel
            k = self.opts[i]
            if mark:
                if i == self.ans:
                    border = GREEN
                    fill = U.mix(PANEL, GREEN, 0.22)
                elif sel:
                    border = RED
                    fill = U.mix(PANEL, RED, 0.28)
                else:
                    border = None
                    fill = PANEL
            elif sel:
                border = ORANGE
                fill = U.mix(PANEL, ORANGE, 0.20)
            else:
                border = None
                fill = PANEL
            U.round_rect(fb, 4, y, 152, 22, 6, fill, border)
            bc = U.mix(PANEL2, LINE, 0.45)
            if mark and i == self.ans:
                bc = GREEN
            elif sel:
                bc = ORANGE
            U.circle(fb, 14, y + 11, 7, bc)
            small(fb, "ABC"[i], 10, y + 3, INK if (sel or (mark and i == self.ans)) else WHITE)
            if self.qtype == 0:
                word_c(fb, ENS[k], 26, 110, y + 2, WHITE)
            else:
                codes = GZS[k]
                _zh.draw(fb, codes, 26 + (110 - _zh.width(codes)) // 2, y + 3, WHITE)
            if mark and i == self.ans:
                U.circle(fb, 148, y + 11, 5, GREEN)
                fb.line(145, y + 11, 147, y + 13, INK)
                fb.line(147, y + 13, 151, y + 8, INK)
            elif mark and sel:
                U.circle(fb, 148, y + 11, 5, RED)
                fb.line(145, y + 8, 151, y + 14, INK)
                fb.line(151, y + 8, 145, y + 14, INK)

        for i in range(LEVEL_LEN):
            if i < self.q_index:
                c = U.mix(ORANGE, INK, 0.20)
            elif i == self.q_index:
                c = U.mix(ORANGE, WHITE, 0.55)
            else:
                c = U.mix(LINE, INK, 0.45)
            fb.fill_rect(4 + i * 15, 124, 13, 3, c)

    # ---------- 反馈 ----------
    def draw_feed(self, fb, now, dt):
        if dt < 320:
            self.draw_quiz(fb, now, 1)
            return
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, H, U.mix(INK, GREEN, 0.16), INK, 12)
        if self.streak >= 2:
            U.round_rect(fb, 114, 4, 42, 17, 6, U.mix(INK, GOLD, 0.28), GOLD)
            small(fb, "x%d" % self.streak, 126, 5, GOLD)
        else:
            small(fb, "+1", 126, 5, GOLD)
        if not ART.blit(fb, "cat_head64", 18, 24):
            U.circle(fb, 50, 58, 28, ORANGE)
        p = (dt - 320) / 640.0
        if p < 1.0:
            fx = 128 - int(52 * p)
            fy = 92 - int(34 * p) - int(math.sin(p * 3.14159) * 10)
            ART.blit(fb, "prop_fish", fx, fy)
        if dt > 900:
            for i in range(5):
                ang = now / 300.0 + i * 1.25
                sx = 50 + int(math.cos(ang) * (30 + i * 2))
                sy = 58 + int(math.sin(ang) * (24 + i * 2))
                U.star(fb, sx, sy, 2, U.mix(GOLD, WHITE, 0.20))
        if dt > 680:
            small(fb, "+1", 94, 30, GOLD)
        word_c(fb, ENS[self.cur], 4, 78, 94, WHITE)
        _zh.draw(fb, GZS[self.cur], 86, 96, GREEN)
        small(fb, "GOOD", 4, 4, GREEN)

    def draw_wrong(self, fb, now, dt):
        if dt < 480:
            self.draw_quiz(fb, now, 2)
            return
        fb.fill(INK)
        if self.shield_hit:
            U.vgrad(fb, 0, 0, W, H, U.mix(INK, CYAN, 0.18), INK, 12)
            _zh.draw(fb, D.Z["SHIELD"], 4, 0, CYAN)
        else:
            U.vgrad(fb, 0, 0, W, H, U.mix(INK, RED, 0.14), INK, 12)
            small(fb, "OOPS", 4, 0, RED)
        ox = int(math.sin(dt / 55.0) * 3)
        if not ART.blit(fb, "cat_head64", 6 + ox, 24):
            U.circle(fb, 38 + ox, 58, 28, ORANGE)
        small(fb, "ANSWER", 78, 4, MUTED)
        word_c(fb, ENS[self.cur], 76, 80, 20, GREEN)
        _zh.draw(fb, GZS[self.cur], 78, 44, GREEN)
        if self.shield_hit:
            draw_shield(fb, 112, 76, 9, CYAN)
            _zh.draw(fb, D.Z["COMBO_KEEP"], 78, 92, GREEN)
        else:
            for i in range(HEARTS):
                U.heart(fb, 80 + i * 12, 102, 4,
                        PINK if i < self.hearts else U.mix(RED, INK, 0.22))
            small(fb, "-1", 138, 4, RED)


    def draw_stink(self, fb, now, dt):
        if dt < 420:
            self.draw_quiz(fb, now, 2)
            return
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, H, U.mix(INK, B.rgb(132, 150, 96), 0.16), INK, 12)
        _zh.draw(fb, D.Z["STINK"], 4, 0, U.mix(GREEN, MUTED, 0.25))
        ox = int(math.sin(dt / 80.0) * 3)
        if not ART.blit(fb, "cat_head64", 16 + ox, 22):
            U.circle(fb, 48 + ox, 56, 28, ORANGE)
        ART.blit(fb, "prop_poop", 102, 44)
        for i in range(3):
            age = (dt + i * 260) % 780
            wx = 106 + i * 9 + int(math.sin(age / 120.0) * 3)
            wy = 40 - int(age / 34.0)
            if wy > 2:
                U.circle(fb, wx, wy, 2, U.mix(GREEN, MUTED, 0.55))
        _zh.draw(fb, D.Z["STINK3"], 4, 94, U.mix(GREEN, MUTED, 0.40))
        for i in range(HEARTS):
            U.heart(fb, 84 + i * 12, 102, 4,
                    PINK if i < self.hearts else U.mix(RED, INK, 0.22))

    def draw_revive(self, fb, now, dt):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, H, U.mix(INK, CYAN, 0.24), INK, 10)
        zc(fb, D.Z["REVIVE"], 2, GOLD, 2)
        U.burst(fb, 80, 66, 22, 62, U.mix(GOLD, INK, 0.35))
        if not ART.blit(fb, "cat_head64", 48, 34):
            U.circle(fb, 80, 66, 30, ORANGE)
        for i in range(HEARTS):
            on = dt > 300 + i * 180
            U.heart(fb, 52 + i * 16, 99, 5,
                    PINK if on else U.mix(LINE, INK, 0.25))
        _zh.draw(fb, D.Z["FULLHP"], 48, 107, GOLD)
    # ---------- 结算 ----------
    def draw_clear(self, fb, now, dt):
        if self.new_form and dt < 2800:
            fb.fill(INK)
            U.vgrad(fb, 0, 0, W, H, U.mix(INK, GOLD, 0.24), INK, 10)
            U.burst(fb, 80, 62, 18, 68, U.mix(GOLD, INK, 0.35))
            zt(fb, "FORMUP", 4, 0, GOLD)
            name, fi = self.form()
            if not ART.blit(fb, name, 32, 12):
                U.circle(fb, 80, 62, 34, ORANGE)
            for i in range(8):
                ang = now / 420.0 + i * 0.785
                sx = 80 + int(math.cos(ang) * 62)
                sy = 62 + int(math.sin(ang) * 46)
                U.star(fb, sx, sy, 3, U.mix(GOLD, WHITE, 0.25))
            U.sparkles(fb, dt, U.mix(GOLD, WHITE, 0.30))
            _zh.draw(fb, D.Z["F%d" % fi], 124, 0, GOLD)
            return

        fb.fill(INK)
        if self.won:
            U.vgrad(fb, 0, 0, W, H, U.mix(INK, GOLD, 0.16), INK, 10)
            zc(fb, D.Z["CLEAR"], 2, GOLD, 2)
        else:
            U.vgrad(fb, 0, 0, W, H, U.mix(INK, RED, 0.16), INK, 10)
            zc(fb, D.Z["FAIL"], 2, RED, 2)

        if self.won:
            for i in range(3):
                on = i < self.earned
                delay = i * 170
                r = 8
                if on and dt > delay and dt < delay + 260:
                    p = (dt - delay) / 260.0
                    r = 7 + int(5 * math.sin(p * 3.14159))
                U.star(fb, 52 + i * 28, 45, r,
                       GOLD if on else U.mix(LINE, INK, 0.35))
        else:
            U.heart(fb, 80, 45, 10, U.mix(RED, INK, 0.15))
            fb.line(75, 41, 85, 49, INK)
            fb.line(85, 41, 75, 49, INK)

        sc = self.run_correct - self.revive_used
        if sc < 0:
            sc = 0
        s = "%d/%d" % (sc, LEVEL_LEN)
        tw = U.pwidth(_fp10, s)
        U.ptext(fb, _fp10, s, (W - tw) // 2, 58, WHITE)

        if self.new_best:
            U.round_rect(fb, 44, 72, 72, 17, 6,
                         U.mix(INK, GOLD, 0.30), GOLD)
            zt(fb, "BEST", 56, 72, GOLD)

        self.draw_fish_icon(fb, 66, 91, CYAN)
        small(fb, "+%d" % self.fish_gain, 79, 90, CYAN)

        if not ART.blit(fb, "cat_head", 6, 70):
            U.circle(fb, 22, 86, 16, ORANGE)

        U.round_rect(fb, 4, 104, 98, 22, 6, GREEN)
        small(fb, "C", 9, 107, INK)
        if self.won:
            if self.level + 1 < LEVELS:
                _zh.draw(fb, D.Z["NEXT"], 21, 107, INK)
            else:
                _zh.draw(fb, D.Z["ALLDONE"], 21, 107, INK)
        else:
            _zh.draw(fb, D.Z["RETRY"], 21, 107, INK)
        U.round_rect(fb, 106, 104, 50, 22, 6, PANEL, LINE)
        small(fb, "D", 111, 107, WHITE)
        _zh.draw(fb, D.Z["MAP"], 123, 107, MUTED)

    # ---------- 图鉴 ----------
    def draw_dex_home(self, fb):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, H, U.mix(INK, ORANGE, 0.12), INK, 6)
        zt(fb, "DEX", 4, 0, ORANGE)
        small(fb, "%d/%d" % (self.dex_total(), N), 42, 1, MUTED)
        medals = 0
        for t in range(6):
            tot, got = self.theme_stat(t)
            if got == tot:
                medals += 1
        U.star(fb, 116, 7, 4, GOLD)
        small(fb, "%d/6" % medals, 124, 1, GOLD)
        got_form = self.form_floor
        if self.natural_form() > got_form:
            got_form = self.natural_form()
        y = 16
        if self.dex_sel == 0:
            U.round_rect(fb, 2, y, 156, 16, 4, U.mix(PANEL, ORANGE, 0.22), ORANGE)
        _zh.draw(fb, D.Z["FORMS"], 6, y, WHITE if self.dex_sel == 0 else MUTED)
        small(fb, "%d/4" % (got_form + 1), 118, y + 4,
              GOLD if got_form >= 3 else WHITE)
        U.circle(fb, 150, y + 8, 3, GOLD if got_form >= 3 else U.mix(LINE, INK, 0.3))
        for t in range(6):
            row = t // 2
            col = t % 2
            x = 2 + col * 79
            cy = 34 + row * 30
            sel = self.dex_sel == t + 1
            if sel:
                U.round_rect(fb, x, cy, 75, 29, 4, U.mix(PANEL, ORANGE, 0.22), ORANGE)
            else:
                U.round_rect(fb, x, cy, 75, 29, 4, U.mix(PANEL, INK, 0.35))
            _zh.draw(fb, D.Z["TH%d" % t], x + 4, cy + 2, WHITE if sel else MUTED)
            tot, got = self.theme_stat(t)
            frac = got / float(tot) if tot else 0.0
            draw_bar(fb, x + 4, cy + 21, 67, 3, frac,
                     GOLD if got == tot else U.mix(ORANGE, WHITE, 0.20),
                     U.mix(LINE, INK, 0.35))

    def draw_dex_theme(self, fb):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, H, U.mix(INK, ORANGE, 0.10), INK, 6)
        t = self.dex_theme
        _zh.draw(fb, D.Z["TH%d" % t], 4, 1, ORANGE)
        tot, got = self.theme_stat(t)
        small(fb, "%d/%d" % (got, tot), 72, 2, MUTED)
        idx = THEME_IDX[t]
        pages = (len(idx) + 4) // 5
        small(fb, "%d/%d" % (self.dex_page + 1, pages), 136, 2, MUTED)
        start = self.dex_page * 5
        for k in range(5):
            pos = start + k
            if pos >= len(idx):
                break
            i = idx[pos]
            y = 18 + k * 21
            U.round_rect(fb, 2, y - 1, 156, 19, 4, U.mix(PANEL, INK, 0.15))
            U.ptext(fb, _fp10, ENS[i], 6, y + 1, WHITE)
            _zh.draw(fb, GZS[i], 74, y + 2, MUTED)
            m = self.words[i] & 3
            for d in range(3):
                U.circle(fb, 118 + d * 8, y + 9, 3,
                         GOLD if d < m else U.mix(LINE, INK, 0.3))
            if self.words[i] & 4:
                U.circle(fb, 150, y + 9, 5, U.mix(RED, INK, 0.2))
                small(fb, "!", 146, y + 2, WHITE)

    def draw_dex_form(self, fb):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, H, U.mix(INK, ORANGE, 0.12), INK, 8)
        i = self.dex_form
        _zh.draw(fb, D.Z["FORMS"], 4, 0, ORANGE)
        small(fb, "%d/4" % (i + 1), 132, 1, MUTED)
        name = "cat_%d" % (i + 1)
        if not ART.blit(fb, name, 32, 16):
            U.circle(fb, 80, 62, 34, ORANGE)
        unlocked = self.form_floor >= i or self.natural_form() >= i
        _zh.draw(fb, D.Z["F%d" % i], 6, 112, GOLD if unlocked else MUTED)
        if unlocked:
            skill = ("4 HEARTS", "SHIELD 1", "SHIELD 2", "SHIELD+REVIVE")[i]
            small(fb, skill, 50, 116, CYAN)
        else:
            need = FORM_STAR[i] - self.total_stars()
            if need < 0:
                need = 0
            small(fb, "NEED %d" % need, 50, 116, MUTED)

    def draw_dex(self, fb, now, dt):
        if self.dex_sub == 0:
            self.draw_dex_home(fb)
        elif self.dex_sub == 1:
            self.draw_dex_theme(fb)
        else:
            self.draw_dex_form(fb)

    # ---------- 调试 ----------
    def dbg_value(self, key):
        if key == "form":
            return "F%d" % self.form()[1]
        if key == "sfx":
            return SOUNDS[self.sfx_idx]
        if key == "mastery":
            return str(self.total_stars())
        if key == "act_wipe":
            if time.ticks_diff(time.ticks_ms(), self.wipe_at) < 4000:
                return "C AGAIN"
            return "C x2"
        if key == "back" or key.startswith("act_"):
            return ""
        return str(getattr(self, key))

    def dbg_adjust(self, now, sign=1):
        key, label, step = DBG_ROWS[self.debug_sel]
        if key == "back":
            if sign > 0:
                self.save_meta()
                self.save_words()
                self.save_levels()
            self.form_ov = -1
            self.demo = 0
            self.set_state(ST_MAP, now)
            return
        if key.startswith("act_"):
            if sign > 0:
                self.dbg_run(key, now)
            return
        if key == "mastery":
            return
        if key == "form":
            cur = self.form()[1]
            if sign > 0:
                self.form_ov = (cur + 1) % 4
            else:
                self.form_ov = (cur + 3) % 4
            return
        if key == "sfx":
            self.sfx_idx = (self.sfx_idx + (1 if sign > 0 else -1)) % len(SOUNDS)
            sfx(SOUNDS[self.sfx_idx], 0)
            return
        if sign < 0:
            setattr(self, key, getattr(self, key) - step)
        else:
            setattr(self, key, getattr(self, key) + step)
        self.dbg_clamp()

    def dbg_run(self, key, now):
        self.demo = 0
        self.form_ov = -1
        if key == "act_home":
            self.set_state(ST_HOME, now)
            return
        if key == "act_pet":
            self.pet_at = now
            self.bond = clamp(self.bond + BOND_PET, 0, BOND_MAX - 1)
            self.set_state(ST_HOME, now)
            sfx("tech", 0)
            return
        if key == "act_fish":
            self.fish = clamp(self.fish + 1, 0, 999)
            return
        if key == "act_catheart":
            self.catheart = clamp(self.catheart + 1, 0, CHEART_MAX)
            return
        if key == "act_bondfull":
            self.bond = BOND_MAX
            self.bond_cat(now)
            self.set_state(ST_HOME, now)
            return
        if key == "act_room":
            self.bond_mile = (self.bond_mile + 1) % 4
            self.set_state(ST_HOME, now)
            return
        if key == "act_map":
            self.set_state(ST_MAP, now)
            return
        if key == "act_quiz_cn" or key == "act_quiz_en":
            self.begin_level(now, demo=1)
            self.qtype = 0 if key == "act_quiz_cn" else 1
            return
        if not self.plan:
            self.begin_level(now, demo=1)
        if key == "act_voice":
            play_word(self.cur)
            return
        if key == "act_feed":
            self.run_correct = 8
            self.q_index = 2
            self.demo = 1
            self.set_state(ST_FEED, now)
            sfx("right", 0)
        elif key == "act_shield":
            self.shield = 1
            self.shield_hit = 1
            self.hearts = HEARTS
            self.demo = 1
            self.set_state(ST_WRONG, now)
            sfx("tech", 0)
        elif key == "act_wrong":
            self.shield = 0
            self.shield_hit = 0
            if self.hearts > 1:
                self.hearts -= 1
            self.demo = 1
            self.set_state(ST_WRONG, now)
            sfx("wrong", 0)
        elif key == "act_stink":
            self.shield = 0
            self.shield_hit = 0
            if self.hearts > 1:
                self.hearts -= 1
            self.demo = 1
            self.set_state(ST_STINK, now)
            sfx("wrong", 0)
        elif key == "act_clear1" or key == "act_clear2" or key == "act_clear3":
            self.won = 1
            self.earned = int(key[-1])
            self.run_correct = (7, 9, 10)[self.earned - 1]
            self.revive_used = 0
            self.new_best = 1
            self.new_form = 0
            self.form_before = self.form()[1]
            self.demo = 1
            self.set_state(ST_CLEAR, now)
            sfx("right", 0)
        elif key == "act_fail":
            self.won = 0
            self.earned = 0
            self.run_correct = 5
            self.revive_used = 0
            self.new_best = 0
            self.new_form = 0
            self.demo = 1
            self.set_state(ST_CLEAR, now)
            sfx("wrong", 0)
        elif key == "act_form":
            self.form_ov = (self.form()[1] + 1) % 4
            self.won = 1
            self.earned = 3
            self.run_correct = 10
            self.new_best = 1
            self.new_form = 1
            self.demo = 1
            self.set_state(ST_CLEAR, now)
            sfx("tech", 0)
        elif key == "act_revive":
            self.hearts = HEARTS
            self.revive_used = 1
            self.demo = 1
            self.set_state(ST_REVIVE, now)
            sfx("tech", 0)
        elif key == "act_dex":
            self.dex_sub = 0
            self.dex_sel = 0
            self.set_state(ST_DEX, now)
        elif key == "act_dex_theme":
            self.dex_sub = 1
            self.dex_page = 0
            self.set_state(ST_DEX, now)
        elif key == "act_dex_form":
            self.dex_sub = 2
            self.set_state(ST_DEX, now)
        elif key == "act_wipe":
            if time.ticks_diff(now, self.wipe_at) < 4000:
                self.answered = 0
                self.correct = 0
                self.best_streak = 0
                self.level = 0
                self.form_floor = 0
                self.ver = 4
                self.words = bytearray(N)
                self.levels = bytearray(LEVELS)
                self.form_ov = -1
                self.map_dirty = 1
                self.wipe_at = -9999
                self.save_meta()
                self.save_words()
                self.save_levels()
            else:
                self.wipe_at = now

    def dbg_clamp(self):
        self.answered = clamp(self.answered, 0, 99999)
        self.correct = clamp(self.correct, 0, 99999)
        self.best_streak = clamp(self.best_streak, 0, 99)
        self.bond = clamp(self.bond, 0, BOND_MAX - 1)
        self.fish = clamp(self.fish, 0, 999)
        self.catheart = clamp(self.catheart, 0, CHEART_MAX)

    def draw_debug(self, fb, now, dt):
        fb.fill(INK)
        U.vgrad(fb, 0, 0, W, H, U.mix(INK, GREEN, 0.08), INK, 6)
        fb.fill_rect(0, 0, W, 14, U.mix(PANEL, INK, 0.15))
        small(fb, "DEBUG", 4, 0, GREEN)
        small(fb, "A/B C+ D-", 84, 0, MUTED)
        top = 0
        if self.debug_sel > 5:
            top = self.debug_sel - 5
        for i in range(6):
            idx = top + i
            if idx >= len(DBG_ROWS):
                break
            key, label, step = DBG_ROWS[idx]
            y = 15 + i * 16
            sel = idx == self.debug_sel
            if sel:
                U.round_rect(fb, 2, y, 156, 15, 4, U.mix(PANEL, GREEN, 0.22), GREEN)
            small(fb, label, 8, y, WHITE if sel else MUTED)
            small(fb, self.dbg_value(key), 104, y, GREEN if sel else WHITE)
        fb.fill_rect(0, 113, W, 15, U.mix(INK, PANEL, 0.6))
        small(fb, "A+B 2s = SAVE/OUT", 8, 114, MUTED)

    # ---------- 主循环 ----------
    def draw(self, fb, now):
        if self.state == ST_HOME:
            self.draw_home(fb, now)
        elif self.state == ST_MAP:
            self.draw_map(fb, now)
        elif self.state == ST_QUIZ:
            self.draw_quiz(fb, now, 0)
        elif self.state == ST_FEED:
            self.draw_feed(fb, now, time.ticks_diff(now, self.state_at))
        elif self.state == ST_WRONG:
            self.draw_wrong(fb, now, time.ticks_diff(now, self.state_at))
        elif self.state == ST_STINK:
            self.draw_stink(fb, now, time.ticks_diff(now, self.state_at))
        elif self.state == ST_REVIVE:
            self.draw_revive(fb, now, time.ticks_diff(now, self.state_at))
        elif self.state == ST_CLEAR:
            self.draw_clear(fb, now, time.ticks_diff(now, self.state_at))
        elif self.state == ST_DEX:
            self.draw_dex(fb, now, time.ticks_diff(now, self.state_at))
        elif self.state == ST_DEBUG:
            self.draw_debug(fb, now, time.ticks_diff(now, self.state_at))
        else:
            self.draw_map(fb, now)
        if self.hold_ad >= 0:
            limit = 2000.0 if self.state == ST_DEBUG else float(HOLD_DEBUG_MS)
            frac = time.ticks_diff(now, self.hold_ad) / limit
            if frac > 1.0:
                frac = 1.0
            fb.fill_rect(0, 123, W, 5, U.mix(INK, PANEL, 0.85))
            fb.fill_rect(0, 123, int(W * frac), 5, GREEN)

    def check_repeat(self, now):
        if self.keys is None or self.state != ST_DEBUG:
            self.rep_key = None
            return None
        if self.keys.held("A") and self.keys.held("B"):
            self.rep_key = None
            return None
        for k in ("A", "B"):
            if self.keys.held(k):
                if self.rep_key != k:
                    self.rep_key = k
                    self.rep_at = now + 380
                elif time.ticks_diff(now, self.rep_at) >= 0:
                    self.rep_at = now + 130
                    return k
                return None
        self.rep_key = None
        return None

    def check_hold(self, now):
        if self.keys is None:
            return
        if time.ticks_diff(now, self.hold_until) < 0:
            return
        if self.state == ST_DEBUG:
            if self.keys.held("A") and self.keys.held("B"):
                if self.hold_ad < 0:
                    self.hold_ad = now
                elif time.ticks_diff(now, self.hold_ad) >= HOLD_DEBUG_MS:
                    self.hold_ad = -1
                    self.hold_until = now + 1200
                    self.save_meta()
                    self.save_words()
                    self.save_levels()
                    self.form_ov = -1
                    self.demo = 0
                    self.set_state(ST_MAP, now)
                    sfx("right", 0)
            else:
                self.hold_ad = -1
            return
        if BRAND.DEBUG and self.keys.held("A") and self.keys.held("B"):
            if self.hold_ad < 0:
                self.hold_ad = now
            elif time.ticks_diff(now, self.hold_ad) >= HOLD_DEBUG_MS:
                self.hold_ad = -1
                self.hold_until = now + 1200
                self.debug_sel = 0
                self.demo = 0
                self.form_ov = -1
                self.set_state(ST_DEBUG, now)
                sfx("tech", 0)
        else:
            self.hold_ad = -1

    def on_key(self, key, now):
        if self.state == ST_HOME:
            if key == "A":
                if self.pet_cat(now):
                    sfx("tech", 0)
            elif key == "B":
                self.feed_cat(now)
            elif key == "C":
                self.map_dirty = 1
                self.set_state(ST_MAP, now)
                sfx("tech", 0)
            elif key == "D":
                self.d_at = now
        elif self.state == ST_MAP:
            if key == "A":
                self.level = (self.level + LEVELS - 1) % LEVELS
            elif key == "B":
                self.level = (self.level + 1) % LEVELS
            elif key == "C":
                if self.unlocked(self.level):
                    self.begin_level(now)
                else:
                    self.say("LOCK", now, 1200)
                    sfx("wrong", 0)
            elif key == "D":
                self.set_state(ST_HOME, now)
                sfx("tech", 0)
        elif self.state == ST_QUIZ:
            if key == "A":
                self.sel = (self.sel + 2) % 3
            elif key == "B":
                self.sel = (self.sel + 1) % 3
            elif key == "C":
                self.answer(self.sel, now)
            elif key == "D":
                self.save_meta()
                self.save_words()
                self.set_state(ST_MAP, now)
        elif self.state == ST_FEED or self.state == ST_WRONG or self.state == ST_STINK or self.state == ST_REVIVE:
            if key == "C" and time.ticks_diff(now, self.state_at) > 500:
                if self.demo:
                    self.demo = 0
                    self.set_state(ST_DEBUG, now)
                else:
                    self.advance(now)
        elif self.state == ST_CLEAR:
            if self.demo:
                if key == "C" or key == "D":
                    self.form_ov = -1
                    self.demo = 0
                    self.set_state(ST_DEBUG, now)
                return True
            if key == "D":
                self.set_state(ST_MAP, now)
            elif key == "C":
                if self.won:
                    if self.level + 1 < LEVELS:
                        self.level += 1
                    self.set_state(ST_MAP, now)
                else:
                    self.begin_level(now)
        elif self.state == ST_DEX:
            if self.dex_sub == 0:
                if key == "A":
                    self.dex_sel = (self.dex_sel + 6) % 7
                elif key == "B":
                    self.dex_sel = (self.dex_sel + 1) % 7
                elif key == "C":
                    sfx("tech", 0)
                    if self.dex_sel == 0:
                        self.dex_form = self.form()[1]
                        self.dex_sub = 2
                    else:
                        self.dex_theme = self.dex_sel - 1
                        self.dex_sub = 1
                        self.dex_page = 0
                elif key == "D":
                    self.set_state(ST_HOME, now)
            elif self.dex_sub == 1:
                pages = (len(THEME_IDX[self.dex_theme]) + 4) // 5
                if key == "A":
                    self.dex_page = (self.dex_page - 1) % pages
                elif key == "B":
                    self.dex_page = (self.dex_page + 1) % pages
                elif key == "C" or key == "D":
                    self.dex_sub = 0
            else:
                if key == "A":
                    self.dex_form = (self.dex_form + 3) % 4
                elif key == "B":
                    self.dex_form = (self.dex_form + 1) % 4
                elif key == "C" or key == "D":
                    self.dex_sub = 0
        elif self.state == ST_DEBUG:
            if key == "A":
                self.debug_sel = (self.debug_sel + len(DBG_ROWS) - 1) % len(DBG_ROWS)
            elif key == "B":
                self.debug_sel = (self.debug_sel + 1) % len(DBG_ROWS)
            elif key == "C":
                self.dbg_adjust(now, 1)
            elif key == "D":
                self.dbg_adjust(now, -1)
        return True

    def auto(self, now):
        dt = time.ticks_diff(now, self.state_at)
        if self.state == ST_HOME and self.d_at >= 0:
            if self.keys is None or not self.keys.held("D"):
                self.d_at = -1
                self.dex_sub = 0
                self.dex_sel = 0
                self.set_state(ST_DEX, now)
                sfx("tech", 0)
            elif time.ticks_diff(now, self.d_at) >= HOLD_EXIT_MS:
                self.d_at = -1
                self.exit_now = 1
            return
        if self.state == ST_FEED and dt >= FEED_MS:
            if self.demo:
                self.demo = 0
                self.set_state(ST_DEBUG, now)
            else:
                self.advance(now)
        elif self.state == ST_WRONG and dt >= WRONG_MS:
            if self.demo:
                self.demo = 0
                self.set_state(ST_DEBUG, now)
            else:
                self.advance(now)
        elif self.state == ST_STINK and dt >= STINK_MS:
            if self.demo:
                self.demo = 0
                self.set_state(ST_DEBUG, now)
            else:
                self.advance(now)
        elif self.state == ST_REVIVE and dt >= REVIVE_MS:
            if self.demo:
                self.demo = 0
                self.set_state(ST_DEBUG, now)
            else:
                self.make_question()
                self.set_state(ST_QUIZ, now)
        elif self.state == ST_CLEAR and self.demo and dt >= 4200:
            self.form_ov = -1
            self.demo = 0
            self.set_state(ST_DEBUG, now)

    def loop(self):
        try:
            FT.setVolume(28)
        except Exception:
            pass
        random.seed(time.ticks_ms())
        while True:
            now = time.ticks_ms()
            self.check_hold(now)
            hits = self.keys.poll()
            for key in hits:
                if not self.on_key(key, now):
                    self.save_meta()
                    self.save_words()
                    self.save_levels()
                    return
            rep = self.check_repeat(now)
            if rep is not None:
                self.on_key(rep, now)
            self.auto(now)
            if self.exit_now:
                self.exit_now = 0
                self.save_meta()
                self.save_words()
                self.save_levels()
                return
            self.draw(self.fb, now)
            self.disp.show()
            if self.voice_at >= 0 and time.ticks_diff(now, self.voice_at) >= 0:
                self.voice_at = -1
                vi = self.voice_idx
                self.voice_idx = -1
                if vi >= 0:
                    play_word(vi)
            flush_sfx(now)
            time.sleep_ms(16)


def run():
    voice_recover()
    Game(True).loop()


def _preview_scenes():
    try:
        ART.ROOT = "build/cat2/"
    except Exception:
        pass
    g = Game(False)
    g.level = 4
    g.hearts = 3
    g.shield = 1
    g.streak = 3
    g.q_index = 2
    g.run_correct = 7
    g.cur = 24
    g.qtype = 0
    g.opts = (24, 25, 31)
    g.ans = 0
    g.sel = 1
    g.levels = bytearray((3, 3, 2, 1, 1, 0, 0, 0, 0, 0, 0, 0))
    g.map_dirty = 1
    for i in range(0, 44):
        g.words[i] = 3
    for i in range(44, 60):
        g.words[i] = 1

    def quiz_en(fb):
        g.qtype = 1
        g.draw_quiz(fb, 900, 0)
        g.qtype = 0

    def clear(n):
        def fn(fb):
            g.won = 1
            g.earned = n
            g.run_correct = (7, 9, 10)[n - 1]
            g.fish_gain = 2 + n
            g.new_best = 1
            g.new_form = 0
            g.form_ov = -1
            g.draw_clear(fb, 1400, 1400)
        return fn

    def fail(fb):
        g.won = 0
        g.earned = 0
        g.run_correct = 5
        g.fish_gain = 1
        g.new_best = 0
        g.new_form = 0
        g.draw_clear(fb, 1400, 1400)

    def form_up(fb):
        g.form_ov = 2
        g.new_form = 1
        g.won = 1
        g.earned = 3
        g.run_correct = 10
        g.draw_clear(fb, 1400, 1100)
        g.form_ov = -1
        g.new_form = 0

    def dex(fb):
        g.dex_sub = 0
        g.dex_sel = 2
        g.draw_dex(fb, 900, 0)

    def dex_t(fb):
        g.dex_sub = 1
        g.dex_page = 0
        g.draw_dex(fb, 900, 0)
        g.dex_sub = 0

    def dex_form(fb):
        g.dex_sub = 2
        g.dex_form = 1
        g.draw_dex(fb, 900, 0)
        g.dex_sub = 0

    def dbg(fb):
        g.debug_sel = 3
        g.draw_debug(fb, 900, 0)

    g.bond = 62
    g.fish = 12
    g.catheart = 1
    g.bond_mile = 2

    def home_feed(fb):
        g.feed_at = 600
        g.draw_home(fb, 900)
        g.feed_at = -9000

    def home_bond(fb):
        g.bond = 0
        g.bond_at = 520
        g.draw_home(fb, 900)
        g.bond_at = -9000
        g.bond = 62

    def shield(fb):
        g.shield = 0
        g.shield_hit = 1
        g.hearts = 3
        g.draw_wrong(fb, 1200, 800)
        g.shield = 1
        g.shield_hit = 0

    return [
        ("home", lambda fb: g.draw_home(fb, 900)),
        ("home_feed", home_feed),
        ("home_bond", home_bond),
        ("map", lambda fb: g.draw_map(fb, 900)),
        ("quiz_cn", lambda fb: g.draw_quiz(fb, 900, 0)),
        ("quiz_en", quiz_en),
        ("feed", lambda fb: g.draw_feed(fb, 1200, 800)),
        ("wrong", lambda fb: g.draw_wrong(fb, 1200, 800)),
        ("shield", shield),
        ("stink", lambda fb: g.draw_stink(fb, 1200, 800)),
        ("revive", lambda fb: g.draw_revive(fb, 1200, 600)),
        ("clear1", clear(1)),
        ("clear2", clear(2)),
        ("clear3", clear(3)),
        ("fail", fail),
        ("form_up", form_up),
        ("dex", dex),
        ("dex_theme", dex_t),
        ("dex_form", dex_form),
        ("debug", dbg),
    ]