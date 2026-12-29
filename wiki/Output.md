# Output

An export makes files from the rows of the CSV file. You choose the kind of output, the format, and where the
files go.

## The three kinds of output

### One file per label

Every row becomes its own file: `label-0001.pdf`, `label-0002.pdf`, … With the format *PDF, PNG and SVG* every row
becomes three files.

Use it for labels that are printed or cut one at a time, for a web shop that needs an image per product, or when
another program lays the labels out.

### One PDF, a page per label

All rows in one file, `labels-pages.pdf`. Every page has the size of the artboard and holds one label. The format
setting does not matter here: the result is always a PDF.

Use it for a label printer, or to send to a print shop that does the layout.

### One sheet with all labels

All rows next to and below each other in one file, `labels-sheet.pdf` (or `.png`, `.svg`).

![A sheet with three labels in three columns](https://raw.githubusercontent.com/jbstoker/VectorCraftLabels/main/images/labels-sheet.png)

- **Columns** is the number of labels next to each other. The rows fill the sheet from left to right, then from
  top to bottom, in the order of the CSV file.
- **Gap** is the space between the labels, in points, both across and down. One point is 1/72 inch, about
  0.35 mm, so 12 points is about 4 mm. A gap of 0 puts the labels against each other.
- The sheet is exactly as large as the grid. There is no margin around it.

A sheet is a plain grid. It does not follow the positions of a printer's label sheet and has no crop marks. To
print on such a sheet, open the exported file and place it on the page, or set the gap and the columns so the
grid has the measures of the sheet.

One file holds at most 1000 labels, for a sheet and for a PDF with pages. For more rows, export in parts with
**Rows**, or use one file per label.

## The formats

| Format | Good for | Notes |
|---|---|---|
| PDF | Print | Vector art. Written without a copy of the VectorCraft document inside, so the file is small |
| PNG | Screens, web shops, programs that take images | Pixels, at the resolution you set. Parts of the label without art are transparent |
| SVG | Cutting machines, the web, more editing | Vector art; text stays text |

## Where the files go

Every export makes a **new folder** in the folder you chose: `labels-001`, then `labels-002`, and so on. An
earlier export is never overwritten, and the files of one export are always together.

When an export fails halfway, the folder it started is removed. You do not end up with half a set of labels.

## File names

For one file per label, **File name** is a pattern. Text in braces is replaced for each row:

| In the pattern | Becomes |
|---|---|
| `{row}` | The number of the row in the CSV file, in four digits: `0001`, `0002`, … |
| `{Name}` | The cell under the heading `Name` in that row. Any heading works, spelled exactly as in the CSV file, capitals included |

Examples, for a row 2 with the name `Citrus Soap`:

| Pattern | File |
|---|---|
| `label-{row}` | `label-0002.pdf` |
| `{Name}` | `Citrus Soap.pdf` |
| `{row} {Name}` | `0002 Citrus Soap.pdf` |

The rules:

- Characters that a file name cannot have (`< > : " / \ | ? *` and line breaks) become `_`.
- Spaces and periods at the start and the end are left out, and a name is cut at 150 characters.
- Every file must get its own name. When two rows would get the same name, the export stops before a file is
  written and names both rows. Add `{row}` to the pattern.
- A heading that is not in the CSV file, or a brace without its partner, is refused.

## Rows

**Rows** takes the first and the last row. Row 1 is the first line below the headings; lines without text are not
counted. `0` as the last row means: up to the end. To export only row 7, type 7 in both fields.

## The report

Every export folder holds `report.json`, which tells exactly what was made:

```json
{
  "tool": "CSV Label Generator",
  "version": "2.0.0",
  "action": "export",
  "layout": "separate",
  "csv": "C:\\Labels\\soap-labels.csv",
  "encoding": "utf-8",
  "delimiter": ",",
  "rowsInCsv": 3,
  "rows": [1, 2, 3],
  "fields": [
    {"heading": "Price", "name": "Price", "id": 8},
    {"heading": "Description", "name": "description-text", "id": 6},
    {"heading": "Name", "name": "Name", "id": 5}
  ],
  "warnings": [],
  "folder": "C:\\Labels\\export\\labels-001",
  "files": ["Lavender Soap.pdf", "Citrus Soap.pdf", "Gift Set.pdf"]
}
```

| Key | Meaning |
|---|---|
| `csv`, `encoding`, `delimiter` | The file that was read, and how it was read |
| `rowsInCsv`, `rows` | The number of rows in the file, and the rows that were exported |
| `fields` | Every text that was filled: the heading, the text's name in the Layers panel and its id in the document |
| `warnings` | The remarks, the same ones the summary showed |
| `folder`, `files` | Where the files are and what they are called |

## Remarks

A remark does not stop the export. It tells you to look at something:

| Remark | Meaning |
|---|---|
| CSV headings without a text object: … | Those columns are not used. Fine when that is what you want; a typing error in a name when it is not |
| The art fills only a small part of the artboard… | The pages will be mostly empty. Make the artboard as large as the label |
| Row 4: the text of Description no longer fits its frame. | The value is too long for an area type frame in that row |
| Export note: … | A note from VectorCraft's own export, such as a font that is not installed and was replaced |

## What an export does to the document

Nothing that stays. For one file per label, the script fills the texts, exports and takes the change back, row by
row. For a sheet or a PDF with pages it copies the artboard with its art once per row, exports, and takes
everything back. The undo list and the redo list are as they were before the export.

Next: [Troubleshooting](Troubleshooting.md)
