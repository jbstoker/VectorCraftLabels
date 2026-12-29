"""Install CSV Label Generator.

    python install.py                          the VectorCraft script, into VectorCraft's Scripts folder
    python install.py --scripts-dir DIR        the same, into the Scripts folder you name
    python install.py --extensions-dir DIR     the Inkscape extension, into Inkscape's User extensions folder

Add --replace to update an installation that is already there. Nothing else is touched.
"""
import argparse
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent
INKSCAPE_FILES = ('csv_labels.inx', 'csv_labels.py', 'csv_labels_core.py')
VECTORCRAFT_SOURCE = ROOT / 'vectorcraft' / 'csv-label-generator.js'
# File > Scripts lists a script under its file name.
VECTORCRAFT_NAME = 'CSV Label Generator.js'


def default_scripts_dir():
    """VectorCraft's Scripts folder: next to its settings. Known for Windows only."""
    appdata = os.environ.get('APPDATA')
    if sys.platform == 'win32' and appdata:
        return Path(appdata) / 'VectorCraft' / 'Scripts'
    return None


def install_inkscape(parser, args):
    source = ROOT / 'extension'
    target = args.extensions_dir.expanduser().resolve() / 'csv-labels'
    if target.exists() and not args.replace:
        parser.error(f'{target} already exists. Use --replace to update these three extension files.')
    for name in INKSCAPE_FILES:
        if not (source / name).is_file():
            parser.error(f'Missing package file: {source / name}')
    target.mkdir(parents=True, exist_ok=True)
    for name in INKSCAPE_FILES:
        shutil.copy2(source / name, target / name)
    print(f'Installed CSV Labels into {target}\nRestart Inkscape, then open Extensions > Text > CSV Label Generator.')


def install_vectorcraft(parser, args):
    folder = args.scripts_dir.expanduser().resolve() if args.scripts_dir else default_scripts_dir()
    if folder is None:
        parser.error('Name VectorCraft\'s Scripts folder with --scripts-dir: its usual place is known for Windows only.')
    if not VECTORCRAFT_SOURCE.is_file():
        parser.error(f'Missing package file: {VECTORCRAFT_SOURCE}')
    target = folder / VECTORCRAFT_NAME
    if target.exists() and not args.replace:
        parser.error(f'{target} already exists. Use --replace to update it.')
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy2(VECTORCRAFT_SOURCE, target)
    print(f'Installed {target}\nIn VectorCraft, choose File > Scripts > CSV Label Generator. '
          'Restart VectorCraft when the script is not listed yet.')


def main():
    parser = argparse.ArgumentParser(
        description='Install CSV Label Generator: the VectorCraft script, or with --extensions-dir the Inkscape extension.')
    parser.add_argument('--scripts-dir', type=Path,
                        help='VectorCraft\'s Scripts folder (default on Windows: %%APPDATA%%\\VectorCraft\\Scripts)')
    parser.add_argument('--extensions-dir', type=Path,
                        help='Install the Inkscape extension instead: the User extensions path from Inkscape '
                             'Preferences > System')
    parser.add_argument('--replace', action='store_true', help='Replace an existing installation')
    args = parser.parse_args()
    if args.extensions_dir and args.scripts_dir:
        parser.error('Give --scripts-dir (VectorCraft) or --extensions-dir (Inkscape), not both.')
    if args.extensions_dir:
        install_inkscape(parser, args)
    else:
        install_vectorcraft(parser, args)


if __name__ == '__main__':
    main()
