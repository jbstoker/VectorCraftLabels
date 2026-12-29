# Preparing the CSV file

A CSV file is a table as plain text: one line per row, with a delimiter between the cells. Every spreadsheet
program can save one.

## The shape of the file

```csv
Name,Description,Price
Lavender Soap,Handmade botanical soap,€5.50
Citrus Soap,"Orange, lemon & sunshine",€6.00
Gift Set,"Three soaps
Wrapped with care",€15.00
```

- **The first line holds the headings.** These are the names you give to the texts in the Layers panel.
- **Every further line is one label.** Row 1 is the first line below the headings.
- **Each heading is used once and none is empty.** Spaces before and after a heading do not count.
- **Every line has as many cells as there are headings.** A line with more or fewer stops the run with the number
  of that line.
- **Lines without any text are skipped**, also lines that hold only delimiters.

## What goes into the label

The text of a cell goes into the label as it is written in the file. The script does not format numbers or dates:
`5,5` stays `5,5` and `€5.50` stays `€5.50`. Format the cells in the spreadsheet the way they must read on the
label, or type them as text.

Spaces at the start and the end of a cell are kept. A space after a word can shift a centered text a little, so
remove spaces you do not mean.

## Quotes, delimiters and line breaks in a cell

A cell with the delimiter, a double quote or a line break in it goes between double quotes. A double quote inside
such a cell is written twice:

```csv
Name,Remark
Citrus Soap,"Orange, lemon & sunshine"
Sign,"Says ""Welcome"" in gold"
Gift Set,"Three soaps
Wrapped with care"
```

Spreadsheet programs do this for you when they save a CSV file. In a spreadsheet, a line break in a cell is
Alt+Enter in Excel and Ctrl+Enter in LibreOffice and Google Sheets.

## The delimiter

With *Detect automatically* the script counts commas, semicolons, tabs and pipes (`|`) in the first line, outside
quotes, and takes the one it finds most. That fits what spreadsheet programs write:

- a comma in most English-language setups,
- a semicolon where the comma is the decimal sign, as in Dutch, German and French setups,
- a tab in `.tsv` and many `.txt` exports.

The detection can only be wrong when the headings themselves hold another delimiter more often than the real one.
Then choose the delimiter yourself in [the dialog](The-dialog.md).

## The encoding

The encoding decides how letters such as `é`, `ü` and `€` are stored. With *Detect automatically*:

1. A file that starts with a byte order mark is read as the mark says (UTF-8 or UTF-16).
2. A file with zero bytes is read as UTF-16.
3. A file that is valid UTF-8 is read as UTF-8.
4. Anything else is read as Windows-1252, the encoding older Windows programs write.

The report of an export names the encoding that was used. When letters come out wrong, such as `Ã©` for `é`,
choose the encoding yourself.

## Saving from a spreadsheet

| Program | How |
|---|---|
| Excel | File › Save As, and choose **CSV UTF-8 (Comma delimited)**. The plain **CSV** choice works too on a Western European Windows; it is read as Windows-1252 |
| LibreOffice Calc | File › Save As, type **Text CSV**. Keep the format, and leave the character set on Unicode (UTF-8) |
| Google Sheets | File › Download › **Comma Separated Values (.csv)** |
| Numbers | File › Export To › **CSV** |

Save only the sheet with the label data: a CSV file holds one table.

## A row range and empty cells

You do not have to split the file to print a part of it. **Rows** in the dialog takes the first and the last row
to export.

An empty cell empties its text. Under *Empty cells* you can instead keep the label's own text for that cell, or
let the run stop and name the row. See [the dialog](The-dialog.md).

## Checklist

1. The first line holds the headings, each one different.
2. The headings are spelled like the names in the Layers panel.
3. Every line has the same number of cells.
4. **Check the CSV file and the label only** reports the number of rows you expect.

Next: [The dialog](The-dialog.md)
