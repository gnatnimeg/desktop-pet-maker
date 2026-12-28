# {{NAME}}

{{NAME}} is a pixel-art desktop pet ({{SPECIES}}) for Windows. It works while Claude Code works, jumps when a tool succeeds, sulks under a rain cloud when one fails, and goes for a walk when nothing has happened for a while.

## Install

You need Windows, Python 3 from python.org, and Pillow (`pip install pillow`). In your own PowerShell window, in this folder:

```powershell
python install.py
```

This adds shortcuts to the Start menu and to Startup, adds the mod to `~/.claude/settings.json` (after a backup), and starts {{NAME}}. Use `--no-startup` or `--no-mod` to leave those parts out, and `--remove` to undo it all. Keep this folder where it is.

## Use

- Drag {{NAME}} anywhere. Double-click for a jump.
- Right-click for skills, size, what it reacts to, and closing it.
- To bring it back after closing: Windows key, type {{NAME}}, Enter.
- In Claude Code, `/{{SLUG}}` shows {{NAME}} in a panel for that session. `/{{SLUG}} off` hides it.

## Privacy

Both of these can be turned on and off in the right-click menu:

- **React to my typing** notes when a key is pressed, never which key. Nothing is saved or sent.
- **React to the Claude app** asks Windows whether the Claude window has a Stop button. It never reads the chat.

## Change it

The drawing and its settings are in `source/pet.json`. Change them and build again with the [desktop-pet-maker](https://github.com/gnatnimeg/desktop-pet-maker) skill.
