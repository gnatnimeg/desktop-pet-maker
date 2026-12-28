"""Turns a reference picture into a first pixel-art grid for a desktop pet.

    python pixelize.py photo.png --out work [--colors 10] [--height 44] [--crop x,y,w,h]
                                 [--tolerance 36] [--keep-background]

Writes into the output folder:
    body.txt      the drawing, 48x48, one letter per pixel ('.' is empty)
    palette.json  the color of each letter
    guide.png     the reference beside the enlarged grid, with coordinates

This is a starting point, not a finished pet: the face, arms, feet and anything held
still have to be painted out of the grid, because the pet's own are drawn and moved
separately. See reference/art-guide.md.
"""
import argparse
import collections
import json
import pathlib

from PIL import Image, ImageDraw, ImageOps

N = 48
GROUND = 46   # the drawing stands on this row
MIDDLE = 23   # and is centered on this column
LETTERS = '0123456789BDEFHJLMNSUXZbdfhjklmqstxyz'  # letters the engine leaves to the pet


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a[:3], b[:3])) ** 0.5


def cut_out(img, tolerance):
    """Makes the background transparent: whatever is joined to the border and close to its color."""
    w, h = img.size
    px = img.load()
    border = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    tones = collections.Counter(tuple(c // 24 for c in px[p][:3]) for p in border)
    keep = [t for t, n in tones.most_common(4) if n > len(border) * 0.08]
    seeds = []
    for tone in keep:
        same = [px[p][:3] for p in border if tuple(c // 24 for c in px[p][:3]) == tone]
        seeds.append(tuple(sum(c[i] for c in same) / len(same) for i in range(3)))

    def is_back(p):
        return any(dist(px[p], s) <= tolerance for s in seeds)
    todo = collections.deque(p for p in set(border) if is_back(p))
    seen = set(todo)
    while todo:
        x, y = todo.popleft()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and is_back(q):
                seen.add(q)
                todo.append(q)
    for p in seen:
        px[p] = (0, 0, 0, 0)
    return len(seen) / (w * h)


def biggest_piece(img):
    """Drops specks: only pieces at least a twentieth as big as the biggest stay."""
    w, h = img.size
    px = img.load()
    seen, pieces = set(), []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] < 128 or (x, y) in seen:
                continue
            piece, todo = [], [(x, y)]
            seen.add((x, y))
            while todo:
                p = todo.pop()
                piece.append(p)
                for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)):
                    if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and px[q][3] >= 128:
                        seen.add(q)
                        todo.append(q)
            pieces.append(piece)
    if not pieces:
        raise SystemExit('Nothing is left after removing the background. Try a lower --tolerance, or --keep-background.')
    most = max(map(len, pieces))
    for piece in pieces:
        if len(piece) < most / 20:
            for p in piece:
                px[p] = (0, 0, 0, 0)


def to_grid(img, height, colors):
    img = img.crop(img.getchannel('A').point(lambda a: 255 if a >= 128 else 0).getbbox())
    w, h = img.size
    scale = min(height / h, 42 / w)
    gw, gh = max(1, round(w * scale)), max(1, round(h * scale))
    alpha = img.getchannel('A')
    flat = Image.new('RGB', img.size, (128, 128, 128))
    flat.paste(img, (0, 0), alpha)
    solid = [flat.getpixel((x, y)) for y in range(h) for x in range(w) if alpha.getpixel((x, y)) >= 128]
    strip = Image.new('RGB', (len(solid), 1))
    strip.putdata(solid)
    small = strip.quantize(colors, method=Image.Quantize.MEDIANCUT, kmeans=3)
    table = small.getpalette()[:colors * 3]
    palette = [tuple(table[i:i + 3]) for i in range(0, len(table), 3)]
    index = {}
    for color, i in zip(solid, small.tobytes()):
        index.setdefault(color, i)

    # each cell takes the color most of it has, so edges stay crisp
    cells = [[None] * gw for _ in range(gh)]
    for gy in range(gh):
        for gx in range(gw):
            votes, total = collections.Counter(), 0
            for y in range(gy * h // gh, max(gy * h // gh + 1, (gy + 1) * h // gh)):
                for x in range(gx * w // gw, max(gx * w // gw + 1, (gx + 1) * w // gw)):
                    total += 1
                    if alpha.getpixel((x, y)) >= 128:
                        votes[index[flat.getpixel((x, y))]] += 1
            if sum(votes.values()) * 2 >= total:
                cells[gy][gx] = votes.most_common(1)[0][0]
    for gy in range(gh):  # a lone pixel close in color to its neighbors joins them
        for gx in range(gw):
            near = [cells[y][x] for x, y in ((gx + 1, gy), (gx - 1, gy), (gx, gy + 1), (gx, gy - 1))
                    if 0 <= x < gw and 0 <= y < gh and cells[y][x] is not None]
            me = cells[gy][gx]
            if me is not None and near and me not in near:
                most = collections.Counter(near).most_common(1)[0][0]
                if dist(palette[me], palette[most]) < 90:
                    cells[gy][gx] = most
    count = collections.Counter(c for row in cells for c in row if c is not None)
    letter = {c: LETTERS[i] for i, (c, _) in enumerate(count.most_common())}
    grid = [['.'] * N for _ in range(N)]
    x0, y0 = MIDDLE - gw // 2, GROUND - gh
    for gy in range(gh):
        for gx in range(gw):
            if cells[gy][gx] is not None and 0 <= y0 + gy < N and 0 <= x0 + gx < N:
                grid[y0 + gy][x0 + gx] = letter[cells[gy][gx]]
    return [''.join(r) for r in grid], {letter[c]: '#%02x%02x%02x' % palette[c] for c, _ in count.most_common()}


def guide(reference, grid, palette, out, s=16):
    side = N * s
    ref = ImageOps.contain(reference.convert('RGBA'), (side, side))
    sheet = Image.new('RGB', (side * 2 + 60, side + 60), '#7d8ba0')
    sheet.paste(ref, (10, 30), ref)
    d = ImageDraw.Draw(sheet)
    ox, oy = side + 40, 30
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != '.':
                d.rectangle([ox + x * s, oy + y * s, ox + x * s + s - 1, oy + y * s + s - 1], fill=palette[ch])
    for i in range(0, N + 1, 5):
        d.line([ox + i * s, oy, ox + i * s, oy + side], fill='#5c687a')
        d.line([ox, oy + i * s, ox + side, oy + i * s], fill='#5c687a')
        d.text((ox + i * s + 2, 16), str(i), fill='white')
        d.text((ox - 16, oy + i * s), str(i), fill='white')
    x = 10
    for ch, color in palette.items():
        d.rectangle([x, side + 38, x + 16, side + 54], fill=color)
        d.text((x + 20, side + 40), ch, fill='white')
        x += 40
    sheet.save(out)


def main():
    ap = argparse.ArgumentParser(description='Turn a reference picture into a first pixel-art grid.')
    ap.add_argument('image')
    ap.add_argument('--out', default='work')
    ap.add_argument('--colors', type=int, default=10)
    ap.add_argument('--height', type=int, default=44)
    ap.add_argument('--crop', help='x,y,w,h in the picture, to use only part of it')
    ap.add_argument('--tolerance', type=float, default=36, help='how far from the background color still counts as background')
    ap.add_argument('--keep-background', action='store_true')
    a = ap.parse_args()
    if not 2 <= a.colors <= 20 or not 20 <= a.height <= 46:
        ap.error('--colors goes from 2 to 20 and --height from 20 to 46')
    img = ImageOps.exif_transpose(Image.open(a.image)).convert('RGBA')
    if a.crop:
        x, y, w, h = map(int, a.crop.split(','))
        img = img.crop((x, y, x + w, y + h))
    img.thumbnail((480, 480), Image.LANCZOS)
    reference = img.copy()
    clear = sum(1 for v in img.getchannel('A').tobytes() if v < 128) / (img.width * img.height)
    if a.keep_background:
        print('background: kept')
    elif clear > 0.02:
        print(f'background: already transparent ({clear:.0%})')
    else:
        print(f'background: removed {cut_out(img, a.tolerance):.0%} of the picture')
    biggest_piece(img)
    grid, palette = to_grid(img, a.height, a.colors)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'body.txt').write_text('\n'.join(grid) + '\n', encoding='utf-8')
    (out / 'palette.json').write_text(json.dumps(palette, indent=2) + '\n', encoding='utf-8')
    guide(reference, grid, palette, out / 'guide.png')
    print('colors:', ' '.join(f'{k}={v}' for k, v in palette.items()))
    print(f'wrote body.txt, palette.json and guide.png in {out}')


if __name__ == '__main__':
    main()
