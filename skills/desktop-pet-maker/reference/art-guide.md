# Drawing a pet in 48x48

## Proportions

- The body fills rows 2 to 45. Row 0 stays free for the outline. The feet stand on row 45 to 47.
- The head is about half the height, and wider than the body. A big head keeps the face readable.
- The middle of the pet is near column 22 or 23. A tail may go left to column 2.
- Under the neck, stay left of column 38. The laptop goes there.
- Leave about 11 columns of chest for the held object.

## Where things go

For a pet of ordinary shape, start with these and adjust:

| | Facing the viewer (`miso`) | Turned to the right (`pip`; `kapi` for a long snout) |
| --- | --- | --- |
| `head` | `[9, 2, 33, 24]` | `[11, 2, 34, 24]` |
| `eyes` | `[[14, 12], [25, 12]]`, big | `[[27, 11]]`, small |
| `mouth` | `[21, 18]` | `[33, 19]` |
| `shoulders` | `[[13.5, 29.5], [29.5, 29.5]]` | `[[12.5, 27], [30.5, 27]]` |
| `feet` | `[[16.2, 45.4], [26.8, 45.4]]` | `[[16.5, 45.4], [28, 45.4]]` |
| `hold` | `[16, 28]` | `[18, 26]` |

## From a picture to shapes

1. Name what makes this one recognizable: ear shape, a patch over one eye, a white chest, a collar. Keep two or three.
2. Take 5 to 9 colors from the picture: base, light and shade of the main color, a second color, an accent or two. Pick slightly stronger colors than a photo has; photos turn gray at this size.
3. Draw from back to front: tail, body, belly, head, ears, markings, muzzle, nose, collar.
4. Markings are whole pixels in small groups. A stripe is 1 or 2 pixels wide. Single scattered pixels look like dirt.

## When it looks like the wrong animal

At 48 pixels the outline decides what animal it is. Compare outlines first, details last. Before drawing, write down what sets this animal apart from the ones it could be mistaken for:

| Animal | Its outline | Goes wrong as |
| --- | --- | --- |
| Capybara | Straight line from crown to nose, deep blunt snout, tiny ears, eyes high up, no neck | dog |
| Dog | A step between forehead and snout, a neck, larger ears | bear |
| Cat | Round flat face, short muzzle inside the face, pointed ears far apart | fox |
| Fox | Narrow pointed snout, big ears, white cheeks, thick tail with a light tip | cat, dog |
| Bear | Small round ears at the corners, short snout, wide shoulders | dog |
| Rabbit | Long ears, no visible snout, round cheeks | mouse |
| Hamster | Cheeks wider than the head, almost no neck or legs | mouse |
| Penguin, duck | Egg-shaped body, the beak is the only thing that sticks out | |

Other things people say, and what usually helps:

- **"Make it rounder" / "cuter"**: a larger head, lower and wider body, shorter legs. Not more detail.
- **"Too round, not realistic"**: bring back the animal's own outline: the line of the back, the chin, the wider bottom.
- **"The colors are off"**: sample them again from the picture.
- **"The body shape is wrong"**: measure the reference, row by row, as left and right edge, scale that to the grid, and draw those edges.

## Cleaning a grid from pixelize.py

- Paint over the eyes and mouth with the colors around them.
- Erase the arms, the feet, and anything held. Often it is quickest to erase everything under the head and draw the body from shapes, as `examples/miso` does.
- Leave the grid's own outline only where it is dark and even; the scripts add the outer one.
- Straighten ragged edges and close holes.

## Dark pets

Dark eyes on dark fur disappear, and so do blinks and smiles. Either give `e` a light color (yellow, green) and `w` a dark one for the pupil, or paint a lighter patch around the eyes. On a dark desktop the app adds a light rim, so a dark body is fine.

## Checklist for poses.png

- **STANDING**: would the owner recognize it? Is only one pair of arms and feet there?
- **Faces**: both eyes on the face, level, not touching the muzzle or the edge. Blinks (`DOZE`), smiles (`SMUG`), `ANGRY` and `REGRET` can be told apart.
- **Holding**: paws at both sides of the object, chin not covered by it.
- **DANCE_UP, RAISE, WINDUP**: arms start at the shoulders and do not cross the face. If they do, move `shoulders` or correct `head`.
- **SCRATCH**: the paw reaches the side of the head.
- **SIT, TYPE**: no doubled collar or cut marking; if there is, move `neck` or the marking.
- **LIE**: the head rests on the ground, with the body behind it.
- **THROW**: the held object is gone from the chest.

Then check the sheets in `preview/`: `moods-dark.png` (does the outline still read?), `skills-light.png`, and `typing.png` (are the hands at the laptop?).
