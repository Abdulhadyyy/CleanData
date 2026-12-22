# CleanData · Business Data Automation Toolkit

A local workspace for combining customer exports, reviewing normalization and producing an auditable clean dataset. Each row retains its source file, file index and source row. Every removal requires an explicit apply action.

**Stack** · Python 3.11 or 3.12, FastAPI, Pydantic, pandas, OpenPyXL, Jinja2 and browser-native JavaScript modules. Inter, IBM Plex Mono and Lucide assets ship locally. No cloud account, database or frontend build is required.

## Run locally

Unzip the project and open a terminal inside the directory containing this README. Create a dedicated virtual environment.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

**macOS or Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Open [the cleaning workspace](http://127.0.0.1:8001). Keep the terminal running. Press Ctrl+C to stop. Once dependencies are installed the application works offline.

## Try a realistic reconciliation

1. The workspace starts with three synthetic monthly customer files in January, February, March order. They use different column headings. **Map columns** shows how Cust ID, Customer number and Customer ID map to the same field. Confirm that each suggested match is appropriate.
2. The sample has 36 rows, 4 duplicate keys, 5 missing cells and 19 rows with normalization edits. Preview retains every row initially. **Before** and **After** switch values within the same rows. Select a row to inspect individual changes and source references.
3. Enable **Remove duplicate rows**. Four rows should be marked for removal. Use the Output only filter to see the remaining 32 rows. The matching result is in `samples/expected_cleaned.csv`. To reproduce it, use Load sample and the default conversions, match on Customer ID and leave missing-value removal off.
4. Try **Review changes**, open a duplicate and choose **Keep this row**. The projected output grows to 33. Use Apply & export, approve the removals and create the files. Closing the dialog before applying leaves the preview unchanged.

## Own files and rules

- **Import files** replaces the current batch. The drop zone opens a picker or appends additional files to an uploaded batch. Your first upload replaces the sample. File changes reset rules. Reloading the page starts a sample session.
- Upload 1–8 UTF-8 CSV or XLSX files, up to 5 MiB each. CSV delimiter detection supports comma, semicolon and tab. The first worksheet and its first row of headers are read. Replace formulas with values before upload. Empty records are skipped. CSV records must have the header width. Keep identifiers with leading zeros as text in Excel.
- Combined limit is 10,000 rows, 80 unique output columns and 200,000 cells. Headers must be unique within a file, up to 100 characters. Cells can contain up to 4,000 characters. Expanded workbook limit is 32 MiB and 500 ZIP entries.
- Mapping aligns aliases and takes the union of column names, then appends rows in file order. The same destination name across files combines fields. Two columns within one file cannot map to one field. Remapping resets rules.
- **Edit** selects trim and at most one conversion per column. Trim collapses whitespace and clears missing tokens. Empty text, NA, N/A, null, none and a single hyphen count as missing, ignoring case and surrounding whitespace. Review these rules when a token has business meaning.
- Lowercase, uppercase and title case apply only to selected values. Date conversion supports YYYY-MM-DD, YYYY/MM/DD, DD/MM/YYYY, DD-MM-YYYY and DD Mon YYYY. Numbers accept a decimal point and optional thousands commas. Invalid conversions preserve the original and appear as issues. Exports store normalized fields as text to preserve IDs and formatting.
- A duplicate compares normalized key columns, or the full row if no keys are selected. Incomplete selected keys never match. The first eligible row in source order is retained. When incomplete-row removal is enabled, an earlier row marked for missing required fields cannot displace a complete copy. Editing rules or removal switches clears keep overrides.
- Green highlights are edits and amber indicates missing cells. The quality bar assigns a duplicate to the duplicate group first, then groups other missing or invalid records under Needs review. Search, filters and paging affect only the preview.

## Outputs and storage

| File | Contents |
| --- | --- |
| cleaned.csv | UTF-8 CSV with BOM for spreadsheet programs |
| cleaned.xlsx | Cleaned records with a frozen header and filters |
| audit.csv | One entry per changed field, or one entry for an unedited row. Includes record, source, original and normalized values, decision, reason, duplicate reference, missing fields and issues |
| report.json | Input and preview identifiers, applied rules and totals |

Use the record number to group audit entries. The original upload is preserved byte for byte. Spreadsheet formula-like text receives an apostrophe prefix in exports. Import CSV identifiers as text if your spreadsheet auto-converts them.

The workflow is implemented in `app/services/` and exposed by `app/api/routes.py`. The browser sends a multipart POST to /api/upload or loads /api/sample. A POST to /api/preview/{input_id} validates the mapping and stores an immutable plan. A POST to /api/apply/{input_id}/{preview_id} requires `{"confirm":"apply"}` and recomputes that exact plan against the stored originals. Download with GET /api/exports/{export_id}/{filename}. All POSTs require the `X-Workspace: local` header.

Uploads, parsed data and plans remain in `uploads/<input-id>/`. Applied results go to `outputs/<export-id>/`. Data remains on disk after closing the browser. Stop the server and remove unneeded session folders to delete local copies. These folders are excluded from Git. Set UPLOAD_DIR or OUTPUT_DIR in the environment before startup to change storage. The example environment file is a reference only.

## Tests and scope

Run `python -m pytest -q` in the activated environment. Windows users can run `.\.venv\Scripts\python.exe -m pytest -q`. The 34 tests cover parsing, invalid files, alias collisions, missing values, duplicates, preservation of original bytes, explicit application, immutable previews, audit decisions and output contents.

Optional browser checks use a running server and a second terminal in this directory with the same environment.

```bash
python -m pip install playwright
python -m playwright install chromium
python tests/browser_smoke.py
```

**Verified during packaging** · Python 3.12, pytest, Chromium desktop and 390-pixel mobile layout, CSV and Excel upload, before/after views, rule updates, per-row retention and all four downloads. The browser test retained one duplicate and verified 33 output rows plus the matching audit entries.

Designed for one trusted local user. There is no login, automatic retention policy or multi-user isolation. Keep the server bound to loopback. Offline operation uses only local static assets. Font and icon licenses ship under `app/static/assets/`.
