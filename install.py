"""Install CSV Label Generator into VectorCraft's Scripts folder.

    python install.py                      on Windows: into %APPDATA%\\VectorCraft\\Scripts
    python install.py --scripts-dir DIR    into the Scripts folder you name
    python install.py --replace            update the script that is already there

The script is one file. This copies it under the name File > Scripts shows it with, and touches nothing else.
Copying csv-label-generator.js into the Scripts folder by hand does the same.
"""
import argparse
import os
from pathlib import Path
import shutil
import sys

SOURCE = Path(__file__).resolve().parent / 'csv-label-generator.js'
# File > Scripts lists a script under its file name.
INSTALLED_NAME = 'CSV Label Generator.js'


def default_scripts_dir():
    """VectorCraft's Scripts folder is next to its settings. Its place is known for Windows only."""
    appdata = os.environ.get('APPDATA')
    if sys.platform == 'win32' and appdata:
        return Path(appdata) / 'VectorCraft' / 'Scripts'
    return None


def main():
    parser = argparse.ArgumentParser(description='Install CSV Label Generator into VectorCraft\'s Scripts folder.')
    parser.add_argument('--scripts-dir', type=Path,
                        help='VectorCraft\'s Scripts folder (default on Windows: %%APPDATA%%\\VectorCraft\\Scripts)')
    parser.add_argument('--replace', action='store_true', help='Replace the script when it is already installed')
    args = parser.parse_args()

    folder = args.scripts_dir.expanduser().resolve() if args.scripts_dir else default_scripts_dir()
    if folder is None:
        parser.error('Name VectorCraft\'s Scripts folder with --scripts-dir: its usual place is known for Windows only.')
    if not SOURCE.is_file():
        parser.error(f'Missing file: {SOURCE}')
    target = folder / INSTALLED_NAME
    if target.exists() and not args.replace:
        parser.error(f'{target} already exists. Use --replace to update it.')
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SOURCE, target)
    print(f'Installed {target}\nIn VectorCraft, choose File > Scripts > CSV Label Generator. '
          'Restart VectorCraft when the script is not listed yet.')


if __name__ == '__main__':
    main()
