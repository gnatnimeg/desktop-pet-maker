"""Installs this pet on Windows, or takes it off again.

    python install.py                 shortcuts, Claude Code mod, and start the pet
    python install.py --no-startup    the same, without starting it with Windows
    python install.py --remove        removes the shortcuts and the mod entry

Run it in your own PowerShell window. Shortcuts made from inside another app can end up
where only that app sees them. Keep this folder where it is afterwards: the shortcuts
and the mod point to it.
"""
import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP = HERE / 'desktop' / 'pet_desktop.pyw'
ICON = HERE / 'desktop' / 'pet.ico'
MOD = HERE / 'mod'
INFO = json.loads((HERE / 'desktop' / 'pet_data.json').read_text(encoding='utf-8'))['INFO']
SETTINGS = Path.home() / '.claude' / 'settings.json'
VARIABLE = 'CLAUDE_CODE_PLUGIN_DIRS'


def powershell(script, **values):
    """Runs a script with its values passed in the environment, so no path is read as code."""
    done = subprocess.run(['powershell', '-NoProfile', '-Command', script], capture_output=True, text=True,
                          env={**os.environ, **{f'PET_{k}': str(v) for k, v in values.items()}})
    if done.returncode:
        raise OSError(done.stderr.strip() or 'PowerShell failed')
    return done.stdout.strip()


def shortcut(folder):
    """The path of this pet's shortcut in 'Programs' (the Start menu) or 'Startup'."""
    return Path(powershell(f"[Environment]::GetFolderPath('{folder}')")) / f"{INFO['name']}.lnk"


def ours(link):
    """Whether a shortcut starts this pet, and not some other program of the same name."""
    return str(APP).lower() in powershell(
        '(New-Object -ComObject WScript.Shell).CreateShortcut($env:PET_LINK).Arguments', LINK=link).lower()


def add_shortcut(folder):
    link = shortcut(folder)
    if link.exists() and not ours(link):
        print(f'Skipped: {link} already exists and belongs to something else.')
        return
    pythonw = Path(sys.executable).with_name('pythonw.exe')
    powershell('$s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:PET_LINK); '
               '$s.TargetPath = $env:PET_EXE; $s.Arguments = \'"\' + $env:PET_APP + \'"\'; '
               '$s.WorkingDirectory = $env:PET_DIR; $s.IconLocation = $env:PET_ICON + ",0"; $s.Save()',
               LINK=link, EXE=pythonw, APP=APP, DIR=APP.parent, ICON=ICON)
    print(f'Shortcut: {link}')


def remove_shortcut(folder):
    link = shortcut(folder)
    if link.exists() and ours(link):
        link.unlink()
        print(f'Removed: {link}')


def change_settings(add, settings=SETTINGS):
    """Adds the mod's folder to Claude Code's settings, or takes it out; the rest stays as it is."""
    try:
        data = json.loads(settings.read_text(encoding='utf-8-sig')) if settings.exists() else {}
        env = data.setdefault('env', {})
        if not isinstance(env, dict) or not isinstance(env.get(VARIABLE, ''), str):
            raise ValueError('its "env" is not what was expected')
    except (ValueError, AttributeError) as problem:
        print(f'The mod was not changed: {settings} could not be read ({problem}).')
        print(f'By hand: in "env", "{VARIABLE}" should {"include" if add else "not include"} {MOD}')
        return False
    before = [p for p in env.get(VARIABLE, '').split(os.pathsep) if p]
    after = [p for p in before if os.path.normcase(p) != os.path.normcase(str(MOD))] + ([str(MOD)] if add else [])
    if before == after:
        return True
    if after:
        env[VARIABLE] = os.pathsep.join(after)
    else:
        env.pop(VARIABLE, None)
        if not env:
            data.pop('env')
    settings.parent.mkdir(parents=True, exist_ok=True)
    if settings.exists():
        backup = settings.with_name(f"settings.backup-{time.strftime('%Y%m%d-%H%M%S')}.json")
        shutil.copy2(settings, backup)
        print(f'Backup of your settings: {backup}')
    fresh = settings.with_name('settings.json.new')
    fresh.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    os.replace(fresh, settings)
    print(f'Claude Code mod {"added to" if add else "removed from"} {settings}')
    return True


def main():
    ap = argparse.ArgumentParser(description=f"Install or remove {INFO['name']}.")
    ap.add_argument('--remove', action='store_true')
    ap.add_argument('--no-startup', action='store_true', help='do not start it with Windows')
    ap.add_argument('--no-mod', action='store_true', help='leave Claude Code alone')
    a = ap.parse_args()
    if sys.platform != 'win32':
        sys.exit('This pet needs Windows.')
    if a.remove:
        remove_shortcut('Programs')
        remove_shortcut('Startup')
        change_settings(False)
        print(f"Done. Right-click {INFO['name']} and choose Close, then delete this folder: {HERE}")
        return
    missing = [name for name, module in (('pillow', 'PIL'), ('tkinter', 'tkinter')) if not importlib.util.find_spec(module)]
    if 'tkinter' in missing:
        sys.exit('This Python has no tkinter. Install Python from python.org, then run this again.')
    if missing:
        sys.exit(f'Pillow is missing. Run this, then try again:\n  "{sys.executable}" -m pip install pillow')
    add_shortcut('Programs')
    if not a.no_startup:
        add_shortcut('Startup')
    if not a.no_mod:
        change_settings(True)
    subprocess.Popen([str(Path(sys.executable).with_name('pythonw.exe')), str(APP)], cwd=APP.parent)
    print(f"{INFO['name']} should be in the bottom-right corner now, saying hi.")
    print('New Claude Code sessions will move it; sessions already open need to be opened again.')


if __name__ == '__main__':
    main()
