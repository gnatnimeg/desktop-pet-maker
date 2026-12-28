---
name: desktop-pet-maker
description: Turns a reference picture (a pet photo, a drawing, an original character) into a pixel-art desktop pet for Windows, with a Claude Code mod it reacts to. Use when someone wants a custom desktop pet, desktop mascot or pixel-art companion, or wants to change one made with this skill.
---

# Desktop pet maker

From one picture you make a 48x48 pixel-art character. The scripts here turn that one drawing into 49 poses, a floating Windows pet, and a Claude Code mod that tells the pet what Claude is doing.

Every pet can: breathe and blink, work while Claude Code runs a tool, jump when it succeeds, sulk under a rain cloud when it fails, go for a walk when nothing happens, dance, be shy, nap, think, lose its temper and regret it, say hi, and (if turned on) type along on a little laptop.

Its right-click menu has the same skills as Kapi, the capybara this was made from (`examples/kapi`): Relax, Type on calculator (or whatever it holds), Happy jump + stars, Sulk under a rain cloud, Go for a walk, Dance party, Get shy, Take a nap, Think hard, Calculator rage quit, Say hello. Typing along on the laptop is not in the menu; it happens when the person types.

Your real work is the drawing. The poses, animation, app and installer are done by the scripts, so do not rewrite them.

## What it needs

- To build: Python 3 with Pillow, on any system.
- To run the pet: Windows, Python 3 from python.org (it includes tkinter) and Pillow. Say this early if the person is on a Mac or Linux: you can still draw and preview the pet, but it will not run there.
- The mod runs in Claude Code (terminal, or the Code tab of the desktop app), not in an ordinary claude.ai chat. The floating pet works without the mod too; it just will not follow Claude Code.

## Steps

`SKILL_DIR` below is the folder this file is in. Work in a folder of the person's, not in `SKILL_DIR`.

### 1. Look at the picture and ask once

Open the reference and look at it. If there is none, ask for one, or offer to draw from a description.

Ask these in a single message, with your suggestion for each, and accept "you choose":

1. The pet's name.
2. What it holds: calculator, phone, mug, book, gamepad, or something of their own.
3. Whether it should react to their typing. It notes *when* a key goes down, never which key, and nothing is stored or sent. Off unless they say yes.
4. Whether it should react to the Claude desktop app. It asks Windows whether the Claude window shows a Stop button; it does not read the chat. Off unless they say yes.

Do not turn on 3 or 4 by yourself. Both can be changed later in the right-click menu.

If the picture is a well-known character that belongs to someone else, say so and offer an original pet inspired by the general idea (the animal, the colors, the mood) instead of a copy. A real person's face does not work at this size and is not what this is for; suggest their pet or a made-up character.

### 2. Make a first grid

```
python SKILL_DIR/scripts/pixelize.py picture.png --out work
```

Look at `work/guide.png`: the picture beside the grid, with coordinates. If the background was not removed cleanly, change `--tolerance`, or use `--crop x,y,w,h`.

Then choose:

- **Use the grid** when the picture is clean art of the whole character, upright, facing the viewer or a little to the right. See `examples/miso`.
- **Draw it from shapes** when it is a photo, a four-legged pose, a cropped body, or the grid is muddy. Take the colors, markings and proportions from the picture, and draw an upright character with `steps`. See `examples/pip`. This is the usual choice for photos.
- **Mix them**: a good head from the grid and a body from shapes.

### 3. Write pet.json

Read `reference/pet-json.md` for every setting and `reference/art-guide.md` for how to draw well at this size. Start from the closest example: `kapi` (turned to the right, round body, no neck, a hat), `miso` (facing the viewer, from a grid) or `pip` (drawn from shapes). Remember:

- **Take the colors from the picture itself** (`palette.json` has them), not from what the animal usually looks like. People notice when the base color is off.

- The body in the grid has **no eyes, mouth, arms, feet or held object**. The scripts draw and move those. Paint them out of the reference.
- The pet stands upright, even if the animal does not.
- Keep the two or three features that make this one recognizable (an ear, a patch, a collar) and drop the rest.

### 4. Check the poses and fix them

```
python SKILL_DIR/scripts/build_pet.py pet.json --check
```

This draws `poses.png` beside `pet.json`. Act on each "look at this" line, then **open the picture and look**. Enlarge the parts that are hard to see. Go through the checklist in `reference/art-guide.md`. Expect three to six rounds; do not stop at the first one that builds.

Compare the standing pose with the reference and ask yourself whether the owner would recognize it.

### 5. Show the drawing and ask, before building

Show the person `poses.png`, or an enlarged crop of STANDING and a few faces, and say in a line or two what you took from the picture and what you left out. Then ask what to change. **Wait for their yes before you build and install.** Kapi took seven rounds here, and they are what made her good.

When they correct you:

- **Find the cause, not only the symptom.** "It looks like a dog" is about proportions, not about detail. See "When it looks like the wrong animal" in `reference/art-guide.md`.
- **Change only what they named.** Keep the parts they said are good exactly as they are, and say that you did.
- **If they send another picture**, ask or work out what it is for: the colors, the outline, or the pose. Take only that from it.
- If the same complaint comes back after a fix, your idea of the cause was wrong. Try a different one instead of pushing the same change further.

`reference/how-kapi-was-made.md` shows these rounds from start to finish.

### 6. Build, and show the result

```
python SKILL_DIR/scripts/build_pet.py pet.json --out my-pet
```

Look at everything in `my-pet/preview/`, the dark sheets too. Then show the person `skills-light.png` or `skills-dark.png`, whichever matches their desktop. To change something, edit `pet.json` and build into the same folder again.

### 7. Install

The person runs this in **their own PowerShell window**, in the `my-pet` folder, once the folder is where it will stay:

```powershell
python -m pip install pillow
python install.py
```

Tell them first what it does: Start menu and Startup shortcuts, one entry in `~/.claude/settings.json` (backed up first), and starting the pet. `--no-startup` and `--no-mod` leave parts out; `--remove` takes it off again.

Have them run it instead of running it yourself: shortcuts created from inside a packaged app can land in a private copy of the Start menu where Windows does not see them.

If you are not on their computer, give them the `my-pet` folder as a zip.

Then:

- The pet appears in the bottom-right corner and waves. It does so again each time Windows starts.
- Drag it anywhere. Right-click for **Skills**, **Size**, and closing it. To bring it back: Windows key, type its name, Enter.
- Claude Code sessions that were already open must be opened again before the pet follows them.
- `/<slug>` in Claude Code shows the pet in a panel for that session, `/<slug> off` hides it. The panel never opens by itself.

Say plainly what you checked (the preview pictures) and what you did not (the pet on their real desktop), and ask them how it looks there. If something is wrong, see `reference/troubleshooting.md`.
