---
title: Command Line Basics (Bash and PowerShell)
kind: article
grade: A
tags: command line, terminal, bash, powershell, shell, linux, windows, files
summary: The terminal runs programs and manages files by typing commands. The table below gives the most useful commands in Bash (Linux, macOS) and PowerShell (Windows) side by side.
caution: Commands that delete files (rm, Remove-Item) do not use the Recycle Bin. Check the path twice before pressing Enter.
sources:
  - GNU Bash Reference Manual (gnu.org)
  - Microsoft Learn, PowerShell documentation
  - The Linux Documentation Project; man pages (run "man <command>")
---
## Getting around

| Task | Bash (Linux/macOS) | PowerShell (Windows) |
|---|---|---|
| Where am I? | `pwd` | `pwd` or `Get-Location` |
| List files | `ls -la` | `ls` or `Get-ChildItem` |
| Change folder | `cd projects` / `cd ..` / `cd ~` | same |
| Make a folder | `mkdir -p a/b` | `mkdir a\b` |
| Copy | `cp a.txt b.txt` / `cp -r dir1 dir2` | `Copy-Item a.txt b.txt` / `-Recurse` |
| Move or rename | `mv old new` | `Move-Item old new` |
| Delete | `rm file` / `rm -r dir` | `Remove-Item file` / `-Recurse` |
| Show a file | `cat file` / `less file` | `Get-Content file` |
| First / last lines | `head -n 20 file` / `tail -f log` | `Get-Content file -TotalCount 20` / `-Tail 20 -Wait` |
| Find text in files | `grep -rn "word" .` | `Select-String -Path *.txt -Pattern word` |
| Find files by name | `find . -name "*.py"` | `Get-ChildItem -Recurse -Filter *.py` |
| Disk space | `df -h` | `Get-PSDrive` |
| Running processes | `ps aux` / `top` | `Get-Process` |
| Stop a process | `kill <pid>` | `Stop-Process -Id <pid>` |
| Help | `man ls` / `ls --help` | `Get-Help Get-ChildItem` |

## Keys that save time

- **Tab**: complete file and command names.
- **Up arrow**: previous commands. **Ctrl+R** (Bash): search command history.
- **Ctrl+C**: stop the running command.
- **Ctrl+L** or `clear`: clear the screen.

## Pipes and redirection

```bash
ls -la | grep ".py"            # send output of one command into another
python script.py > out.txt     # save output to a file (overwrite)
python script.py >> out.txt    # append
command 2> errors.txt          # save error output
```

## Paths

- **Absolute**: from the root: `/home/sam/notes.txt` or `C:\Users\Sam\notes.txt`.
- **Relative**: from where you are: `notes.txt`, `../other/file`.
- `.` is the current folder, `..` the parent, `~` your home folder.
- Quote paths with spaces: `cd "My Documents"`.

## Scripts

A shell script saves a sequence of commands:

```bash
#!/usr/bin/env bash
set -euo pipefail          # stop on errors
for f in *.jpg; do
  echo "Backing up $f"
  cp "$f" backup/
done
```

Run with `bash backup.sh`, or `chmod +x backup.sh` then `./backup.sh`. PowerShell scripts end in `.ps1`.

See [[git-essentials]] and [[python-quick-reference]].
