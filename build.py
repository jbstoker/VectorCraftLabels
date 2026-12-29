"""Build a distributable ZIP using only the Python standard library."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
VERSION = '2.0.0'


def main():
    output = ROOT / 'dist' / f'csv-labels-{VERSION}.zip'
    output.parent.mkdir(exist_ok=True)
    files = [ROOT / 'README.md', ROOT / 'install.py', ROOT / 'CHANGELOG.md']
    for folder in ('vectorcraft', 'extension', 'examples', 'wiki'):
        files.extend(p for p in (ROOT / folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, 'csv-labels/' + path.relative_to(ROOT).as_posix())
    print(output)


if __name__ == '__main__':
    main()
