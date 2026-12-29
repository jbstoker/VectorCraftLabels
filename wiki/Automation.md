# Automation

The script also runs without its dialog. Give it arguments, and it does the job and logs a report. That makes it
usable from `vectorcraft-cli`, from a batch file, and for AI agents that drive VectorCraft.

## How it works

VectorCraft runs a script with the command `script.run`. Its `args` are the script's settings:

- **Without arguments** the script shows the dialog.
- **With arguments** it shows no dialog and no message. It logs one line that starts with `CSV-LABELS `, followed
  by the report as JSON.
- When something is wrong, the line is `CSV-LABELS {"error": "…"}` with the same message the dialog would show.

## From the command line

`vectorcraft-cli run` opens a document without a window, runs commands and prints one line of JSON per step. It
leaves a VectorCraft window that is open alone.

Put the steps in a file, `steps.json`:

```json
[
  {"command": "script.run", "params": {
    "path": "C:/labels/csv-label-generator.js",
    "args": {
      "csv": "C:/labels/labels.csv",
      "action": "export",
      "layout": "sheet",
      "format": "pdf",
      "columns": 3
    }
  }}
]
```

and run it on the label:

```
vectorcraft-cli run --in C:/labels/label.vectorcraft --commands steps.json
```

The reply of the step holds the script's log:

```
CSV-LABELS {"tool":"CSV Label Generator","version":"2.0.0","action":"export","layout":"sheet", … ,
"folder":"C:\\Users\\you\\AppData\\Roaming\\VectorCraft\\Script Data\\1a2b3c4d5e6f7a8b\\exports\\labels-001",
"files":["labels-sheet.pdf"]}
```

`folder` and `files` tell where the result is. The keys are described in [Output](Output.md#the-report).

On Windows, `vectorcraft-cli.exe` is in `C:\Program Files\VectorCraft`.

## File access without a person

VectorCraft lets a script read and write only what a person picked in a file dialog. With nobody at the screen
there is no file dialog, so:

- **The CSV file must be in the folder of the script, or in a folder below it.** Copy the script next to your
  data, or the data next to the script. A CSV file somewhere else gives *Cannot read the CSV file*.
- **The export goes to the script's own data folder**, in `exports`. That is the default of `output` when the
  script runs with arguments, and the only place it may write. Read `folder` in the report and copy the files from
  there.

VectorCraft keeps one data folder for each place a script file is in.

## The arguments

Only `csv` is needed; everything else has a default.

| Argument | Values | Default |
|---|---|---|
| `csv` | Path of the CSV file | none |
| `action` | `preview`, `check`, `export` | `preview` |
| `previewRow` | The row to show, for `preview` | `1` |
| `layout` | `separate` (one file per label), `pages` (one PDF), `sheet` | `separate` |
| `format` | `pdf`, `png`, `svg`, `all` | `pdf` |
| `output` | Folder for the export | `exports` in the script's data folder |
| `first`, `last` | The rows to export; `last` 0 is the last row | `1`, `0` |
| `pattern` | File name for `separate` | `label-{row}` |
| `columns` | Labels next to each other on a sheet, 1 to 100 | `2` |
| `gap` | Space between the labels on a sheet, in points | `12` |
| `ppi` | PNG resolution, 1 to 4608 | `300` |
| `delimiter` | `auto`, `comma`, `semicolon`, `tab`, `pipe` | `auto` |
| `encoding` | `auto`, `utf-8`, `utf-16`, `windows-1252` | `auto` |
| `empty` | `clear`, `keep`, `error` | `clear` |
| `ignoreCase` | `true`, `false` | `false` |
| `selectedOnly` | `true`, `false` | `false` |
| `dialog` | `true` shows the dialog, filled with the other arguments | `false` |

The arguments mean the same as the settings in [the dialog](The-dialog.md).

## Useful combinations

Check a CSV file against a label, without writing anything:

```json
{"csv": "C:/labels/labels.csv", "action": "check"}
```

One PDF per product, named after the product:

```json
{"csv": "C:/labels/labels.csv", "action": "export", "layout": "separate", "pattern": "{Name}"}
```

Rows 20 to 40 as images for a web shop:

```json
{"csv": "C:/labels/labels.csv", "action": "export", "format": "png", "ppi": 150, "first": 20, "last": 40}
```

## The document

`action: "preview"` changes the text in the document, as in the dialog. With `vectorcraft-cli run` that changed
document is not saved unless you add a step or an `--export` that writes it.

`check` and `export` leave the document as it was.

## Agents

VectorCraft has an MCP server and a control channel, through which an agent can run every command, `script.run`
included. An agent can therefore make labels with the same arguments as above. The file rules above were tested
with `vectorcraft-cli run`; running the script through an agent in the open VectorCraft window has not been
tested yet.

Back to [Home](Home.md)
