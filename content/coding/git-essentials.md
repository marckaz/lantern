---
title: Git Essentials
kind: article
grade: A
tags: git, version control, commit, branch, merge, undo, github, coding
summary: Git saves snapshots (commits) of your project so you can go back, try ideas on branches and work with others. The daily loop is edit, git add, git commit, and git push if you share.
sources:
  - Scott Chacon and Ben Straub, Pro Git, 2nd edition (git-scm.com/book, CC BY-NC-SA)
  - Git reference documentation (git-scm.com/docs)
---
## The model

![Git moves changes from your working folder to the staging area (git add) to the history (git commit) and to a shared remote (git push)](git-flow.svg)

- **Working folder**: your files as they are now.
- **Staging area**: changes you have chosen to include in the next snapshot.
- **Commit**: a saved snapshot with a message, author and date.
- **Branch**: a movable label pointing to a line of commits.
- **Remote**: a copy elsewhere (a server, GitHub, a USB drive) you push to and pull from.

## First-time setup

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git init                    # start tracking the current folder
git clone <url-or-path>     # or copy an existing repository
```

## The daily loop

```bash
git status                  # what has changed?
git diff                    # see the exact line changes
git add file.py             # stage one file  (git add . stages everything)
git commit -m "Add ration calculator"
git log --oneline --graph   # history
```

Commit small, working steps with messages that say **why**.

## Branches

```bash
git switch -c try-new-layout      # create and switch to a branch
# ...edit and commit...
git switch main
git merge try-new-layout          # bring the work back into main
git branch -d try-new-layout      # delete the merged branch
```

If a merge reports a **conflict**, open the files, choose between the sections marked `<<<<<<<`, `=======` and `>>>>>>>`, delete the markers, then `git add` and `git commit`.

## Sharing

```bash
git remote add origin <url>
git push -u origin main     # first push
git pull                    # get others' changes
```

Git works fully offline. A bare repository on a USB drive is a valid remote: `git init --bare /media/usb/project.git`.

## Undoing things

| Situation | Command |
|---|---|
| Discard unstaged edits to a file | `git restore file.py` |
| Unstage a file (keep the edits) | `git restore --staged file.py` |
| Fix the last commit message or add a forgotten file (not yet pushed) | `git commit --amend` |
| Undo a commit safely, even after pushing | `git revert <commit>` (makes a new commit that reverses it) |
| Move back to an earlier commit, keeping changes as edits | `git reset --soft HEAD~1` |
| Find a "lost" commit | `git reflog` |

> ! `git reset --hard` and `git push --force` throw work away. Make a backup branch first: `git branch backup`.

## .gitignore

List files Git should not track (secrets, build output, large data):

```
.venv/
__pycache__/
*.log
.env
```

Never commit passwords or API keys. If you do, change the secret: removing it from history is not enough.
