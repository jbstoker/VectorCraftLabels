# The dialog

**File › Scripts › CSV Label Generator** opens the dialog. It has three parts, in the order you use them.

![The dialog](https://raw.githubusercontent.com/jbstoker/VectorCraftLabels/main/images/dialog.png)

The script needs an open document. Without one it says *Open the label document first.*

## 1. Data

| Setting | Meaning |
|---|---|
| **CSV file** | **Choose…** opens VectorCraft's file picker. Picking the file there is also what allows the script to read it. A long path is shown with its middle left out |
| **Delimiter** | *Detect automatically*, or comma, semicolon, tab or pipe. See [Preparing the CSV file](Preparing-the-CSV-file.md) |
| **Encoding** | *Detect automatically*, or UTF-8, UTF-16 or Windows-1252 |
| **Empty cells** | What a cell without text does. *Leave the text empty* empties the text on that label. *Keep the label's own text* leaves the text as it is in the document. *Stop and tell me* stops before anything is exported and names the row and the heading |
| **Ignore capitals when matching names to headings** | `name` and `Name` are the same. Two headings that differ only in capitals are then refused |
| **Only the selected objects** | Fill only the selected texts, and the texts in selected groups and layers. The whole label is still exported |

## 2. What to do

| Choice | Result |
|---|---|
| **Show one row in this document** | The label shows the row you type. This is one undo step: Edit › Undo brings the label's own text back |
| **Check the CSV file and the label only** | A summary with the number of rows and the headings that fill a text. Nothing changes and nothing is written |
| **Export the labels** | The files described under 3 |

The third part of the dialog is only available with *Export the labels*.

## 3. Export

| Setting | Meaning |
|---|---|
| **Output** | *One file per label*, *One PDF, a page per label*, or *One sheet with all labels* |
| **Format** | PDF, PNG, SVG, or all three. One PDF with pages is always a PDF |
| **Folder** | **Choose…** opens the folder picker. Each export makes a new folder in it: `labels-001`, `labels-002`, … |
| **Rows** | The first and the last row to export. `0` as the last row means the last row of the file |
| **File name** | For one file per label. `{row}` is the row number in four digits; `{Name}` is the cell under the heading `Name`. The extension is added |
| **Sheet** | For one sheet: the number of columns, and the gap between the labels in points |
| **PNG resolution** | Pixels per inch for PNG files. 300 is usual for print, 96 to 150 for the screen |

All of this is explained with examples in [Output](Output.md).

## The buttons

- **Run** does what is chosen under *2. What to do*, then shows a summary.
- **Cancel** closes the dialog. Nothing changes.
- **Choose…** closes the dialog for a moment, opens the picker, and shows the dialog again with everything you
  had filled in.
- **Stop**, below the dialog, is VectorCraft's own button. It ends the script and undoes what this run changed in
  the document. Files that were already written stay.

When a value is not right, such as a letter where a number belongs, the script says what is wrong and shows the
dialog again with your values.

## The summary

After **Run** a message tells what happened:

```
3 label(s) exported as 3 file(s) to:
C:\Labels\export\labels-001

Fills: Price, Description, Name
```

*Fills* lists the headings that fill a text, with the number of texts when there is more than one:
`Name (2 texts)`. Remarks follow as a list: headings without a text, a text that no longer fits its frame, a font
that was replaced. The same remarks are in `report.json`.

## Settings are remembered

The script starts with the settings of the last time you clicked **Run** with valid values, in every document. They are kept in
the script's own data folder in VectorCraft's `Script Data` folder.

VectorCraft keeps the permission to read the CSV file and to write in the folder separately. After an update of
the script it has to be given again: when the script says it cannot read the file or cannot make a folder, pick
it once more with **Choose…**.

Next: [Output](Output.md)
