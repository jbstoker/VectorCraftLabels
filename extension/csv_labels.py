#!/usr/bin/env python3
"""Native Inkscape extension entry point. Export-only: never modifies the input."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

from csv_labels_core import LabelError, Template, export_job, find_inkscape, read_csv


def parser():
    p = argparse.ArgumentParser(description='Generate labels from a CSV and an SVG template.')
    p.add_argument('input_file')
    p.add_argument('--id', action='append', default=[])
    p.add_argument('--selected-nodes', action='append', default=[])
    p.add_argument('--tab', default='data')
    p.add_argument('--csv', required=True)
    p.add_argument('--output-dir', default='')
    p.add_argument('--action', choices=['preview', 'validate', 'export'], default='preview')
    p.add_argument('--scope', choices=['all', 'selected'], default='all')
    p.add_argument('--delimiter', default='auto')
    p.add_argument('--encoding', default='utf-8-sig')
    p.add_argument('--case-insensitive', default='false')
    p.add_argument('--match-ids', default='false')
    p.add_argument('--open-preview', default='true')
    p.add_argument('--mode', choices=['separate', 'combined'], default='separate')
    p.add_argument('--format', choices=['svg', 'png', 'pdf', 'all'], default='svg')
    p.add_argument('--start', type=int, default=1)
    p.add_argument('--end', type=int, default=0)
    p.add_argument('--preview-row', type=int, default=1)
    p.add_argument('--pattern', default='label-{row}')
    p.add_argument('--columns', type=int, default=2)
    p.add_argument('--gap', type=float, default=12)
    p.add_argument('--empty', choices=['clear', 'keep', 'error'], default='clear')
    p.add_argument('--dpi', type=float, default=300)
    p.add_argument('--inkscape', default='')
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    truth = lambda value: value.lower() in ('true', '1', 'yes')
    try:
        headers, rows = read_csv(args.csv, args.delimiter, args.encoding, truth(args.case_insensitive))
        template = Template(Path(args.input_file).read_bytes(), headers, args.id, args.scope,
                            truth(args.case_insensitive), truth(args.match_ids))
        document = os.environ.get('DOCUMENT_PATH') or args.input_file
        job, report = export_job(template, rows, args.output_dir, action=args.action, mode=args.mode,
                                 formats=('svg', 'png', 'pdf') if args.format == 'all' else (args.format,),
                                 start=args.start, end=args.end, preview_row=args.preview_row,
                                 pattern=args.pattern, columns=args.columns, gap=args.gap,
                                 empty=args.empty, dpi=args.dpi, executable=args.inkscape,
                                 base=Path(document).resolve().parent)
        message = f'{args.action.title()} complete: {len(report["records"])} record(s), {len(template.fields)} text field(s).'
        if job:
            message += f'\nOutput: {job}'
        message += '\n' + '\n'.join(report['warnings'])
        if args.action == 'preview' and truth(args.open_preview):
            try:
                subprocess.Popen([find_inkscape(args.inkscape), str(job / report['files'][0])],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except (OSError, LabelError) as exc:
                message += f'\nPreview saved, but could not open automatically: {exc}'
        print(message.strip(), file=sys.stderr)
        # Inkscape treats empty stdout as no document changes.
        return 0
    except (LabelError, OSError, ValueError) as exc:
        print(f'CSV Labels: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())