"""Builds a desktop pet for Windows and its Claude Code mod from one description, pet.json.

    python build_pet.py pet.json --out my-pet     build everything
    python build_pet.py pet.json --check          draw the pose sheet only, beside pet.json

pet.json is explained in reference/pet-json.md. The drawing is 48x48 letters; every
pose the skills need is made from it here, so the art is only ever drawn once.
"""
import argparse
import json
import math
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE.parent / 'template'
N = 48
W, H = 68, 64      # the canvas around the drawing
SX, SY = 10, 14    # where the drawing sits on it
FOOT = 46.5        # the pet leans about this row
SIT = 3            # how far it goes down when it sits

SYSTEM = {  # colors the effects, the laptop and the faces use; a pet may change the first five
    'o': '#2a140b', 'e': '#1c0a02', 'w': '#ffffff', 'n': '#3a1d0c', 'r': '#f09a8a',
    'P': '#ff8fab', 'p': '#e9607f', 'Q': '#e5533d',
    'G': '#b9c0c8', 'g': '#8e96a0', 'K': '#5d656f', 'Y': '#f7cc45',
}
MAY_CHANGE = 'oewnr'
RESERVED = set(SYSTEM) | set('CcRWAaiIuTOVv')

OBJECTS = {  # ready-made things to hold: the picture, and the same with its screen or steam changed
    'calculator': ({'q': '#d4e6c6', 's': '#5f7656'}, [
        '.ooooooooo.', 'oGGGGGGGGGo', 'oGqqqqqqqGo', 'oGqsssqsqGo', 'oGGGGGGGGGo', 'oGKKGKKGKGo',
        'oGGGGGGGGGo', 'oGKKGKKGKGo', 'oGGGGGGGGGo', 'oGKKGKKGKGo', '.ooooooooo.'], {3: 'oGqsqsssqGo'}),
    'phone': ({'q': '#bfe3ff', 's': '#3f7fbf'}, [
        '..ooooooo..', '..oKKKKKo..', '..oqqqqqo..', '..oqsssqo..', '..oqqqqqo..', '..oqssqqo..',
        '..oqqqqqo..', '..oqsssqo..', '..oqqqqqo..', '..oKKGKKo..', '..ooooooo..'],
        {3: '..oqssqqo..', 7: '..oqssqqo..'}),
    'mug': ({'q': '#e9574f', 's': '#b93c37'}, [
        '...W..W....', '....W..W...', '...W..W....', 'ooooooooo..', 'oqqqqqqsooo', 'oqWWqqqso.o',
        'oqWqqqqso.o', 'oqqqqqqsooo', 'oqqqqqqso..', 'ossssssso..', '.ooooooo...'],
        {0: '....W..W...', 1: '...W..W....', 2: '....W..W...'}),
    'book': ({'q': '#3f7f63', 's': '#fff4dc'}, [
        '...........', '...........', '.oooo.oooo.', 'osssssssss' + 'o', 'osKKsosKKso', 'ossssosssso',
        'osKKsosKKso', 'ossssosssso', 'oqqqqqqqqqo', '.ooooooooo.', '...........'],
        {4: 'osKKsosKsso', 6: 'osKssosKKso'}),
    'gamepad': ({'q': '#5a6ee0', 's': '#3b4aa8'}, [
        '...........', '...........', '..ooo.ooo..', '.oqqqoqqqo.', 'oqqWqqqYqqo', 'oqWWWqQqPqo',
        'oqqWqqqRqqo', 'oqqqqqqqqqo', 'oqsooooosqo', 'osso...osso', '.oo.....oo.'],
        {5: 'oqWWWqqqPqo', 6: 'oqqWqqqqqqo'}),
}

ACTIONS = {  # what the Skills menu calls working with each of them
    'calculator': 'Type on calculator', 'phone': 'Tap on phone', 'mug': 'Warm up with mug',
    'book': 'Read the book', 'gamepad': 'Play on gamepad',
}

# ---- faces: patterns placed so that their '+' column and row fall on the anchor ----
# Each is (dx, dy, rows): dx, dy is where the top-left letter goes from the anchor.
EYES = {
    'small': {  # two pixels wide, the anchor is the top-left pixel
        'calm': (0, 0, ['ew', 'ee', 'ee']),
        'blink': (-1, 1, ['eee']),
        'happy': (-1, 1, ['.ee.', 'e..e']),
        'sad': (-1, -1, ['.nn', 'n..', '.ee', '.ee']),
        'shy': (-1, 1, ['e..e', '.ee.']),
        'look_down': (0, 1, ['ew', 'ee', 'ee']),
        'up': (0, -1, ['ee', 'ee', 'ww']),
        'half': (-1, 1, ['eeee', '.ee.']),
        'you': (-1, 0, ['ewe', 'eee', 'eee']),
        'squeeze': (-1, 0, ['e..', '.ee', 'e..']),
        'angry': (-1, -1, ['ee..', '.eee', '.eee', '.ee.']),
    },
    'big': {  # four wide and five high, the anchor is the top-left pixel
        'calm': (0, 0, ['.ee.', 'ewwe', 'ewee', 'eeee', '.ee.']),
        'blink': (0, 2, ['e..e', '.ee.']),
        'happy': (0, 1, ['.ee.', 'e..e', 'e..e']),
        'sad': (-1, -1, ['..nn.', 'nn...', '.eeee', '.ewee', '.eeee', '..ee.']),
        'shy': (0, 2, ['e..e', 'e..e', '.ee.']),
        'look_down': (0, 0, ['....', '.ee.', 'eeee', 'ewwe', '.ee.']),
        'up': (0, -1, ['.ee.', 'ewwe', 'eeee', '.ee.']),
        'half': (0, 2, ['eeee', 'ewee', '.ee.']),
        'you': (0, 0, ['.ee.', 'ewwe', 'ewwe', 'eeee', '.ee.']),
        'squeeze': (0, 0, ['ee..', '..ee', '..ee', 'ee..']),
        'angry': (-1, -1, ['ee...', '.eee.', '.eeee', '.ewee', '.eeee', '..ee.']),
    },
}
EYE_WIDTH = {'small': 2, 'big': 4}
MOUTHS = {
    'side': {  # at the front of a snout that points right; the anchor is the middle pixel
        'calm': (-1, -1, ['.n', '.n', 'n.']),
        'frown': (-2, 0, ['.nn', 'n..']),
        'yawn': (-2, -1, ['.nn.', 'nnnn', 'nrrn', '.nn.']),
        'smile': (-2, -1, ['...n', '..n.', 'nn..']),
    },
    'front': {  # under the nose of a face that looks at you
        'calm': (-2, 0, ['n.n.n', '.n.n.']),
        'frown': (-2, 0, ['.nnn.', 'n...n']),
        'yawn': (-2, -1, ['.nnn.', 'nrrrn', 'nrrrn', '.nnn.']),
        'smile': (-2, 0, ['n...n', '.nnn.']),
    },
}


class Bad(Exception):
    pass


# ---- reading pet.json ----

def triple(value, name):
    """'F' or ['F', 'h', 'f']: a plain color, or base, light and shade."""
    if isinstance(value, str):
        value = [value] * 3
    if len(value) != 3 or any(len(v) != 1 for v in value):
        raise Bad(f'{name} must be one letter, or three: base, light, shade')
    return tuple(value)


def shape_of(op):
    """What an op covers, as inside(px, py), and its box."""
    if 'ellipse' in op or 'squircle' in op:
        cx, cy, rx, ry, *n = op.get('ellipse') or op['squircle']
        n = n[0] if n else (2.0 if 'ellipse' in op else 3.0)
        return (lambda x, y: abs((x - cx) / rx) ** n + abs((y - cy) / ry) ** n <= 1.0), (cx - rx, cy - ry, cx + rx, cy + ry)
    if 'rect' in op:  # whole pixels, both corners included
        x0, y0, x1, y1 = op['rect']
        return (lambda x, y: x0 <= x < x1 + 1 and y0 <= y < y1 + 1), (x0, y0, x1 + 1, y1 + 1)
    if 'poly' in op:
        pts = op['poly']

        def inside(x, y):
            hit = False
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                    hit = not hit
            return hit
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return inside, (min(xs), min(ys), max(xs), max(ys))
    raise Bad(f'a drawing step needs one of ellipse, squircle, rect, poly, pixels, rows: {op}')


def draw_body(spec, folder):
    """The body as {(x, y): letter}: the grid file, then the drawing steps over it."""
    body = {}
    art = spec['body']
    if art.get('grid'):
        rows = (folder / art['grid']).read_text(encoding='utf-8').split()
        if len(rows) != N or any(len(r) != N for r in rows):
            raise Bad(f"{art['grid']} must be {N} rows of {N} letters")
        body = {(x, y): ch for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != '.'}
    axis = art.get('axis', 23.0)

    def cells(op, flip):
        at = (lambda x: 2 * axis - x) if flip else (lambda x: x)
        if 'pixels' in op:
            return {(math.floor(at(x + 0.5)), y): op['fill'] for x, y in op['pixels']}
        if 'rows' in op:
            x0, y0, rows = op['rows']
            return {(math.floor(at(x0 + i + 0.5)), y0 + j): ch
                    for j, row in enumerate(rows) for i, ch in enumerate(row) if ch != ' '}
        inside, (x0, y0, x1, y1) = shape_of(op)
        base, light, shade = triple(op['fill'], 'fill')
        out = {}
        for y in range(N):
            for x in range(N):
                px, py = at(x + 0.5), y + 0.5
                if inside(px, py):
                    u, v = (x + 0.5 - (at(x1) if flip else x0)) / max(1, x1 - x0), (py - y0) / max(1, y1 - y0)
                    lit = (u - 0.5) * 1.25 - (v - 0.5) * 0.95  # the light comes from the top right
                    out[x, y] = shade if lit < -0.52 else (light if lit > 0.52 else base)
        return out

    for op in art.get('steps', []):
        if 'fill' not in op and 'rows' not in op:
            raise Bad(f'a drawing step needs a fill: {op}')
        for flip in ((False, True) if op.get('mirror') else (False,)):
            new = cells(op, flip)
            if op.get('inside'):
                new = {p: ch for p, ch in new.items() if p in body}
            before = set(body)
            for (x, y), ch in new.items():
                if ch == '.':
                    body.pop((x, y), None)
                elif 0 <= x < N and 0 <= y < N:
                    lined = op.get('line') and any(
                        q in before and q not in new for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
                    body[x, y] = 'o' if lined else ch
    if not body:
        raise Bad('the body is empty: give body.grid, body.steps or both')
    return body


class Pet:
    def __init__(self, spec, folder):
        self.spec = spec
        for key in ('name', 'slug', 'species', 'palette', 'body', 'fur', 'head', 'shoulders', 'feet', 'face', 'object', 'hold'):
            if key not in spec:
                raise Bad(f'pet.json has no "{key}"')
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 -]{0,23}', spec['name']):
            raise Bad('name: letters, digits, spaces and hyphens, at most 24')
        if not re.fullmatch(r'[a-z][a-z0-9-]{1,23}', spec['slug']):
            raise Bad('slug: lowercase letters, digits and hyphens, starting with a letter')
        self.pal = dict(SYSTEM)
        for ch, color in spec['palette'].items():
            if len(ch) != 1 or ch == '.' or (ch in RESERVED and ch not in MAY_CHANGE):
                raise Bad(f'palette letter {ch!r} is taken by the engine; free ones are '
                          '0-9 and B D E F H J L M N S U X Z b d f h j k l m q s t x y z')
            if not re.fullmatch(r'#[0-9a-fA-F]{6}', color) or color.lower() == '#ff00fe':
                raise Bad(f'palette {ch}: {color!r} must be like #d9a262 (and not #ff00fe, the see-through color)')
            self.pal[ch] = color.lower()
        self.body = draw_body(spec, folder)
        self.fur = triple(spec['fur'], 'fur')
        self.arm = triple(spec.get('arm', spec['fur']), 'arm')
        self.paw = triple(spec.get('paw', spec['fur']), 'paw')
        self.foot = triple(spec.get('foot', spec.get('paw', spec['fur'])), 'foot')
        self.arm_r = spec.get('arm_radius', 2.3)
        self.head = spec['head']
        self.neck = spec.get('neck', self.head[3] + 1)
        self.left, self.right = spec['shoulders']
        self.feet = spec['feet']
        self.foot_r = spec.get('foot_radius', [4.2, 2.2])
        self.hold = tuple(spec['hold'])
        self.face = spec['face']
        self.eyes = self.face['eyes']
        self.eye_kind = self.face.get('eye_style', 'small')
        self.front = len(self.eyes) == 2
        self.mouth_kind = self.face.get('mouth_style', 'front' if self.front else 'side')
        if self.eye_kind not in EYES or self.mouth_kind not in MOUTHS or len(self.eyes) not in (1, 2):
            raise Bad('face: 1 or 2 eyes, eye_style small or big, mouth_style side or front')
        self.read_object()
        self.check_letters()

    def read_object(self):
        ob = self.spec['object']
        if 'preset' in ob:
            if ob['preset'] not in OBJECTS:
                raise Bad(f"object preset must be one of {', '.join(OBJECTS)}")
            pal, rows, changed = OBJECTS[ob['preset']]
            other = [changed.get(i, r) for i, r in enumerate(rows)]
            colors = {**pal, **ob.get('palette', {})}
        else:
            rows, other, colors = ob['rows'], ob.get('rows_2', ob['rows']), ob.get('palette', {})
        self.object_name = ob.get('name') or ob['preset']
        self.action = ob.get('action') or ACTIONS.get(self.object_name, f'Play with {self.object_name.lower()}')
        if not re.fullmatch(r'[A-Za-z][A-Za-z -]{0,29}', self.action):
            raise Bad('object action: letters, spaces and hyphens, at most 30')
        if not re.fullmatch(r'[A-Za-z][A-Za-z -]{0,19}', self.object_name):
            raise Bad('object name: letters, spaces and hyphens, at most 20')
        spare = [c for c in 'qsxyzjklmtUXZ' + '9876543210' if c not in self.pal and c not in RESERVED]
        swap = {}
        for ch, color in colors.items():  # its colors get letters the pet does not use
            if not spare:
                raise Bad('too many colors: the pet and its object have no letters left')
            swap[ch] = spare.pop(0)
            self.pal[swap[ch]] = color.lower()

        def fit(rows):  # into 11x11, standing on the bottom, in the middle
            wide = max(map(len, rows))
            if wide > 11 or len(rows) > 11:
                raise Bad('the object must fit in 11x11 pixels')
            pad = (11 - wide) // 2
            rows = [('.' * pad + r).ljust(11, '.') for r in rows]
            return [''.join(swap.get(c, c) for c in r) for r in ['.' * 11] * (11 - len(rows)) + rows]
        self.object, self.object_2 = fit(rows), fit(other)

    def check_letters(self):
        used = set(self.body.values()) | set(self.fur + self.arm + self.paw + self.foot)
        used |= set(''.join(self.object + self.object_2)) - {'.'}
        missing = {c for c in used if c not in self.pal and c not in 'CcRWAaV'}
        if missing:
            raise Bad(f"no color for {' '.join(sorted(missing))} in the palette")

    def warnings(self):
        out = []
        xs, ys = [x for x, _ in self.body], [y for _, y in self.body]
        if max(ys) < 43:
            out.append(f'the body ends at row {max(ys)}: it should reach row 44 or 45, or the pet floats')
        if min(ys) < 1:
            out.append('the drawing touches the top row; leave row 0 free for the outline')
        low = [x for x, y in self.body if y >= self.neck + 4]
        if low and max(low) > 38:
            out.append(f'the lower body reaches column {max(low)}: past 38 it hides the laptop')
        if min(xs) < 2:
            out.append('the drawing starts left of column 2')
        x0, y0, x1, y1 = self.head
        for ex, ey in self.eyes:
            if not (x0 <= ex <= x1 and y0 <= ey <= y1):
                out.append(f'the eye at {ex},{ey} is outside the head box')
            under = {self.body.get((ex + i, ey + j)) for i in range(EYE_WIDTH[self.eye_kind]) for j in range(3)}
            if None in under:
                out.append(f'the eye at {ex},{ey} is not all on the body')
            if len(under) > 2:
                out.append(f'the body has {len(under)} colors under the eye at {ex},{ey}: paint the reference\'s own eye out')
        def rgb(ch):
            return [int(self.pal.get(ch, '#808080')[i:i + 2], 16) for i in (1, 3, 5)]
        around = {self.body.get((ex + i, ey + 1)) for ex, ey in self.eyes for i in range(EYE_WIDTH[self.eye_kind])} - {None}
        if any(sum((a - b) ** 2 for a, b in zip(rgb('e'), rgb(ch))) ** 0.5 < 80 for ch in around):
            out.append('the eyes are nearly the color of the face, so blinks and smiles vanish: set "e" in the palette '
                       'to a light color ("w" is the glint), or paint a lighter patch around the eyes')
        return out

    # ---- painting one pose ----

    def pose(self, lean=0.0, eyes='calm', mouth='calm', blush='calm', sit=False, lie=False, feet=None,
             obj=None, obj_2=False, obj_top=False, paws=(), arms=(), crop=True, parts=False):
        """One pose on the 68x64 canvas. obj: the object's top-left; paws: their centers;
        arms: (points..., behind) with the points from the shoulder to the paw."""
        col, part = {}, {}
        layers = [0]

        def stamp(pixels, name):
            layers[0] += 1
            for p, ch in pixels.items():
                col[p], part[p] = ch, (layers[0], name)

        def ball(cx, cy, rx, ry, tones):
            base, light, shade = tones
            return {(x, y): light if y + 0.5 < cy - ry * 0.25 and x + 0.5 > cx - rx * 0.1 else
                    (shade if y + 0.5 > cy + ry * 0.5 else base)
                    for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1)
                    for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1)
                    if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0}

        for points, behind in arms:
            if behind:
                stamp(self.limb(points), 'arm')
        if lie:
            dy = 46 - self.neck
            stamp(self.loaf(), 'loaf')
            stamp({(x, y + dy): ch for (x, y), ch in self.body.items() if y < self.neck}, 'body')
            stamp(ball(min(self.head[2] - 4, 36), 45.0, 3.2, 1.9, self.paw), 'foot')
        elif sit:
            dy = SIT
            first = min(self.neck + 3, 38)
            cuts = [first + round(i * (43 - first) / 3) for i in range(SIT)]
            stamp({(x, y + sum(1 for c in cuts if c > y)): ch for (x, y), ch in self.body.items() if y not in cuts}, 'body')
        else:
            dy = 0
            stamp(self.body, 'body')
        if sit:
            (ax, _), (bx, _) = self.feet
            if self.front:
                ax, bx = ax - 0.8, bx + 0.8
            else:
                ax, bx = ax + 7.8, bx + 3.4
            stamp(ball(ax, 45.4, self.foot_r[0], self.foot_r[1], self.foot), 'foot')
            stamp(ball(bx, 45.2, self.foot_r[0], self.foot_r[1], self.foot), 'foot2')
        elif feet:
            for (fx, fy), lift, name in zip(self.feet, {'stand': (0, 0), 'a': (-2, 0), 'b': (0, -2)}[feet], ('foot', 'foot2')):
                stamp(ball(fx, fy + lift, self.foot_r[0], self.foot_r[1], self.foot), name)
        thing = {}
        if obj:
            rows = self.object_2 if obj_2 else self.object
            thing = {(obj[0] + i, obj[1] + j + (dy if sit else 0)): ch
                     for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != '.'}
        if thing and not obj_top:
            stamp(thing, 'object')
        for i, (px, py) in enumerate(paws):
            stamp(ball(px, py + (dy if sit else 0), 2.8, 2.5, self.paw), f'paw{i}')
        if thing and obj_top:
            stamp(thing, 'object')
        for points, behind in arms:
            if not behind:
                stamp(self.limb(points), 'arm')

        out = dict(col)
        for (x, y), (z, name) in part.items():
            if name == 'object':
                continue  # drawn with its own line
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in part or part[q][0] < z:
                    out[x, y] = 'o'
                    break
        if eyes:
            self.put_face(out, dy, eyes, mouth, blush, part)
        if parts:
            return out, part
        slope = math.tan(math.radians(lean))  # leaning slides each row sideways, so pixels stay whole
        canvas = {}
        for (x, y), ch in out.items():
            X, Y = x + SX + round((FOOT - y - 0.5) * slope), y + SY
            if 0 <= X < W and 0 <= Y < H:
                canvas[X, Y] = ch
        return cropped(canvas) if crop else canvas

    def limb(self, points):
        """An arm along the points, with a round paw at the end."""
        r = self.arm_r
        out = {}
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        for y in range(math.floor(min(ys) - 4), math.ceil(max(ys) + 4)):
            for x in range(math.floor(min(xs) - 4), math.ceil(max(xs) + 4)):
                px, py = x + 0.5, y + 0.5
                best = None
                for (ax, ay), (bx, by) in zip(points, points[1:]):
                    dx, dy = bx - ax, by - ay
                    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1.0)))
                    qx, qy = px - ax - t * dx, py - ay - t * dy
                    if best is None or qx * qx + qy * qy < best[0]:
                        best = (qx * qx + qy * qy, qx, qy)
                ex, ey = px - points[-1][0], py - points[-1][1]
                if ex * ex + ey * ey <= (r + 0.6) ** 2:
                    tones, qx, qy = self.paw, ex, ey
                elif best[0] <= r * r:
                    tones, qx, qy = self.arm, best[1], best[2]
                else:
                    continue
                lit = (qx - qy) * 0.7
                out[x, y] = tones[1] if lit > r * 0.45 else (tones[2] if lit < -r * 0.45 else tones[0])
        return out

    def loaf(self):
        """The body of the pet lying down, behind its head."""
        x0, y0, x1, y1 = self.head
        left = max(-8, min(3, x0 - 7))
        right = x1 - 3
        high = max(13, min(20, (y1 - y0) * 0.75))
        cx, rx, cy, ry = (left + right) / 2, (right - left) / 2, FOOT - high / 2, high / 2
        base, light, shade = triple(self.spec.get('loaf', self.fur), 'loaf')
        out = {}
        for y in range(N):
            for x in range(math.floor(left), math.ceil(right)):
                u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                if abs(u) ** 2.6 + abs(v) ** 2.6 <= 1.0:
                    lit = u * 0.6 - v * 0.5
                    out[x, y] = shade if lit < -0.5 else (light if lit > 0.2 and v < -0.5 else base)
        return out

    def put_face(self, grid, dy, eyes, mouth, blush, part):
        def put(ax, ay, pattern, flip=0):
            dx, ddy, rows = pattern
            for j, row in enumerate(rows):
                for i, ch in enumerate(row):
                    if ch != '.':
                        x = ax + dx + i if not flip else ax + flip - 1 - (dx + i)
                        if part.get((x, ay + ddy + j + dy), (0, ''))[1] == 'body':  # an arm in front hides it
                            grid[x, ay + ddy + j + dy] = ch
        kind = EYES[self.eye_kind][eyes]
        cheeks = self.face.get('blush', [])
        if blush != 'calm' or self.face.get('always_blush'):
            ch, dark = {'calm': 'rr', 'shy': 'Pp', 'angry': 'Qp'}[blush]
            wide = 3 if blush == 'calm' else 4
            for bx, by in cheeks:
                put(bx, by, (-(wide // 2), 0, [(ch + dark + ch + dark)[:wide] if blush == 'shy' else ch * wide, ch * wide]))
        for i, (ex, ey) in enumerate(self.eyes):
            other = self.front and i == 1 and eyes not in ('calm', 'you', 'look_down', 'up')
            put(ex, ey, kind, EYE_WIDTH[self.eye_kind] if other else 0)
        mx, my = self.face['mouth']
        put(mx, my, MOUTHS[self.mouth_kind][mouth])

    # ---- every frame the desktop window and the mod need ----

    def frames(self):
        ox, oy = self.hold
        paws = self.hold_paws()
        full, part = self.pose(obj=self.hold, paws=paws, feet='stand', parts=True)
        body, _ = self.pose(obj=self.hold, parts=True)
        blink, _ = self.pose(obj=self.hold, eyes='blink', parts=True)
        happy, _ = self.pose(obj=self.hold, eyes='happy', parts=True)
        plain, _ = self.pose(obj=self.hold, eyes=None, parts=True)
        sit, _ = self.pose(sit=True, obj=self.hold, paws=paws, parts=True)
        sad, _ = self.pose(sit=True, obj=self.hold, paws=paws, eyes='sad', parts=True)
        frown, _ = self.pose(sit=True, obj=self.hold, paws=paws, mouth='frown', parts=True)

        def feet(which):
            pic, p = self.pose(obj=self.hold, paws=paws, feet=which, parts=True)
            return self.layer({q: pic[q] for q in pic if p[q][1] in ('foot', 'foot2')})

        def rows(pic):
            return [''.join(pic.get((x, y), '.') for x in range(N)) for y in range(N)]

        def diff(a, b, dy=0):
            new = {p: b.get(p, '.') for p in set(a) | set(b) if a.get(p) != b.get(p)}
            return self.layer({(x, y - dy): ch for (x, y), ch in new.items()} or {(ox, oy): a.get((ox, oy + dy), 'o')})
        changed = [(i, j) for j in range(11) for i in range(11) if self.object[j][i] != self.object_2[j][i]] or [(5, 5)]

        def screen(src):  # what is under the object shows where a frame of it is empty
            return self.layer({(ox + i, oy + j): src[j][i] if src[j][i] != '.' else plain_body.get((ox + i, oy + j), '.')
                               for i, j in changed})
        plain_body, _ = self.pose(eyes=None, parts=True)
        return {
            'N': N, 'PAL': self.pal,
            'BODY': rows(body), 'SIT': rows(sit),
            'FEET': feet('stand'), 'FEET_A': feet('a'), 'FEET_B': feet('b'),
            'PAW_NEAR': self.layer({q: full[q] for q in full if part[q][1] == 'paw0'}),
            'PAW_FAR': self.layer({q: full[q] for q in full if part[q][1] == 'paw1'}),
            'BLINK': diff(body, blink), 'HAPPY': diff(body, happy),
            'SAD': diff(sit, sad, SIT), 'FROWN': diff(sit, frown, SIT),
            'DIGITS_A': screen(self.object), 'DIGITS_B': screen(self.object_2),
            'OBJECT': self.object,
        }

    @staticmethod
    def layer(pixels):
        return cropped(pixels)

    def hold_paws(self):
        x, y = self.hold
        return [(x - 0.2, y + 5.6), (x + 11.0, y + 5.0)]

    def poses(self):
        (lx, ly), (rx, ry) = self.left, self.right
        x0, y0, x1, y1 = self.head
        ox, oy = self.hold
        mx, my = self.face['mouth']
        both = self.hold_paws()
        hold = dict(obj=self.hold, paws=both)
        near, far = hold | {'paws': both[:1]}, hold | {'paws': both[1:]}
        arm = lambda *points, behind=False: (list(points), behind)

        side_l, side_r = arm((lx, ly), (lx - 3, ly + 6.8)), arm((rx, ry), (rx + 2.6, ry + 6.6))
        sides = [side_l, side_r]
        sit_l, sit_r = [arm(*[(x, y + SIT) for x, y in s[0]]) for s in sides]
        up_x0, up_x1 = min(lx - 6, x0 - 1.5), max(rx + 9, x1 + 2.5)
        up_l, up_r = arm((lx + 0.4, ly), (up_x0, ly - 9.8)), arm((rx - 0.4, ry + 1), (up_x1, ry - (9.8 if self.front else 6.5)))
        chin = [arm((rx - 1.4, ry + 5.5), (mx + (3.5 if self.front else -2.2), my + (4.0 if self.front else 4.6)))]
        scratch = lambda dx, dy: [arm((lx + 0.4, ly + 1), (x0 + 0.5 + dx, y0 + 8 + dy))]
        lift_y = max(-13, y0 - 11)
        top = round((x0 + x1) / 2) - (5 if self.front else 9)

        def raised(shift):  # both paws hold the object over the head; round a wide head, not across the face
            at = (top + shift, lift_y)
            left, right = (at[0] - 0.6, lift_y + 6.4), (at[0] + 11.6, lift_y + 6.4)
            if self.front:
                mid = (y0 + ly) / 2
                return at, [arm((lx, ly), (x0 - 1.5, mid), left, behind=True), arm((rx, ry), (x1 + 2.5, mid), right, behind=True)]
            return at, [arm((lx - 1, ly - 1), left), arm((rx - 3.4, ry - 7), right, behind=True)]
        up_at, up_arms = raised(0)
        back_at, back_arms = raised(-5)
        wave_x = max(-6.5, min(lx - 5.2, x0 - 2.0))
        wave = lambda dx, dy: far | {'arms': [arm((lx, ly + 0.5), (wave_x + dx, ly - 13.4 + dy))]}
        throw = [arm((rx - 2.4, ry - 3), (max(rx + 13.6, x1 + 4), ry - 9), behind=True), arm((lx + 2.4, ly + 2), (rx + 9.6, ry))]
        reach = [sit_l, arm((rx + 0.6, ry + 8), (41.4, 41.6))]

        def typing(back, front):
            return [arm((rx - 0.4, ry + 8), (40.4, 41.6 + back), behind=True), arm((rx + 0.6, ry + 6.5), (44.4, 41.2 + front))]
        together = dict(obj=(ox, oy - 2), paws=[(ox + 3.0, oy + 10.4), (ox + 8.0, oy + 10.2)])
        angry = dict(eyes='angry', mouth='frown', blush='angry')
        glad = dict(eyes='happy', mouth='smile')
        p = self.pose
        return {
            'DANCE_UP': p(arms=[up_l, up_r], eyes='happy'),
            'DANCE_UP_R': p(6, arms=[up_l, up_r], eyes='happy'),
            'DANCE_UP_L': p(-6, arms=[up_l, up_r], eyes='happy'),
            'DANCE_ONE': p(3, arms=[side_l, up_r], **glad),
            'REACH': p(sit=True, arms=reach),
            'REACH_SLEEPY': p(sit=True, arms=reach, eyes='half'),
            'SIT_EMPTY': p(sit=True, arms=[sit_l, sit_r]),
            'SIT_DOZE': p(sit=True, arms=[sit_l, sit_r], eyes='blink'),
            'SHY_BOW': p(4, eyes='shy', **hold),
            'SHY_BLUSH': p(4, eyes='shy', blush='shy', **hold),
            'SHY_HANDS': p(4, eyes='shy', blush='shy', **together),
            'YAWN': p(-3, eyes='squeeze', mouth='yawn', **hold),
            'DROWSY': p(eyes='half', **hold),
            'DOZE': p(eyes='blink', **hold),
            'LIE': p(lie=True, eyes='blink'),
            'LIE_HALF': p(lie=True, eyes='half'),
            'LIE_AWAKE': p(lie=True),
            'THINK_CHIN': p(arms=chin, **near),
            'THINK_UP': p(arms=chin, eyes='up', **near),
            'THINK_TILT': p(-5, arms=chin, eyes='up', **near),
            'SCRATCH_A': p(-5, arms=scratch(0, 0), eyes='squeeze', **far),
            'SCRATCH_B': p(-5, arms=scratch(1.2, -1.6), eyes='squeeze', **far),
            'EUREKA': p(**glad, **hold),
            'LOOK_CALC': p(eyes='look_down', **hold),
            'ANGRY': p(**angry, **hold),
            'RAISE': p(obj=up_at, obj_top=True, arms=up_arms, **angry),
            'WINDUP': p(-9, obj=back_at, obj_top=True, arms=back_arms, **angry),
            'THROW': p(8, arms=throw, **(angry | {'mouth': 'yawn'})),
            'SMUG': p(arms=sides, **glad),
            'EMPTY': p(arms=sides),
            'EMPTY_DOWN': p(arms=sides, eyes='look_down'),
            'REGRET': p(5, arms=sides, eyes='sad', mouth='frown'),
            'SAD_WALK': p(arms=sides, eyes='sad', mouth='frown'),
            'HOLD': p(**hold),
            'SIT_SET_CALC': p(sit=True, arms=[arm((lx + 0.4, ly + 8), (3.6, 42.0)), sit_r]),
            **{f'TYPE_{name}_{look}': p(lean, sit=True, arms=typing(*lift), eyes=eyes)
               for name, lift in (('HOVER', (-1.6, -1.6)), ('DOWN', (0, 0)), ('L', (0, -2)), ('R', (-2, 0)))
               for look, lean, eyes in (('KEYS', 0, 'look_down'), ('SCREEN', 4, 'calm'))},
            'HELLO_LOOK': p(eyes='you', **hold),
            'HELLO_TILT': p(5, eyes='you', **hold),
            'HELLO_UP': p(5, eyes='you', **wave(0, 0)),
            'HELLO_WAVE_A': p(5, eyes='you', mouth='smile', **wave(-2.0, 1.6)),
            'HELLO_WAVE_B': p(5, eyes='you', mouth='smile', **wave(2.0, -1.4)),
            'HELLO_SMILE': p(5, **glad, **hold),
        }

    def info(self):
        base = [int(self.pal[self.fur[2]][i:i + 2], 16) for i in (1, 3, 5)]
        if sum(base) < 240:  # the shape has to stand out on a dark desktop
            base = [min(255, c + 90) for c in base]
        watch = self.spec.get('watch', {})
        return {
            'name': self.spec['name'], 'slug': self.spec['slug'], 'species': self.spec['species'],
            'object': self.object_name.lower(), 'action': self.action, 'rim': '#%02x%02x%02x' % tuple(base),
            'port': 47400 + sum(ord(c) * 31 ** i for i, c in enumerate(self.spec['slug'])) % 2000,
            'watch_typing': bool(watch.get('typing', False)),
            'watch_claude_app': bool(watch.get('claude_app', False)),
        }


def cropped(pixels):
    """{(x, y): letter} as [x, y, rows]."""
    x0, x1 = min(p[0] for p in pixels), max(p[0] for p in pixels)
    y0, y1 = min(p[1] for p in pixels), max(p[1] for p in pixels)
    return [x0, y0, [''.join(pixels.get((x, y), '.') for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)]]


# ---- checking and writing ----

def pose_sheet(pet, poses, out, s=4, cols=7):
    from PIL import Image, ImageDraw
    colors = {'W': '#fffbe8', 'C': '#d3d9e2', 'c': '#aab2c0', 'R': '#6fa8ea', 'A': '#eda31c', 'a': '#ffd84f',
              'V': '#c9e7ff', **pet.pal}
    standing, _ = pet.pose(obj=pet.hold, paws=pet.hold_paws(), feet='stand', parts=True)
    shown = {'STANDING': cropped({(x + SX, y + SY): c for (x, y), c in standing.items()}), **poses}
    n = (len(shown) + cols - 1) // cols
    img = Image.new('RGB', (cols * (W * s + 6), n * (H * s + 20)), '#6b7a8f')
    d = ImageDraw.Draw(img)
    for i, (name, (x0, y0, rows)) in enumerate(shown.items()):
        ox, oy = i % cols * (W * s + 6), i // cols * (H * s + 20)
        d.rectangle([ox, oy, ox + W * s - 1, oy + H * s - 1], fill='#dfe5ec' if i % 2 else '#8a97aa')
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != '.':
                    X, Y = ox + (x0 + x) * s, oy + (y0 + y) * s
                    d.rectangle([X, Y, X + s - 1, Y + s - 1], fill=colors[ch])
        d.text((ox + 4, oy + H * s + 4), name, fill='white')
    img.save(out)


def write(pet, poses, source, folder, out):
    marker = out / 'desktop' / 'pet_data.json'
    if out.exists() and any(out.iterdir()) and not marker.exists():
        raise Bad(f'{out} has other files in it; choose a new or empty folder')
    info = pet.info()
    out.mkdir(parents=True, exist_ok=True)
    for part in ('desktop', 'mod'):
        shutil.copytree(TEMPLATE / part, out / part, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
    for name in ('install.py', 'README.md'):
        shutil.copy(TEMPLATE / name, out / name)
    for path in [out / 'README.md', *(p for p in (out / 'mod').rglob('*') if p.is_file())]:
        text = path.read_text(encoding='utf-8')
        for key, value in (('NAME', info['name']), ('SLUG', info['slug']), ('SPECIES', info['species']), ('OBJECT', info['object'])):
            text = text.replace('{{' + key + '}}', value)
        path.write_text(text, encoding='utf-8')
    frames = pet.frames()
    marker.write_text(json.dumps({'INFO': info, 'FRAMES': frames, 'POSES': poses}), encoding='utf-8')
    (out / 'mod' / 'hooks' / 'frames.js').write_text(
        '// Generated by build_pet.py from source/pet.json: the pixel frames. Edit that, not this file.\n'
        'export const FRAMES = ' + json.dumps(frames, indent=1) + '\n', encoding='utf-8')
    (out / 'source').mkdir(exist_ok=True)
    if source.resolve() != (out / 'source' / 'pet.json').resolve():
        shutil.copy(source, out / 'source' / 'pet.json')
        if pet.spec['body'].get('grid'):
            target = out / 'source' / pet.spec['body']['grid']
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(folder / pet.spec['body']['grid'], target)
    views = out / 'preview'
    views.mkdir(exist_ok=True)
    pose_sheet(pet, poses, views / 'poses.png')
    app = [sys.executable, '-B', str(out / 'desktop' / 'pet_desktop.pyw')]
    for args in (['--icon', str(out / 'desktop' / 'pet.ico')], ['--snapshot', str(views / 'moods-light.png')],
                 ['--snapshot', str(views / 'moods-dark.png'), '--dark'], ['--skills', str(views / 'skills-light.png')],
                 ['--skills', str(views / 'skills-dark.png'), '--dark'], ['--typing', str(views / 'typing.png')]):
        subprocess.run(app + args, check=True)


def main():
    ap = argparse.ArgumentParser(description='Build a desktop pet and its Claude Code mod from pet.json.')
    ap.add_argument('spec')
    ap.add_argument('--out', help='the folder to build into')
    ap.add_argument('--check', action='store_true', help='only draw the pose sheet')
    a = ap.parse_args()
    source = pathlib.Path(a.spec)
    try:
        spec = json.loads(source.read_text(encoding='utf-8'))
        pet = Pet(spec, source.resolve().parent)
        poses = pet.poses()
        for note in pet.warnings():
            print('look at this:', note)
        if a.check or not a.out:
            sheet = source.with_name('poses.png')
            pose_sheet(pet, poses, sheet)
            print(f'{len(poses)} poses drawn -> {sheet}')
            return
        write(pet, poses, source, source.resolve().parent, pathlib.Path(a.out))
        print(f"{spec['name']} is built in {a.out}. Look at preview/, then run install.py on Windows.")
    except (Bad, json.JSONDecodeError, FileNotFoundError) as problem:
        sys.exit(f'Not built: {problem}')


if __name__ == '__main__':
    main()
