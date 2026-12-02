"""Apply a patch script's replacements forward or in reverse, so one commit per change can be
rebuilt from the final tree.   python3 replay.py <forward|reverse> patch_X.py   (run from CADRE_REMESHER)"""
import sys

mode, script = sys.argv[1], sys.argv[2]
steps = []

def sub(path, old, new, count=1):
    steps.append((path, old, new))

import re
text = open(script).read()
# the patch files carry their own sub(); drop it so the recording one above is used
text = re.sub(r"def sub\(.*?open\(path, 'w'\)\.write\(s\.replace\(old, new\)\)\n", "", text, count=1, flags=re.S)
assert 'def sub(' not in text
exec(compile(text, script, 'exec'), {'sub': sub, '__name__': 'patch'})
if mode == 'reverse':
    steps = [(p, n, o) for p, o, n in reversed(steps)]
for path, old, new in steps:
    s = open(path).read()
    assert s.count(old) == 1, (mode, script, path, old[:70], s.count(old))
    open(path, 'w').write(s.replace(old, new))
print(f"{mode} {script}: {len(steps)} replacements")
