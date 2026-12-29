"""Copy the pages of the wiki folder to the repository's Wiki tab on GitHub.

    python publish_wiki.py              publish
    python publish_wiki.py --dry-run    show what would change, and push nothing

The Wiki tab is a second git repository, <repository>.wiki.git. There a link to another page is written
without ".md"; in the wiki folder it is written with ".md", so the pages also work when read in the
repository. This copies the pages with that one change, commits and pushes.

The wiki must exist: GitHub makes it when the first page is saved on the website.
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PAGES = ROOT / 'wiki'
# [text](Page.md) and [text](Page.md#part): a link to another page of the wiki
PAGE_LINK = re.compile(r'\]\(([A-Za-z0-9_-]+)\.md(#[^)\s]*)?\)')


def git(*args, cwd, capture=False):
    result = subprocess.run(['git', *args], cwd=cwd, check=True, text=True, encoding='utf-8',
                            stdout=subprocess.PIPE if capture else None)
    return result.stdout.strip() if capture else ''


def for_wiki(text):
    return PAGE_LINK.sub(lambda match: f']({match.group(1)}{match.group(2) or ""})', text)


def remove(folder):
    def writable(function, path, _error):
        os.chmod(path, stat.S_IWRITE)  # git's object files are read-only on Windows
        function(path)
    shutil.rmtree(folder, onerror=writable)


def main():
    parser = argparse.ArgumentParser(description='Copy the wiki folder to the Wiki tab on GitHub.')
    parser.add_argument('--dry-run', action='store_true', help='Show what would change, and push nothing')
    parser.add_argument('--message', help='Commit message (default: names the commit the pages come from)')
    args = parser.parse_args()

    pages = sorted(PAGES.glob('*.md'))
    if not pages:
        sys.exit(f'No pages in {PAGES}')
    origin = git('remote', 'get-url', 'origin', cwd=ROOT, capture=True)
    wiki_url = re.sub(r'(\.git)?/?$', '.wiki.git', origin, count=1)
    source = git('rev-parse', '--short', 'HEAD', cwd=ROOT, capture=True)

    work = Path(tempfile.mkdtemp(prefix='wiki-'))
    try:
        clone = work / 'wiki'
        git('clone', '--quiet', wiki_url, str(clone), cwd=work)
        # The same author as in this repository, not the computer's default.
        for key in ('user.name', 'user.email'):
            git('config', key, git('config', key, cwd=ROOT, capture=True), cwd=clone)
        for old in clone.glob('*.md'):
            old.unlink()
        for page in pages:
            text = for_wiki(page.read_text(encoding='utf-8'))
            with open(clone / page.name, 'w', encoding='utf-8', newline='\n') as copy:
                copy.write(text)
        git('add', '--all', cwd=clone)
        changed = git('status', '--short', cwd=clone, capture=True)
        if not changed:
            print('The Wiki tab is up to date.')
            return
        print(changed)
        if args.dry_run:
            print('Dry run: nothing was pushed.')
            return
        git('commit', '--quiet', '-m', args.message or f'Update the wiki from {source}', cwd=clone)
        git('push', '--quiet', cwd=clone)
        print(f'Published {len(pages)} pages to {wiki_url}')
    finally:
        remove(work)


if __name__ == '__main__':
    main()
