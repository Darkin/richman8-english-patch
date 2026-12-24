#!/usr/bin/env python3
"""English patch for Richman 8. Usage: patch.py install|uninstall [game folder]"""
import hashlib
import os
import shutil
import sys

BACKUP = 'english-patch-backup'
USUAL = [r'C:\Program Files (x86)\Steam\steamapps\common', r'C:\Program Files\Steam\steamapps\common',
         r'D:\SteamLibrary\steamapps\common', r'E:\SteamLibrary\steamapps\common']


class Problem(Exception):
    pass


def is_game(d):
    return all(os.path.isfile(os.path.join(d, *p)) for p in (('config', 'string.bin'), ('texture', 'tex0000.dat')))


def find_game(given):
    if given:
        if is_game(given):
            return given
        raise Problem(f'This does not look like the Richman 8 folder:\n  {given}\n'
                      'It should contain Richman8.exe and the folders "config" and "texture".')
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (os.getcwd(), here, os.path.dirname(here)):
        if is_game(d):
            return d
    for root in USUAL:
        if os.path.isdir(root):
            for name in sorted(os.listdir(root)):
                if is_game(os.path.join(root, name)):
                    return os.path.join(root, name)
    answer = input('Drag the Richman 8 folder onto this window and press Enter:\n> ').strip().strip('"')
    return find_game(answer or '(nothing entered)')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def originals():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'english_patch', 'originals.sha256')
    with open(path) as f:
        return {l.split()[1]: l.split()[0] for l in f if l.strip()}


def path_in(root, name):
    return os.path.join(root, *name.split('/'))


def read_file(path):
    with open(path, 'rb') as f:
        return f.read()


def write_file(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.new', 'wb') as f:
        f.write(data)
    os.replace(path + '.new', path)


def load_originals(game):
    """The untouched files: from the game, or from our backup if the patch is already installed."""
    found = {}
    for name, digest in originals().items():
        for root in (game, os.path.join(game, BACKUP)):
            p = path_in(root, name)
            if os.path.isfile(p):
                data = read_file(p)
                if sha(data) == digest:
                    found[name] = data
                    break
        else:
            raise Problem(f'{name} is not the original Steam file, so nothing was changed.\n'
                          'It was changed by another patch, or your game is a different version.\n'
                          'In Steam: right-click the game > Properties > Installed Files >\n'
                          '"Verify integrity of game files", then run this again.')
    return found


def install(game):
    try:
        from english_patch import pictures, translate
        from english_patch.files import Archive
    except ImportError:
        raise Problem('Pillow is missing. Run:  python -m pip install -r requirements.txt')
    print('Checking the game files...')
    source = load_originals(game)
    backup = os.path.join(game, BACKUP)
    print('Saving the originals in', backup)  # nothing in the game is changed before everything is ready
    for name, data in source.items():
        write_file(path_in(backup, name), data)
    print('Translating the text...')
    new = translate.all_files(source.__getitem__)
    print('Drawing the English buttons...')
    small = Archive(path_in(backup, 'texture/tex0001.dat'))
    big = Archive(os.path.join(game, 'texture', 'tex0000.dat'))

    def read(name):
        n = name.encode('cp950')
        return (small if n in small.entries else big).read(n)

    # the game prefers pictures in tex0001.dat, so the big tex0000.dat is only read, never changed
    contents = {n: small.read(n) for n in small.entries}
    try:
        contents.update((n.encode('cp950'), d) for n, d in pictures.draw_all(read).items())
    except (KeyError, ValueError):
        raise Problem('tex0000.dat is not the version this patch was made for. The game was not changed.')
    new['texture/tex0001.dat'] = small.pack(contents)
    if set(new) != set(source):
        raise Problem('Internal error: file lists differ. The game was not changed.')
    for name, data in new.items():
        write_file(path_in(game, name), data)
    print(f'Done. {len(new)} files are now in English. Run the uninstaller to go back to Chinese.')


def uninstall(game):
    backup = os.path.join(game, BACKUP)
    if not os.path.isdir(backup):
        raise Problem('No backup found, so the patch does not seem to be installed here.')
    known = originals()
    data = {}
    for name, digest in known.items():
        p = path_in(backup, name)
        if not os.path.isfile(p) or sha(read_file(p)) != digest:
            raise Problem(f'The backup of {name} is missing or damaged. Nothing was changed.\n'
                          'Use "Verify integrity of game files" in Steam instead.')
        data[name] = read_file(p)
    for name, d in data.items():
        write_file(path_in(game, name), d)
    shutil.rmtree(backup)
    print('Done. The game is back to the original Chinese.')


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('install', 'uninstall'):
        print(__doc__)
        return 2
    try:
        game = find_game(sys.argv[2] if len(sys.argv) > 2 else None)
        print('Game folder:', game)
        (install if sys.argv[1] == 'install' else uninstall)(game)
    except Problem as e:
        print('\n' + str(e))
        return 1
    except PermissionError as e:
        print(f'\nWindows would not allow a change to {e.filename}.\nClose the game and try again.')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
