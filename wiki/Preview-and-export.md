# Preview, validation, and output

## Recommended workflow

1. Save your original SVG template.
2. Select fields if using selected scope.
3. Select the CSV, matching rules, and existing output directory.
4. Use **Validate** to check all records in your selected range.
5. Use **Preview** for a representative row and the longest values.
6. Inspect the separate generated SVG. Return to the original template for adjustments.
7. Switch to **Export**, choose layout/format, and Apply.

Always run a new batch from the original template, not a preview copy. Inkscape may show the completion message in a script-output dialog; a completion message is not necessarily an error. No document is sent back to replace your template.

## Preview details

Preview creates only one SVG and a JSON report in a new `csv-labels-preview-...` directory. It does not export the entire batch, even when PNG/PDF/all is selected. Automatic opening launches a separate Inkscape document; disable it when running headlessly. If automatic opening fails, the saved SVG remains available.

Preview uses the Preview data row, not the first export row. It previews that record's complete template, not the combined-sheet layout. To inspect a sheet, export a small combined range first. Preview is an explicit Apply action rather than the built-in Live Preview checkbox, avoiding unintended repeated file writes.

## Row range

First data row is inclusive and starts at 1. Last data row is inclusive; 0 means the end of the CSV. Invalid or reversed ranges are errors. Preview-row input must also be a valid record number. Numbers in filename tokens are original CSV record numbers, not numbering restarted at the range's beginning.

## Separate outputs

Each row becomes a full SVG, PNG, or PDF, or all three. SVG remains editable. PNG uses the chosen DPI. PDF remains vector where supported; DPI controls rasterized effects, not page size. The page area is used, not the drawing bounds.

Filename pattern examples:

- `label-{row}` → `label-0001.svg`
- `{row}-{Name}` → `0001-Lavender Soap.svg`
- `badge-{Department}-{row}` uses another CSV heading.

`{row}` is reserved for a minimum-four-digit row number. Other tokens must exactly match CSV headings, even when field matching ignores case. Add no extension: the exporter supplies it. Invalid filesystem characters become underscores; reserved Windows device names are prefixed. Stems are limited to 150 characters. Duplicate names after sanitization are rejected case-insensitively; add `{row}` to avoid collisions. Braces in substituted values are currently rejected.

## Combined outputs

Combined mode produces `labels-combined.svg`, `.png`, and/or `.pdf`. It ignores the per-record filename pattern. Every version includes the complete template. Columns control left-to-right placement; gap is measured in SVG pixels (96 per inch). The final row can be partly empty.

The combined SVG is a single large page with a named layer per record and clipped nested SVG viewports. It is **not** a multi-page SVG, a multi-page PDF, or automatic A4/Letter label-stock imposition. For a printer sheet, calculate your template dimensions, column count, gap, and total dimensions first. There are no automatic crop marks, bleed, page margins, or printer compensation.

## Output folders and reports

Select a pre-existing directory. Each invocation creates a unique subdirectory named `csv-labels-export-...` or `csv-labels-preview-...`; no overwrite switch is needed. A successful run adds `report.json` containing action, mode, CSV record numbers, field mappings, warnings, and output filenames.

Most failures occur during preflight before any directory is created. If rendering fails, that run's new folder is removed. The original SVG and CSV are never overwritten. If the process is forcefully terminated or the computer shuts down, an incomplete directory may remain; check for a completed report before relying on it.

The renderer has a 180-second timeout per image/PDF. A very large high-DPI contact sheet can require substantial memory; lower DPI or split the range if necessary.