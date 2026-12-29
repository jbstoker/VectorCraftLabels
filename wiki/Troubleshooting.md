# Troubleshooting and known limitations

| Symptom | What to check |
| --- | --- |
| Extension missing from menu | Verify the User extensions folder, keep the INX and two Python files together, and restart every Inkscape window. |
| No matching fields | Check object Label versus SVG ID, exact heading spelling/case, and selection scope. Text converted to paths cannot match. |
| Static wording is replaced | Its containing group/layer matches a heading. Move static text outside that group or label only the intended field. |
| Only one CSV column appears | Choose the delimiter explicitly; spreadsheet exports commonly use semicolons or tabs. |
| CSV line has wrong cell count | Quote separators inside cells; make sure every nonblank record has the same width as the heading. |
| Accents are garbled | Re-export as UTF-8 or choose the correct encoding. |
| Preview shows one record only | This is intentional. Use a small combined export to preview sheet layout. |
| Preview does not open | Read the saved output path, open the SVG manually, or set the executable in Advanced. |
| Renderer cannot be found | Choose the actual Inkscape executable, not its shortcut; SVG export still works without discovery. |
| Duplicate filenames | Include `{row}`; names are checked after safe-character replacement and case folding. |
| Image missing | Save the source template and verify the local linked file exists. Embed remote images yourself. |
| Font or layout differs | Install the same fonts, simplify mixed spans, and inspect the longest field values. |
| Export appears blank | Check hidden layers, opacity, page area, text colors, and whether content is outside the page. |
| Template contains multiple pages | Make a single-page template; this release intentionally rejects multi-page input. |
| Large batch is slow | Split record ranges; use SVG only during iteration and reduce PNG DPI for test batches. |

## Deliberate limitations

- No live, in-dialog spreadsheet editor, arbitrary column-mapping table, conditional formatting, barcode/QR generator, image-per-row substitution, or automatic fitting.
- No multipage template replication or printer-stock presets.
- Matched legacy flowed text and text-on-path are not supported.
- Rich per-character styling is flattened. Newlines use fixed 1.2 em line spacing.
- External CSS, animation, scripts, complex embedded foreign content, and non-image external references are outside the supported workflow. Prefer straightforward Inkscape SVG with inline styles.
- Combined documents rewrite common IDs and fragment references, not every possible SVG extension or CSS construct.
- The parser reserializes XML. Namespace prefixes and metadata formatting can change in generated copies. The source document is not rewritten.
- Structural validation cannot detect visual overflow, font substitution, bad color profiles, or incorrect printer settings.
- Runtime permissions, disk space, renderer availability, and OS process termination can still prevent a completed export.

## Reporting a reproducible issue

Record Inkscape version, operating system, selected action/format, the exact error, and the smallest synthetic SVG/CSV that reproduces it. Replace personal data before sharing. Include `report.json` if one exists, noting it may contain personal information in filenames. Do not send your entire customer spreadsheet by default.