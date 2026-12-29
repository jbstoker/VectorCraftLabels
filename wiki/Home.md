# CSV Label Generator wiki

## VectorCraft

**VectorCraft.md** is the whole guide for the VectorCraft script: install, prepare the label and the CSV file,
every setting, the report, problems, and running it without the dialog.

The pages below describe the Inkscape extension. What they say about CSV files holds for both. In VectorCraft a
field is the name of a text in the Layers panel, where Inkscape uses the text's Label.

## Inkscape: reading order

1. **Installation.md** — install, upgrade, uninstall, and portability.
2. **Templates.md** — text labels, layer names, selection, typography, and artwork.
3. **CSV-data.md** — spreadsheet preparation, encodings, delimiters, and validation.
4. **Preview-and-export.md** — preview, row ranges, filename tokens, formats, sheets, and reports.
5. **Troubleshooting.md** — actionable fixes and known limitations.
6. **Development.md** — architecture, command-line usage, tests, packaging, and acceptance checks, for both versions.

## Concept

An SVG is the template. Each nonblank CSV data row becomes a complete copy of that template. Only matched text changes: borders, logos, colors, shapes, and static wording stay in place. A CSV heading is a field name, not a layer number or an XML element type.

For example, `Name,Description,Price` can drive three labels in a product design. Repeating the `Name` field in several text objects repeats the same cell value in all of them. Selecting one group can restrict the operation to that group while exporting the whole design.

## Safety model

The extension does not mutate the document supplied by Inkscape. Preview and export write into a new uniquely named subdirectory of your chosen output directory. Existing exports are not overwritten. Validation writes no files. Renderer failures remove that invocation's incomplete directory; force-killing the process can leave an incomplete directory to remove manually.

No cloud service or telemetry is involved. Remote linked images are rejected instead of downloaded by the image embedding step. However, use trusted SVG templates: this extension is not a general-purpose SVG sanitizer, and Inkscape renders the SVG's contents.