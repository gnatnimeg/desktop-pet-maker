# How Kapi was made

Kapi is the capybara this skill was made from. Her final version is in `examples/kapi`. This is how the work went, so that you can expect the same turns with other pets.

## The request

A pixel-art capybara, warm brown with a lighter belly, a small navy graduation cap with a yellow tassel, a gray calculator in her paws, standing upright and turned a little to the right. She should breathe, type while Claude works, jump, sulk under a rain cloud, and go for a walk. **Preview first, install after a yes.**

## The rounds

| Round | What the person said | What was wrong | What changed |
| --- | --- | --- | --- |
| 1 | "Not capybara enough. Rounder and cuter, like this picture" | Drawn from an idea of the animal, on 32x32 | Shape taken from a reference picture |
| 2 | "I want the base color to match the picture I sent" | Colors were chosen by eye | Colors sampled from the picture's pixels |
| 3 | "Not round enough, use more pixels" | 32x32 cannot hold smooth curves | 48x48, which this skill uses from the start |
| 4 | "Now it is too round and not realistic. Follow the shape in this one" | A ball is not a capybara | Taller body, smaller head |
| 5 | "It looks like a dog now" | A tapering snout, and a neck | No neck, a boxy snout |
| 6 | "Still like a dog" | The real cause: a step between forehead and snout. Dogs have one, capybaras do not | One straight line from crown to nose, a deep blunt snout, a small eye high up |
| 7 | "Good. Now the curve of the body" | The body was a plain loaf | Edges measured from the reference: a long curved back, a tuck under the chin, a wide bottom. **The approved head was left alone** |
| | "That is it. Install it" | | |

## What to take from it

- The outline decides the animal. Rounds 4 to 7 were all about the outline.
- When a fix does not help (round 5), the cause was guessed wrong. Look for another one.
- Keep what was approved, exactly.
- A reference is for learning proportions and colors. The pet is still drawn anew: her cap, calculator and pixels are her own.

## What came after

The skills were added one request at a time, and every pet now has them: dance party, get shy, take a nap, think hard, rage quit, and say hello, then the laptop that comes out when the person types. Later corrections became rules that are built in:

- Effects, outline and shadow follow the light or dark Windows theme. Dark dots and notes used to vanish on a dark desktop.
- The menu is one list with short English names, without numbers or dividers.
- She says hi when Windows starts, when she is opened again, and when the laptop wakes.
- The panel inside Claude does not open by itself. The pet on the desktop is the one people want.
- She follows every Claude Code session, not only the one she was made in.
