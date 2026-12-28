# pet.json

One file describes the pet. Coordinates are pixels in the 48x48 drawing: x goes right, y goes down, and 0,0 is the top left. Shapes may use fractions.

## Settings

| Key | Needed | Meaning |
| --- | --- | --- |
| `name` | yes | Letters, digits, spaces, hyphens; at most 24 |
| `slug` | yes | Lowercase name for its command and data folder, such as `miso`. Two pets need different slugs |
| `species` | yes | A few words, such as `orange tabby cat` |
| `palette` | yes | Letter to color, such as `"F": "#d9a262"` |
| `body` | yes | The drawing (below) |
| `fur` | yes | `[base, light, shade]` letters, for arms and the lying body. One letter works for a flat color |
| `head` | yes | `[x0, y0, x1, y1]`, the box around the head. Used for raised arms, scratching and lying down |
| `neck` | no | The first row of the body under the head. Default: one below the head box |
| `shoulders` | yes | `[[left x, y], [right x, y]]`, where the arms start |
| `feet` | yes | `[[left x, y], [right x, y]]`, centers of the feet; y is usually 45.4 |
| `face` | yes | Eyes, mouth, blush (below) |
| `object` | yes | What it holds (below) |
| `hold` | yes | `[x, y]`, the top left of the held object's 11x11 box |
| `arm`, `paw`, `foot`, `loaf` | no | `[base, light, shade]` where these differ from `fur`: socks, orange feet, another body color when lying down |
| `arm_radius` | no | Default 2.3 |
| `foot_radius` | no | `[x, y]`, default `[4.2, 2.2]` |
| `watch` | no | `{"typing": false, "claude_app": false}`: what it reacts to when first started. Ask the person before setting either to true |

## Palette letters

Free for the pet: `0-9 B D E F H J L M N S U X Z b d f h j k l m q s t x y z`

These have a default color that the pet may change:

| Letter | Used for | Default |
| --- | --- | --- |
| `o` | outline | `#2a140b` |
| `e` | eyes | `#1c0a02` |
| `w` | glint in the eyes | `#ffffff` |
| `n` | mouth and sad brows | `#3a1d0c` |
| `r` | blush, inside of the mouth | `#f09a8a` |

The other letters belong to effects, the laptop and ready-made objects. `#ff00fe` cannot be used: it is the window's see-through color.

## body

```json
"body": {
  "grid": "body.txt",
  "axis": 21.5,
  "steps": [ ... ]
}
```

`grid` is a file of 48 rows of 48 letters, `.` for empty, such as the one `pixelize.py` writes. `steps` are drawn over it in order. Give either or both. `axis` is the x that `mirror` flips around (default 23).

Each step has one shape:

| Shape | Value |
| --- | --- |
| `ellipse` | `[cx, cy, rx, ry]` |
| `squircle` | `[cx, cy, rx, ry, n]`; n 2 is an ellipse, 3 is boxier |
| `rect` | `[x0, y0, x1, y1]`, both corners included |
| `poly` | `[[x, y], ...]` |
| `pixels` | `[[x, y], ...]`, single pixels |
| `rows` | `[x, y, ["FF.F", ...]]`, letters placed from x, y. A space leaves what is there, `.` erases |

and these options:

- `fill`: a letter, or `[base, light, shade]`, lit from the top right. `"."` erases.
- `inside: true`: paints only where there already is something. Use it for bellies, patches and markings.
- `line: true`: draws a dark line where the shape meets what is under it. Use it for a head over a body, or a collar.
- `mirror: true`: draws it a second time, flipped around `axis`.

The outer outline is added by itself. Do not draw it.

## face

```json
"face": {
  "eyes": [[14, 12], [25, 12]],
  "eye_style": "big",
  "mouth": [21, 18],
  "blush": [[12, 18], [30, 18]],
  "always_blush": true
}
```

- `eyes`: two for a pet that faces the viewer, one for a pet turned to the right. Each is the **top-left pixel** of the open eye.
- `eye_style`: `small` is 2x3 pixels, `big` is 4x5.
- `mouth_style`: `front` or `side`. It follows the number of eyes unless you set it. The anchor is the middle of the mouth.
- `blush`: centers of the cheeks. They color when it is shy or angry; with `always_blush` they always show a little.

Draw the nose or beak in the body.

## object

A ready-made one: `{"preset": "mug"}`. Presets: `calculator`, `phone`, `mug`, `book`, `gamepad`. Its colors can be changed with a `palette` for its letters `q` and `s`.

Or your own, at most 11x11:

```json
"object": {
  "name": "fish",
  "rows":   [".oooo..o", "ozzzzooo", "ozwzzzzo", "ozzzzooo", ".oooo..o"],
  "rows_2": [".oooo..o", "ozzzzooo", "ozwzzzzo", "ozzzzooo", ".oooo.o."],
  "palette": {"z": "#6fb7d9"}
}
```

Either kind may have an `action`, the menu's name for working with it, such as `"Type on calculator"`. Ready-made objects have one already.

`rows_2` is the second picture while the pet works (a changing screen, steam). Without it the object stays still. Draw its outline with `o`. Its palette is its own, so letters may repeat the pet's.
