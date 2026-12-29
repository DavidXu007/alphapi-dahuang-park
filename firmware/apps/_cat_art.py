# -*- coding: utf-8 -*-
"""大黄的素材贴图：从板上 /cat_*.bin、/prop_*.bin 读 RGB565 位图。

bin 里每像素 2 字节，按面板顺序（真彩高字节在前）；framebuf 按小端读进来
正好等于 _board.rgb() 的值，所以和手绘部分颜色一致。
透明色 0x1FF8 = 真彩洋红 0xF81F 交换后的值。

素材文件由 tools/make_cat_sprites_v2.py 生成，换图只换 bin 即可。
"""

import gc

import framebuf

KEY = 0x1FF8

ROOT = "/"

SIZES = {
    "cat_head": (32, 32),
    "cat_head64": (64, 64),
    "cat_1": (96, 96),
    "cat_2": (96, 96),
    "cat_3": (96, 96),
    "cat_4": (96, 96),
    "prop_fish": (26, 26),
    "prop_bowl": (34, 34),
    "prop_poop": (30, 30),
    "prop_bed": (48, 48),
    "prop_bed_w": (112, 34),
}

_CACHE = {}
_ORDER = []
LIMIT = 4


def sprite(name):
    sp = _CACHE.get(name)
    if sp is not None:
        return sp
    wh = SIZES.get(name)
    if not wh:
        return None
    side_w, side_h = wh
    try:
        with open(ROOT + name + ".bin", "rb") as fh:
            data = bytearray(fh.read())
    except Exception:
        return None
    if len(data) != side_w * side_h * 2:
        return None
    sp = framebuf.FrameBuffer(data, side_w, side_h, framebuf.RGB565)
    if len(_ORDER) >= LIMIT:
        _CACHE.clear()
        _ORDER[:] = []
        gc.collect()
    _CACHE[name] = sp
    _ORDER.append(name)
    return sp


def size_of(name):
    wh = SIZES.get(name)
    return wh[0] if wh else 0


def blit(fb, name, x, y):
    """贴图；素材缺失返回 False（调用方自己退化成手绘）。"""
    sp = sprite(name)
    if sp is None:
        return False
    fb.blit(sp, x, y, KEY)
    return True