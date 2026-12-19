---
title: SQL Basics
kind: article
grade: A
tags: sql, database, sqlite, query, select, join, data
summary: SQL asks questions of tables. SELECT chooses columns, WHERE filters rows, GROUP BY summarises, JOIN combines tables, and ORDER BY sorts. SQLite needs no server and is built into Python.
sources:
  - SQLite documentation, SQL As Understood By SQLite (sqlite.org/lang.html)
  - ISO/IEC 9075 SQL standard (general syntax)
---
## Tables

A table is rows and columns, like a spreadsheet with strict types:

```sql
CREATE TABLE supplies (
  id        INTEGER PRIMARY KEY,
  name      TEXT NOT NULL,
  category  TEXT,
  qty       INTEGER DEFAULT 0,
  expires   DATE
);
```

## Adding and changing data

```sql
INSERT INTO supplies (name, category, qty, expires)
VALUES ('Rice 5 kg', 'food', 2, '2028-01-01');

UPDATE supplies SET qty = qty - 1 WHERE name = 'Rice 5 kg';

DELETE FROM supplies WHERE qty = 0;
```

> ! An `UPDATE` or `DELETE` with no `WHERE` changes **every** row. Run the same `WHERE` with `SELECT` first to see what will be affected.

## Asking questions

```sql
SELECT name, qty FROM supplies
WHERE category = 'food' AND expires < '2027-06-01'
ORDER BY expires ASC
LIMIT 10;
```

- `LIKE 'rice%'`: text starting with "rice" (`%` is any characters).
- `IN ('food', 'water')`, `BETWEEN 1 AND 5`, `IS NULL`.

## Summaries

```sql
SELECT category, COUNT(*) AS items, SUM(qty) AS total
FROM supplies
GROUP BY category
HAVING total > 5
ORDER BY total DESC;
```

`WHERE` filters rows before grouping; `HAVING` filters groups after.

## Joining tables

```sql
SELECT p.name, s.name AS item, a.qty
FROM assignments a
JOIN people   p ON p.id = a.person_id
JOIN supplies s ON s.id = a.supply_id;
```

`JOIN` (inner) keeps only matching rows; `LEFT JOIN` keeps every row from the left table, with `NULL` where there is no match.

## SQLite from Python

```python
import sqlite3
db = sqlite3.connect("kit.db")
db.execute("CREATE TABLE IF NOT EXISTS supplies (name TEXT, qty INTEGER)")
db.execute("INSERT INTO supplies VALUES (?, ?)", ("Water 4 L", 6))   # ? placeholders
db.commit()
for name, qty in db.execute("SELECT name, qty FROM supplies"):
    print(name, qty)
```

Always use `?` placeholders for values. Never build SQL by pasting user input into a string, which allows SQL injection.

Lantern itself stores every module in SQLite with a full-text search index. See [[python-quick-reference]].
