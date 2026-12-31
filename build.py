#!/usr/bin/env python3
"""build.py stock.bin [out.bin]"""
import subprocess, sys, shutil, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / 'scripts'
ASSETS = ROOT / 'assets'

# each step runs as: script <in> <out> [extra args]; add new mods here
STEPS = [
    ('rebrand.py', []),
    ('logo.py', ['logo.png', 'icon.png']),
]

def run(script, *args):
    print(f'== {script}')
    subprocess.run([sys.executable, SCRIPTS/script, *map(str, args)], check=True)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    stock = Path(sys.argv[1])
    out = Path(sys.argv[2] if len(sys.argv) > 2 else 'xenda.bin')
    with tempfile.TemporaryDirectory() as tmp:
        cur = Path(tmp, '0.raw')
        run('xenda.py', 'unpack', stock, cur)
        for i, (script, extra) in enumerate(STEPS, 1):
            nxt = Path(tmp, f'{i}.raw')
            run(script, cur, nxt, *(ASSETS/a for a in extra))
            cur = nxt
        run('xenda.py', 'pack', stock, cur, out)
    print('built', out)