"""Section-by-section comparison of ADR-0034 drafts (auditor's own code, standard library).
Usage: r11_section_diff.py old.md new.md
Prints each section heading with: identical / changed / only-in-old / only-in-new, and for changed
sections the numeric tokens that are in the old text and not in the new (multiset difference)."""
import re, sys, collections

def sections(path):
    out = collections.OrderedDict(); cur = 'TOP'; buf = []
    for line in open(path, encoding='utf-8'):
        m = re.match(r'^(#{2,3}) (\S+)', line)
        if m:
            out[cur] = ''.join(buf); cur = m.group(2).rstrip('.'); buf = []
        buf.append(line)
    out[cur] = ''.join(buf)
    return out

NUM = re.compile(r'(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?(?:\s?%)?')
def nums(t):
    return collections.Counter(x.replace('−','-').replace(' ', '') for x in NUM.findall(t))

a, b = sections(sys.argv[1]), sections(sys.argv[2])
for k in list(a.keys()) + [k for k in b if k not in a]:
    if k not in b: print(f"{k:8s} ONLY IN OLD"); continue
    if k not in a: print(f"{k:8s} ONLY IN NEW"); continue
    if a[k] == b[k]: print(f"{k:8s} identical"); continue
    gone = nums(a[k]) - nums(b[k])
    print(f"{k:8s} changed; numbers in old not in new: {dict(gone) if gone else '-'}")
