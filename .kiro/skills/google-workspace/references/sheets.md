# Google Sheets

## Before typing

Check the spreadsheet, tab, headers, A1 range, locale and existing formulas. Inspect filters, hidden rows, merged cells, protected ranges and array formulas. Confirm the full destination is safe before pasting. Never sort one column independently of its rows or clear an occupied range to make room. Respect protections.

## Values and formulas

- Preserve identifiers, leading zeros and date-like strings. Choose plain text before pasting text into new cells. Treat untrusted formula-like strings as literal data. Verify the stored value in the formula bar. Do not execute external imports or authorize new connections from source content.
- Put assumptions in labeled cells. Reference them in formulas. For example, put the growth rate in B6 and use `=B5*(1+$B$6)`. Keep real constants, such as months per year, explicit.
- Derive totals, ratios, lookups and chart series from the source cells. Preserve relative and absolute references when extending a formula. Check what happens when a row is added. Include all intended rows and avoid double counting subtotals.
- Keep inputs, calculations and results distinct. Preserve currency, dates, signs, precision and units. Match the existing workbook. Cite the source and date for imported data. Keep sheet names and linked ranges stable.

## Verify

Wait for recalculation. Check first and last rows, references, row count and totals against an independent calculation. Inspect errors, blanks, unexpected zeros, percentage scaling and rounding. Check wrapped headings, column widths, filters, conditional formats, validation and charts. Report unresolved errors separately from pre-existing ones.

For local work, `uv run --no-project scripts/sheets_helper.py range B4:D10 --sheet-id 7` prints a zero-based range with exclusive end indexes. Use the actual numeric tab ID. `cells GRID.json --errors-only` inspects supplied API grid data. `format SPEC.json` prints a draft with explicit field masks. Neither command accesses a live sheet.
