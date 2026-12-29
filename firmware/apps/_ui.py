"""绘图小工具：渐变、圆角、圆形、星星、位图字体、带声调拼音。

只依赖 framebuf，PC 预览和板上行为一致。
"""

import math

import _font7
import _font12


def unswap(v):
    return ((v & 0xFF) << 8) | (v >> 8)


def swap(v):
    return ((v & 0xFF) << 8) | (v >> 8)


def mix(a, b, t):
    """在两个 _board 颜色之间混合，t=0 取 a，t=1 取 b。"""
    av = unswap(a)
    bv = unswap(b)
    ar = (av >> 11) & 0x1F
    ag = (av >> 5) & 0x3F
    ab = av & 0x1F
    br = (bv >> 11) & 0x1F
    bg = (bv >> 5) & 0x3F
    bb = bv & 0x1F
    r = int(ar + (br - ar) * t)
    g = int(ag + (bg - ag) * t)
    bl = int(ab + (bb - ab) * t)
    return swap((r << 11) | (g << 5) | bl)


def vgrad(fb, x, y, w, h, top, bottom, steps=8):
    """竖向渐变，用横向色带近似（160 宽的屏看不出来）。"""
    if steps > h:
        steps = h
    band = h // steps
    for i in range(steps):
        color = mix(top, bottom, i / (steps - 1) if steps > 1 else 0)
        yy = y + i * band
        hh = band if i < steps - 1 else h - i * band
        fb.fill_rect(x, yy, w, hh, color)


_CORNERS = {}


def _corner(r):
    table = _CORNERS.get(r)
    if table is not None:
        return table
    table = []
    for dy in range(r):
        edge = int(math.sqrt(r * r - (r - dy) * (r - dy)) + 0.5)
        table.append(edge)
    _CORNERS[r] = table
    return table


def _round_fill(fb, x, y, w, h, r, color):
    if r <= 0:
        fb.fill_rect(x, y, w, h, color)
        return
    if r * 2 > h:
        r = h // 2
    if r * 2 > w:
        r = w // 2
    table = _corner(r)
    fb.fill_rect(x + r, y, w - 2 * r, h, color)
    for dy in range(r):
        inset = r - table[dy]
        fb.fill_rect(x + inset, y + dy, w - 2 * inset, 1, color)
        fb.fill_rect(x + inset, y + h - 1 - dy, w - 2 * inset, 1, color)
    if h > 2 * r:
        fb.fill_rect(x, y + r, w, h - 2 * r, color)


def round_rect(fb, x, y, w, h, r, color, border=None, bw=1):
    """圆角实心矩形，可带描边。"""
    if border is None or bw <= 0:
        _round_fill(fb, x, y, w, h, r, color)
        return
    _round_fill(fb, x, y, w, h, r, border)
    _round_fill(fb, x + bw, y + bw, w - 2 * bw, h - 2 * bw, max(0, r - bw), color)


def circle(fb, cx, cy, r, color):
    if r <= 0:
        return
    for dy in range(-r, r + 1):
        span = int(math.sqrt(r * r - dy * dy) + 0.5)
        fb.fill_rect(cx - span, cy + dy, span * 2 + 1, 1, color)


def ring(fb, cx, cy, r, color):
    steps = max(10, r * 8)
    last = None
    for i in range(steps + 1):
        a = i * 6.28318 / steps
        px = cx + int(r * math.cos(a))
        py = cy + int(r * math.sin(a))
        if last is not None:
            fb.line(last[0], last[1], px, py, color)
        last = (px, py)


_STAR = None


def _star_points():
    global _STAR
    if _STAR is None:
        pts = []
        for i in range(10):
            a = -1.5708 + i * 0.628318
            rad = 1.0 if i % 2 == 0 else 0.45
            pts.append((math.cos(a) * rad, math.sin(a) * rad))
        _STAR = pts
    return _STAR


def star(fb, cx, cy, r, color):
    """五角星（扫描线填充）。"""
    pts = _star_points()
    xs = [cx + p[0] * r for p in pts]
    ys = [cy + p[1] * r for p in pts]
    y0 = int(min(ys))
    y1 = int(max(ys) + 0.999)
    n = len(pts)
    for y in range(y0, y1):
        sy = y + 0.5
        cross = []
        for i in range(n):
            x1 = xs[i]
            y_1 = ys[i]
            x2 = xs[(i + 1) % n]
            y_2 = ys[(i + 1) % n]
            if y_1 == y_2:
                continue
            if (y_1 <= sy < y_2) or (y_2 <= sy < y_1):
                xx = x1 + (sy - y_1) * (x2 - x1) / (y_2 - y_1)
                cross.append(xx)
        cross.sort()
        for i in range(0, len(cross) - 1, 2):
            a = int(cross[i] + 0.5)
            b = int(cross[i + 1] + 0.5)
            if b > a:
                fb.fill_rect(a, y, b - a, 1, color)


def heart(fb, cx, cy, r, color):
    rr = max(1, r // 2)
    circle(fb, cx - rr, cy - rr // 2, rr, color)
    circle(fb, cx + rr, cy - rr // 2, rr, color)
    polygon(fb, [(cx - r - rr // 2, cy - rr // 3),
                 (cx + r + rr // 2, cy - rr // 3),
                 (cx, cy + r)], color)


def polygon(fb, pts, color):
    """任意简单多边形，扫描线填充。"""
    n = len(pts)
    ys = [p[1] for p in pts]
    y0 = int(min(ys))
    y1 = int(max(ys) + 0.999)
    for y in range(y0, y1):
        sy = y + 0.5
        cross = []
        for i in range(n):
            x1, y_1 = pts[i]
            x2, y_2 = pts[(i + 1) % n]
            if y_1 == y_2:
                continue
            if (y_1 <= sy < y_2) or (y_2 <= sy < y_1):
                cross.append(x1 + (sy - y_1) * (x2 - x1) / (y_2 - y_1))
        cross.sort()
        for i in range(0, len(cross) - 1, 2):
            a = int(cross[i] + 0.5)
            b = int(cross[i + 1] + 0.5)
            if b > a:
                fb.fill_rect(a, y, b - a, 1, color)


def glyph_rows(F, ch):
    if hasattr(F, "CHARS"):
        idx = F.CHARS.find(ch)
        if idx < 0:
            idx = 0
        return F.DATA, idx
    code = ord(ch)
    if code < F.FIRST or code >= F.FIRST + len(F.DATA) // F.CH:
        code = 63
    return F.DATA, code - F.FIRST


def font_width(F, s, scale=1):
    return len(s) * F.CW * scale


def font_text(fb, F, s, x, y, fg, bg=None, scale=1):
    cw = F.CW
    ch = F.CH
    if bg is not None:
        fb.fill_rect(x, y, len(s) * cw * scale, ch * scale, bg)
    ox = x
    for c in s:
        data, idx = glyph_rows(F, c)
        base = idx * ch
        for row in range(ch):
            bits = data[base + row]
            if not bits:
                continue
            col = 0
            while col < cw:
                if bits & (1 << (cw - 1 - col)):
                    run = 1
                    while col + run < cw and bits & (1 << (cw - 1 - col - run)):
                        run += 1
                    fb.fill_rect(ox + col * scale, y + row * scale, run * scale, scale, fg)
                    col += run
                else:
                    col += 1
        ox += cw * scale


def fb_width(fb):
    try:
        return fb.width
    except Exception:
        try:
            return fb.w
        except Exception:
            return 160


def font_text_center(fb, F, s, y, fg, bg=None, scale=1):
    font_text(fb, F, s, (fb_width(fb) - len(s) * F.CW * scale) // 2, y, fg, bg, scale)


def _glyph_top(F, ch):
    code = ord(ch) - F.FIRST
    if code < 0 or code >= len(F.DATA) // F.CH:
        return F.CH
    base = code * F.CH
    for row in range(F.CH):
        if F.DATA[base + row]:
            return row
    return F.CH


def pinyin(fb, s, cx, y, fg):
    """s 形如 tian2 / tang2 / hua1，声调画在元音上方。"""
    if isinstance(s, bytes):
        s = s.decode()
    tone = 0
    if s and s[-1].isdigit():
        tone = int(s[-1])
        s = s[:-1]
    total = len(s) * _font12.CW
    x = cx - total // 2
    font_text(fb, _font12, s, x, y, fg)
    if tone == 0:
        return
    idx = -1
    for ch in "aoe":
        pos = s.find(ch)
        if pos >= 0:
            idx = pos
            break
    if idx < 0:
        for ch in "iuv":
            pos = s.rfind(ch)
            if pos >= 0:
                idx = pos
                break
    if idx < 0:
        return
    mx = x + idx * _font12.CW + _font12.CW // 2
    my = y + 3
    if tone == 1:
        fb.fill_rect(mx - 4, my, 9, 2, fg)
    elif tone == 2:
        fb.line(mx - 4, my + 4, mx + 4, my - 1, fg)
        fb.line(mx - 4, my + 5, mx + 4, my, fg)
    elif tone == 3:
        fb.line(mx - 4, my, mx, my + 4, fg)
        fb.line(mx, my + 4, mx + 4, my, fg)
        fb.line(mx - 4, my + 1, mx, my + 5, fg)
        fb.line(mx, my + 5, mx + 4, my + 1, fg)
    elif tone == 4:
        fb.line(mx - 4, my - 1, mx + 4, my + 4, fg)
        fb.line(mx - 4, my, mx + 4, my + 5, fg)


def pinyin_small(fb, s, cx, y, fg):
    """7x16 小号拼音，声调画在元音上方；y 为整个音节的顶部。"""
    if isinstance(s, bytes):
        s = s.decode()
    tone = 0
    if s and s[-1].isdigit():
        tone = int(s[-1])
        s = s[:-1]
    cw = _font7.CW
    x = cx - len(s) * cw // 2
    font_text(fb, _font7, s, x, y + 5, fg)
    if tone == 0:
        return
    idx = -1
    for ch in "aoe":
        pos = s.find(ch)
        if pos >= 0:
            idx = pos
            break
    if idx < 0:
        for ch in "iuv":
            pos = s.rfind(ch)
            if pos >= 0:
                idx = pos
                break
    if idx < 0:
        return
    mx = x + idx * cw + cw // 2
    top = y + 5 + _glyph_top(_font7, s[idx])
    if tone == 1:
        fb.fill_rect(mx - 3, top - 2, 7, 1, fg)
    elif tone == 2:
        fb.line(mx - 3, top - 1, mx + 3, top - 4, fg)
    elif tone == 3:
        fb.line(mx - 3, top - 4, mx, top - 1, fg)
        fb.line(mx, top - 1, mx + 3, top - 4, fg)
    elif tone == 4:
        fb.line(mx - 3, top - 4, mx + 3, top - 1, fg)


_BURST = tuple((math.cos(i * 0.5235988), math.sin(i * 0.5235988)) for i in range(12))
_SPARKLES = ((16, 24), (144, 46), (150, 92), (8, 64), (122, 104), (30, 104), (78, 22))


def burst(fb, cx, cy, r_in, r_out, color):
    # 奖章背后的放射礼花
    for dx, dy in _BURST:
        fb.line(cx + int(dx * r_in), cy + int(dy * r_in),
                cx + int(dx * r_out), cy + int(dy * r_out), color)


def medal(fb, cx, cy, r, ring, face, mark, ribbon):
    # 奖章：飘带 + 圆盘 + 内星
    inner = int(r * 0.30)
    outer = int(r * 1.02)
    top = cy - int(r * 1.50)
    band = int(r * 0.32)
    quad = ((cx + inner, cy - int(r * 0.50)),
            (cx + outer, top),
            (cx + outer - band, top),
            (cx + inner - band, cy - int(r * 0.50)))
    polygon(fb, [quad[0], quad[1], quad[2], quad[3]], ribbon)
    polygon(fb, [(2 * cx - x, y) for x, y in quad], ribbon)
    circle(fb, cx, cy, r, ring)
    circle(fb, cx, cy, r - 2, face)
    star(fb, cx, cy, int(r * 0.58), mark)


def sparkles(fb, t, color):
    # 闪烁礼花点
    step = t // 170
    for i in range(len(_SPARKLES)):
        if (step + i) % 3:
            continue
        x, y = _SPARKLES[i]
        fb.fill_rect(x, y, 1, 5, color)
        fb.fill_rect(x - 2, y + 2, 5, 1, color)

def pwidth(F, s, scale=1):
    """等比宽字库（带 W 表）的字符串宽度。"""
    total = 0
    codes = F.W
    n = len(codes)
    for c in s:
        idx = ord(c) - F.FIRST
        if idx < 0 or idx >= n:
            idx = 63 - F.FIRST
        total += codes[idx]
    return total * scale


def ptext(fb, F, s, x, y, fg, bg=None, scale=1):
    """按每个字形自己的宽度前进；字库必须带 W 表（tools/make_fonts_prop.py 生成）。"""
    cw = F.CW
    ch = F.CH
    if bg is not None:
        fb.fill_rect(x, y, pwidth(F, s, scale), ch * scale, bg)
    ox = x
    for c in s:
        data, idx = glyph_rows(F, c)
        w = F.W[idx] if idx < len(F.W) else cw
        base = idx * ch
        for row in range(ch):
            bits = data[base + row]
            if not bits:
                continue
            col = 0
            while col < w:
                if bits & (1 << (cw - 1 - col)):
                    run = 1
                    while col + run < w and bits & (1 << (cw - 1 - col - run)):
                        run += 1
                    fb.fill_rect(ox + col * scale, y + row * scale, run * scale, scale, fg)
                    col += run
                else:
                    col += 1
        ox += w * scale
    return ox - x