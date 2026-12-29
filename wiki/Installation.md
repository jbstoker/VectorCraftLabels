# Installation

The script is one file: `csv-label-generator.js`. Installing it means putting that file in VectorCraft's Scripts
folder. Nothing else is installed and nothing is changed in VectorCraft.

## What you need

- VectorCraft with **File › Scripts**. The script was made and tested with VectorCraft 0.27.0 on Windows 11. It has
  not been tried on macOS or Linux yet.
- Python 3.9 or later only when you want to use the installer or run the tests.

## Install by hand

1. Download [`csv-label-generator.js`](https://github.com/jbstoker/VectorCraftLabels/blob/main/csv-label-generator.js):
   open the file on GitHub and use the download button. Downloading the whole repository as a ZIP works too.
2. Open VectorCraft's **Scripts** folder. It is next to VectorCraft's settings. On Windows:

   ```
   %APPDATA%\VectorCraft\Scripts
   ```

   Paste that in the address bar of Explorer. When there is no `Scripts` folder yet, make it.
3. Put the file in that folder and rename it to `CSV Label Generator.js`. File › Scripts shows a script under its
   file name without the extension, so this is the name you will see in the menu.
4. In VectorCraft choose **File › Scripts › CSV Label Generator**. Restart VectorCraft when the script is not listed
   yet.

A subfolder of the Scripts folder becomes a submenu. Put the file in `Scripts\Labels` and it is listed as
File › Scripts › Labels › CSV Label Generator.

## Install with the installer

In the folder of the repository:

```
python install.py
```

On Windows this copies the script to `%APPDATA%\VectorCraft\Scripts\CSV Label Generator.js` and makes the folder
when it is missing. On another system, name the Scripts folder:

```
python install.py --scripts-dir "/path/to/VectorCraft/Scripts"
```

The installer refuses to replace a script that is already there, unless you add `--replace`.

## Update

Replace the file in the Scripts folder with the new one, or run `python install.py --replace`. The menu reads the
file each time you start the script, so VectorCraft does not need a restart.

After an update, pick the CSV file and the output folder once more with **Choose…**. VectorCraft keeps a script's
permission to read a file or write in a folder for one exact version of the script file; a changed script starts
without them. The other settings of your last run are kept.

## Remove

Delete `CSV Label Generator.js` from the Scripts folder.

The settings of the last run are in a folder that VectorCraft keeps for the script, inside `Script Data` next to
the Scripts folder. Deleting that folder makes the script forget its settings. Kept file permissions are listed
in VectorCraft's preferences under Script File Access, where you can revoke them.

## Run without installing

VectorCraft's **Other Script…** command runs a script file from any folder. Because the file is not in the Scripts
folder, VectorCraft first shows what the script needs (it reads and writes files and shows dialogs) and asks
whether to run it.

A script that runs this way has the same abilities, with one difference: VectorCraft keeps its settings for the
place the file is in. Move the file and the script starts with its defaults.

## Check the script before you trust it

The script is plain text. Open it in any editor to read what it does: it does not use the network, and it reads
and writes only through VectorCraft's file dialogs and its own data folder.

VectorCraft can also check a script without running it, with its **Check Script…** command. For this script the
check reports no problems and lists what it needs: the document, files and dialogs.

Next: [Quick start](Quick-start.md)
