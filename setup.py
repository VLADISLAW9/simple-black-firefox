"""Install Simple Black Firefox into a closed Firefox profile."""
import argparse
import configparser
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
NAME = 'simple-black-firefox'
STYLES = ('userChrome.css', 'userContent.css')
CLOCK = ('index.html', 'clock.js', 'house.svg', 'manifest.json')


def profiles():
    home = Path.home()
    if sys.platform == 'darwin':
        base = home / 'Library/Application Support/Firefox'
    elif os.name == 'nt':
        base = Path(os.environ['APPDATA']) / 'Mozilla/Firefox'
    else:
        base = home / '.mozilla/firefox'
    ini = configparser.ConfigParser(interpolation=None)
    ini.read(base / 'profiles.ini', encoding='utf-8-sig')
    return [(ini[s]['Name'], (base / ini[s]['Path']).resolve())
            for s in ini if s.startswith('Profile') and 'Path' in ini[s]]


def write(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    os.replace(tmp.name, path)


def pref_keys(settings):
    return tuple(('user_pref("' + key + '",').encode() for key in settings)


def update(profile, remove=False, theme_only=False):
    chrome = profile / 'chrome'
    target = chrome / NAME
    prefs = profile / 'prefs.js'
    if not prefs.is_file() or any(p.is_symlink() for p in
            [chrome, target, prefs, *(chrome / s for s in STYLES)]):
        raise ValueError('Нужна папка профиля с prefs.js без символьных ссылок.')
    if os.name == 'nt':
        if (profile / 'parent.lock').exists():
            raise ValueError('Закройте Firefox и повторите.')
    else:
        import fcntl
        if (profile / 'lock').is_symlink():
            raise ValueError('Закройте Firefox и повторите.')
        lock = (profile / '.parentlock').open('a+b')
        fcntl.lockf(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    try:
        apply_changes(profile, target, prefs, remove, theme_only)
    finally:
        if os.name != 'nt':
            lock.close()


def apply_changes(profile, target, prefs, remove, theme_only):
    chrome = target.parent
    state = target / 'installation.json'
    if target.exists() and not state.is_file():
        raise ValueError('Папка темы занята.')
    if remove and not state.exists():
        raise ValueError('Тема не установлена.')
    settings = {'toolkit.legacyUserProfileCustomizations.stylesheets': True,
                'sidebar.verticalTabs': True}
    if sys.platform == 'darwin':
        settings['widget.macos.native-context-menus'] = False
    if not theme_only:
        settings.update({'browser.startup.homepage': (target / 'index.html').as_uri(),
                         'browser.startup.page': 1})
    raw = prefs.read_bytes()
    if state.exists():
        meta = json.loads(state.read_text(encoding='utf-8'))
        if not remove and settings != meta['settings']:
            raise ValueError('Сначала удалите предыдущую установку.')
        settings = meta['settings']
    else:
        meta = dict(settings=settings, original=[line.decode() for line in raw.splitlines(True)
                    if line.lstrip().startswith(pref_keys(settings))],
                    created=[s for s in STYLES if not (chrome / s).exists()])
    backup = Path(tempfile.mkdtemp(prefix=NAME+'-backup-', dir=profile))
    print('Backup', backup)
    for file in [prefs, *(chrome / s for s in STYLES)]:
        if file.exists():
            shutil.copy2(file, backup)
    if target.exists():
        shutil.copytree(target, backup / NAME)
    if not remove:
        target.mkdir(parents=True, exist_ok=True)
        write(state, json.dumps(meta).encode())
        for s in (*STYLES, 'sidebar.css', 'Lucide-LICENSE.txt'):
            write(target / s, (ROOT / 'chrome' / s).read_bytes())
        for s in CLOCK:
            write(target / s, (ROOT / 'extension' / s).read_bytes())
    for s in STYLES:
        file = chrome / s
        data = file.read_bytes() if file.exists() else b''
        rule = f'@import url("{NAME}/{s}");\n'.encode()
        bom = b'\xef\xbb\xbf' if data.startswith(b'\xef\xbb\xbf') else b''
        body = data[len(bom):].replace(rule, b'')
        if remove and not body and s in meta['created']:
            file.unlink(missing_ok=True)
        else:
            write(file, bom + (b'' if remove else rule) + body)
    kept = b''.join(line for line in raw.splitlines(True)
                    if not line.lstrip().startswith(pref_keys(settings)))
    if kept and not kept.endswith(b'\n'):
        kept += b'\n'
    values = meta['original'] if remove else [
        f'user_pref("{key}", {json.dumps(value)});\n' for key, value in settings.items()]
    write(prefs, kept + ''.join(values).encode())
    if remove:
        shutil.rmtree(target)
    print('Готово', profile)


def build():
    dist = ROOT / 'dist'
    dist.mkdir(exist_ok=True)
    with zipfile.ZipFile(dist / 'simple-black-clock.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for name in CLOCK:
            z.write(ROOT / 'extension' / name, name)
    with zipfile.ZipFile(dist / (NAME+'.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for name in ['README.md','docs/preview.png','setup.py','install.sh','install.ps1','test_setup.py',
                     *('chrome/'+s for s in (*STYLES,'sidebar.css','Lucide-LICENSE.txt')),
                     *('extension/'+s for s in CLOCK)]:
            z.write(ROOT / name, NAME+'/'+name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['install','uninstall','list','build'], default='install', nargs='?')
    parser.add_argument('--profile', type=Path)
    parser.add_argument('--theme-only', action='store_true')
    args = parser.parse_args()
    if args.action == 'build':
        return build()
    choices = profiles()
    if args.action == 'list' or (not args.profile and len(choices) != 1):
        for name, path in choices:
            print(name, path)
        if args.action != 'list':
            parser.error('Укажите --profile "путь к профилю"')
        return
    update((args.profile or choices[0][1]).resolve(), args.action == 'uninstall', args.theme_only)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
