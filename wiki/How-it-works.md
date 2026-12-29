# How it works

For people who want to change the script, or write their own script for VectorCraft and want to know what was
learned here.

## The files

| File | What it is |
|---|---|
| `csv-label-generator.js` | The script. One file, no dependencies |
| `install.py` | Copies the script into VectorCraft's Scripts folder |
| `examples/` | A label and a CSV file to try, also used by the tests |
| `tests/test_csv_label_generator.py` | Tests that run the script in VectorCraft without a window |
| `wiki/` | These pages. The Wiki tab on GitHub is a copy of this folder |
| `publish_wiki.py` | Copies the pages to the Wiki tab |
| `images/` | The pictures in the README and the wiki |

## The script in seven steps

VectorCraft runs the script from File › Scripts. The script talks to VectorCraft through
`vc.run(command, parameters)`, the same commands the menus and the command line use, and builds its dialog with
ScriptUI (`new Window("dialog")`).

1. **Read the CSV file.** The script reads the file itself and has its own parser, so it can read semicolons and
   pipes and detect the encoding. A file with a byte order mark arrives from VectorCraft already decoded, which
   shows as fewer characters than bytes; other files arrive as bytes and are decoded in the script.
2. **Find the fields.** `document.inspect` gives the layer tree. A text is a field when its name, or the name of
   the nearest group or layer around it, is a heading.
3. **Plan.** Row range, empty cells and file names are checked for all rows before anything is written, so a
   problem in row 90 stops the run before row 1 is exported.
4. **One file per label.** Per row one `command.batch` with `discard: true`: set the texts, export, and VectorCraft
   takes the edits back. Nothing reaches the undo list.
5. **One PDF or one sheet.** Fill the label and copy the artboard with its art (`artboard.duplicate`) once per
   row. For a sheet, lay the artboards in a grid (`artboard.rearrange`) and put one artboard around the grid as
   the page. Export, then `app.undo()` takes back every step. `app.undo()` only undoes the run's own edits, so the
   person's undo list is safe.
6. **Show one row.** Plain `text.setText` calls. VectorCraft makes one undo step of a whole run.
7. **Report.** The result goes to `report.json`, to the summary, and to the log as one line that starts with
   `CSV-LABELS `.

Messages for the person are thrown as a `LabelError`. The dialog shows them and comes back; any other error is a
mistake in the script and ends the run, after which VectorCraft puts the document back.

## What VectorCraft's script engine taught us

Found with VectorCraft 0.27.0. Later versions may differ.

- **The library is ES5.** `String.fromCodePoint`, `Array.prototype.includes`, `Array.prototype.find`,
  `String.prototype.padStart` and `Number.isInteger` do not exist. `Object.keys`, `Array.isArray`, `JSON` and the
  ES5 array functions do.
- **`const` and arrow functions run in a script file.** `let` runs too, but VectorCraft's own check
  (**Check Script…**, or the command `script.check`) reports it as newer syntax. The script uses `var` and
  `const` and passes that check without remarks.
- **A script given as text is stricter than a script file.** `script.run` with `source` refuses `const`; the same
  code in a file runs.
- **Errors have no `stack`.**
- **A dialog cannot open from inside a button's handler.** A file picker or a message started from `onClick`
  throws. So the Choose… buttons close the dialog with their own result code, the picker opens, and the dialog is
  shown again with its values.
- **A panel's title is drawn over the panel's first row.** The script gives each section a text above a panel
  without a title.
- **A script cannot measure text.** The sizes of controls are left to VectorCraft's layout and read as -1. The
  script cannot count on a long text being cut to its box, so it estimates the width of a path and leaves out
  its middle.
- **File access is by permission.** A script reads its own folder and what a person picked with `File.openDialog`,
  and writes in `Folder.userData` and what a person picked with `Folder.selectDialog`. VectorCraft can keep such a
  permission, for one exact version of the script file.
- **`Folder.userData` belongs to the place of the script file.** Each copy of the script has its own.
- **A run is one transaction.** It is one undo step when it succeeds, and it is rolled back when it fails.

## Tests

```
python -m unittest discover -s tests -v
```

The tests need VectorCraft. They run the script through `vectorcraft-cli run`, which works without a window and
does not touch a VectorCraft that is open. Without VectorCraft they are skipped; set `VECTORCRAFT_CLI` to the full
path of `vectorcraft-cli` when it is not in `C:\Program Files\VectorCraft`.

How they work:

- Settings go in as arguments. The dialog is tested with the `answers` of `script.run`, which click and fill
  controls by their name.
- A script without a person may read only its own folder. So the tests copy the script and their CSV files to
  `tests/work`, and export to the data folder VectorCraft keeps for that copy. Both are removed afterwards.

Covered: field matching (names, groups and layers, selection, capitals), delimiters, encodings with and without
byte order mark, quoted and multi-line cells, malformed CSV files, empty cells, file names, row ranges, all three
outputs in all formats, locked and hidden art, that an export leaves the document and earlier edits alone,
refused settings, and the dialog: running, changing settings, a wrong value, the Choose… buttons, cancel and
remembered settings.

### Check by hand

The tests cannot see the dialog or use the file pickers. After a change to the dialog, check in VectorCraft:

1. The script is listed in File › Scripts, its dialog opens, and no text runs into another.
2. Choose… opens the file picker and the folder picker, and the dialog comes back with the choice shown.
3. *Show one row* changes the label, and Edit › Undo takes it back in one step.
4. An export writes to the chosen folder, and the undo list is as before.
5. The second run starts with the settings of the first.

## Changing the script

- Keep it one file without dependencies: that is what makes installing it a matter of copying.
- Add a test for what you change. For a change in field matching, test nested groups; for a change in output,
  test that the document is as it was afterwards.
- Run **Check Script…** on the result. It should report no problems.
- Use made-up data in examples and tests. Keep customer files and exported labels out of the repository.
- Messages are for people who make labels, not for programmers: say what is wrong and what to do.

## The wiki

The pages are kept in the `wiki` folder, so they are versioned with the script. The Wiki tab on GitHub is a
second repository, `VectorCraftLabels.wiki.git`, that holds a copy of the same pages. After changing a page:

```
python publish_wiki.py --dry-run
python publish_wiki.py
```

The first shows which pages would change, the second copies and pushes them. One thing differs between the two
places: in the folder a link to another page ends in `.md`, on the Wiki tab it must not. The script takes care of
that. Pictures are linked with their full address, so they show in both places.

Back to [Home](Home.md)
