"""Get background photos ready for the planner.

Usage: python3 prep_photos.py <folder with downloaded photos> <out folder> <list.json>
list.json is a list of {"src": "<file name in the folder>", "f": "<short-name>"}.

For each photo it writes <f>.jpg (at most 2400 px wide) and <f>-s.jpg (a small copy for the
"week of backgrounds" tiles), suggests the four colors the planner needs, and saves
contact.png: every photo with a 10% grid, to choose x and y (what part of the photo to show).
Prints a JSON list to paste into the backgrounds, with colors filled in and x, y, z at safe defaults."""
import colorsys, json, os, sys
from PIL import Image, ImageDraw, ImageOps

def lum(rgb):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

def hexc(rgb):
    return '#%02x%02x%02x' % tuple(round(x) for x in rgb)

def from_hls(h, l, s):
    return tuple(x * 255 for x in colorsys.hls_to_rgb(h, l, s))

def main_hue(im):
    """The most colorful common color in the photo, so the accent matches it."""
    small = im.resize((80, round(80 * im.height / im.width)))
    best, score = (0.08, 0.6), -1
    buckets = {}
    for rgb in (small.get_flattened_data() if hasattr(small,"get_flattened_data") else small.getdata()):
        h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in rgb))
        if s < 0.25 or l < 0.12 or l > 0.9:
            continue
        k = round(h * 24) % 24
        n, sat = buckets.get(k, (0, 0))
        buckets[k] = (n + 1, sat + s)
    for k, (n, sat) in buckets.items():
        sc = n * (sat / n) ** 2
        if sc > score:
            best, score = (k / 24, min(0.85, sat / n + 0.15)), sc
    return best

def colors(im):
    h, s = main_hue(im)
    white, night = (255, 255, 255), (12, 17, 22)
    l = 0.5
    while contrast(from_hls(h, l, s), white) < 5 and l > 0.05:
        l -= 0.01
    j = from_hls(h, l, s)
    l = 0.55
    while contrast(from_hls(h, l, s), night) < 8 and l < 0.95:
        l += 0.01
    a = from_hls(h, l, s)
    return {'j': hexc(j), 'a': hexc(a), 'sky': hexc(from_hls(h, 0.92, 0.45)), 'base': hexc(from_hls(h, 0.17, 0.25))}

def main():
    folder, out, lst = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
    os.makedirs(out, exist_ok=True)
    cols = 4
    sheet = Image.new('RGB', (cols * 400, ((len(lst) + cols - 1) // cols) * 300), 'white')
    res = []
    for k, item in enumerate(lst):
        im = ImageOps.exif_transpose(Image.open(os.path.join(folder, item['src'])))
        icc = im.info.get('icc_profile')
        im = im.convert('RGB')
        if im.width > 2400:
            im = im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS)
        im.save(os.path.join(out, item['f'] + '.jpg'), quality=80, progressive=True, icc_profile=icc)
        sm = im.resize((240, round(im.height * 240 / im.width)), Image.LANCZOS)
        sm.save(os.path.join(out, item['f'] + '-s.jpg'), quality=78, icc_profile=icc)
        t = im.resize((394, round(im.height * 394 / im.width)))
        d = ImageDraw.Draw(t)
        for q in range(1, 10):
            d.line([(t.width * q / 10, 0), (t.width * q / 10, 14 if q == 5 else 6)], fill='red', width=2)
            d.line([(0, t.height * q / 10), (14 if q == 5 else 6, t.height * q / 10)], fill='red', width=2)
        sheet.paste(t, (k % cols * 400, k // cols * 300))
        ImageDraw.Draw(sheet).text((k % cols * 400 + 4, k // cols * 300 + min(t.height, 280) + 2), item['f'], fill='black')
        res.append({'f': item['f'], **colors(im), 'z': 1.2, 'x': 50, 'y': 50})
    sheet.save(os.path.join(out, 'contact.png'))
    print(json.dumps(res, indent=1))

main()
