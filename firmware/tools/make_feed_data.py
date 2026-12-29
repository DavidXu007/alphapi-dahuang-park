# -*- coding: utf-8 -*-
"""生成 apps/feed_data.py：喂大黄的英语词表 + 界面中文字串（GB2312 字节）。"""
import io
import os

HZK = os.path.join("firmware", "assets", "fonts", "HZK16")
hzk = open(HZK, "rb").read()
assert len(hzk) == 267616, len(hzk)

WORDS = [
    ("cat", "\u732b", 0), ("dog", "\u72d7", 0), ("pig", "\u732a", 0),
    ("duck", "\u9e2d\u5b50", 0), ("bird", "\u9e1f", 0), ("fish", "\u9c7c", 0),
    ("rabbit", "\u5154\u5b50", 0), ("tiger", "\u8001\u864e", 0), ("lion", "\u72ee\u5b50", 0),
    ("monkey", "\u7334\u5b50", 0), ("panda", "\u718a\u732b", 0), ("elephant", "\u5927\u8c61", 0),
    ("bear", "\u718a", 0), ("horse", "\u9a6c", 0), ("cow", "\u5976\u725b", 0),
    ("sheep", "\u7ef5\u7f8a", 0), ("mouse", "\u8001\u9f20", 0), ("frog", "\u9752\u86d9", 0),
    ("snake", "\u86c7", 0), ("chicken", "\u5c0f\u9e21", 0),

    ("apple", "\u82f9\u679c", 1), ("banana", "\u9999\u8549", 1), ("orange", "\u6a58\u5b50", 1),
    ("pear", "\u68a8", 1), ("peach", "\u6843\u5b50", 1), ("grape", "\u8461\u8404", 1),
    ("watermelon", "\u897f\u74dc", 1), ("strawberry", "\u8349\u8393", 1), ("lemon", "\u67e0\u6aac", 1),
    ("mango", "\u8292\u679c", 1), ("rice", "\u7c73\u996d", 1), ("bread", "\u9762\u5305", 1),
    ("cake", "\u86cb\u7cd5", 1), ("egg", "\u9e21\u86cb", 1), ("milk", "\u725b\u5976", 1),
    ("water", "\u6c34", 1), ("juice", "\u679c\u6c41", 1), ("candy", "\u7cd6", 1),
    ("noodle", "\u9762\u6761", 1), ("meat", "\u8089", 1),

    ("red", "\u7ea2\u8272", 2), ("blue", "\u84dd\u8272", 2), ("green", "\u7eff\u8272", 2),
    ("yellow", "\u9ec4\u8272", 2), ("black", "\u9ed1\u8272", 2), ("white", "\u767d\u8272", 2),
    ("pink", "\u7c89\u8272", 2), ("purple", "\u7d2b\u8272", 2), ("brown", "\u68d5\u8272", 2),
    ("gray", "\u7070\u8272", 2), ("one", "\u4e00", 2), ("two", "\u4e8c", 2),
    ("three", "\u4e09", 2), ("four", "\u56db", 2), ("five", "\u4e94", 2),
    ("six", "\u516d", 2), ("seven", "\u4e03", 2), ("eight", "\u516b", 2),
    ("nine", "\u4e5d", 2), ("ten", "\u5341", 2),

    ("book", "\u4e66", 3), ("pen", "\u94a2\u7b14", 3), ("pencil", "\u94c5\u7b14", 3),
    ("bag", "\u4e66\u5305", 3), ("ruler", "\u5c3a\u5b50", 3), ("eraser", "\u6a61\u76ae", 3),
    ("desk", "\u4e66\u684c", 3), ("chair", "\u6905\u5b50", 3), ("school", "\u5b66\u6821", 3),
    ("teacher", "\u8001\u5e08", 3), ("paper", "\u7eb8", 3), ("crayon", "\u8721\u7b14", 3),
    ("clock", "\u949f", 3), ("door", "\u95e8", 3), ("window", "\u7a97\u6237", 3),
    ("box", "\u76d2\u5b50", 3), ("ball", "\u7403", 3), ("class", "\u73ed\u7ea7", 3),
    ("home", "\u5bb6", 3), ("room", "\u623f\u95f4", 3),

    ("mother", "\u5988\u5988", 4), ("father", "\u7238\u7238", 4), ("sister", "\u59d0\u59b9", 4),
    ("brother", "\u5144\u5f1f", 4), ("grandma", "\u5976\u5976", 4), ("grandpa", "\u7237\u7237", 4),
    ("baby", "\u5a74\u513f", 4), ("family", "\u5bb6\u5ead", 4), ("head", "\u5934", 4),
    ("eye", "\u773c\u775b", 4), ("ear", "\u8033\u6735", 4), ("nose", "\u9f3b\u5b50", 4),
    ("mouth", "\u5634", 4), ("hand", "\u624b", 4), ("foot", "\u811a", 4),
    ("hair", "\u5934\u53d1", 4), ("face", "\u8138", 4), ("arm", "\u624b\u81c2", 4),
    ("leg", "\u817f", 4), ("tooth", "\u7259\u9f7f", 4),

    ("run", "\u8dd1", 5), ("jump", "\u8df3", 5), ("swim", "\u6e38\u6cf3", 5),
    ("sing", "\u5531\u6b4c", 5), ("dance", "\u8df3\u821e", 5), ("read", "\u8bfb", 5),
    ("write", "\u5199", 5), ("draw", "\u753b", 5), ("eat", "\u5403", 5),
    ("drink", "\u559d", 5), ("sleep", "\u7761\u89c9", 5), ("play", "\u73a9", 5),
    ("walk", "\u8d70", 5), ("sit", "\u5750", 5), ("stand", "\u7ad9", 5),
    ("open", "\u6253\u5f00", 5), ("close", "\u5173\u95ed", 5), ("up", "\u4e0a", 5),
    ("down", "\u4e0b", 5), ("in", "\u91cc", 5),
]

UI = [
    ("NAME", "\u5582\u5927\u9ec4"),
    ("STINK", "\u597d\u81ed"),
    ("FEED", "\u5582"),
    ("HUB_SUB", "\u5582\u732b\u5b66\u82f1\u8bed"),
    ("CORRECT", "\u7b54\u5bf9"),
    ("TASTY", "\u597d\u5403"),
    ("PURR", "\u5495\u565c"),
    ("DEX", "\u56fe\u9274"),
    ("ANSWER", "\u7b54\u9898"),
    ("DEBUG", "\u8c03\u8bd5"),
    ("TH0", "\u52a8\u7269"),
    ("TH1", "\u98df\u7269"),
    ("TH2", "\u989c\u8272\u6570\u5b57"),
    ("TH3", "\u5b66\u6821"),
    ("TH4", "\u5bb6\u4eba\u8eab\u4f53"),
    ("TH5", "\u52a8\u4f5c"),
    ("FORMS", "\u5f62\u6001"),
    ("F0", "\u5976\u732b"),
    ("F1", "\u5c0f\u6a58"),
    ("F2", "\u5927\u6a58"),
    ("F3", "\u738b\u8005"),
    ("MAP", "\u5730\u56fe"),
    ("SHIELD", "\u62a4\u76fe"),
    ("REVIVE", "\u590d\u6d3b"),
    ("CLEAR", "\u8fc7\u5173"),
    ("FAIL", "\u5931\u8d25"),
    ("RETRY", "\u91cd\u8bd5"),
    ("NEXT", "\u4e0b\u4e00\u5173"),
    ("BEST", "\u65b0\u8bb0\u5f55"),
    ("FORMUP", "\u8fdb\u5316"),
    ("LOCK", "\u5148\u8fc7\u4e0a\u4e00\u5173"),
    ("STINK3", "\u8fde\u9519\u4e09\u6b21"),
    ("ALLDONE", "\u5168\u90e8\u901a\u5173"),
    ("COMBO_KEEP", "\u8fde\u51fb\u4fdd\u7559"),
    ("FULLHP", "\u6ee1\u8840\u590d\u6d3b"),
    ("NEST", "\u732b\u7a9d"),
    ("PET1", "\u6478"),
    ("GO1", "\u95ef"),
    ("TU", "\u56fe"),
    ("BOND", "\u4eb2\u5bc6"),
    ("CHEART", "\u732b\u5fc3"),
    ("EXIT", "\u9000\u51fa"),
    ("BONDUP", "\u66f4\u9ecf\u4f60"),
    ("NOCHEART", "\u6ca1\u732b\u5fc3"),
    ("MEOW", "\u55b5"),
]


def check_glyph(ch):
    b = ch.encode("gb2312")
    assert len(b) == 2, ch
    hi, lo = b[0], b[1]
    idx = ((hi - 0xA1) * 94 + (lo - 0xA1)) * 32
    data = hzk[idx:idx + 32]
    assert len(data) == 32 and any(data), "missing glyph %r" % ch


for w, zh, th in WORDS:
    for ch in zh:
        check_glyph(ch)
for key, text in UI:
    for ch in text:
        check_glyph(ch)

lines = ["# Auto-generated by tools/make_feed_data.py -- (english, meaning_gb2312, theme)"]
lines.append("WORDS = (")
for w, zh, th in WORDS:
    lines.append("    (%r, %r, %d)," % (w.encode("ascii"), zh.encode("gb2312"), th))
lines.append(")")
lines.append("")
lines.append("Z = {")
for key, text in UI:
    lines.append("    %r: %r," % (key, text.encode("gb2312")))
lines.append("}")
lines.append("")
with io.open(os.path.join("firmware", "apps", "feed_data.py"), "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(lines))
print("WORDS", len(WORDS), "UI", len(UI), "bytes", os.path.getsize(os.path.join("firmware", "apps", "feed_data.py")))