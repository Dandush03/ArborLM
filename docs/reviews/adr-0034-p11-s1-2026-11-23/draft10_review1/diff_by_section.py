"""Map each hunk of the draft 9 -> draft 10 diff to its section heading (in draft 10 and draft 9).
Standard library only. Usage: python diff_by_section.py <diff> <draft9> <draft10>"""
import re, sys
diff, d9, d10 = sys.argv[1:4]
def heads(path):
    out = []
    for i, line in enumerate(open(path, encoding="utf-8"), 1):
        if line.startswith("#"):
            out.append((i, line.strip()))
    return out
h9, h10 = heads(d9), heads(d10)
def sec(hs, n):
    cur = "(top)"
    for i, t in hs:
        if i <= n:
            cur = t
    return cur
for line in open(diff, encoding="utf-8"):
    m = re.match(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
    if m:
        a, b = int(m.group(1)), int(m.group(3))
        print(f"\n### hunk -{a} +{b} | d9: {sec(h9, max(a,1))[:70]} | d10: {sec(h10, max(b,1))[:70]}")
    elif line.startswith(("-", "+")) and not line.startswith(("---", "+++")):
        print(line[:1].rstrip() + " " + line[1:].rstrip()[:420])
