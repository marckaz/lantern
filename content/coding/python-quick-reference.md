---
title: Python Quick Reference
kind: article
grade: A
tags: python, programming, reference, syntax, strings, lists, dictionaries, files, scripting
summary: Core Python 3 syntax on one page: strings, lists, dictionaries, loops, functions, files, errors, and the standard-library modules you will use most.
sources:
  - Python Software Foundation, The Python Tutorial and Library Reference, Python 3.12 (docs.python.org)
  - PEP 8, Style Guide for Python Code
---
## Running Python

```bash
python --version          # check it is installed (python3 on macOS/Linux)
python script.py          # run a file
python                    # interactive prompt; exit() to leave
python -m venv .venv      # make an isolated environment for a project
```

Indentation (4 spaces) defines blocks. `#` starts a comment.

## Strings

```python
name = "Ada"
f"Hello, {name}!"            # f-string formatting
"a,b,c".split(",")           # ['a', 'b', 'c']
" - ".join(["a", "b"])       # 'a - b'
"  hi  ".strip()             # 'hi'
"Hello".lower(), "hello".upper()
"lantern"[0:4]               # 'lant' (slicing)
"water" in "drinking water"  # True
```

## Lists

```python
items = ["rice", "beans"]
items.append("oil")
items[0]          # 'rice';  items[-1] is the last item
len(items)        # 3
sorted(items)     # new sorted list
[x.upper() for x in items if x != "oil"]   # list comprehension
```

## Dictionaries

```python
stock = {"rice": 5, "beans": 3}
stock["oil"] = 2
stock.get("salt", 0)      # 0 if missing, no error
for item, qty in stock.items():
    print(item, qty)
```

## Control flow

```python
if qty == 0:
    ...
elif qty < 3:
    ...
else:
    ...

while qty > 0:
    qty -= 1

for i, item in enumerate(items):   # index and value
    print(i, item)
```

## Functions

```python
def ration(total, people, days=14):
    """Return amount per person per day."""
    return total / (people * days)

ration(56, 4)          # 1.0
ration(56, 4, days=7)  # 2.0
```

## Files

```python
from pathlib import Path

text = Path("notes.txt").read_text(encoding="utf-8")
Path("out.txt").write_text("done\n", encoding="utf-8")

with open("data.csv", encoding="utf-8") as f:
    for line in f:
        print(line.strip())
```

## Errors

```python
try:
    n = int(input("How many? "))
except ValueError:
    print("Please type a whole number")
```

Read tracebacks from the **bottom up**: the last line says what went wrong, the lines above show where. See [[debugging-method]].

## Standard library highlights

| Module | Use |
|---|---|
| `pathlib`, `shutil` | Files and folders |
| `json`, `csv`, `sqlite3` | Data formats and a built-in database |
| `datetime` | Dates and times |
| `re` | Regular expressions |
| `math`, `statistics`, `random` | Numbers |
| `http.server`, `urllib` | Simple web server and requests |
| `argparse` | Command-line arguments |

Offline documentation: run `python -m pydoc -b` to browse the docs for everything installed, with no internet needed.
