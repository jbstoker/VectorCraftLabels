"""Tests of the VectorCraft script, run through vectorcraft-cli without a window.

They need VectorCraft. Without it they are skipped: set VECTORCRAFT_CLI to the full path of
vectorcraft-cli when it is not in its usual place. A VectorCraft window that is open is left alone.

A script may read files only in its own folder, and write only in its own data folder, unless a
person allows more. So the tests copy the script and their CSV files into tests/work and export
into the data folder VectorCraft keeps for that copy. Both are removed afterwards.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'vectorcraft' / 'csv-label-generator.js'
# A fixed place: VectorCraft keys a script's data folder on the script's path.
WORK = Path(__file__).resolve().parent / 'work'
PREFIX = 'CSV-LABELS '

OK_BUTTON = [{'kind': 'window', 'value': [{'control': 'ok', 'event': 'click'}]}]
OK_ALERT = [{'kind': 'alert', 'value': 'ok'}]


def find_cli():
    candidates = [
        os.environ.get('VECTORCRAFT_CLI'),
        shutil.which('vectorcraft-cli'),
        r'C:\Program Files\VectorCraft\vectorcraft-cli.exe',
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return str(candidate)
    return None


CLI = find_cli()


class Run:
    """One run of the script: its report, the dialogs it showed and the document's text afterwards."""

    def __init__(self, script_result, texts, names):
        self.result = script_result
        self.texts = texts  # object id -> text
        self.names = names  # object id -> name in the Layers panel
        reports = [line[len(PREFIX):] for line in script_result.get('log', []) if line.startswith(PREFIX)]
        self.report = json.loads(reports[-1]) if reports else None
        self.error = (self.report or {}).get('error')
        self.changed = script_result.get('changed', [])
        self.alerts = [d['message'] for d in script_result.get('dialogs', []) if d['kind'] == 'alert']


@unittest.skipUnless(CLI, 'vectorcraft-cli not found: set VECTORCRAFT_CLI to its full path')
class VectorCraftScriptTest(unittest.TestCase):
    ORIGINAL = {8: 'Price', 6: 'Description', 5: 'Product name', 4: 'THE LITTLE SOAP SHOP'}

    @classmethod
    def setUpClass(cls):
        shutil.rmtree(WORK, ignore_errors=True)
        WORK.mkdir(parents=True)
        shutil.copy2(SCRIPT, WORK / SCRIPT.name)
        shutil.copy2(ROOT / 'examples' / 'template.svg', WORK / 'template.svg')
        shutil.copy2(ROOT / 'examples' / 'labels.csv', WORK / 'labels.csv')
        cls.jobs = []

    @classmethod
    def tearDownClass(cls):
        data_folders = set()
        for job in cls.jobs:
            data_folders.add(job.parent.parent)
            shutil.rmtree(job, ignore_errors=True)
        for data in data_folders:
            (data / 'settings.json').unlink(missing_ok=True)
            for folder in (data / 'exports', data):
                try:
                    folder.rmdir()  # only when nothing else is in it
                except OSError:
                    pass
        shutil.rmtree(WORK, ignore_errors=True)

    # ------------------------------------------------------------ helpers

    def write(self, name, text, encoding='utf-8'):
        path = WORK / name
        path.write_bytes(text.encode(encoding))
        return path.as_posix()

    def run_script(self, args=None, before=(), answers=None, template='template.svg'):
        params = {'path': (WORK / SCRIPT.name).as_posix()}
        if args is not None:
            params['args'] = args
        if answers:
            params['answers'] = answers
        steps = list(before) + [
            {'command': 'script.run', 'params': params},
            {'command': 'document.inspect', 'params': {'kind': 'Type'}},
        ]
        steps_file = WORK / 'steps.json'
        steps_file.write_text(json.dumps(steps), encoding='utf-8')
        process = subprocess.run(
            [CLI, 'run', '--in', str(WORK / template), '--commands', str(steps_file)],
            capture_output=True, encoding='utf-8', timeout=180,
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        results = [json.loads(line) for line in process.stdout.splitlines() if line.strip()]
        commands = [entry for entry in results if entry.get('step') != 'open']
        self.assertEqual(len(commands), len(steps))
        nodes = commands[-1]['result']['nodes']
        run = Run(commands[-2]['result'], {n['id']: n['text'] for n in nodes}, {n['id']: n['name'] for n in nodes})
        if run.report and run.report.get('folder'):
            self.jobs.append(Path(run.report['folder']))
        return run

    def labels(self, **args):
        """A run on the example CSV with nobody at the screen."""
        args.setdefault('csv', (WORK / 'labels.csv').as_posix())
        return self.run_script(args)

    def export(self, **args):
        run = self.labels(action='export', **args)
        self.assertIsNone(run.error)
        return run, Path(run.report['folder'])

    def pages(self, pdf):
        """The pages of a PDF, counted by VectorCraft reading it back: a page becomes an artboard."""
        process = subprocess.run([CLI, 'info', str(pdf)], capture_output=True, encoding='utf-8', timeout=180)
        self.assertEqual(process.returncode, 0, process.stderr)
        return len(json.loads(process.stdout)['artboards'])

    def assertUntouched(self, run):
        self.assertEqual(run.texts, self.ORIGINAL)
        self.assertEqual(run.changed, [])

    def assertRefused(self, run, fragment):
        self.assertIsNotNone(run.error, 'the run was expected to be refused')
        self.assertIn(fragment, run.error)
        self.assertEqual(run.changed, [])

    # ------------------------------------------------------------ check and preview

    def test_check_finds_the_fields_and_writes_nothing(self):
        run = self.labels(action='check')
        self.assertIsNone(run.error)
        self.assertEqual(run.report['rows'], [1, 2, 3])
        self.assertEqual(run.report['delimiter'], ',')
        self.assertEqual(run.report['encoding'], 'utf-8')
        fields = {(field['heading'], field['name']) for field in run.report['fields']}
        # "description-text" is a field through the layer around it, which is named Description.
        self.assertEqual(fields, {('Name', 'Name'), ('Price', 'Price'), ('Description', 'description-text')})
        self.assertIsNone(run.report['folder'])
        self.assertEqual(run.report['warnings'], [])
        self.assertUntouched(run)

    def test_preview_shows_one_row_in_the_document(self):
        run = self.labels(action='preview', previewRow=3)
        self.assertIsNone(run.error)
        self.assertEqual(run.texts, {8: '€15.00', 6: 'Three soaps\nWrapped with care', 5: 'Gift Set',
                                     4: 'THE LITTLE SOAP SHOP'})
        self.assertEqual(run.changed, ['template.svg'])

    def test_preview_keeps_a_text_that_was_never_named_a_field(self):
        # A text nobody named shows its own text as its name, so typing the heading is enough.
        # The preview names it, or it would stop being a field once its text changes.
        template = self.write('unnamed.svg', '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="80">'
                                             '<text x="10" y="40" font-size="12">Name</text></svg>')
        run = self.run_script({'csv': (WORK / 'labels.csv').as_posix(), 'action': 'preview', 'previewRow': 2},
                              template=Path(template).name)
        self.assertIsNone(run.error)
        self.assertEqual(list(run.texts.values()), ['Citrus Soap'])
        self.assertEqual(list(run.names.values()), ['Name'])
        # Two remarks: headings nothing is named after, and a text that is far smaller than its artboard.
        self.assertEqual(len(run.report['warnings']), 2)
        self.assertIn('CSV headings without a text object: Description, Price', run.report['warnings'])
        self.assertTrue(any('Fit to Artwork Bounds' in warning for warning in run.report['warnings']))

    def test_preview_row_must_exist(self):
        self.assertRefused(self.labels(action='preview', previewRow=4), 'between 1 and 3')

    # ------------------------------------------------------------ export

    def test_separate_files_in_every_format(self):
        run, job = self.export(layout='separate', format='all', ppi=96)
        names = sorted(path.name for path in job.iterdir())
        self.assertEqual(names, sorted(['report.json'] + [f'label-000{n}.{ext}' for n in (1, 2, 3)
                                                          for ext in ('pdf', 'png', 'svg')]))
        self.assertTrue((job / 'label-0001.pdf').read_bytes().startswith(b'%PDF'))
        self.assertTrue((job / 'label-0001.png').read_bytes().startswith(b'\x89PNG'))
        third = (job / 'label-0003.svg').read_text(encoding='utf-8')
        for text in ('Gift Set', 'Three soaps', 'Wrapped with care', '€15.00', 'THE LITTLE SOAP SHOP'):
            self.assertIn(text, third)
        self.assertNotIn('Product name', third)
        self.assertEqual(json.loads((job / 'report.json').read_text(encoding='utf-8'))['files'], run.report['files'])
        self.assertUntouched(run)

    def test_one_pdf_with_a_page_per_label(self):
        run, job = self.export(layout='pages')
        self.assertEqual(run.report['files'], ['labels-pages.pdf'])
        self.assertEqual(self.pages(job / 'labels-pages.pdf'), 3)
        self.assertUntouched(run)

    def test_one_sheet_holds_every_label(self):
        run, job = self.export(layout='sheet', format='all', ppi=72, columns=2, gap=12)
        self.assertEqual(sorted(run.report['files']), ['labels-sheet.pdf', 'labels-sheet.png', 'labels-sheet.svg'])
        sheet = (job / 'labels-sheet.svg').read_text(encoding='utf-8')
        for text in ('Lavender Soap', 'Citrus Soap', 'Gift Set', '€5.50', '€6.00', '€15.00'):
            self.assertEqual(sheet.count(text), 1, text)
        self.assertEqual(sheet.count('THE LITTLE SOAP SHOP'), 3)
        self.assertEqual(self.pages(job / 'labels-sheet.pdf'), 1)
        # 2 columns of 255.12 pt with a 12 pt gap, 2 rows of 155.91 pt: 522 x 324 px at 72 ppi.
        png = (job / 'labels-sheet.png').read_bytes()
        width, height = int.from_bytes(png[16:20], 'big'), int.from_bytes(png[20:24], 'big')
        self.assertAlmostEqual(width, 522, delta=2)
        self.assertAlmostEqual(height, 324, delta=2)
        self.assertUntouched(run)

    def test_sheet_copies_locked_art_and_leaves_hidden_art_out(self):
        before = [
            {'command': 'object.setProps', 'params': {'id': 2, 'locked': True}},  # the background
            {'command': 'object.setProps', 'params': {'id': 5, 'locked': True}},  # the Name text
            {'command': 'object.setProps', 'params': {'id': 3, 'visible': False}},  # the border
        ]
        run = self.run_script({'csv': (WORK / 'labels.csv').as_posix(), 'action': 'export', 'layout': 'sheet',
                               'format': 'svg'}, before=before)
        self.assertIsNone(run.error)
        sheet = (Path(run.report['folder']) / 'labels-sheet.svg').read_text(encoding='utf-8')
        self.assertEqual(sheet.count('<rect'), 3)
        self.assertEqual(sheet.count('<path'), 0)
        for text in ('Lavender Soap', 'Citrus Soap', 'Gift Set'):
            self.assertEqual(sheet.count(text), 1, text)

    def test_export_leaves_earlier_edits_alone(self):
        # Edits made before the script ran stay, also where a row holds the text that is already there.
        before = [
            {'command': 'text.setText', 'params': {'id': 4, 'text': 'MY OWN EDIT'}},
            {'command': 'text.setText', 'params': {'id': 5, 'text': 'Lavender Soap'}},
        ]
        for layout in ('separate', 'pages', 'sheet'):
            with self.subTest(layout=layout):
                run = self.run_script({'csv': (WORK / 'labels.csv').as_posix(), 'action': 'export',
                                       'layout': layout, 'format': 'pdf'}, before=before)
                self.assertIsNone(run.error)
                self.assertEqual(run.texts, {8: 'Price', 6: 'Description', 5: 'Lavender Soap', 4: 'MY OWN EDIT'})
                self.assertEqual(run.changed, [])

    def test_rows_and_file_names(self):
        run, job = self.export(layout='separate', format='svg', first=2, last=3, pattern='{Name} {row}')
        self.assertEqual(run.report['rows'], [2, 3])
        self.assertEqual(run.report['files'], ['Citrus Soap 0002.svg', 'Gift Set 0003.svg'])
        self.assertTrue((job / 'Gift Set 0003.svg').is_file())

    def test_file_names_are_made_safe(self):
        csv = self.write('unsafe.csv', 'Name,Price\n"a/b: ""c""?",1\nCON,2\n')
        run = self.run_script({'csv': csv, 'action': 'export', 'format': 'svg', 'pattern': '{Name}'})
        self.assertIsNone(run.error)
        self.assertEqual(run.report['files'], ['a_b_ _c__.svg', '_CON.svg'])

    def test_file_names_must_differ(self):
        csv = self.write('same.csv', 'Name,Price\nSoap,1\nsoap,2\n')
        run = self.run_script({'csv': csv, 'action': 'export', 'format': 'svg', 'pattern': '{Name}'})
        self.assertRefused(run, 'rows 1 and 2')

    def test_unknown_field_in_the_file_name(self):
        self.assertRefused(self.labels(action='export', pattern='{Naam}'), '{Naam}')

    def test_rows_out_of_range(self):
        self.assertRefused(self.labels(action='export', first=3, last=2), 'within 1 to 3')
        self.assertRefused(self.labels(action='export', first=1, last=9), 'within 1 to 3')

    # ------------------------------------------------------------ CSV files

    def test_semicolons_and_windows_1252(self):
        # What Excel writes on a Dutch computer.
        csv = self.write('excel.csv', 'Name;Description;Price\r\nCrème;"Zacht; fris";€ 4,50\r\n', 'cp1252')
        run = self.run_script({'csv': csv, 'action': 'preview'})
        self.assertIsNone(run.error)
        self.assertEqual(run.report['delimiter'], ';')
        self.assertEqual(run.report['encoding'], 'windows-1252')
        self.assertEqual((run.texts[5], run.texts[6], run.texts[8]), ('Crème', 'Zacht; fris', '€ 4,50'))

    def test_utf16_with_tabs(self):
        # With a byte order mark (what Excel's Unicode Text has) and without one, in both byte orders.
        # A marked file is read as its mark says, whatever encoding is chosen.
        cases = [('utf-16', 'auto'), ('utf-16', 'windows-1252'), ('utf-16-le', 'auto'), ('utf-16-be', 'auto'),
                 ('utf-16-le', 'utf-16')]
        for written, chosen in cases:
            with self.subTest(written=written, chosen=chosen):
                csv = self.write('unicode.csv', 'Name\tPrice\nCrème ♥\t€ 5\n', written)
                run = self.run_script({'csv': csv, 'action': 'preview', 'encoding': chosen})
                self.assertIsNone(run.error)
                self.assertEqual(run.report['delimiter'], 'tab')
                self.assertEqual(run.report['encoding'], 'utf-16')
                self.assertEqual((run.texts[5], run.texts[8]), ('Crème ♥', '€ 5'))

    def test_utf8_with_mark_quotes_and_blank_lines(self):
        text = '\ufeff Name ,Description,Price\n\n"Soap ""deluxe""","one,\ntwo 😀",€1\n,,\n'
        run = self.run_script({'csv': self.write('quotes.csv', text), 'action': 'preview'})
        self.assertIsNone(run.error)
        self.assertEqual(run.report['rowsInCsv'], 1)
        self.assertEqual(run.report['encoding'], 'utf-8')
        self.assertEqual((run.texts[5], run.texts[6], run.texts[8]), ('Soap "deluxe"', 'one,\ntwo 😀', '€1'))

    def test_utf8_without_mark(self):
        csv = self.write('plain.csv', 'Name,Price\nCrème 😀,€ 2\n')
        for chosen in ('auto', 'utf-8'):
            with self.subTest(chosen=chosen):
                run = self.run_script({'csv': csv, 'action': 'preview', 'encoding': chosen})
                self.assertEqual(run.report['encoding'], 'utf-8')
                self.assertEqual((run.texts[5], run.texts[8]), ('Crème 😀', '€ 2'))

    def test_a_chosen_delimiter_wins(self):
        csv = self.write('pipe.csv', 'Name|Price\nA,B;C|1\n')
        run = self.run_script({'csv': csv, 'action': 'preview', 'delimiter': 'pipe'})
        self.assertEqual((run.texts[5], run.texts[8]), ('A,B;C', '1'))

    def test_bad_csv_files(self):
        cases = {
            'Name,Name\na,b\n': 'each must be different',
            'Name,,Price\na,b,c\n': 'must not be empty',
            'Name,Price\na\n': 'line 2: expected 2 cells, got 1',
            'Name,Price\n"a,1\n': 'not closed',
            'Name,Price\n': 'no rows',
            '': 'empty',
            'Naam,Prijs\na,1\n': 'No text matches a CSV heading',
        }
        for number, (text, fragment) in enumerate(cases.items()):
            with self.subTest(fragment=fragment):
                run = self.run_script({'csv': self.write(f'bad-{number}.csv', text), 'action': 'check'})
                self.assertRefused(run, fragment)

    def test_csv_that_cannot_be_read(self):
        self.assertRefused(self.labels(csv=(WORK / 'missing.csv').as_posix(), action='check'), 'Cannot read the CSV file')
        # Outside the script's folder nobody gave permission.
        self.assertRefused(self.labels(csv=(ROOT / 'examples' / 'labels.csv').as_posix(), action='check'),
                           'Cannot read the CSV file')

    def test_not_utf8_when_utf8_is_chosen(self):
        csv = self.write('latin.csv', 'Name,Price\nCrème,1\n', 'cp1252')
        self.assertRefused(self.run_script({'csv': csv, 'action': 'check', 'encoding': 'utf-8'}), 'not UTF-8')

    # ------------------------------------------------------------ matching

    def test_capitals_matter_unless_ignored(self):
        csv = self.write('lower.csv', 'name,PRICE\nSoap,1\n')
        self.assertRefused(self.run_script({'csv': csv, 'action': 'check'}), 'No text matches')
        run = self.run_script({'csv': csv, 'action': 'preview', 'ignoreCase': True})
        self.assertIsNone(run.error)
        self.assertEqual((run.texts[5], run.texts[8]), ('Soap', '1'))

    def test_only_the_selected_objects(self):
        args = {'csv': (WORK / 'labels.csv').as_posix(), 'action': 'preview', 'selectedOnly': True}
        self.assertRefused(self.run_script(args), 'nothing is selected')
        # The layer named Description is selected: the text in it is the only field.
        run = self.run_script(args, before=[{'command': 'select.set', 'params': {'ids': [7]}}])
        self.assertIsNone(run.error)
        self.assertEqual(run.texts, {**self.ORIGINAL, 6: 'Handmade botanical soap'})

    def test_empty_cells(self):
        csv = self.write('empty.csv', 'Name,Price\nSoap,\n')
        cleared = self.run_script({'csv': csv, 'action': 'preview', 'empty': 'clear'})
        self.assertEqual((cleared.texts[5], cleared.texts[8]), ('Soap', ''))
        kept = self.run_script({'csv': csv, 'action': 'preview', 'empty': 'keep'})
        self.assertEqual((kept.texts[5], kept.texts[8]), ('Soap', 'Price'))
        self.assertRefused(self.run_script({'csv': csv, 'action': 'preview', 'empty': 'error'}),
                           'Row 1: the cell of Price is empty')

    def test_kept_text_on_a_sheet_is_the_labels_own(self):
        csv = self.write('keep.csv', 'Name,Price\nOne,1\nTwo,\nThree,3\n')
        run = self.run_script({'csv': csv, 'action': 'export', 'layout': 'sheet', 'format': 'svg', 'empty': 'keep'})
        self.assertIsNone(run.error)
        sheet = (Path(run.report['folder']) / 'labels-sheet.svg').read_text(encoding='utf-8')
        self.assertEqual(sheet.count('>Price<'), 1)  # row 2 keeps the label's own text, not row 3's
        self.assertEqual(sheet.count('>1<') + sheet.count('>3<'), 2)

    def test_a_document_with_two_artboards_is_refused(self):
        before = [{'command': 'artboard.duplicate', 'params': {'index': 0, 'art': True}}]
        run = self.run_script({'csv': (WORK / 'labels.csv').as_posix(), 'action': 'check'}, before=before)
        self.assertIsNotNone(run.error)
        self.assertIn('one artboard', run.error)

    def test_wrong_settings_are_refused(self):
        self.assertRefused(self.labels(action='export', columns=0), 'sheet columns')
        self.assertRefused(self.labels(action='export', format='jpg'), 'Format')
        self.assertRefused(self.labels(action='export', gap='wide'), 'gap')

    # ------------------------------------------------------------ dialog

    def test_dialog_runs_and_reports(self):
        run = self.run_script({'dialog': True, 'csv': (WORK / 'labels.csv').as_posix(), 'action': 'check'},
                              answers=OK_BUTTON + OK_ALERT)
        self.assertIsNone(run.error)
        self.assertEqual(len(run.alerts), 1)
        self.assertIn('fit together', run.alerts[0])
        self.assertUntouched(run)

    def test_dialog_settings_reach_the_export(self):
        settings = [
            {'control': 'actExport', 'event': 'click'},
            {'control': 'layout', 'event': 'change', 'value': 2},  # one sheet
            {'control': 'format', 'event': 'change', 'value': 1},  # PNG
            {'control': 'columns', 'event': 'change', 'value': '3'},
            {'control': 'gap', 'event': 'change', 'value': '0'},
            {'control': 'ppi', 'event': 'change', 'value': '72'},
            {'control': 'first', 'event': 'change', 'value': '2'},
            {'control': 'ok', 'event': 'click'},
        ]
        run = self.run_script({'dialog': True, 'csv': (WORK / 'labels.csv').as_posix()},
                              answers=[{'kind': 'window', 'value': settings}] + OK_ALERT)
        self.assertIsNone(run.error)
        self.assertEqual(run.report['rows'], [2, 3])
        self.assertEqual(run.report['files'], ['labels-sheet.png'])
        png = (Path(run.report['folder']) / 'labels-sheet.png').read_bytes()
        self.assertAlmostEqual(int.from_bytes(png[16:20], 'big'), 510, delta=2)  # two labels side by side, no gap
        self.assertIn('2 label(s) exported', run.alerts[0])
        self.assertUntouched(run)

    def test_dialog_explains_a_problem_and_comes_back(self):
        answers = [
            {'kind': 'window', 'value': [{'control': 'previewRow', 'event': 'change', 'value': 'two'},
                                         {'control': 'ok', 'event': 'click'}]},
            {'kind': 'alert', 'value': 'ok'},
            {'kind': 'window', 'value': [{'control': 'previewRow', 'event': 'change', 'value': '2'},
                                         {'control': 'ok', 'event': 'click'}]},
            {'kind': 'alert', 'value': 'ok'},
        ]
        run = self.run_script({'dialog': True, 'csv': (WORK / 'labels.csv').as_posix()}, answers=answers)
        self.assertIn('whole number', run.alerts[0])
        self.assertIn('Row 2 is shown', run.alerts[1])
        self.assertEqual(run.texts[5], 'Citrus Soap')

    def test_dialog_choose_buttons_and_cancel(self):
        # Nobody is there to pick a file or a folder, so the choice stays empty and the dialog returns.
        answers = [
            {'kind': 'window', 'value': [{'control': 'chooseCsv', 'event': 'click'}]},
            # The export settings can be used once Export is chosen.
            {'kind': 'window', 'value': [{'control': 'actExport', 'event': 'click'},
                                         {'control': 'chooseFolder', 'event': 'click'}]},
            {'kind': 'window', 'value': [{'control': 'actCheck', 'event': 'click'}, {'control': 'ok', 'event': 'click'}]},
            {'kind': 'alert', 'value': 'ok'},
            {'kind': 'window', 'value': [{'control': 'cancel', 'event': 'click'}]},
        ]
        run = self.run_script({'dialog': True}, answers=answers)
        self.assertIsNone(run.report)
        self.assertEqual(run.alerts, ['Choose the CSV file first.'])
        self.assertUntouched(run)

    def test_settings_are_remembered_for_the_next_run(self):
        first = [
            {'control': 'actExport', 'event': 'click'},
            {'control': 'format', 'event': 'change', 'value': 2},  # SVG
            {'control': 'pattern', 'event': 'change', 'value': 'remembered-{row}'},
            {'control': 'last', 'event': 'change', 'value': '1'},
            {'control': 'ok', 'event': 'click'},
        ]
        run = self.run_script({'dialog': True, 'csv': (WORK / 'labels.csv').as_posix()},
                              answers=[{'kind': 'window', 'value': first}] + OK_ALERT)
        self.assertEqual(run.report['files'], ['remembered-0001.svg'])
        # No arguments at all: the way File > Scripts runs it. Run is pressed without changing anything.
        again = self.run_script(None, answers=OK_BUTTON + OK_ALERT)
        self.assertIsNotNone(again.report)
        self.assertEqual(again.report['files'], ['remembered-0001.svg'])
        self.assertNotEqual(again.report['folder'], run.report['folder'])


if __name__ == '__main__':
    unittest.main()
