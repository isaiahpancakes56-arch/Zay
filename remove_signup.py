#!/usr/bin/env python3
# Put next to make_zip.py and run: python remove_signup.py
import re

s = open("make_zip.py", encoding="utf-8").read()

def cut(pattern, count):
    global s
    s, n = re.subn(pattern, "", s, flags=re.S | re.M)
    if n != count:
        raise SystemExit("Expected %d matches, found %d: %s" % (count, n, pattern))

cut(r"^F\[\"[^\"\n]*/(?:Persona|TikTokProActivity)\.java\"\] = r'''.*?^'''\n", 2)
cut(r"\s*<activity\s+android:name=\"\.TikTokProActivity\".*?/>", 1)
cut(r"^        home\.add\(e\(\"(?:TikTok Pro|New User)\".*?;\n", 2)
cut(r"^        addDock\(dock, home\.get\(0\), dIcon\);\n", 1)
cut(r"^        if \(\"(?:tiktokpro|newuser)\"\.equals\(a\.special\)\) \{.*?^        \}\n", 2)
cut(r"^  (?:TikTokProActivity|Persona) .*?\n", 2)

open("make_zip_clean.py", "w", encoding="utf-8", newline="\n").write(s)
print("Done. Now run: python make_zip_clean.py")
