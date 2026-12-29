"""CSV Labels: dependency-free template engine and safe batch exporter."""
from __future__ import annotations

import copy
import csv
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass

SVG = 'http://www.w3.org/2000/svg'
INK = 'http://www.inkscape.org/namespaces/inkscape'
SOD = 'http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd'
XLINK = 'http://www.w3.org/1999/xlink'
for prefix, uri in [('', SVG), ('inkscape', INK), ('sodipodi', SOD), ('xlink', XLINK)]:
    ET.register_namespace(prefix, uri)


class LabelError(ValueError):
    """An actionable user input or export error."""


def tag(name):
    return f'{{{SVG}}}{name}'


def parse_svg(data):
    if b'<!ENTITY' in data.upper():
        raise LabelError('SVG entity declarations are not supported.')
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        raise LabelError(f'Invalid SVG: {exc}') from exc
    if root.tag != tag('svg'):
        raise LabelError('The template must be an SVG document.')
    if len(root.findall(f'.//{{{INK}}}page')) > 1:
        raise LabelError('Use a single-page template. Output can contain many labels.')
    if root.find(f'.//{tag("script")}') is not None:
        raise LabelError('Scripted SVG templates are not supported.')
    return root


def read_csv(path, delimiter='auto', encoding='utf-8-sig', insensitive=False):
    try:
        text = Path(path).read_text(encoding=encoding)
        if '\x00' in text:
            raise LabelError('CSV contains NUL bytes; check the selected encoding.')
        if delimiter == 'auto':
            try:
                delimiter = csv.Sniffer().sniff(text[:65536], delimiters=',;\t|').delimiter
            except csv.Error:
                delimiter = ','
        delimiter = {'tab': '\t', 'comma': ',', 'semicolon': ';', 'pipe': '|'}.get(delimiter, delimiter)
        reader = csv.reader(io.StringIO(text, newline=''), delimiter=delimiter, strict=True)
        headers = [h.strip().lstrip('\ufeff') for h in next(reader)]
        keys = [h.casefold() if insensitive else h for h in headers]
        if not headers or any(not h for h in headers) or len(set(keys)) != len(keys):
            raise LabelError('CSV headings must be nonempty and unique (after trimming/case matching).')
        rows = []
        for values in reader:
            if not values or all(not v.strip() for v in values):
                continue
            if len(values) != len(headers):
                raise LabelError(f'CSV line {reader.line_num}: expected {len(headers)} cells, got {len(values)}.')
            rows.append(dict(zip(headers, values)))
        if not rows:
            raise LabelError('CSV has no nonblank data rows.')
        return headers, rows
    except (OSError, UnicodeError, LookupError, csv.Error, StopIteration) as exc:
        raise LabelError(f'Cannot read CSV: {exc}. Try UTF-8 or choose the correct encoding/delimiter.') from exc


@dataclass
class Field:
    element: ET.Element
    heading: str
    source: str


class Template:
    def __init__(self, data, headers, selected=(), scope='all', insensitive=False, ids=False):
        self.root = parse_svg(data)
        self.fields = []
        self.warnings = []
        normalize = lambda s: s.strip().casefold() if insensitive else s.strip()
        lookup = {normalize(h): h for h in headers}
        selected = set(selected)
        if scope == 'selected' and not selected:
            raise LabelError('Select text objects, groups, or layers before using Selected scope.')

        def walk(node, inherited=None, active=False):
            active = active or node.get('id') in selected
            label = node.get(f'{{{INK}}}label', '')
            own = lookup.get(normalize(label)) if label else None
            if own is None and ids:
                own = lookup.get(normalize(node.get('id', '')))
            field = own or inherited
            if node.tag in (tag('text'), tag('flowRoot')):
                if field and (scope == 'all' or active):
                    if node.tag == tag('flowRoot') or node.find(f'.//{tag("textPath")}') is not None:
                        raise LabelError(f'Field {field}: convert flowed/path text to regular text first.')
                    self.fields.append(Field(node, field, label or node.get('id', '(unnamed)')))
                return
            # Do not bind text inside definitions, metadata, or cloned symbols.
            if node.tag in (tag('defs'), tag('metadata'), tag('symbol')):
                return
            for child in node:
                walk(child, field if node.tag == tag('g') else inherited, active)

        walk(self.root)
        if not self.fields:
            raise LabelError('No matching text fields. Set an object/layer Label to a CSV heading; check selection and case.')
        used = {f.heading for f in self.fields}
        unused = [h for h in headers if h not in used]
        if unused:
            self.warnings.append('Unused CSV headings: ' + ', '.join(unused))
        if self.root.find(f'.//{tag("style")}') is not None:
            self.warnings.append('Embedded CSS is retained. For combined output use inline object styles; document-wide selectors can cross label boundaries.')

    def render(self, row, empty='clear', multiline=1.2):
        root = copy.deepcopy(self.root)
        originals = list(self.root.iter())
        clones = list(root.iter())
        for field in self.fields:
            node = clones[originals.index(field.element)]
            value = row[field.heading]
            if not value and empty == 'keep':
                continue
            if not value and empty == 'error':
                raise LabelError(f'Empty CSV value for {field.heading}.')
            first = next(node.iter(tag('tspan')), None)
            style = first.get('style') if first is not None else None
            x = node.get('x', first.get('x', '0') if first is not None else '0')
            y = node.get('y', first.get('y') if first is not None else None)
            for child in list(node):
                node.remove(child)
            node.text = None
            node.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            for index, line in enumerate(value.replace('\r\n', '\n').replace('\r', '\n').split('\n')):
                attrs = {'x': x, f'{{{SOD}}}role': 'line'}
                if index == 0 and y is not None:
                    attrs['y'] = y
                elif index:
                    attrs['dy'] = f'{multiline:g}em'
                if style:
                    attrs['style'] = style
                ET.SubElement(node, tag('tspan'), attrs).text = line or '\u00a0'
        return root

    def report(self):
        return [{'heading': f.heading, 'label': f.source, 'id': f.element.get('id')} for f in self.fields]


def serialize(root):
    return ET.tostring(root, encoding='utf-8', xml_declaration=True)


def embed_images(root, base):
    """Embed local linked images so moving exports does not break their paths."""
    import base64
    import mimetypes
    from urllib.parse import unquote, urlparse
    from urllib.request import url2pathname
    for image in root.iter(tag('image')):
        for key in ('href', f'{{{XLINK}}}href'):
            href = image.get(key)
            if not href or href.startswith(('data:', '#')):
                continue
            parsed = urlparse(href)
            if parsed.scheme == 'file':
                path = Path(url2pathname(parsed.path))
            elif parsed.scheme and not re.match(r'^[A-Za-z]:[\\/]', href):
                raise LabelError('Remote images are not downloaded. Embed them in the template first.')
            else:
                path = Path(unquote(href))
                if not path.is_absolute():
                    if base is None:
                        raise LabelError('Save the template before exporting relative linked images.')
                    path = Path(base) / path
            try:
                content = path.read_bytes()
            except OSError as exc:
                raise LabelError(f'Cannot embed linked image {path}: {exc}') from exc
            mime = mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
            image.set(key, f'data:{mime};base64,' + base64.b64encode(content).decode('ascii'))


def dimensions(root):
    units = {'': 1, 'px': 1, 'mm': 96 / 25.4, 'cm': 96 / 2.54, 'in': 96, 'pt': 96 / 72, 'pc': 16}
    def length(value):
        match = re.fullmatch(r'\s*([\d.eE+\-]+)\s*([a-z]*)\s*', value or '')
        if not match or match[2] not in units:
            raise LabelError('Combined output needs explicit page width/height in px, mm, cm, in, pt, or pc.')
        return float(match[1]) * units[match[2]]
    width, height = length(root.get('width')), length(root.get('height'))
    if not all(math.isfinite(v) and v > 0 for v in (width, height)):
        raise LabelError('Page dimensions must be positive and finite.')
    return width, height


def combined(roots, columns=2, gap=12):
    if not roots or columns < 1 or gap < 0 or not math.isfinite(gap):
        raise LabelError('Invalid combined-sheet layout.')
    width, height = dimensions(roots[0])
    columns = min(columns, len(roots))
    rows = math.ceil(len(roots) / columns)
    w, h = columns * width + (columns - 1) * gap, rows * height + (rows - 1) * gap
    result = ET.Element(tag('svg'), {'width': f'{w:g}', 'height': f'{h:g}', 'viewBox': f'0 0 {w:g} {h:g}', 'version': '1.1'})
    for index, original in enumerate(roots, 1):
        root = copy.deepcopy(original)
        mapping = {el.get('id'): f'row{index}_{el.get("id")}' for el in root.iter() if el.get('id')}
        def references(value):
            # Rewrites fragment hrefs, url(#...), and CSS ID selectors, not hex colors.
            value = re.sub(r'url\(\s*([\'"]?)#([^\s)\'"]+)\1\s*\)', lambda m: f'url(#{mapping.get(m[2], m[2])})', value)
            return value
        for el in root.iter():
            for key, value in list(el.attrib.items()):
                if key == 'id':
                    el.set(key, mapping[value])
                elif key in ('href', f'{{{XLINK}}}href') and value.startswith('#'):
                    el.set(key, '#' + mapping.get(value[1:], value[1:]))
                else:
                    el.set(key, references(value))
            if el.tag == tag('style') and el.text:
                el.text = references(el.text)
                for old, new in sorted(mapping.items(), key=lambda pair: -len(pair[0])):
                    el.text = re.sub(r'#' + re.escape(old) + r'(?![\w-])(?=[^{}]*\{)', '#' + new, el.text)
        for child in list(root):
            if child.tag == f'{{{SOD}}}namedview':
                root.remove(child)
        root.set('x', str(((index - 1) % columns) * (width + gap)))
        root.set('y', str(((index - 1) // columns) * (height + gap)))
        root.set('width', str(width))
        root.set('height', str(height))
        root.set('overflow', 'hidden')
        group = ET.SubElement(result, tag('g'), {f'{{{INK}}}groupmode': 'layer', f'{{{INK}}}label': f'Record {index}', 'id': f'csv_record_{index}'})
        group.append(root)
    return result


def filename(pattern, row, index):
    def substitute(match):
        key = match[1]
        if key == 'row':
            return f'{index:04d}'
        if key not in row:
            raise LabelError(f'Unknown filename field {{{key}}}. Use {{row}} or a CSV heading.')
        return row[key]
    value = re.sub(r'\{([^{}]+)\}', substitute, pattern)
    if '{' in value or '}' in value:
        raise LabelError('Unmatched braces in filename pattern or substituted value.')
    value = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', value).strip(' .')[:150].rstrip(' .')
    if not value:
        raise LabelError('Filename pattern produced an empty name.')
    if re.match(r'^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)', value, re.I):
        value = '_' + value
    return value


def find_inkscape(explicit=''):
    candidates = [explicit, os.environ.get('INKSCAPE_COMMAND', ''), shutil.which('inkscape')]
    candidates += [str(Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'Inkscape/bin/inkscape.exe'), '/Applications/Inkscape.app/Contents/MacOS/inkscape']
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return str(candidate)
    raise LabelError('Inkscape executable not found. Set its full path in Advanced options.')


def render_file(svg, output, executable, dpi=300, timeout=180):
    command = [executable, str(svg), '--export-area-page', f'--export-filename={output}', f'--export-dpi={dpi}']
    try:
        result = subprocess.run(command, capture_output=True, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise LabelError(f'Inkscape renderer failed: {exc}') from exc
    if result.returncode or not output.exists() or not output.stat().st_size:
        raise LabelError('Inkscape export failed: ' + result.stderr.decode('utf-8', errors='replace')[-2000:])


def export_job(template, rows, output, *, action='export', mode='separate', formats=('svg',), start=1, end=0, preview_row=1, pattern='label-{row}', columns=2, gap=12, empty='clear', dpi=300, executable='', base=None):
    if action not in ('export', 'preview', 'validate') or mode not in ('separate', 'combined'):
        raise LabelError('Invalid action or output mode.')
    if not set(formats) <= {'svg', 'png', 'pdf'} or not formats:
        raise LabelError('Choose SVG, PNG, PDF, or all formats.')
    end = end or len(rows)
    if not 1 <= start <= end <= len(rows):
        raise LabelError(f'Row range must be within 1–{len(rows)}.')
    if not 1 <= preview_row <= len(rows):
        raise LabelError(f'Preview row must be within 1–{len(rows)}.')
    if not math.isfinite(dpi) or not 1 <= dpi <= 9600:
        raise LabelError('DPI must be between 1 and 9600.')
    indices = [preview_row] if action == 'preview' else list(range(start, end + 1))
    report = {'action': action, 'mode': mode, 'records': indices, 'fields': template.report(), 'warnings': template.warnings, 'files': []}
    roots = []
    names = []
    # Preflight every record before creating output. Original template is never changed.
    for index in indices:
        root = template.render(rows[index - 1], empty=empty)
        embed_images(root, base)
        roots.append(root)
        names.append(filename(pattern, rows[index - 1], index) if mode == 'separate' and action != 'preview' else str(index))
    if action == 'preview':
        names, formats = [f'preview-{preview_row:04d}'], ('svg',)
    elif mode == 'combined':
        roots, names = [combined(roots, columns, gap)], ['labels-combined']
    if len(set(n.casefold() for n in names)) != len(names):
        raise LabelError('Filename pattern produces duplicate names. Include {row} to make them unique.')
    if action == 'validate':
        return None, report
    if not str(output).strip():
        raise LabelError('Choose an output directory.')
    destination = Path(output).expanduser().resolve()
    if not destination.is_dir():
        raise LabelError('Output directory does not exist; create or select it first.')
    renderer = find_inkscape(executable) if set(formats) - {'svg'} else None
    # Each invocation gets an exclusive directory; existing exports are never overwritten.
    job = Path(tempfile.mkdtemp(prefix='csv-labels-preview-' if action == 'preview' else 'csv-labels-export-', dir=destination))
    try:
        for name, root in zip(names, roots):
            svg = job / f'{name}.svg'
            svg.write_bytes(serialize(root))
            for fmt in formats:
                target = job / f'{name}.{fmt}'
                if fmt != 'svg':
                    render_file(svg, target, renderer, dpi)
                report['files'].append(target.name)
            if 'svg' not in formats:
                svg.unlink()
        (job / 'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    except Exception:
        shutil.rmtree(job)
        raise
    return job, report