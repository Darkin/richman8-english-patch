"""Used when building the Windows installer: collects the licenses of everything packed into it."""
import os
import sys
from importlib.metadata import files


def package(name):
    found = [f for f in files(name) if f.name.upper().startswith(('LICENSE', 'COPYING'))]
    if not found:
        sys.exit(f'No license found for {name}')
    return '\n\n'.join(f.locate().read_text(encoding='utf-8') for f in found)


def read(*path):
    with open(os.path.join(*path), encoding='utf-8') as f:
        return f.read()


here = os.path.dirname(os.path.abspath(__file__))
parts = [
    ('Richman 8 English patch', read(here, 'LICENSE')),
    ('Baloo 2 font', read(here, 'english_patch', 'font', 'OFL.txt')),
    ('Python, with the libraries that come with it', read(sys.base_prefix, 'LICENSE.txt')),
    ('Pillow', package('pillow')),
    ('PyInstaller', package('pyinstaller')),
]
with open(sys.argv[1], 'w', encoding='utf-8') as out:
    for title, text in parts:
        out.write(f'{"=" * 70}\n{title}\n{"=" * 70}\n\n{text.strip()}\n\n\n')
        print(title, len(text))
