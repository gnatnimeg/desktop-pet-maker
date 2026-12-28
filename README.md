# Desktop pet maker

A [Claude](https://claude.com/claude-code) skill that turns a picture you upload into your own pixel-art desktop pet for Windows.

![From a reference picture to a pixel-art pet](docs/from-picture-to-pet.png)

You give Claude a picture of your cat, your drawing, or your own character. Claude redraws it as pixel art, and the scripts in this skill turn that drawing into 49 poses, a floating desktop pet, and a Claude Code mod.

![Two pets made with this skill](docs/pets.gif)

## What every pet can do

- **Follow Claude Code**: it works while a tool runs, jumps when it succeeds, and sulks under a rain cloud when it fails
- **Skills** in its right-click menu: dance, be shy, nap, think, lose its temper (and regret it), say hi
- **Walk around** when nothing has happened for a while
- **Type along** on a little laptop when you type (off until you turn it on)
- **React to the Claude app** while a reply is being written (off until you turn it on)
- Be dragged anywhere, in three sizes, on light and dark desktops

## Install the skill

In Claude Code:

```
/plugin marketplace add gnatnimeg/desktop-pet-maker
/plugin install desktop-pet-maker@desktop-pet-maker
```

Or copy the folder `skills/desktop-pet-maker` into `~/.claude/skills/`.

## Make a pet

Start a new session, attach a picture, and ask:

> Make a desktop pet from this picture. Her name is Luna and she holds a mug.

Claude shows you the poses, changes what you do not like, and builds a folder with the pet in it. Then you run `python install.py` in that folder, in your own PowerShell window.

Good pictures show the whole character on a plain background. Photos work too: Claude then draws an upright version with the same colors and markings.

## What you need

- To make a pet: Claude Code, and Python 3 with Pillow
- To run it: Windows, Python 3 from [python.org](https://www.python.org/downloads/), and Pillow (`python -m pip install pillow`)

The pet does not run on macOS or Linux. The mod works in Claude Code (the terminal, and the Code tab of the desktop app), not in ordinary chats.

## Privacy

The pet sends nothing anywhere. If you turn on typing, it notes when a key goes down, never which key. If you turn on the Claude app, it asks Windows whether the Claude window has a Stop button and does not read the chat.

Please use your own pets, drawings and characters, or ones you have permission to use.

## Without Claude

The scripts also work by hand. Copy one of the [examples](skills/desktop-pet-maker/examples), change its `pet.json` ([all settings](skills/desktop-pet-maker/reference/pet-json.md)), and run:

```
python skills/desktop-pet-maker/scripts/build_pet.py pet.json --out my-pet
```

## Status

The drawings, the mod's logic and the installer's settings changes were tested on Linux, with the Windows parts simulated. The generated app comes from [Kapi](https://github.com/gnatnimeg/kapi), a capybara made for Windows, but a freshly generated pet has not been tried on many Windows computers yet. Please open an issue if yours misbehaves.

## License

[MIT](LICENSE)
