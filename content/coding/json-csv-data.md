---
title: Working With JSON and CSV Data
kind: article
grade: A
tags: json, csv, data, files, parsing, python, javascript, spreadsheet
summary: CSV stores table rows as comma-separated text and opens in any spreadsheet; JSON stores nested objects and lists and is the language of web APIs. Always read and write them with a proper library rather than splitting strings by hand.
sources:
  - Python documentation, json and csv modules (docs.python.org)
  - RFC 8259, The JSON Data Interchange Format
  - RFC 4180, Common Format and MIME Type for CSV Files
---
## CSV: tables

```
name,category,qty,expires
"Rice, white",food,2,2050-01-01
Water 4 L,water,6,
```

- First row is usually the header.
- Values containing commas, quotes or newlines are wrapped in double quotes; a quote inside is doubled (`""`).
- No types: everything is text until you convert it.
- Watch out: spreadsheets may change values when opening CSVs (long numbers, leading zeros, dates). Opening with an import wizard and choosing "text" columns avoids this.

### Python

```python
import csv

with open("supplies.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
total = sum(int(r["qty"]) for r in rows)

with open("low.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["name", "qty"])
    w.writeheader()
    for r in rows:
        if int(r["qty"]) < 3:
            w.writerow({"name": r["name"], "qty": r["qty"]})
```

Do not use `line.split(",")`: it breaks on quoted commas such as `"Rice, white"`.

## JSON: nested data

```json
{
  "household": "Smith",
  "people": 4,
  "pins": [
    {"label": "Rally point A", "lat": 39.74, "lon": -104.99},
    {"label": "Creek water", "lat": 39.75, "lon": -105.01}
  ],
  "has_generator": true,
  "notes": null
}
```

Types: object `{}`, array `[]`, string `""` (double quotes only), number, `true`/`false`, `null`. No comments and no trailing commas.

### Python

```python
import json
from pathlib import Path

data = json.loads(Path("plan.json").read_text(encoding="utf-8"))
for pin in data["pins"]:
    print(pin["label"], pin["lat"], pin["lon"])

data["people"] += 1
Path("plan.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
```

### JavaScript

```js
const data = JSON.parse(text);
const out = JSON.stringify(data, null, 2);
const res = await fetch("/api/modules"); const mods = await res.json();
```

Lantern's map exports pins as JSON, and its API returns JSON ([[javascript-quick-reference]]).

## Converting between them

```python
import csv, json
rows = list(csv.DictReader(open("supplies.csv", newline="", encoding="utf-8")))
json.dump(rows, open("supplies.json", "w", encoding="utf-8"), indent=2)
```

For anything bigger or with relationships between tables, put the data in SQLite ([[sql-basics]]).

## Common problems

| Problem | Fix |
|---|---|
| Strange characters (Ã©) | Read and write with `encoding="utf-8"` |
| Extra blank rows in CSV on Windows | Open files with `newline=""` |
| `JSONDecodeError` | Single quotes, trailing commas or comments in the file: JSON allows none of them |
| Numbers stored as text | Convert explicitly: `int()`, `float()` |
| Huge files | Process row by row instead of loading everything; for JSON use JSON Lines (one object per line) |

See [[regex-reference]] and [[debugging-method]].
