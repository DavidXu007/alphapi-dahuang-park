# -*- coding: utf-8 -*-
"""大黄：橘猫的四种形态（奶猫 / 少年 / 大橘 / 大橘王）+ 菜单用猫猫头。

draw(fb, cx, by, form, mood, t)：cx 水平中心，by 脚底基线。
head_icon(fb, cx, cy, r, t)：只有脑袋，给游戏基地用，会眨眼。
"""

import math

import _board as B

OUTL = B.rgb(118, 60, 22)
FUR = B.rgb(248, 158, 66)
FUR_D = B.rgb(214, 116, 38)
CREAM = B.rgb(255, 232, 198)
PINK = B.rgb(246, 156, 156)
EYE = B.rgb(48, 40, 46)
WHITE = B.rgb(255, 255, 255)
GOLD = B.rgb(255, 202, 62)
GOLD_D = B.rgb(198, 140, 26)


def ellipse(fb, cx, cy, rx, ry, color):
    if rx <= 0 or ry <= 0:
        return
    for dy in range(-ry, ry + 1):
        k = 1.0 - (dy * dy) / float(ry * ry)
        if k <= 0:
            continue
        w = int(rx * math.sqrt(k))
        fb.fill_rect(cx - w, cy + dy, 2 * w + 1, 1, color)


def circle(fb, cx, cy, r, color):
    ellipse(fb, cx, cy, r, r, color)


def tri(fb, p1, p2, p3, color):
    p1 = (int(p1[0]), int(p1[1]))
    p2 = (int(p2[0]), int(p2[1]))
    p3 = (int(p3[0]), int(p3[1]))
    xs = (p1[0], p2[0], p3[0])
    ys = (p1[1], p2[1], p3[1])
    for y in range(min(ys), max(ys) + 1):
        cross = []
        for i in range(3):
            x1 = xs[i]
            y1 = ys[i]
            x2 = xs[(i + 1) % 3]
            y2 = ys[(i + 1) % 3]
            if y1 == y2:
                if y == y1:
                    cross.append(x1)
                    cross.append(x2)
                continue
            if min(y1, y2) <= y <= max(y1, y2):
                k = (y - y1) / float(y2 - y1)
                cross.append(int(x1 + (x2 - x1) * k))
        if len(cross) >= 2:
            cross.sort()
            fb.fill_rect(cross[0], y, cross[-1] - cross[0] + 1, 1, color)


def _ear(fb, cx, hcy, hr, side):
    bi = (cx + side * hr * 0.42, hcy - hr * 0.52)
    ap = (cx + side * hr * 0.82, hcy - hr * 1.52)
    bo = (cx + side * hr * 1.02, hcy - hr * 0.34)
    tri(fb, bi, ap, bo, OUTL)
    tri(fb,
        (cx + side * hr * 0.50, hcy - hr * 0.52),
        (cx + side * hr * 0.80, hcy - hr * 1.28),
        (cx + side * hr * 0.92, hcy - hr * 0.44), PINK)


def _tail(fb, pts):
    for px, py in pts:
        circle(fb, px, py, 4, OUTL)
    for px, py in pts:
        circle(fb, px, py, 3, FUR)


def _tail_pts(x, y, up, sway, size):
    pts = []
    for i in range(8):
        p = i / 7.0
        ang = -1.45 + p * 2.35
        rad = size * (0.6 + p * 0.55)
        px = x + int(math.cos(ang) * rad) + int(sway * p)
        py = y - int(math.sin(ang) * rad * up)
        pts.append((px, py))
    return pts


def _eye_open(fb, cx, cy, r, look=0):
    circle(fb, cx, cy, r, WHITE)
    circle(fb, cx + look, cy, r - 2 if r >= 4 else 1, EYE)
    fb.fill_rect(cx + look - 1, cy - r + 2, 1, 1, WHITE)


def draw(fb, cx, by, form, mood=70, t=0):
    breath = 1 if (t // 760) % 2 == 0 else 0
    blink = (t % 3000) < 140
    sway = math.sin(t / 430.0) * 1.6

    if form == 0:
        hr = 13
        hcy = by - 25
        brx = 10
        bry = 7 + breath
        _tail(fb, _tail_pts(cx + brx - 1, by - 6, 0.45, sway, 8))
        ellipse(fb, cx, by - bry, brx + 1, bry + 1, OUTL)
        ellipse(fb, cx, by - bry, brx, bry, FUR)
        ellipse(fb, cx, by - 3, int(brx * 0.6), 3, CREAM)
        _ear(fb, cx, hcy, hr, -1)
        _ear(fb, cx, hcy, hr, 1)
        circle(fb, cx, hcy, hr + 1, OUTL)
        circle(fb, cx, hcy, hr, FUR)
        ellipse(fb, cx, hcy + 6, 8, 4, CREAM)
        for i in range(2):
            fb.fill_rect(cx - 4 + i * 1, hcy - hr + 3 + i * 3, 8 - i * 3, 1, FUR_D)
        if blink:
            fb.fill_rect(cx - 10, hcy + 1, 6, 2, EYE)
            fb.fill_rect(cx + 4, hcy + 1, 6, 2, EYE)
        else:
            _eye_open(fb, cx - 6, hcy + 2, 5)
            _eye_open(fb, cx + 6, hcy + 2, 5)
        tri(fb, (cx - 2, hcy + 6), (cx + 2, hcy + 6), (cx, hcy + 9), PINK)
        _mouth(fb, cx, hcy + 10, mood)
        return

    if form == 1:
        hr = 11
        hcy = by - 31
        brx = 13
        bry = 11 + breath
        _tail(fb, _tail_pts(cx + brx - 2, by - 8, 1.0, sway, 11))
        ellipse(fb, cx, by - bry, brx + 1, bry + 1, OUTL)
        ellipse(fb, cx, by - bry, brx, bry, FUR)
        ellipse(fb, cx, by - 4, int(brx * 0.55), 4, CREAM)
        _ear(fb, cx, hcy, hr, -1)
        _ear(fb, cx, hcy, hr, 1)
        circle(fb, cx, hcy, hr + 1, OUTL)
        circle(fb, cx, hcy, hr, FUR)
        ellipse(fb, cx, hcy + 5, 7, 3, CREAM)
        for i in range(2):
            fb.fill_rect(cx - 3 + i, hcy - hr + 3 + i * 3, 7 - i * 2, 1, FUR_D)
        if blink:
            fb.fill_rect(cx - 8, hcy, 5, 2, EYE)
            fb.fill_rect(cx + 3, hcy, 5, 2, EYE)
        else:
            _eye_open(fb, cx - 5, hcy - 1, 4)
            _eye_open(fb, cx + 5, hcy - 1, 4)
        tri(fb, (cx - 2, hcy + 5), (cx + 2, hcy + 5), (cx, hcy + 7), PINK)
        _mouth(fb, cx, hcy + 9, mood)
        return

    if form == 2:
        hr = 12
        hcy = by - 33
        brx = 19
        bry = 13 + breath
        _tail(fb, _tail_pts(cx + brx - 2, by - 6, 0.6, sway, 12))
        ellipse(fb, cx, by - bry, brx + 1, bry + 1, OUTL)
        ellipse(fb, cx, by - bry, brx, bry, FUR)
        ellipse(fb, cx, by - 4, 11, 5, CREAM)
        _ear(fb, cx, hcy, hr, -1)
        _ear(fb, cx, hcy, hr, 1)
        circle(fb, cx, hcy, hr + 1, OUTL)
        circle(fb, cx, hcy, hr, FUR)
        ellipse(fb, cx, hcy + 5, 8, 5, CREAM)
        for i in range(2):
            fb.fill_rect(cx - 4 + i, hcy - hr + 3 + i * 3, 8 - i * 2, 1, FUR_D)
        ellipse(fb, cx - 8, hcy + 3, 4, 3, CREAM)
        ellipse(fb, cx + 8, hcy + 3, 4, 3, CREAM)
        if blink or mood < 40:
            fb.line(cx - 9, hcy + 1, cx - 5, hcy - 3, EYE)
            fb.line(cx - 5, hcy - 3, cx - 1, hcy + 1, EYE)
            fb.line(cx + 1, hcy + 1, cx + 5, hcy - 3, EYE)
            fb.line(cx + 5, hcy - 3, cx + 9, hcy + 1, EYE)
        else:
            _eye_open(fb, cx - 6, hcy, 4)
            _eye_open(fb, cx + 6, hcy, 4)
        tri(fb, (cx - 2, hcy + 6), (cx + 2, hcy + 6), (cx, hcy + 9), PINK)
        _mouth(fb, cx, hcy + 10, mood)
        return

    hr = 13
    hcy = by - 37
    brx = 20
    bry = 14 + breath
    ellipse(fb, cx, hcy + 3, hr + 7, hr + 2, OUTL)
    ellipse(fb, cx, hcy + 3, hr + 6, hr + 1, FUR_D)
    _tail(fb, _tail_pts(cx + brx, by - 10, 1.15, sway, 13))
    ellipse(fb, cx, by - bry, brx + 1, bry + 1, OUTL)
    ellipse(fb, cx, by - bry, brx, bry, FUR)
    ellipse(fb, cx, by - 4, 12, 5, CREAM)
    _ear(fb, cx, hcy, hr, -1)
    _ear(fb, cx, hcy, hr, 1)
    circle(fb, cx, hcy, hr + 1, OUTL)
    circle(fb, cx, hcy, hr, FUR)
    ellipse(fb, cx, hcy + 5, 9, 5, CREAM)
    for i in range(3):
        fb.fill_rect(cx - 4 + i, hcy - hr + 3 + i * 3, 8 - i * 2, 1, FUR_D)
    fb.line(cx - 10, hcy - 4, cx - 4, hcy - 1, EYE)
    fb.line(cx + 4, hcy - 1, cx + 10, hcy - 4, EYE)
    if blink:
        fb.fill_rect(cx - 9, hcy + 1, 5, 2, EYE)
        fb.fill_rect(cx + 4, hcy + 1, 5, 2, EYE)
    else:
        _eye_open(fb, cx - 6, hcy + 2, 3)
        _eye_open(fb, cx + 6, hcy + 2, 3)
    tri(fb, (cx - 2, hcy + 6), (cx + 2, hcy + 6), (cx, hcy + 9), PINK)
    _mouth(fb, cx, hcy + 10, mood)
    base = hcy - hr - 8
    tri(fb, (cx - 11, base + 9), (cx - 11, base), (cx - 2, base + 6), GOLD)
    tri(fb, (cx - 5, base + 6), (cx, base - 3), (cx + 5, base + 6), GOLD)
    tri(fb, (cx + 2, base + 6), (cx + 11, base), (cx + 11, base + 9), GOLD)
    fb.fill_rect(cx - 11, base + 8, 23, 2, GOLD_D)
    circle(fb, cx - 11, base, 1, GOLD_D)
    circle(fb, cx, base - 3, 1, GOLD_D)
    circle(fb, cx + 11, base, 1, GOLD_D)


def _mouth(fb, cx, y, mood):
    if mood >= 60:
        fb.line(cx - 3, y, cx, y + 2, EYE)
        fb.line(cx, y + 2, cx + 3, y, EYE)
    elif mood >= 30:
        fb.fill_rect(cx - 3, y + 1, 7, 1, EYE)
    else:
        fb.line(cx - 3, y + 2, cx, y, EYE)
        fb.line(cx, y, cx + 3, y + 2, EYE)


def head_icon(fb, cx, cy, r, t=0):
    """菜单用猫猫头：会眨眼。"""
    hr = r
    blink = (t % 2400) < 150
    _ear(fb, cx, cy, hr, -1)
    _ear(fb, cx, cy, hr, 1)
    circle(fb, cx, cy, hr + 1, OUTL)
    circle(fb, cx, cy, hr, FUR)
    ellipse(fb, cx, cy + int(hr * 0.40), int(hr * 0.62), int(hr * 0.36), CREAM)
    for i in range(2):
        fb.fill_rect(cx - 3 + i, cy - hr + 3 + i * 2, 6 - i * 2, 1, FUR_D)
    er = max(2, hr // 4)
    if blink:
        fb.fill_rect(cx - hr // 2 - er // 2, cy, er + 1, 2, EYE)
        fb.fill_rect(cx + hr // 2 - er // 2, cy, er + 1, 2, EYE)
    else:
        _eye_open(fb, cx - hr // 2, cy + 1, er + 1)
        _eye_open(fb, cx + hr // 2, cy + 1, er + 1)
    tri(fb, (cx - 1, cy + hr // 2), (cx + 1, cy + hr // 2), (cx, cy + hr // 2 + 2), PINK)