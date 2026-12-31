#!/usr/bin/env python3
"""logo.py k.in k.out logo.png [icon.png]   (needs: pip install pillow)"""
import sys, io, struct
from pathlib import Path
from PIL import Image

src, dst, logo_path, *rest = sys.argv[1:]
k = bytearray(open(src, 'rb').read())
logo = Image.open(logo_path).convert('RGBA')
logo = logo.crop(logo.getchannel('A').getbbox())
icon = Image.open(rest[0]).convert('RGBA') if rest else None

def fit(im, size):
    c = Image.new('RGBA', size)
    t = im.copy(); t.thumbnail(size, Image.LANCZOS)
    c.paste(t, ((size[0]-t.width)//2, (size[1]-t.height)//2))
    return c

def png(im, room):
    for colors in (None, 256, 64, 32, 16, 8, 4):
        b = io.BytesIO()
        (im if colors is None else im.quantize(colors, method=Image.FASTOCTREE)).save(b, 'PNG', optimize=True)
        if b.tell() <= room:
            return b.getvalue()
    sys.exit(f'image too complex for {room} bytes, simplify it')

def slot(off):
    assert k[off:off+4] == b'\x89PNG', f'no PNG at {off:#x}'
    n = k.find(b'IEND', off) + 8 - off
    return Image.open(io.BytesIO(k[off:off+n])).convert('RGBA'), n

def put(off, data, n):
    k[off:off+n] = data.ljust(n, b'\0')

# standalone logos: orange, orange, white
for off, white in ((0x218644, False), (0x22633c, False), (0x237ba8, True)):
    old, n = slot(off)
    new = fit(logo, old.size)
    if white:
        alt = Path(logo_path).with_name('logo-inverse.png')
        if alt.exists():
            new = fit(Image.open(alt).convert('RGBA'), old.size)
        else:
            a = new.getchannel('A')
            new = Image.new('RGBA', new.size, 'white'); new.putalpha(a)
    put(off, png(new, n), n)

# sprite: replace only the wordmark at top right
old, n = slot(0x229ff4)
x0, y0, x1, y1 = old.crop((400, 0, 620, 70)).getchannel('A').getbbox()
box = (400+x0, y0, 400+x1, y1)
old.paste(fit(logo, (x1-x0, y1-y0)), box[:2])
put(0x229ff4, png(old, n), n)

# favicon (32x32), only if an icon is given
if icon:
    off = 0x197d14
    count = struct.unpack_from('<H', k, off+4)[0]
    n = max(sum(struct.unpack_from('<II', k, off+6+16*i+8)) for i in range(count))
    data = png(fit(icon, (32, 32)), n - 22)
    ico = struct.pack('<HHHBBBBHHII', 0, 1, 1, 32, 32, 0, 0, 1, 32, len(data), 22) + data
    put(off, ico, n)

open(dst, 'wb').write(k)
print('done')
