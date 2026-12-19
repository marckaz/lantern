---
title: Regular Expressions Quick Reference
kind: article
grade: A
tags: regex, regular expressions, pattern matching, text, search, python, javascript, grep
summary: A regular expression is a pattern for finding text. \d matches a digit, \w a word character, . any character, * zero or more, + one or more, ? optional, [] a set, () a group, ^ and $ the start and end. Test patterns on sample text before trusting them.
sources:
  - Python documentation, re: Regular expression operations (docs.python.org)
  - MDN Web Docs, Regular expressions guide (developer.mozilla.org)
  - GNU grep manual
---
## Building blocks

| Pattern | Matches |
|---|---|
| `abc` | the literal text "abc" |
| `.` | any single character (except newline) |
| `\d` / `\D` | a digit 0 to 9 / not a digit |
| `\w` / `\W` | a word character (letter, digit, underscore) / not one |
| `\s` / `\S` | whitespace (space, tab, newline) / not whitespace |
| `[aeiou]` | one character from the set |
| `[^0-9]` | one character **not** in the set |
| `[a-zA-Z]` | a letter |
| `^` / `$` | start / end of the line or string |
| `\b` | a word boundary |
| `a\|b` | a or b |
| `\.` `\(` `\\` | a literal dot, bracket, backslash (escape special characters) |

## How many times

| Quantifier | Meaning |
|---|---|
| `*` | 0 or more |
| `+` | 1 or more |
| `?` | 0 or 1 (optional) |
| `{3}` | exactly 3 |
| `{2,5}` | 2 to 5 |
| `*?` `+?` | "lazy": as few as possible |

## Groups

- `(abc)+`: repeat a group. `(…)` also **captures** the matched text.
- `(?:…)`: group without capturing.
- `(?P<year>\d{4})` (Python) or `(?<year>\d{4})` (JavaScript): a named group.

## Useful patterns

| Find | Pattern |
|---|---|
| A date like 2026-12-18 | `\d{4}-\d{2}-\d{2}` |
| A whole word "fuse" (not "refuse") | `\bfuse\b` |
| Blank lines | `^\s*$` |
| Trailing spaces | `[ \t]+$` |
| A number with optional decimals | `-?\d+(\.\d+)?` |
| Something that looks like an email | `[\w.+-]+@[\w-]+\.[\w.]+` (good enough to search; not a full validator) |
| Text between quotes | `"([^"]*)"` |

## In Python

```python
import re
text = "Batch 12 expires 2027-03-01; batch 13 expires 2027-09-15."
re.findall(r"\d{4}-\d{2}-\d{2}", text)             # ['2027-03-01', '2027-09-15']
m = re.search(r"batch (\d+)", text, re.IGNORECASE)
m.group(1)                                          # '12'
re.sub(r"\s+", " ", "too    many   spaces")         # 'too many spaces'
```

Use **raw strings** (`r"..."`) so backslashes reach the regex engine unchanged.

## In JavaScript

```js
const text = "Batch 12 expires 2027-03-01";
text.match(/\d{4}-\d{2}-\d{2}/g);          // ["2027-03-01"]
"a-b_c".replace(/[-_]/g, " ");             // "a b c"
/^\d+$/.test("12345");                     // true
```

Flags: `g` all matches, `i` ignore case, `m` multi-line `^` and `$`.

## On the command line

```bash
grep -rnE "TODO|FIXME" src/        # search files (extended regex)
grep -c "^ERROR" app.log           # count matching lines
```

## Tips

- Build patterns step by step and test them on real sample text.
- Regex is the wrong tool for parsing HTML, JSON or nested structures: use a parser ([[json-csv-data]]).
- Very complex patterns become unreadable. Add comments with Python's `re.VERBOSE`, or split the work into simpler steps.

See [[python-quick-reference]] and [[command-line-basics]].
