# Troubleshooting

The script stops with a message when it cannot do what you asked, before it writes a file. This page lists the
messages and what to do. Messages are shortened here; `…` stands for your own names and numbers.

## Starting the script

| What you see | What to do |
|---|---|
| The script is not in File › Scripts | Check that the file is in VectorCraft's Scripts folder and ends in `.js`. Restart VectorCraft. See [Installation](Installation.md) |
| *Open the label document first.* | The script works on the open document. Open the label and start the script again |
| VectorCraft asks whether to run the script | You started it with Other Script… from a folder that is not the Scripts folder. That is fine; install it to skip the question |

## The CSV file

| Message | What to do |
|---|---|
| *Choose the CSV file first.* | Click **Choose…** next to CSV file |
| *Cannot read the CSV file: …* | VectorCraft does not allow the script to read that file (any more), or the file was moved. Pick it again with **Choose…**. This is needed once after every update of the script |
| *The CSV file is empty.* | The file has no text. Save it again from the spreadsheet |
| *The CSV file has headings but no rows with data.* | Only the first line has text. Add the rows |
| *The CSV headings must not be empty and each must be different. Headings read: …* | Look at the headings in the message. One long heading with commas or semicolons in it means the delimiter is wrong: choose it yourself. Otherwise give every column its own heading |
| *CSV line 7: expected 3 cells, got 4.* | That line has more or fewer cells than there are headings. A cell with the delimiter in it must be in double quotes: `"Orange, lemon"` |
| *CSV line 7: a quoted cell is not closed.* | A double quote opens a cell and never closes. Close it, or write a quote inside a cell twice: `""` |
| *The CSV file is not UTF-8. …* | You chose UTF-8, but the file is something else. Set Encoding to *Detect automatically* |
| *The CSV file is not text in this encoding. …* | The same, for UTF-16. Set Encoding to *Detect automatically* |
| Wrong letters on the label, such as `Ã©` for `é` | The file was read in the wrong encoding. Choose UTF-8 or Windows-1252 yourself, or save the file again as UTF-8 |

## The label

| Message | What to do |
|---|---|
| *No text matches a CSV heading. CSV headings: …* | No text in the document has the name of a heading. Compare the names in the Layers panel with the headings in the message. Check the spelling and the capitals, and with *Only the selected objects* the selection |
| *Use a document with one artboard: the label. This one has 3.* | Keep the label on one artboard and remove the others, or copy the label to a new document |
| *Only the selected objects is on, but nothing is selected.* | Select the texts, groups or layers to fill, or turn the setting off |
| Remark: *CSV headings without a text object: …* | Those columns are not used. When one of them should be used, a name in the Layers panel is spelled differently |
| Remark: *The art fills only a small part of the artboard…* | Object › Artboards › Fit to Artwork Bounds makes the artboard as large as the label |
| The wrong text is filled | A text that nobody named counts under its own words. Give a caption that reads like a heading another name. See [Preparing the label](Preparing-the-label.md) |
| A text lost its bold or colored word | A replaced text takes the style of its first character. Use a text object per style |

## Rows and empty cells

| Message | What to do |
|---|---|
| *The row to show must be between 1 and 12.* | The CSV file has 12 rows. Type a row in that range |
| *The rows must be within 1 to 12, and the first not after the last.* | Correct **Rows**. `0` as the last row means the last row of the file |
| *Row 5: the cell of Price is empty.* | *Empty cells* is set to *Stop and tell me*. Fill the cell, or choose another setting |
| Remark: *Row 4: the text of Description no longer fits its frame.* | The value is too long for the area type frame. Shorten it, enlarge the frame or make the text smaller |

## Exporting

| Message | What to do |
|---|---|
| *Choose the folder for the labels first.* | Click **Choose…** next to Folder |
| *Cannot make a folder in: …* | VectorCraft does not allow the script to write there (any more), or the folder is gone. Pick the folder again with **Choose…** |
| *The file name pattern gives the name … for rows 2 and 5. Add {row} to make each name different.* | Two rows have the same text in the column you use for the file name. Add `{row}` to the pattern |
| *Unknown field {…} in the file name.* | Use `{row}` or a heading of the CSV file between the braces, spelled exactly, capitals included |
| *The file name has a { or } without its partner.* | Remove the loose brace |
| *The file name pattern gives an empty name for row 3.* | The cell used for the file name is empty in that row. Add `{row}` or fixed text to the pattern |
| *One file holds at most 1000 labels.* | Set **Rows** to a smaller range and export in parts, or choose *One file per label* |
| *The folder holds too many label folders.* | The folder already has `labels-001` to `labels-999`. Choose another folder or remove old ones |
| *Row 3: …* or *Making the combined file failed: …* | VectorCraft could not export. The rest of the message is VectorCraft's own reason. The folder of this export was removed; nothing half is left behind |
| Remark: *Export note: fonts that aren't available were written in the fallback font…* | A font of the label is not installed. Install it or choose another font |

## Wrong values in the dialog

| Message | What to do |
|---|---|
| *The first row must be a whole number from 1 to 1000000.* (and the same for the last row, the row to show, the sheet columns and the PNG resolution) | Type a whole number in the range the message gives |
| *The gap must be a number from 0 to 10000 (points).* | Type a number; decimals are allowed |

## After the run

| What you see | What to do |
|---|---|
| The label keeps showing one row | That is *Show one row in this document*. Edit › Undo brings the label's own text back |
| *The script was stopped and its changes were undone* in the status bar | The run was stopped, for example with **Stop**, VectorCraft's own button. Nothing changed in the document |
| The pages or the sheet are mostly empty | The artboard is much larger than the label. Fit the artboard to the art and export again |
| The labels overlap on the sheet | Art sticks out of the artboard. Make the artboard as large as the art, or set a larger gap |
| I cannot find the files | The summary and `report.json` give the folder: a new `labels-00…` folder inside the folder you chose |

## More to look at

- **Check the CSV file and the label only** answers most questions without writing anything.
- VectorCraft's **Script Console** shows what a run logged, including the full report.
- When something looks like a mistake in the script, open an
  [issue](https://github.com/jbstoker/VectorCraftLabels/issues) with the message, the VectorCraft version, and a
  small CSV file and label that show it. Use made-up data.

Back to [Home](Home.md)
