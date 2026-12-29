"""PC 端预览工具：在没有板子的情况下把 app 的绘制结果渲染成 PNG。

原理：注入一个与 MicroPython 行为一致的 framebuf 模拟层（RGB565 小端存储），
再用桩模块顶掉 machine / st7789 / hal / protocol / network，
这样 app 的绘制代码可以原封不动地跑在 PC 上。

用法：
    python -I firmware/tools/preview.py firmware/apps/home/main.py
    python -I firmware/tools/preview.py firmware/apps/home/main.py --out preview_out/home --scale 2

app 里可选导出 _preview_scenes()，返回 [(场景名, 绘制函数fb)]，供预览使用。
"""

import importlib.util
import os
import struct
import sys
import zlib

APPS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "apps")

RGB565 = 1
MONO_HLSB = 3
MONO_VLSB = 0


class FrameBuffer:
    def __init__(self, buf, width, height, fmt=RGB565, stride=None):
        self.buf = buf
        self.w = width
        self.h = height
        self.fmt = fmt
        self.stride = stride or width * 2

    def _put(self, x, y, color):
        i = y * self.stride + x * 2
        self.buf[i] = color & 0xFF
        self.buf[i + 1] = (color >> 8) & 0xFF

    def _get(self, x, y):
        i = y * self.stride + x * 2
        return self.buf[i] | (self.buf[i + 1] << 8)

    def fill(self, color):
        self.fill_rect(0, 0, self.w, self.h, color)

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytearray((x1 - x0) * 2)
        for i in range(x1 - x0):
            row[i * 2] = color & 0xFF
            row[i * 2 + 1] = (color >> 8) & 0xFF
        for yy in range(y0, y1):
            i = yy * self.stride + x0 * 2
            self.buf[i:i + len(row)] = row

    def pixel(self, x, y, color=None):
        if not (0 <= x < self.w and 0 <= y < self.h):
            return None
        if color is None:
            return self._get(x, y)
        self._put(x, y, color)

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def rect(self, x, y, w, h, color):
        self.hline(x, y, w, color)
        self.hline(x, y + h - 1, w, color)
        self.vline(x, y, h, color)
        self.vline(x + w - 1, y, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.pixel(x0, y0, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def blit(self, src, x, y, key=-1):
        for sy in range(src.h):
            for sx in range(src.w):
                c = src._get(sx, sy)
                if key >= 0 and c == key:
                    continue
                self.pixel(x + sx, y + sy, c)


def _make_stubs():
    import types
    import time as _t
    if not hasattr(_t, "ticks_ms"):
        _t.ticks_ms = lambda: int(_t.time() * 1000)
        _t.ticks_diff = lambda a, b: a - b
        _t.sleep_ms = lambda ms: _t.sleep(ms / 1000.0)

    fb_mod = types.ModuleType("framebuf")
    fb_mod.FrameBuffer = FrameBuffer
    fb_mod.RGB565 = RGB565
    fb_mod.MONO_HLSB = MONO_HLSB
    fb_mod.MONO_VLSB = MONO_VLSB
    sys.modules["framebuf"] = fb_mod

    machine = types.ModuleType("machine")

    class Pin:
        IN = 0
        OUT = 1
        PULL_UP = 2
        PULL_DOWN = 3

        def __init__(self, *a, **k):
            self._v = 0

        def value(self, v=None):
            if v is None:
                return self._v
            self._v = v

        def on(self):
            self._v = 1

        def off(self):
            self._v = 0

    machine.Pin = Pin
    machine.SPI = lambda *a, **k: None
    machine.ADC = lambda *a, **k: type("A", (), {"read": lambda self: 0, "read_u16": lambda self: 0})()
    sys.modules["machine"] = machine

    st = types.ModuleType("st7789")
    st.ST7789 = lambda *a, **k: type("T", (), {"init": lambda self: None, "blit_buffer": lambda *a, **k: None})()
    sys.modules["st7789"] = st

    hal = types.ModuleType("hal")
    hal.gpio_map = {"tft_cs": 34, "tft_sck": 37, "tft_dc": 36, "tft_miso": 45,
                    "tft_rest": 35, "tft_bgl": 33, "tft_mosi": 38, "buzzer": 21}
    sys.modules["hal"] = hal

    proto = types.ModuleType("protocol")
    proto.GetAccelerationRaw = lambda: [0, 0, -1000]
    sys.modules["protocol"] = proto

    net = types.ModuleType("network")
    net.STA_IF = 0
    net.AP_IF = 1

    class WLAN:
        def __init__(self, *a):
            self._on = False

        def active(self, v=None):
            if v is None:
                return self._on
            self._on = v

        def scan(self):
            return []

    net.WLAN = WLAN
    sys.modules["network"] = net


def _write_png(path, w, h, rows):
    raw = b"".join(b"\x00" + r for r in rows)

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n")
        fh.write(chunk(b"IHDR", header))
        fh.write(chunk(b"IDAT", zlib.compress(raw, 9)))
        fh.write(chunk(b"IEND", b""))


def dump(disp, path, scale=1):
    """把 Display 的帧缓冲写成 PNG（按面板要求的大端 RGB565 解读）。"""
    w, h = disp.fb.w, disp.fb.h
    buf = disp.buf
    rows = []
    for y in range(h):
        row = bytearray()
        for _ in range(scale):
            pass
        line = bytearray()
        for x in range(w):
            i = y * disp.fb.stride + x * 2
            v = (buf[i] << 8) | buf[i + 1]
            r = ((v >> 11) & 0x1F) * 255 // 31
            g = ((v >> 5) & 0x3F) * 255 // 63
            b = (v & 0x1F) * 255 // 31
            px = bytes((r, g, b))
            for _ in range(scale):
                line += px
        for _ in range(scale):
            rows.append(bytes(line))
    _write_png(path, w * scale, h * scale, rows)


def load_app(path):
    _make_stubs()
    if APPS_DIR not in sys.path:
        sys.path.insert(0, APPS_DIR)
    name = "app_" + os.path.splitext(os.path.basename(os.path.dirname(os.path.abspath(path))))[0]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 1
    out = os.path.join("preview_out")
    scale = 2
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    if "--scale" in argv:
        scale = int(argv[argv.index("--scale") + 1])
    os.makedirs(out, exist_ok=True)

    app = load_app(args[0])
    import _board
    try:
        import _zh
        _zh.HZK_PATH = os.path.join(os.path.dirname(APPS_DIR), "assets", "fonts", "HZK16")
    except Exception:
        pass

    disp = _board.Display(use_hw=False)
    scenes = app._preview_scenes() if hasattr(app, "_preview_scenes") else [("default", None)]
    if hasattr(app, "ART"):
        try:
            art_dir = "cat2" if "feed" in app.__name__ else "cat"
            app.ART.ROOT = os.path.join(os.path.dirname(APPS_DIR), "build", art_dir) + "/"
        except Exception:
            pass
    base = os.path.splitext(os.path.basename(args[0]))[0]
    folder = os.path.splitext(os.path.basename(os.path.dirname(os.path.abspath(args[0]))))[0]
    made = []
    for scene, fn in scenes:
        disp.clear()
        if fn is not None:
            fn(disp.fb)
        path = os.path.join(out, "%s_%s.png" % (folder, scene))
        dump(disp, path, scale)
        made.append(path)
    for p in made:
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
