---
title: A Method for Debugging Anything
kind: article
grade: B
tags: debugging, errors, bugs, troubleshooting, stack trace, coding, problem solving
summary: Reproduce the bug, read the whole error message, form one hypothesis, test it with the smallest experiment, and change one thing at a time. Most bugs are found by narrowing down where good turns into bad.
sources:
  - David J. Agans, Debugging: The 9 Indispensable Rules for Finding Even the Most Elusive Software and Hardware Problems (2002)
  - Andreas Zeller, Why Programs Fail: A Guide to Systematic Debugging, 2nd edition (2009)
---
## 1. Reproduce it

You cannot fix what you cannot make happen. Find the exact steps, inputs and environment that trigger the bug. Write them down. If it only happens sometimes, note what differs when it does.

## 2. Read the error, all of it

- Read the **last line** of a Python traceback first (the error type and message), then the lines above it to find **your** file and line number.
- In a browser, open the console (F12). Click the file link next to the error.
- Search the library or the docs for the exact error type, for example `KeyError` or `TypeError: x is undefined`.

| Common error | Usually means |
|---|---|
| `NameError` / `ReferenceError` | A typo in a name, or using a variable before it exists |
| `TypeError` | Wrong kind of value: adding text to a number, calling something that is not a function, `None`/`undefined` where an object was expected |
| `KeyError` / `IndexError` | Looking up a key or position that is not there |
| `SyntaxError` | A missing bracket, quote, colon or comma, often on the line **before** the one reported |
| `ModuleNotFoundError` | Package not installed, or installed in a different environment |
| `Permission denied` | File is open elsewhere, or you lack rights to it |
| Off by one | Loop runs one time too many or too few: check `<` vs `<=` and start at 0 vs 1 |

## 3. Look, do not guess

Make the program tell you what it is actually doing:

```python
print(f"{user=} {len(items)=}")      # Python 3.8+ shows name and value
breakpoint()                         # stop here and inspect in pdb
```

```js
console.log({ user, items });
debugger;   // pauses here when DevTools is open
```

Check your assumptions: what type is this value? Is this function even being called? Is this the file you think is running?

## 4. Divide and conquer

Find the point where the data goes from right to wrong. Check it halfway through the process. If it is already wrong, the bug is in the first half; if not, the second half. Repeat. `git bisect` does this automatically across commits ([[git-essentials]]).

## 5. Change one thing at a time

Make one change, run it, observe. If it did not help, **undo it** before trying the next idea. Several changes at once hide which one mattered, and leave junk behind.

## 6. Shrink the problem

Cut the failing case down to the fewest lines and smallest input that still fail. Often the bug becomes obvious. If not, that small example is exactly what to show someone else.

## 7. Explain it out loud

Describe the code line by line to someone, or to an object on your desk ("rubber duck debugging"). Saying what each line **should** do reveals where it does not.

## 8. When it is fixed

- Understand **why** it broke, not just that it now works.
- Add a test or check that would catch it again.
- Look for the same mistake elsewhere.

Use the [[debugging-checklist]] when you are stuck. The same method works for hardware: see [[multimeter-use]].
