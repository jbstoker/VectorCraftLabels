# CSV Label Generator in VectorCraft

The script fills the text of the open label with the rows of a CSV file. One label document, many labels.

## Install and start

1. Run `python install.py` in the project folder, or copy `vectorcraft/csv-label-generator.js` into VectorCraft's
   Scripts folder and name it `CSV Label Generator.js`. On Windows the folder is `%APPDATA%\VectorCraft\Scripts`.
2. Open the label document.
3. Choose **File › Scripts › CSV Label Generator**. Restart VectorCraft when the script is not listed yet.

Update with `python install.py --replace`. Remove the script by deleting the file from the Scripts folder.
VectorCraft's **Other Script…** command runs the script from any folder without installing it, after a warning.

## Prepare the label

**One artboard, the size of the label.** The artboard is what gets exported and what is repeated on a sheet. A
small label on a large artboard gives pages that are mostly empty; the script remarks on that.
Object › Artboards › Fit to Artwork Bounds makes the artboard as large as the art. A document with more than
one artboard is refused.

**Name the texts.** In the Layers panel, give each text that changes the name of a CSV heading.

| In the Layers panel | What is filled |
|---|---|
| A text object named `Name` | That text, with the cell under `Name` |
| Three text objects named `Name` | All three |
| A group or layer named `Description` | Every text in it, unless a text has the name of another heading itself |
| A text nobody named, which reads `Price` | That text: its own text is its name |

Names are compared exactly. Turn on **Ignore capitals** to let `name` fill `Name`. Spaces before and after a name
or a heading do not count.

A caption that must stay as it is (the word `Price` before the amount, say) needs a name that is not a heading.

A text keeps its place, font, size, color and alignment. It takes the style of its first character, so a text with
two styles becomes one style. Point type grows with the text; area type keeps its frame, and the summary tells
when a text no longer fits.

## Prepare the CSV file

- The first line holds the headings. Each heading is used once and none is empty.
- Every further line is one label. Lines without any text are skipped.
- A cell with the delimiter, a quote or a line break in it goes in double quotes; a quote in such a cell is
  written twice. Spreadsheet programs do this themselves.
- The delimiter is detected from the first line: comma, semicolon, tab or pipe. Excel on a Dutch computer writes
  semicolons. Choose the delimiter yourself when the detection is wrong.
- The encoding is detected: UTF-8, UTF-16 and Windows-1252. A file that starts with a byte order mark is read as
  the mark says, whatever is chosen.

## The dialog

**1. Data**

| Setting | Meaning |
|---|---|
| CSV file | **Choose…** opens the file picker. VectorCraft asks whether the script may read the file |
| Delimiter, Encoding | Detected, or what you choose |
| Empty cells | *Leave the text empty*, *Keep the label's own text*, or *Stop and tell me* |
| Ignore capitals | `name` and `Name` are the same heading |
| Only the selected objects | Fill only the selected texts, and the texts in selected groups and layers |

**2. What to do**

| Choice | Result |
|---|---|
| Show one row in this document | The label shows that row. One undo step: Edit › Undo brings the label's own text back |
| Check the CSV file and the label only | A summary of the rows and of the headings that fill a text. Nothing changes |
| Export the labels | The files described below |

**3. Export**

| Setting | Meaning |
|---|---|
| Output | *One file per label*, *One PDF, a page per label*, or *One sheet with all labels* |
| Format | PDF, PNG, SVG or all three. One PDF with pages is always PDF |
| Folder | Where the export goes. Each export makes a new folder in it: `labels-001`, `labels-002`, … |
| Rows | The first and the last row to export. 0 as the last row means the last row of the file |
| File name | For one file per label. `{row}` is the row number in four digits; `{Name}` is the cell under `Name` |
| Sheet | The number of columns and the gap between the labels in points |
| PNG resolution | Pixels per inch. 300 for print |

Characters that a file name cannot have become `_`. Two rows that would get the same file name stop the export
before a file is written; add `{row}` to the name.

The settings are remembered for the next run.

## What an export does to the document

Nothing that stays. For one file per label, the script fills the texts, exports and takes the change back, row by
row. For one PDF or one sheet it copies the artboard with its art once per row, exports and takes everything back.
The undo list and the redo list are as they were before the export. When an export fails, the folder it started
is removed.

## The report

Each export folder holds `report.json`: the CSV file, the encoding and delimiter that were used, the rows, the
fields (heading, name and id of each text), the files and the remarks. Remarks are also in the summary:

- CSV headings that no text is named after.
- Art that fills only a small part of the artboard.
- A text that no longer fits its frame, with the row.
- Notes from the export, such as a font that is not installed and was replaced.

## Problems

| Message | What to do |
|---|---|
| No text matches a CSV heading | Compare the names in the Layers panel with the headings in the message. Check capitals and, with *Only the selected objects*, the selection |
| The CSV headings must not be empty and each must be different | When the message shows one long heading, the delimiter is wrong: choose it yourself |
| CSV line 7: expected 3 cells, got 4 | That line has a delimiter too many. Put the cell in double quotes |
| Cannot read the CSV file / Cannot make a folder | VectorCraft did not allow it (any more). Choose the file or folder again with **Choose…** |
| Use a document with one artboard | Keep the label on one artboard and remove the others, or copy the label to a new document |
| The file name pattern gives the name … for rows 2 and 5 | Add `{row}` to the file name |
| One file holds at most 1000 labels | Export in parts with **Rows**, or choose one file per label |
| Wrong letters such as `Ã©` | Choose the encoding yourself: Windows-1252 or UTF-8 |

File › Scripts shows the script under its file name. The messages a run logs are in VectorCraft's Script Console.

## Without the dialog

The script takes its settings as arguments, for automation with `vectorcraft-cli` or an AI agent. With arguments
it shows no dialog and logs one line that starts with `CSV-LABELS ` followed by the report as JSON, or by
`{"error": "…"}`.

```json
[{"command": "script.run", "params": {
  "path": "C:/labels/csv-label-generator.js",
  "args": {"csv": "C:/labels/labels.csv", "action": "export", "layout": "sheet", "format": "pdf", "columns": 3}
}}]
```

```
vectorcraft-cli run --in label.vectorcraft --commands steps.json
```

| Argument | Values | Default |
|---|---|---|
| `csv` | Path of the CSV file | none |
| `output` | Folder for the export | the script's own data folder |
| `action` | `preview`, `check`, `export` | `preview` |
| `previewRow` | Row to show | 1 |
| `layout` | `separate`, `pages`, `sheet` | `separate` |
| `format` | `pdf`, `png`, `svg`, `all` | `pdf` |
| `first`, `last` | Rows; `last` 0 is the last row | 1, 0 |
| `pattern` | File name | `label-{row}` |
| `columns`, `gap` | Sheet | 2, 12 |
| `ppi` | PNG resolution | 300 |
| `delimiter` | `auto`, `comma`, `semicolon`, `tab`, `pipe` | `auto` |
| `encoding` | `auto`, `utf-8`, `utf-16`, `windows-1252` | `auto` |
| `empty` | `clear`, `keep`, `error` | `clear` |
| `ignoreCase`, `selectedOnly` | `true`, `false` | `false` |
| `dialog` | `true` shows the dialog, filled with the other arguments | `false` |

With nobody at the screen VectorCraft gives a script no permissions: it reads the CSV file only from its own
folder or a folder below it, and it writes only in its own data folder. That is why `output` has that default.
