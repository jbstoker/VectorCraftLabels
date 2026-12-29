import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'extension'))
from csv_labels_core import (INK, LabelError, Template, combined, dimensions, embed_images,
                             export_job, filename, parse_svg, read_csv, serialize, tag)


class LabelsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.data = (ROOT / 'examples/template.svg').read_bytes()
        self.headers, self.rows = read_csv(ROOT / 'examples/labels.csv')
        self.template = Template(self.data, self.headers)

    def csv(self, text, **kwargs):
        path = self.path / 'data.csv'
        path.write_text(text, encoding='utf-8')
        return read_csv(path, **kwargs)

    def test_csv_unicode_quotes_multiline(self):
        self.assertEqual(len(self.rows), 3)
        self.assertIn('\n', self.rows[2]['Description'])
        self.assertEqual(self.rows[0]['Price'], '€5.50')

    def test_csv_semicolon_bom_and_blank(self):
        h, rows = self.csv('\ufeff Name ;Price\nAlice;5\n\nBob;6\n', delimiter='semicolon')
        self.assertEqual(h, ['Name', 'Price'])
        self.assertEqual(len(rows), 2)

    def test_csv_errors(self):
        for text in ('A,A\n1,2', ',B\n1,2', 'A,B\n1,2,3', 'A,B\n1', 'A,B\n', ''):
            with self.subTest(text=text), self.assertRaises(LabelError):
                self.csv(text, delimiter='comma')

    def test_case_duplicate_headers(self):
        with self.assertRaises(LabelError):
            self.csv('Name,name\na,b', insensitive=True)

    def test_matching_and_immutable_template(self):
        before = serialize(self.template.root)
        result = self.template.render(self.rows[0])
        self.assertEqual(len(self.template.fields), 3)
        self.assertIn('Lavender Soap', ''.join(result.itertext()))
        self.assertIn('THE LITTLE SOAP SHOP', ''.join(result.itertext()))
        self.assertEqual(before, serialize(self.template.root))

    def test_selected_group(self):
        t = Template(self.data, self.headers, ['description'], 'selected')
        self.assertEqual([f.heading for f in t.fields], ['Description'])

    def test_selected_text(self):
        t = Template(self.data, self.headers, ['name'], 'selected')
        self.assertEqual([f.heading for f in t.fields], ['Name'])

    def test_child_field_overrides_parent(self):
        data = self.data.replace(b'id="description-text"', b'id="description-text" inkscape:label="Name"')
        t = Template(data, self.headers, ['description'], 'selected')
        self.assertEqual([f.heading for f in t.fields], ['Name'])

    def test_selected_descendant_inherits_unselected_parent(self):
        t = Template(self.data, self.headers, ['description-text'], 'selected')
        self.assertEqual([f.heading for f in t.fields], ['Description'])

    def test_unused_pattern_does_not_break_combined_or_preview(self):
        for options in ({'mode': 'combined'}, {'action': 'preview'}):
            job, report = export_job(self.template, self.rows, self.path, pattern='{not-a-heading}', **options)
            self.assertTrue(job.is_dir())

    def test_utf16(self):
        path = self.path / 'utf16.csv'
        path.write_text('Name,Price\nZoë,€5', encoding='utf-16')
        self.assertEqual(read_csv(path, encoding='utf-16')[1][0]['Name'], 'Zoë')

    def test_unsafe_svg_and_multipage_rejected(self):
        for data in (b'<!DOCTYPE svg [<!ENTITY x "oops">]><svg/>',
                     self.data.replace(b'<defs>', b'<script>test</script><defs>'),
                     self.data.replace(b'<defs>', b'<inkscape:page/><inkscape:page/><defs>')):
            with self.assertRaises(LabelError):
                parse_svg(data)

    def test_selection_and_no_match_errors(self):
        with self.assertRaises(LabelError):
            Template(self.data, self.headers, scope='selected')
        with self.assertRaises(LabelError):
            Template(self.data, ['NoSuchField'])

    def test_case_and_ids(self):
        self.assertEqual(len(Template(self.data, ['NAME'], insensitive=True).fields), 1)
        self.assertEqual(len(Template(self.data, ['price'], ids=True).fields), 1)

    def test_empty_policies(self):
        row = dict.fromkeys(self.headers, '')
        with self.assertRaises(LabelError):
            self.template.render(row, empty='error')
        self.assertIn('Product name', ''.join(self.template.render(row, empty='keep').itertext()))
        self.assertNotIn('Product name', ''.join(self.template.render(row).itertext()))

    def test_escape_and_multiline(self):
        row = dict(self.rows[0], Name='<script>& " test\nSecond line')
        root = self.template.render(row)
        raw = serialize(root)
        self.assertIn(b'&lt;script&gt;&amp;', raw)
        self.assertIn(b'dy="1.2em"', raw)
        parse_svg(raw)

    def test_unsupported_text(self):
        data = self.data.replace(b'Product name', b'<textPath href="#p">Name</textPath>')
        with self.assertRaises(LabelError):
            Template(data, self.headers)

    def test_combined_ids_and_references(self):
        roots = [self.template.render(row) for row in self.rows]
        result = combined(roots, columns=2, gap=10)
        ids = [el.get('id') for el in result.iter() if el.get('id')]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn(b'url(#row2_paper)', serialize(result))
        self.assertEqual(len(result.findall(tag('g'))), 3)
        w, h = dimensions(result)
        tw, th = dimensions(self.template.root)
        self.assertAlmostEqual(w, tw * 2 + 10, places=2)
        self.assertAlmostEqual(h, th * 2 + 10, places=2)

    def test_filename_safety(self):
        self.assertEqual(filename('{Name}-{row}', {'Name': '../a:b'}, 3), '_a_b-0003')
        self.assertEqual(filename('{Name}', {'Name': 'CON'}, 1), '_CON')
        with self.assertRaises(LabelError):
            filename('{missing}', {}, 1)

    def test_export_and_manifest(self):
        job, report = export_job(self.template, self.rows, self.path)
        self.assertEqual(len(report['files']), 3)
        self.assertEqual(json.loads((job / 'report.json').read_text())['records'], [1, 2, 3])
        for file in report['files']:
            parse_svg((job / file).read_bytes())
        other, _ = export_job(self.template, self.rows, self.path)
        self.assertNotEqual(job, other)

    def test_preview_and_validate(self):
        job, report = export_job(self.template, self.rows, self.path, action='preview', preview_row=2, formats=('pdf',))
        self.assertEqual(report['files'], ['preview-0002.svg'])
        count = len(list(self.path.iterdir()))
        job, report = export_job(self.template, self.rows, '', action='validate')
        self.assertIsNone(job)
        self.assertEqual(len(list(self.path.iterdir())), count)

    def test_range_and_duplicate_preflight(self):
        for options in ({'start': 0}, {'end': 4}, {'preview_row': 0}, {'pattern': 'constant'}):
            with self.subTest(options=options), self.assertRaises(LabelError):
                export_job(self.template, self.rows, self.path, **options)
        self.assertEqual(list(self.path.iterdir()), [])

    def test_failed_renderer_cleans_job(self):
        with patch('csv_labels_core.find_inkscape', return_value='fake'), patch('csv_labels_core.render_file', side_effect=LabelError('failed')):
            with self.assertRaises(LabelError):
                export_job(self.template, self.rows, self.path, formats=('png',))
        self.assertEqual(list(self.path.iterdir()), [])

    def test_images(self):
        (self.path / 'test.png').write_bytes(b'test image data')
        root = ET.fromstring('<svg xmlns="http://www.w3.org/2000/svg"><image href="test.png"/></svg>')
        embed_images(root, self.path)
        self.assertTrue(root[0].get('href').startswith('data:image/png;base64,'))
        root[0].set('href', 'https://example.com/private.png')
        with self.assertRaises(LabelError):
            embed_images(root, self.path)

    def test_cli_no_document_output(self):
        result = subprocess.run([sys.executable, str(ROOT / 'extension/csv_labels.py'),
                                 str(ROOT / 'examples/template.svg'), '--csv', str(ROOT / 'examples/labels.csv'),
                                 '--action=validate'], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, b'')

    def test_installer(self):
        command = [sys.executable, str(ROOT / 'install.py'), '--extensions-dir', str(self.path)]
        result = subprocess.run(command, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.path / 'csv-labels/csv_labels.inx').exists())
        self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
        self.assertEqual(subprocess.run(command + ['--replace'], capture_output=True).returncode, 0)

    @unittest.skipUnless(os.environ.get('TEST_INKSCAPE'), 'Set TEST_INKSCAPE for real rendering checks')
    def test_real_inkscape_all_formats(self):
        for mode in ('separate', 'combined'):
            job, report = export_job(self.template, self.rows, self.path, mode=mode,
                                     formats=('svg', 'png', 'pdf'), executable=os.environ['TEST_INKSCAPE'], dpi=96)
            for file in report['files']:
                raw = (job / file).read_bytes()
                if file.endswith('.png'):
                    self.assertTrue(raw.startswith(b'\x89PNG\r\n\x1a\n'))
                elif file.endswith('.pdf'):
                    self.assertTrue(raw.startswith(b'%PDF'))
                else:
                    parse_svg(raw)


if __name__ == '__main__':
    unittest.main()