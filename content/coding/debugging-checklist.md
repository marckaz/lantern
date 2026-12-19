---
title: Stuck on a Bug Checklist
kind: checklist
grade: B
tags: debugging, checklist, errors, troubleshooting, coding
summary: Work down this list when a program is not doing what you expect. Most bugs fall to one of the first ten checks.
sources:
  - David J. Agans, Debugging: The 9 Indispensable Rules (2002)
  - Common software engineering practice
---
## Basics

- [ ] Did I save the file?
- [ ] Am I running the file and version I think I am? (Print something at the top to prove it)
- [ ] Did I read the **whole** error message, including the line number?
- [ ] Can I reproduce it every time with the same steps?
- [ ] What changed since it last worked? (`git diff`, see [[git-essentials]])

## Assumptions

- [ ] Print the actual values and types going in and coming out
- [ ] Is the function actually being called? Add a print at the top of it
- [ ] Is a value `None`, `null`, `undefined`, empty or zero when I expect data?
- [ ] Text vs number: is `"5"` being treated as `5`?
- [ ] Off by one: `<` vs `<=`, starting at 0 vs 1, last item included?
- [ ] Am I changing a copy when I meant to change the original, or the other way round?

## Environment

- [ ] Is the right package or library installed in the environment I am using?
- [ ] File paths: relative to where? Spaces in the path? Wrong slashes?
- [ ] Permissions: is the file open in another program or read-only?
- [ ] Is the right port, URL or database being used?
- [ ] Clear caches, restart the program, and restart the computer

## Narrowing down

- [ ] Shrink the input to the smallest case that still fails
- [ ] Comment out half the code; does it still fail?
- [ ] Undo my last change: does the bug go away?
- [ ] Compare with a known-good example from the docs

## Getting unstuck

- [ ] Explain the code line by line out loud
- [ ] Take a 10-minute break away from the screen
- [ ] Write down what I have tried and what I saw
- [ ] Prepare a minimal example and ask someone

See the full [[debugging-method]].
