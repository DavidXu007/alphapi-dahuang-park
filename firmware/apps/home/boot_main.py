"""开机入口：先铺开机图，再预热 home；主菜单出现前一直显示开机图。"""
import os
import sys
import time

for path in ("/lib", "/apps"):
    if path not in sys.path:
        sys.path.insert(0, path)


def show_splash(disp, w, h):
    """把 /boot_splash.bin（w*h RGB565，面板字节序）铺满屏幕。"""
    try:
        with open("/boot_splash.bin", "rb") as fh:
            data = fh.read()
    except Exception:
        data = b""
    try:
        if len(data) == w * h * 2:
            disp.buf[:] = data
        else:
            disp.fb.fill(0)
        disp.show()
    except Exception:
        pass


def preload():
    """只预热 home（约 1.5s），音频库留给进入游戏时再加载。"""
    try:
        import _board as B
    except Exception:
        return None, None
    try:
        disp = B.Display()
    except Exception:
        return None, None
    show_splash(disp, B.W, B.H)
    try:
        import home as h
    except Exception:
        return disp, None
    show_splash(disp, B.W, B.H)
    return disp, h


def main():
    if "stock.run" in os.listdir("/"):
        os.remove("/stock.run")
        exec(open("/main_stock.py").read())
        return
    try:
        import machine
        pin = machine.Pin(13, machine.Pin.IN)
        if pin.value():
            t0 = time.ticks_ms()
            while pin.value() and time.ticks_diff(time.ticks_ms(), t0) < 1500:
                time.sleep_ms(20)
            if time.ticks_diff(time.ticks_ms(), t0) >= 1500:
                disp, _home = preload()
                import launcher
                launcher.run()
                return
    except Exception:
        pass
    _disp, _home = preload()
    if _home is not None:
        try:
            _home.run()
        except Exception as exc:
            try:
                with open("/home_boot_error.txt", "w") as fh:
                    fh.write("%s: %s\n" % (type(exc).__name__, exc))
                    fh.flush()
            except Exception:
                pass
            sys.print_exception(exc)
    import launcher
    launcher.run()


try:
    main()
except Exception as exc:
    sys.print_exception(exc)