import io
bad = 0
for p in ["firmware/apps/quest/main.py", "firmware/apps/air/main.py", "firmware/apps/home/main.py", "firmware/apps/feed/main.py"]:
    src = io.open(p, encoding="utf-8").read()
    try:
        compile(src, p, "exec")
        print("OK  %-24s %d bytes" % (p, len(src.encode("utf-8"))))
    except SyntaxError as e:
        bad = 1
        print("ERR %s line %s: %s" % (p, e.lineno, e.msg))
print("bad" if bad else "all good")
