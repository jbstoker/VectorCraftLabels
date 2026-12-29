// CSV Label Generator for VectorCraft
//
// Fills the text of a label with the rows of a CSV file and exports one label per row.
// A text object is filled when its name in the Layers panel is a CSV heading. Text inside a
// group or layer with that name is filled too.
//
// Install: copy this file into VectorCraft's Scripts folder as "CSV Label Generator.js"
// (see README.md, or run install.py). Then choose File > Scripts > CSV Label Generator.
//
// The export never changes the open document: every change it makes is taken back.
// "Show one row in this document" changes the text on purpose, as one undo step.
//
// https://github.com/jbstoker/VectorCraftLabels
// Copyright (c) 2026 JB Stoker. MIT licence: see the LICENSE file.

(function () {
  const TITLE = "CSV Label Generator";
  const VERSION = "2.0.0";
  const REPORT_PREFIX = "CSV-LABELS ";

  // Codes the dialog closes with.
  const RUN = 1;
  const CHOOSE_CSV = 10;
  const CHOOSE_FOLDER = 11;

  const DEFAULTS = {
    csv: "",
    output: "",
    delimiter: "auto", // auto | comma | semicolon | tab | pipe
    encoding: "auto", // auto | utf-8 | utf-16 | windows-1252
    ignoreCase: false,
    selectedOnly: false,
    empty: "clear", // clear | keep | error
    action: "preview", // preview | check | export
    previewRow: 1,
    layout: "separate", // separate | pages | sheet
    format: "pdf", // pdf | png | svg | all
    first: 1,
    last: 0, // 0 = the last row
    pattern: "label-{row}",
    columns: 2,
    gap: 12,
    ppi: 300,
  };

  const DELIMITERS = { comma: ",", semicolon: ";", tab: "\t", pipe: "|" };
  const MAX_COMBINED = 1000; // VectorCraft holds at most 1000 artboards

  // An error the person can fix: shown as a message, never as a crash.
  function LabelError(message) {
    this.message = message;
    this.isLabelError = true;
  }

  // Whether an object holds a key itself: a heading may be called "constructor" or "toString".
  function has(object, key) {
    return Object.prototype.hasOwnProperty.call(object, key);
  }

  function messageOf(error) {
    return error && error.message ? String(error.message) : String(error);
  }

  // ---------------------------------------------------------------- CSV

  // The text of the CSV file. A file that starts with a byte order mark is read by VectorCraft as
  // its mark says, in any encoding setting. Every other file comes as its bytes and is decoded here.
  function readCsvFile(path, encoding) {
    const file = new File(path);
    file.encoding = "BINARY";
    if (!file.exists || !file.open("r")) {
      throw new LabelError(
        "Cannot read the CSV file:\n" + path + "\n\nChoose the CSV file again, so VectorCraft can ask for permission to read it."
      );
    }
    const size = file.length;
    const data = file.read();
    file.close();
    if (data.length === size) {
      return decode(data, encoding);
    }
    // Fewer characters than bytes: the mark was taken off and the text is already decoded.
    return { text: data, encoding: size === 3 + utf8Length(data) ? "utf-8" : "utf-16" };
  }

  function utf8Length(text) {
    var length = 0;
    for (var i = 0; i < text.length; i++) {
      const code = text.charCodeAt(i);
      // Each half of a surrogate pair counts 2: the pair is 4 bytes.
      length += code < 0x80 ? 1 : code < 0x800 || (code >= 0xd800 && code <= 0xdfff) ? 2 : 3;
    }
    return length;
  }
  const UTF8_SEQUENCE =
    /[\xC2-\xDF][\x80-\xBF]|\xE0[\xA0-\xBF][\x80-\xBF]|[\xE1-\xEC\xEE\xEF][\x80-\xBF]{2}|\xED[\x80-\x9F][\x80-\xBF]|\xF0[\x90-\xBF][\x80-\xBF]{2}|[\xF1-\xF3][\x80-\xBF]{3}|\xF4[\x80-\x8F][\x80-\xBF]{2}/g;

  function isUtf8(bytes) {
    return !/[\x80-\xFF]/.test(bytes.replace(UTF8_SEQUENCE, ""));
  }

  function fromUtf8(bytes) {
    return bytes.replace(UTF8_SEQUENCE, function (sequence) {
      const first = sequence.charCodeAt(0);
      var code = sequence.length === 2 ? first & 0x1f : sequence.length === 3 ? first & 0x0f : first & 0x07;
      for (var i = 1; i < sequence.length; i++) {
        code = (code << 6) | (sequence.charCodeAt(i) & 0x3f);
      }
      if (code < 0x10000) {
        return String.fromCharCode(code);
      }
      // Outside the basic plane (emoji and such): a surrogate pair.
      code -= 0x10000;
      return String.fromCharCode(0xd800 + (code >> 10), 0xdc00 + (code & 0x3ff));
    });
  }

  // Windows-1252 differs from Latin-1 only in 0x80-0x9F.
  const CP1252 = [
    0x20ac, 0x81, 0x201a, 0x0192, 0x201e, 0x2026, 0x2020, 0x2021, 0x02c6, 0x2030, 0x0160, 0x2039, 0x0152, 0x8d, 0x017d, 0x8f,
    0x90, 0x2018, 0x2019, 0x201c, 0x201d, 0x2022, 0x2013, 0x2014, 0x02dc, 0x2122, 0x0161, 0x203a, 0x0153, 0x9d, 0x017e, 0x0178,
  ];

  function fromWindows1252(bytes) {
    return bytes.replace(/[\x80-\x9F]/g, function (byte) {
      return String.fromCharCode(CP1252[byte.charCodeAt(0) - 0x80]);
    });
  }

  // UTF-16 without a byte order mark: the order shows in where the zero bytes of plain letters are.
  function fromUtf16(bytes) {
    var even = 0;
    var odd = 0;
    for (var i = 0; i < bytes.length && i < 4096; i++) {
      if (bytes.charCodeAt(i) === 0) {
        if (i % 2) {
          odd++;
        } else {
          even++;
        }
      }
    }
    const bigEndian = even > odd;
    const parts = [];
    for (var i = 0; i + 1 < bytes.length; i += 2) {
      const a = bytes.charCodeAt(i);
      const b = bytes.charCodeAt(i + 1);
      parts.push(String.fromCharCode(bigEndian ? (a << 8) | b : (b << 8) | a));
    }
    return parts.join("");
  }

  function decode(bytes, encoding) {
    var used = encoding;
    if (encoding === "auto") {
      used = bytes.indexOf("\0") !== -1 ? "utf-16" : isUtf8(bytes) ? "utf-8" : "windows-1252";
    }
    var text;
    if (used === "utf-16") {
      text = fromUtf16(bytes);
    } else if (used === "utf-8") {
      if (!isUtf8(bytes)) {
        throw new LabelError("The CSV file is not UTF-8. Set Encoding to Detect automatically or Windows-1252.");
      }
      text = fromUtf8(bytes);
    } else {
      text = fromWindows1252(bytes);
    }
    if (text.indexOf("\0") !== -1) {
      throw new LabelError("The CSV file is not text in this encoding. Set Encoding to Detect automatically.");
    }
    return { text: text, encoding: used };
  }
  // The delimiter that occurs most in the heading line, outside quotes.
  function detectDelimiter(text) {
    const counts = { ",": 0, ";": 0, "\t": 0, "|": 0 };
    var quoted = false;
    for (var i = 0; i < text.length && i < 65536; i++) {
      const ch = text[i];
      if (ch === '"') {
        quoted = !quoted;
      } else if (!quoted) {
        if (ch === "\n" || ch === "\r") {
          break;
        }
        if (counts[ch] !== undefined) {
          counts[ch]++;
        }
      }
    }
    var best = ",";
    [";", "\t", "|"].forEach(function (candidate) {
      if (counts[candidate] > counts[best]) {
        best = candidate;
      }
    });
    return best;
  }

  // Records with the line they start on. Quoted cells may hold delimiters, quotes ("") and line breaks.
  function parseCsv(text, delimiter) {
    const records = [];
    const length = text.length;
    var cells = [];
    var cell = "";
    var quoted = false;
    var wasQuoted = false;
    var line = 1;
    var startLine = 1;
    var i = 0;
    while (i < length) {
      const ch = text[i];
      if (quoted) {
        if (ch === '"') {
          if (text[i + 1] === '"') {
            cell += '"';
            i += 2;
          } else {
            quoted = false;
            i++;
          }
        } else {
          if (ch === "\n" || (ch === "\r" && text[i + 1] !== "\n")) {
            line++;
          }
          cell += ch;
          i++;
        }
      } else if (ch === '"' && cell === "" && !wasQuoted) {
        quoted = true;
        wasQuoted = true;
        i++;
      } else if (ch === delimiter) {
        cells.push(cell);
        cell = "";
        wasQuoted = false;
        i++;
      } else if (ch === "\r" || ch === "\n") {
        i += ch === "\r" && text[i + 1] === "\n" ? 2 : 1;
        line++;
        cells.push(cell);
        records.push({ line: startLine, cells: cells });
        cells = [];
        cell = "";
        wasQuoted = false;
        startLine = line;
      } else {
        cell += ch;
        i++;
      }
    }
    if (quoted) {
      throw new LabelError("CSV line " + startLine + ": a quoted cell is not closed.");
    }
    if (cell !== "" || cells.length || wasQuoted) {
      cells.push(cell);
      records.push({ line: startLine, cells: cells });
    }
    return records;
  }

  function readCsv(text, options) {
    const delimiter = options.delimiter === "auto" ? detectDelimiter(text) : DELIMITERS[options.delimiter];
    const records = parseCsv(text, delimiter);
    if (!records.length) {
      throw new LabelError("The CSV file is empty.");
    }
    const headers = records[0].cells.map(function (heading) {
      return heading.replace(/^\uFEFF/, "").trim();
    });
    const keys = headers.map(function (heading) {
      return options.ignoreCase ? heading.toLowerCase() : heading;
    });
    const unique = {};
    for (var i = 0; i < headers.length; i++) {
      if (!headers[i] || unique["k" + keys[i]]) {
        throw new LabelError(
          "The CSV headings must not be empty and each must be different.\n\nHeadings read: " +
            headers.join(" | ") +
            "\n\nIf this looks like one long heading, choose another Delimiter."
        );
      }
      unique["k" + keys[i]] = true;
    }
    const rows = [];
    for (var r = 1; r < records.length; r++) {
      const cells = records[r].cells;
      const blank = cells.every(function (value) {
        return !value.trim();
      });
      if (blank) {
        continue;
      }
      if (cells.length !== headers.length) {
        throw new LabelError(
          "CSV line " + records[r].line + ": expected " + headers.length + " cells, got " + cells.length + "."
        );
      }
      const row = {};
      for (var c = 0; c < headers.length; c++) {
        row[headers[c]] = cells[c].replace(/\r\n?/g, "\n");
      }
      rows.push(row);
    }
    if (!rows.length) {
      throw new LabelError("The CSV file has headings but no rows with data.");
    }
    return { headers: headers, rows: rows, delimiter: delimiter };
  }

  // ---------------------------------------------------------------- template

  // The text objects that take a CSV value. A text object is a field of the heading its own name
  // matches, else of the heading that the nearest group or layer around it is named after.
  function collectFields(layers, headers, options, selection) {
    const normalize = function (name) {
      const trimmed = String(name).trim();
      return options.ignoreCase ? trimmed.toLowerCase() : trimmed;
    };
    const lookup = {};
    headers.forEach(function (heading) {
      lookup["k" + normalize(heading)] = heading;
    });
    const selected = {};
    selection.forEach(function (id) {
      selected[id] = true;
    });
    const fields = [];
    function walk(node, inherited, active) {
      active = active || selected[node.id] === true;
      const own = node.name ? lookup["k" + normalize(node.name)] : undefined;
      const heading = own || inherited;
      if (node.kind === "Type") {
        if (heading && (!options.selectedOnly || active)) {
          fields.push({
            id: node.id,
            heading: heading,
            name: node.name,
            direct: own !== undefined,
            text: node.text === undefined ? "" : node.text,
          });
        }
        return;
      }
      const container = /layer|group/i.test(String(node.kind));
      (node.children || []).forEach(function (child) {
        walk(child, container ? heading : inherited, active);
      });
    }
    layers.forEach(function (layer) {
      walk(layer, undefined, false);
    });
    return fields;
  }

  // The part of the artboard that the visible art covers (1 when the art is as large or larger).
  function artShare(document) {
    const board = document.artboards[0];
    var left = Infinity;
    var top = Infinity;
    var right = -Infinity;
    var bottom = -Infinity;
    document.layers.forEach(function (layer) {
      const bounds = layer.bounds;
      if (layer.visible === false || !bounds || !(bounds.width > 0) || !(bounds.height > 0)) {
        return;
      }
      left = Math.min(left, bounds.x);
      top = Math.min(top, bounds.y);
      right = Math.max(right, bounds.x + bounds.width);
      bottom = Math.max(bottom, bounds.y + bounds.height);
    });
    if (right <= left || !(board.width > 0) || !(board.height > 0)) {
      return 1; // nothing to measure: no remark
    }
    return Math.min(1, ((right - left) * (bottom - top)) / (board.width * board.height));
  }

  function fileName(pattern, row, index) {
    var unknown = null;
    var value = pattern.replace(/\{([^{}]+)\}/g, function (match, key) {
      if (key === "row") {
        return ("000" + index).slice(-4);
      }
      if (!has(row, key)) {
        unknown = key;
        return "";
      }
      return row[key];
    });
    if (unknown !== null) {
      throw new LabelError("Unknown field {" + unknown + "} in the file name. Use {row} or a CSV heading, spelled exactly.");
    }
    if (value.indexOf("{") !== -1 || value.indexOf("}") !== -1) {
      throw new LabelError("The file name has a { or } without its partner.");
    }
    value = value
      .replace(/[<>:"\/\\|?*\x00-\x1f]/g, "_")
      .replace(/^[ .]+|[ .]+$/g, "")
      .slice(0, 150)
      .replace(/[ .]+$/g, "");
    if (!value) {
      throw new LabelError("The file name pattern gives an empty name for row " + index + ".");
    }
    if (/^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\.|$)/i.test(value)) {
      value = "_" + value;
    }
    return value;
  }

  // What each chosen row puts in each heading: text, or null to leave the template's text.
  function planRows(rows, fields, options) {
    const used = {};
    fields.forEach(function (field) {
      used[field.heading] = true;
    });
    const headings = Object.keys(used);
    const from = options.action === "preview" ? options.previewRow : options.first;
    const to = options.action === "preview" ? options.previewRow : options.last || rows.length;
    if (options.action === "preview") {
      if (from < 1 || from > rows.length) {
        throw new LabelError("The row to show must be between 1 and " + rows.length + ".");
      }
    } else if (from < 1 || to < from || to > rows.length) {
      throw new LabelError("The rows must be within 1 to " + rows.length + ", and the first not after the last.");
    }
    const plan = [];
    const names = {};
    for (var index = from; index <= to; index++) {
      const row = rows[index - 1];
      const values = {};
      headings.forEach(function (heading) {
        const value = row[heading];
        if (value !== "") {
          values[heading] = value;
        } else if (options.empty === "keep") {
          values[heading] = null;
        } else if (options.empty === "error") {
          throw new LabelError("Row " + index + ": the cell of " + heading + " is empty.");
        } else {
          values[heading] = "";
        }
      });
      const entry = { index: index, values: values, name: String(index) };
      if (options.action !== "preview" && options.layout === "separate") {
        entry.name = fileName(options.pattern, row, index);
        const key = "k" + entry.name.toLowerCase();
        if (names[key]) {
          throw new LabelError(
            "The file name pattern gives the name " + entry.name + " for rows " + names[key] + " and " + index +
              ". Add {row} to make each name different."
          );
        }
        names[key] = index;
      }
      plan.push(entry);
    }
    return plan;
  }

  // ---------------------------------------------------------------- output

  function joinPath(folder, name) {
    return folder.replace(/[\\\/]+$/, "") + "/" + name;
  }

  // A new folder for this run, so an earlier export is never overwritten.
  function newJobFolder(base) {
    for (var number = 1; number < 10000; number++) {
      const folder = new Folder(joinPath(base, "labels-" + ("00" + number).slice(-3)));
      if (!folder.exists) {
        if (!folder.create()) {
          throw new LabelError(
            "Cannot make a folder in:\n" + base + "\n\nChoose the folder again, so VectorCraft can ask for permission to write there."
          );
        }
        return folder.fsName;
      }
    }
    throw new LabelError("The folder holds too many label folders. Choose another one.");
  }

  function removeJob(job, files) {
    files.concat(["report.json"]).forEach(function (name) {
      try {
        new File(joinPath(job, name)).remove();
      } catch (ignored) {
        // nothing to remove
      }
    });
    try {
      new Folder(job).remove();
    } catch (ignored) {
      // a folder that is not empty stays
    }
  }

  function exportStep(path, format, options, extra) {
    const params = { path: path, format: format };
    if (format === "png") {
      params.ppi = options.ppi;
    }
    if (format === "pdf") {
      // A label is output, not a working file: no copy of the document inside the PDF.
      params.preserveEditing = false;
    }
    Object.keys(extra || {}).forEach(function (key) {
      params[key] = extra[key];
    });
    return { command: "document.export", params: params };
  }

  function setTextSteps(fields, values, restore) {
    const steps = [];
    fields.forEach(function (field) {
      const value = values[field.heading];
      if (value !== null) {
        steps.push({ command: "text.setText", params: { id: field.id, text: value } });
      } else if (restore) {
        steps.push({ command: "text.setText", params: { id: field.id, text: field.text } });
      }
    });
    return steps;
  }

  // Notes from a batch: text that no longer fits its frame, and what an export left out.
  function noteResults(results, rowIndex, fields, report) {
    (results || []).forEach(function (result) {
      if (!result) {
        return;
      }
      (result.overflow || []).forEach(function (id) {
        const field = fields.filter(function (candidate) {
          return candidate.id === id;
        })[0];
        addWarning(report, "Row " + rowIndex + ": the text of " + (field ? field.heading : "object " + id) + " no longer fits its frame.");
      });
      (result.warnings || []).forEach(function (warning) {
        addWarning(report, "Export note: " + warning);
      });
    });
  }

  function addWarning(report, text) {
    if (report.warnings.indexOf(text) === -1) {
      report.warnings.push(text);
    }
  }

  // One file per row. Each row runs as a batch that VectorCraft takes back afterwards,
  // so the files are written and the document stays as it was.
  function exportSeparate(plan, fields, job, formats, options, report) {
    for (var p = 0; p < plan.length; p++) {
      const entry = plan[p];
      const commands = setTextSteps(fields, entry.values, false);
      formats.forEach(function (format) {
        commands.push(exportStep(joinPath(job, entry.name + "." + format), format, options));
        report.files.push(entry.name + "." + format);
      });
      var result;
      try {
        result = vc.run("command.batch", { discard: true, commands: commands });
      } catch (error) {
        throw new LabelError("Row " + entry.index + ": " + messageOf(error));
      }
      noteResults(result.results, entry.index, fields, report);
    }
  }

  // All labels in one file: the label is filled and copied once per row (artboard with its art).
  // "pages" exports the artboards as the pages of one PDF. "sheet" lays them in a grid and
  // exports the grid as one page. Every step is undone afterwards.
  function exportCombined(plan, fields, job, formats, options, report) {
    var steps = 0;
    const run = function (id, params) {
      const result = vc.run(id, params);
      steps++;
      return result;
    };
    const fill = function (entry) {
      const commands = setTextSteps(fields, entry.values, true);
      if (commands.length) {
        const result = run("command.batch", { commands: commands });
        noteResults(result.results, entry.index, fields, report);
      }
    };
    try {
      // Copies are added after the last artboard, so row 2 is copied first and row 1 is filled last.
      for (var p = 1; p < plan.length; p++) {
        fill(plan[p]);
        // Locked and hidden art (a locked background, say) belongs to the label too.
        run("artboard.duplicate", { index: 0, art: true, lockedAndHidden: true, patterns: true });
      }
      fill(plan[0]);
      if (options.layout === "pages") {
        const result = run("document.export", exportStep(joinPath(job, "labels-pages.pdf"), "pdf", options).params);
        report.files.push("labels-pages.pdf");
        noteResults([result], 0, fields, report);
        return;
      }
      if (plan.length > 1) {
        run("artboard.rearrange", {
          layout: "gridByRow",
          columns: Math.min(options.columns, plan.length),
          spacing: options.gap,
          moveArtwork: true,
          lockedAndHidden: true,
          patterns: true,
        });
      }
      const boards = vc.run("document.inspect", { depth: 0 }).artboards;
      var left = Infinity;
      var top = Infinity;
      var right = -Infinity;
      var bottom = -Infinity;
      boards.forEach(function (board) {
        left = Math.min(left, board.x);
        top = Math.min(top, board.y);
        right = Math.max(right, board.x + board.width);
        bottom = Math.max(bottom, board.y + board.height);
      });
      // One artboard around the whole grid is the sheet's page.
      const sheet = run("artboard.new", { x: left, y: top, width: right - left, height: bottom - top, name: "Sheet" }).index;
      formats.forEach(function (format) {
        const extra = format === "pdf" ? { range: String(sheet + 1) } : { artboard: sheet };
        const result = run("document.export", exportStep(joinPath(job, "labels-sheet." + format), format, options, extra).params);
        report.files.push("labels-sheet." + format);
        noteResults([result], 0, fields, report);
      });
    } catch (error) {
      if (error && error.isLabelError) {
        throw error;
      }
      throw new LabelError("Making the combined file failed: " + messageOf(error));
    } finally {
      // Take back every step, so the document is as it was.
      for (var s = 0; s < steps; s++) {
        app.undo();
      }
    }
  }

  // Shows one row in the open document, as one undo step (Edit > Undo takes it back).
  function showRow(entry, fields) {
    fields.forEach(function (field) {
      // A text object that was never named shows its own text as its name, so the name would
      // change with the text. Naming it keeps it a field for the next run.
      if (field.direct && String(field.name).trim() === String(field.text).trim()) {
        vc.run("object.setProps", { id: field.id, name: field.name });
      }
    });
    const overflow = [];
    setTextSteps(fields, entry.values, false).forEach(function (step) {
      const result = vc.run(step.command, step.params);
      (result.overflow || []).forEach(function (id) {
        overflow.push(id);
      });
    });
    return overflow;
  }

  function writeReport(job, report) {
    const file = new File(joinPath(job, "report.json"));
    file.encoding = "UTF-8";
    if (file.open("w")) {
      file.write(JSON.stringify(report, null, 2));
      file.close();
    }
  }

  // ---------------------------------------------------------------- the job

  function formatsOf(options) {
    if (options.layout === "pages") {
      return ["pdf"];
    }
    return options.format === "all" ? ["pdf", "png", "svg"] : [options.format];
  }

  function runJob(options) {
    if (!vc.document) {
      throw new LabelError("Open the label document first.");
    }
    if (!options.csv) {
      throw new LabelError("Choose the CSV file first.");
    }
    const decoded = readCsvFile(options.csv, options.encoding);
    const csv = readCsv(decoded.text, options);

    const document = vc.run("document.inspect", {});
    if (document.artboards.length !== 1) {
      throw new LabelError(
        "Use a document with one artboard: the label. This one has " + document.artboards.length + ". The output can hold many labels."
      );
    }
    const selection = vc.document.selection || [];
    if (options.selectedOnly && !selection.length) {
      throw new LabelError("Only the selected objects is on, but nothing is selected. Select the text objects, groups or layers to fill.");
    }
    const fields = collectFields(document.layers, csv.headers, options, selection);
    if (!fields.length) {
      throw new LabelError(
        "No text matches a CSV heading.\n\nCSV headings: " + csv.headers.join(", ") +
          "\n\nIn the Layers panel, give a text object (or the group or layer around it) the name of a heading. " +
          "Check the spelling, the capitals and the selection."
      );
    }
    const plan = planRows(csv.rows, fields, options);

    const report = {
      tool: TITLE,
      version: VERSION,
      action: options.action,
      layout: options.action === "export" ? options.layout : null,
      csv: options.csv,
      encoding: decoded.encoding,
      delimiter: csv.delimiter === "\t" ? "tab" : csv.delimiter,
      rowsInCsv: csv.rows.length,
      rows: plan.map(function (entry) {
        return entry.index;
      }),
      fields: fields.map(function (field) {
        return { heading: field.heading, name: field.name, id: field.id };
      }),
      warnings: [],
      folder: null,
      files: [],
    };
    const usedHeadings = {};
    fields.forEach(function (field) {
      usedHeadings[field.heading] = true;
    });
    const unused = csv.headers.filter(function (heading) {
      return !has(usedHeadings, heading);
    });
    if (unused.length) {
      addWarning(report, "CSV headings without a text object: " + unused.join(", "));
    }
    if (artShare(document) < 0.25) {
      addWarning(
        report,
        "The art fills only a small part of the artboard, and the artboard is the label. " +
          "Object > Artboards > Fit to Artwork Bounds makes the artboard as large as the art."
      );
    }

    if (options.action === "check") {
      return report;
    }
    if (options.action === "preview") {
      showRow(plan[0], fields).forEach(function (id) {
        const field = fields.filter(function (candidate) {
          return candidate.id === id;
        })[0];
        addWarning(report, "The text of " + (field ? field.heading : "object " + id) + " no longer fits its frame.");
      });
      return report;
    }

    if (options.layout !== "separate" && plan.length > MAX_COMBINED) {
      throw new LabelError(
        "One file holds at most " + MAX_COMBINED + " labels. Set the rows to a smaller range, or choose One file per label."
      );
    }
    if (!options.output) {
      throw new LabelError("Choose the folder for the labels first.");
    }
    const job = newJobFolder(options.output);
    report.folder = job;
    try {
      if (options.layout === "separate") {
        exportSeparate(plan, fields, job, formatsOf(options), options, report);
      } else {
        exportCombined(plan, fields, job, formatsOf(options), options, report);
      }
      writeReport(job, report);
    } catch (error) {
      removeJob(job, report.files);
      throw error;
    }
    return report;
  }

  function summary(report) {
    const lines = [];
    if (report.action === "check") {
      lines.push("The CSV file and the label fit together.");
      lines.push(report.rows.length + " row(s), " + report.fields.length + " text field(s).");
    } else if (report.action === "preview") {
      lines.push("Row " + report.rows[0] + " is shown in the document.");
      lines.push("Edit > Undo brings the label's own text back.");
    } else {
      lines.push(report.rows.length + " label(s) exported as " + report.files.length + " file(s) to:");
      lines.push(report.folder);
    }
    // Which headings are used, and how many texts each one fills.
    const counts = {};
    const order = [];
    report.fields.forEach(function (field) {
      if (!has(counts, field.heading)) {
        counts[field.heading] = 0;
        order.push(field.heading);
      }
      counts[field.heading]++;
    });
    lines.push("");
    lines.push(
      "Fills: " +
        order
          .map(function (heading) {
            return heading + (counts[heading] > 1 ? " (" + counts[heading] + " texts)" : "");
          })
          .join(", ")
    );
    if (report.warnings.length) {
      lines.push("");
      report.warnings.slice(0, 6).forEach(function (warning) {
        lines.push("- " + (warning.length > 220 ? warning.slice(0, 217) + "..." : warning));
      });
      if (report.warnings.length > 6) {
        lines.push("- and " + (report.warnings.length - 6) + " more" + (report.folder ? " (see report.json)" : ""));
      }
    }
    return lines.join("\n");
  }

  // ---------------------------------------------------------------- settings

  function wholeNumber(value, label, minimum, maximum) {
    const text = String(value).trim();
    if (!/^\d+$/.test(text) || Number(text) < minimum || Number(text) > maximum) {
      throw new LabelError(label + " must be a whole number from " + minimum + " to " + maximum + ".");
    }
    return Number(text);
  }

  function oneOf(value, allowed, label) {
    if (allowed.indexOf(value) === -1) {
      throw new LabelError(label + " must be one of: " + allowed.join(", ") + ".");
    }
    return value;
  }

  // Checked values from the dialog's state, or from the arguments of an automated run.
  function checkOptions(state) {
    const gapText = String(state.gap).trim().replace(",", ".");
    if (!/^\d+(\.\d+)?$/.test(gapText) || Number(gapText) > 10000) {
      throw new LabelError("The gap must be a number from 0 to 10000 (points).");
    }
    return {
      csv: String(state.csv || ""),
      output: String(state.output || ""),
      delimiter: oneOf(state.delimiter, ["auto", "comma", "semicolon", "tab", "pipe"], "Delimiter"),
      encoding: oneOf(state.encoding, ["auto", "utf-8", "utf-16", "windows-1252"], "Encoding"),
      ignoreCase: state.ignoreCase === true,
      selectedOnly: state.selectedOnly === true,
      empty: oneOf(state.empty, ["clear", "keep", "error"], "Empty cells"),
      action: oneOf(state.action, ["preview", "check", "export"], "Action"),
      previewRow: wholeNumber(state.previewRow, "The row to show", 1, 1000000),
      layout: oneOf(state.layout, ["separate", "pages", "sheet"], "Output"),
      format: oneOf(state.format, ["pdf", "png", "svg", "all"], "Format"),
      first: wholeNumber(state.first, "The first row", 1, 1000000),
      last: wholeNumber(state.last, "The last row", 0, 1000000),
      pattern: String(state.pattern),
      columns: wholeNumber(state.columns, "The sheet columns", 1, 100),
      gap: Number(gapText),
      ppi: wholeNumber(state.ppi, "The PNG resolution", 1, 4608),
    };
  }

  function settingsFile() {
    return new File(joinPath(Folder.userData.fsName, "settings.json"));
  }

  function loadSettings() {
    const state = {};
    Object.keys(DEFAULTS).forEach(function (key) {
      state[key] = DEFAULTS[key];
    });
    try {
      const file = settingsFile();
      file.encoding = "UTF-8";
      if (file.exists && file.open("r")) {
        const saved = JSON.parse(file.read());
        file.close();
        Object.keys(DEFAULTS).forEach(function (key) {
          if (saved && typeof saved[key] === typeof DEFAULTS[key]) {
            state[key] = saved[key];
          }
        });
      }
    } catch (ignored) {
      // settings that cannot be read are the defaults
    }
    return state;
  }

  function saveSettings(options) {
    try {
      const folder = new Folder(Folder.userData.fsName);
      if (!folder.exists) {
        folder.create();
      }
      const file = settingsFile();
      file.encoding = "UTF-8";
      if (file.open("w")) {
        file.write(JSON.stringify(options, null, 2));
        file.close();
      }
    } catch (ignored) {
      // the next run starts with the defaults
    }
  }

  // ---------------------------------------------------------------- dialog

  const CHOICES = {
    delimiter: [
      ["auto", "Detect automatically"],
      ["comma", "Comma  ,"],
      ["semicolon", "Semicolon  ;"],
      ["tab", "Tab"],
      ["pipe", "Pipe  |"],
    ],
    encoding: [
      ["auto", "Detect automatically"],
      ["utf-8", "UTF-8"],
      ["utf-16", "UTF-16"],
      ["windows-1252", "Windows-1252"],
    ],
    empty: [
      ["clear", "Leave the text empty"],
      ["keep", "Keep the label's own text"],
      ["error", "Stop and tell me"],
    ],
    layout: [
      ["separate", "One file per label"],
      ["pages", "One PDF, a page per label"],
      ["sheet", "One sheet with all labels"],
    ],
    format: [
      ["pdf", "PDF"],
      ["png", "PNG"],
      ["svg", "SVG"],
      ["all", "PDF, PNG and SVG"],
    ],
  };

  // The box that shows a path is this many characters wide.
  const PATH_CHARACTERS = 46;

  // A script cannot measure text, and a text that is wider than its box could run into the
  // button next to it. So a width is estimated, in lowercase letters of the dialog's font.
  function roughWidth(text) {
    var width = 0;
    for (var i = 0; i < text.length; i += 1) {
      const character = text.charAt(i);
      if (" .,:;'|!\\/-()[]ijlftrI".indexOf(character) >= 0) {
        width += 0.65;
      } else if ("mwMW@%".indexOf(character) >= 0) {
        width += 1.7;
      } else if ((character >= "A" && character <= "Z") || (character >= "0" && character <= "9")) {
        width += 1.35;
      } else {
        width += 1;
      }
    }
    return width;
  }

  // A path that does not fit its box loses its middle: the end, with the file name, says most.
  function shortPath(path, none) {
    if (!path) {
      return none;
    }
    // Measured in VectorCraft 0.27: a box of 46 characters holds about 50 lowercase letters.
    const room = PATH_CHARACTERS;
    if (roughWidth(path) <= room) {
      return path;
    }
    var head = Math.ceil(path.length / 3);
    var tail = path.length - head;
    var text = path;
    while (head + tail > 8) {
      if (head * 2 > tail) {
        head -= 1;
      } else {
        tail -= 1;
      }
      text = path.slice(0, head) + " ... " + path.slice(path.length - tail);
      if (roughWidth(text) <= room) {
        break;
      }
    }
    return text;
  }

  function buildDialog(state) {
    const window = new Window("dialog", TITLE);
    window.orientation = "column";
    window.alignChildren = "fill";

    // VectorCraft draws a panel's own title over the panel's first row, so a section has its
    // heading as a text above a panel without a title.
    const section = function (title) {
      const group = window.add("group");
      group.orientation = "column";
      group.alignChildren = "fill";
      group.spacing = 4;
      group.add("statictext", undefined, title);
      const panel = group.add("panel");
      panel.orientation = "column";
      panel.alignChildren = "left";
      return panel;
    };

    const labelled = function (parent, text) {
      const group = parent.add("group");
      group.orientation = "row";
      group.alignChildren = "center";
      const label = group.add("statictext", undefined, text);
      label.preferredSize.width = 110;
      return group;
    };
    const dropdown = function (parent, name) {
      const list = parent.add(
        "dropdownlist",
        undefined,
        CHOICES[name].map(function (choice) {
          return choice[1];
        }),
        { name: name }
      );
      list.preferredSize.width = 200;
      return list;
    };
    const field = function (parent, name, characters) {
      const edit = parent.add("edittext", undefined, "", { name: name });
      edit.characters = characters;
      return edit;
    };

    // 1. Data
    const data = section("1. Data");
    var row = labelled(data, "CSV file");
    const csvPath = row.add("statictext", undefined, "", { name: "csvPath" });
    csvPath.characters = PATH_CHARACTERS;
    const chooseCsv = row.add("button", undefined, "Choose...", { name: "chooseCsv" });
    row = labelled(data, "Delimiter");
    const delimiter = dropdown(row, "delimiter");
    row = labelled(data, "Encoding");
    const encoding = dropdown(row, "encoding");
    row = labelled(data, "Empty cells");
    const empty = dropdown(row, "empty");
    const ignoreCase = data.add("checkbox", undefined, "Ignore capitals when matching names to headings", { name: "ignoreCase" });
    const selectedOnly = data.add("checkbox", undefined, "Only the selected objects", { name: "selectedOnly" });
    data.add("statictext", undefined, "A text is filled when its name in the Layers panel is a CSV heading.");

    // 2. What to do
    const action = section("2. What to do");
    row = action.add("group");
    const actPreview = row.add("radiobutton", undefined, "Show one row in this document:  row", { name: "actPreview" });
    const previewRow = field(row, "previewRow", 6);
    const actCheck = action.add("radiobutton", undefined, "Check the CSV file and the label only", { name: "actCheck" });
    const actExport = action.add("radiobutton", undefined, "Export the labels", { name: "actExport" });

    // 3. Export
    const output = section("3. Export");
    row = labelled(output, "Output");
    const layout = dropdown(row, "layout");
    row = labelled(output, "Format");
    const format = dropdown(row, "format");
    row = labelled(output, "Folder");
    const outputPath = row.add("statictext", undefined, "", { name: "outputPath" });
    outputPath.characters = PATH_CHARACTERS;
    const chooseFolder = row.add("button", undefined, "Choose...", { name: "chooseFolder" });
    row = labelled(output, "Rows");
    const first = field(row, "first", 6);
    row.add("statictext", undefined, "to");
    const last = field(row, "last", 6);
    row.add("statictext", undefined, "(0 = the last row)");
    row = labelled(output, "File name");
    const pattern = field(row, "pattern", 24);
    row.add("statictext", undefined, "{row} or {a heading}");
    row = labelled(output, "Sheet");
    const columns = field(row, "columns", 4);
    row.add("statictext", undefined, "columns, gap");
    const gap = field(row, "gap", 5);
    row.add("statictext", undefined, "pt");
    row = labelled(output, "PNG resolution");
    const ppi = field(row, "ppi", 6);
    row.add("statictext", undefined, "ppi");

    const buttons = window.add("group");
    buttons.alignment = "right";
    const cancel = buttons.add("button", undefined, "Cancel", { name: "cancel" });
    const ok = buttons.add("button", undefined, "Run", { name: "ok" });

    const lists = { delimiter: delimiter, encoding: encoding, empty: empty, layout: layout, format: format };
    const edits = { previewRow: previewRow, first: first, last: last, pattern: pattern, columns: columns, gap: gap, ppi: ppi };

    const enable = function () {
      output.enabled = actExport.value === true;
      previewRow.enabled = actPreview.value === true;
    };
    actPreview.onClick = enable;
    actCheck.onClick = enable;
    actExport.onClick = enable;
    chooseCsv.onClick = function () {
      window.close(CHOOSE_CSV);
    };
    chooseFolder.onClick = function () {
      window.close(CHOOSE_FOLDER);
    };
    ok.onClick = function () {
      window.close(RUN);
    };
    cancel.onClick = function () {
      window.close(2);
    };

    return {
      window: window,
      // state -> controls
      refresh: function () {
        csvPath.text = shortPath(state.csv, "No file chosen yet");
        outputPath.text = shortPath(state.output, "No folder chosen yet");
        Object.keys(lists).forEach(function (name) {
          const index = CHOICES[name]
            .map(function (choice) {
              return choice[0];
            })
            .indexOf(state[name]);
          lists[name].selection = index < 0 ? 0 : index;
        });
        Object.keys(edits).forEach(function (name) {
          edits[name].text = String(state[name]);
        });
        ignoreCase.value = state.ignoreCase === true;
        selectedOnly.value = state.selectedOnly === true;
        actPreview.value = state.action === "preview";
        actCheck.value = state.action === "check";
        actExport.value = state.action === "export";
        enable();
      },
      // controls -> state
      read: function () {
        Object.keys(lists).forEach(function (name) {
          const selection = lists[name].selection;
          const index = selection && typeof selection.index === "number" ? selection.index : 0;
          state[name] = CHOICES[name][index][0];
        });
        Object.keys(edits).forEach(function (name) {
          state[name] = edits[name].text;
        });
        state.ignoreCase = ignoreCase.value === true;
        state.selectedOnly = selectedOnly.value === true;
        state.action = actExport.value ? "export" : actCheck.value ? "check" : "preview";
      },
    };
  }

  function interactive(state) {
    if (!vc.document) {
      alert("Open the label document first.", TITLE, true);
      return;
    }
    const dialog = buildDialog(state);
    for (;;) {
      dialog.refresh();
      const code = dialog.window.show();
      dialog.read();
      if (code === CHOOSE_CSV) {
        const file = File.openDialog("Choose the CSV file", "CSV:*.csv;Text:*.txt;TSV:*.tsv;All files:*.*", false);
        if (file) {
          state.csv = file.fsName;
        }
        continue;
      }
      if (code === CHOOSE_FOLDER) {
        const folder = Folder.selectDialog("Choose the folder for the labels");
        if (folder) {
          state.output = folder.fsName;
        }
        continue;
      }
      if (code !== RUN) {
        return;
      }
      var report = null;
      var problem = null;
      try {
        const options = checkOptions(state);
        saveSettings(options);
        report = runJob(options);
      } catch (error) {
        if (!error || !error.isLabelError) {
          throw error;
        }
        problem = error.message;
      }
      if (problem !== null) {
        alert(problem, TITLE, true);
        continue;
      }
      vc.log(REPORT_PREFIX + JSON.stringify(report));
      alert(summary(report), TITLE);
      return;
    }
  }

  // A run with arguments needs nobody at the screen: vc.args holds the settings.
  // {dialog: true} shows the dialog, starting from the given settings.
  function automated(args) {
    const state = {};
    Object.keys(DEFAULTS).forEach(function (key) {
      state[key] = args[key] === undefined ? DEFAULTS[key] : args[key];
    });
    if (!state.output) {
      // Without a person to choose a folder, the script's own data folder is the one it may write in.
      state.output = joinPath(Folder.userData.fsName, "exports");
      const folder = new Folder(state.output);
      if (!folder.exists) {
        folder.create();
      }
    }
    if (args.dialog === true) {
      interactive(state);
      return;
    }
    try {
      vc.log(REPORT_PREFIX + JSON.stringify(runJob(checkOptions(state))));
    } catch (error) {
      if (!error || !error.isLabelError) {
        throw error;
      }
      vc.log(REPORT_PREFIX + JSON.stringify({ error: error.message }));
    }
  }

  const args = vc.args;
  if (args && typeof args === "object" && Object.keys(args).length) {
    automated(args);
  } else {
    interactive(loadSettings());
  }
})();
