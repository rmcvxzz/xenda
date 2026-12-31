#!/usr/bin/env python3
"""rebrand.py k.raw k.mod"""
import re, sys

k = open(sys.argv[1], 'rb').read()

def title(m):
    old = m.group(1)
    new = old.replace(b'Tenda', b'Xenda')
    if old == b'Wireless Extender':
        new = b'Xenda Extender'.ljust(len(old))
    return b'<title>' + new + b'</title>'

out, _ = re.subn(rb'<title>(Tenda[^<]{0,60}|Wireless Extender)</title>', title, k)
assert len(out) == len(k)
print(sum(a != b for a, b in zip(k, out)), 'bytes changed')
print(re.findall(rb'<title>[^<]*Xenda[^<]*</title>', out))
open(sys.argv[2], 'wb').write(out)
