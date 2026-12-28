# Troubleshooting

**`python` opens the Microsoft Store, or is not found.** Install Python from python.org with "Add python.exe to PATH" on, then open a new PowerShell window.

**Nothing appears.** In PowerShell, in the `desktop` folder, run `python pet_desktop.pyw`; with `python` instead of `pythonw`, errors are shown. If it ends at once with no message, the pet is already running: look in the bottom-right corner of the main screen.

**It does not follow Claude Code.** Open a new session; only new ones load the mod. Then check that `CLAUDE_CODE_PLUGIN_DIRS` in the `env` part of `~/.claude/settings.json` includes the pet's `mod` folder, and that the folder was not moved. Mods need a recent Claude Code, and an organization can turn them off.

**The folder was moved.** Run `python install.py` again from the new place, and take the old `mod` path out of `CLAUDE_CODE_PLUGIN_DIRS`. If it says a shortcut belongs to something else, delete the old shortcut first.

**It does not react to typing or to the Claude app.** Both are off until they are turned on in the right-click menu. Windows does not report keys typed into programs that run as administrator.

**Several pets.** They can run side by side, if each has its own `slug`. The settings variable then holds several folders, separated by `;`.

**Where its data is.** `~/.claude/pets/<slug>/`: size, place, what it reacts to, and the current mood of each session. Nothing is sent anywhere.
