# Lantern: an offline field library

**Lantern is an offline search engine for practical knowledge.** Type a question and get answers from a library of first aid, survival, food, repair and power, electronics and coding. It all runs on your own computer, opens in your web browser, and keeps working with no internet at all. It needs no account, sends no telemetry, and makes no network calls except when you choose to download modules.

**Every article is graded by evidence and cites its sources.** It also has printable checklists, diagrams, an offline map for your rally points, and an Ask box on every page that finds the best passage for a plain-English question.

### Instant answers

| You do this | Lantern responds in |
|---|---|
| Search the whole library (533 articles) | **about 12 milliseconds** for a full page of 40 results |
| Open an article with its knowledge map | **about 2 milliseconds** |
| Ask a question in plain words | **about 6 milliseconds** for the best passage plus five more |

Measured on an ordinary Windows desktop with all 6 modules installed. A blink takes about 100 ms, so results appear faster than you can blink.

### 100% offline

- **No internet needed.** Once you've downloaded the modules, you can unplug the router and Lantern works exactly the same.
- **Nothing leaves your computer.** There are no accounts, no tracking, no telemetry and no cloud services. Lantern only talks to the internet when *you* click Install on the Modules page.
- **Nothing to install.** It's one program plus a folder of module files. Copy that folder to a USB stick and it runs on any Windows PC or Mac. It also runs on Linux with Python.
- **Works during outages.** It runs on a laptop on battery, and with `--host 0.0.0.0` other people's phones on the same Wi-Fi hotspot can use it too.

## How it works: no AI inside

**Lantern has no language model in it, and nothing is generated while you use it.** Every answer is stored text, shown exactly as it was written. It works the same way on a ten-year-old laptop with no internet and no GPU.

Where the text comes from:

- **Original articles (77)** were written for Lantern and checked against the sources listed at the bottom of each article. The medical ones have **not yet been reviewed** by a clinician.
- **Imported articles (456)** are copied word for word from US government documents (US Army manuals and FEMA), with page numbers. They are labelled "imported · unreviewed" until a person has checked the conversion.

It's fast because the work is done ahead of time ("pre-baked"):

- **A network of articles (nodes and links).** Each article is a node. When a module is built, every `[[link]]` between articles is saved in the module file as a connection, and topic tags are saved alongside. When Lantern starts, it also connects articles that share topics. That takes milliseconds and happens once. So when you open article A, Lantern already knows A is connected to B, C and D. It simply looks them up to draw the knowledge map and the Related list.
- **A search index.** When a module is built, every section of every article is broken into words and stored in a full-text index (SQLite FTS5). Searching is an index lookup, like the index at the back of a book, not a computer reading everything again. Results are ranked by how well the words match and how many of your words appear.
- **Evidence grades, sources and checklists** are plain stored data that is shown exactly as written.

**Ask works the same way.** When you type a question, Lantern drops the filler words, looks the rest up in the same index, and shows the best matching passage in full, with its article, source and evidence grade, followed by the next-best passages. No AI writes or rewrites anything, so you always see the library's own words.

## Get started (Windows)

1. Download **`Lantern.exe`** from the [latest release](../../releases/latest).
2. Put it in a folder of its own (for example `Documents\Lantern`) and double-click it.
   Windows may warn that the app is unrecognised, because it isn't code-signed. Click **More info → Run anyway**.
3. Your browser opens Lantern. Click **Get modules → Install all**. That's about 5 MB, and each module is a single `.lkm` file saved in a `modules` folder next to the exe.
4. That's it. From now on everything works offline. To stop Lantern, close its console window.

To put it on another computer without internet, copy the folder (exe plus `modules`) to a USB stick.

## Get started (Mac)

1. Download the Mac zip from the [latest release](../../releases/latest): **`Lantern-mac-apple-silicon.zip`** for M1/M2/M3/M4 Macs, or **`Lantern-mac-intel.zip`** for older Intel Macs. (Not sure? Apple menu → **About This Mac**: "Chip: Apple M…" means Apple Silicon.)
2. Double-click the zip to unzip it, and move the **Lantern** folder somewhere permanent, such as Documents.
3. Open the folder and double-click **Lantern**. A Terminal window opens and Lantern opens in your browser.
   The first time, macOS says it can't verify Lantern, because the app isn't signed by Apple. Click **Done**, open **System Settings → Privacy & Security**, scroll down, click **Open Anyway** next to Lantern, then double-click Lantern again.
4. Click **Get modules → Install all** (about 5 MB, once). From then on everything works offline. To stop Lantern, close its Terminal window.

## Linux, or any computer with Python

Download `Lantern-<version>-source.zip` from the release and unzip it. Then run `sh start.sh` (Linux and macOS) or double-click `start.bat` (Windows). The only requirement is Python 3.9 or newer; Lantern uses only the standard library.

Options: `--port 8787`, `--no-browser`, and `--host 0.0.0.0` to share Lantern with phones and laptops on your Wi-Fi.

## Modules

| Module | What's in it |
|---|---|
| First Aid & Medical | 18 original articles: severe bleeding, CPR, choking, recovery position, burns, shock, heat and cold, anaphylaxis, stroke and heart attack, wounds, dehydration, fractures and sprains, seizures, low blood sugar, poisoning, a home-remedies evidence check, and kit and casualty-check checklists. Plus 219 articles imported from the US Army's 2026 first aid manual (ATP 4-02.11) |
| Survival & Preparedness | 12 original articles: water purification and storage, survival priorities, shelter, fire, sanitation, signalling, floods, earthquakes, wildfire and smoke, a go-bag and a household plan. Plus 237 imported articles from the US Army *Survival* manual (ATP 3-50.21) and FEMA's *Are You Ready?* guide |
| Food, Growing & Foraging | Food safety during outages, safe home canning, drying, how long stored food lasts, cooking with little fuel, sprouting, emergency nutrition, high-yield gardening, safe foraging, and a two-week food supply checklist |
| Repair, Power & Skills | Generator safety and sizing, small solar systems, battery care, jump-starting a car, changing a tyre, basic plumbing repairs, radios and emergency frequencies, navigating without GPS, knots, utility shut-offs, and a power-outage checklist |
| Electronics & Circuit Boards | Ohm's law, components, resistor codes, LED resistors, breadboards, transistor and MOSFET switches, power supplies and regulators, multimeters, soldering, schematics, microcontrollers, PCB design in KiCad, making boards at home, electrical safety, and a PCB review checklist |
| Coding | Programming fundamentals, quick references for Python, JavaScript, HTML and CSS, SQL, regular expressions, JSON and CSV, and the command line, Git, a debugging method, and a debugging checklist |

## Evidence grades

- **A: official / consensus.** Government manuals, standards bodies, major medical consensus (ILCOR, AHA, WHO, CDC), and official documentation.
- **B: established practice.** Field manuals, long-standing trade practice, and expert references.
- **C: traditional / anecdotal.** Included only where it's useful, always labelled, and with warnings where it could hurt someone.

You can filter search by grade. Articles imported automatically from source documents carry an **"imported · unreviewed"** label until a person checks them.

> **Medical disclaimer.** Lantern is general reference information, not medical advice, and not a substitute for training or professional care. In an emergency, call your local emergency number first. The original medical articles follow current published guidance but have not yet been reviewed by a clinician. The imported US Army first aid manual is written for military settings.

## Offline maps (optional)

Put one or more raster `.mbtiles` files in `maps/` and restart Lantern. Without one, you can still drop pins on a coordinate grid. Pins stay in your browser and can be exported as JSON.

One way to make a map file for your area is QGIS: *Processing → Generate XYZ tiles (MBTiles)*. Use a basemap you're licensed to use, and keep its attribution (OpenStreetMap data is ODbL).

## Write and build modules

Module sources live in `content/<module>/`. Each article is a Markdown file with front matter:

```markdown
---
title: Severe Bleeding and Tourniquets
kind: article            # or checklist
grade: A                 # A, B or C
tags: bleeding, trauma, tourniquet
summary: One sentence that answers the question.
caution: Optional red warning banner.
sources:
  - US Army TC 4-02.1, First Aid (2015)
---
## Section
Text with **bold**, `code`, [[links-to-other-articles]], tables, > notes, > ! danger notes,
![Caption](diagram.svg) from assets/, and checklists:
- [ ] item
```

Build with `python build_module.py --all`. Stop Lantern first on Windows, because it locks module files while running.

## Import manuals and guides

`import_source.py` turns a PDF, HTML, TXT or Markdown document into graded, cited Lantern articles. It removes running headers and footers, page numbers and contents pages. It finds chapter and section headings, merges tiny sections, splits long ones, and turns WARNING and CAUTION blocks into red callouts. Every article gets tags, a summary and page-numbered citations.

```bash
python import_source.py guide.pdf --module survival --grade A \
    --title "FEMA, Are You Ready? (P-2064, 2020)" --prefix fema-ayr \
    --url https://www.ready.gov/collection/are-you-ready --license "US federal work, public domain"
python import_source.py guide.pdf ... --dry-run     # preview the articles first
python import_source.py --fetch                     # download the vetted documents in sources/sources.json
python import_source.py --manifest                  # import all of them
python build_module.py --all
```

PDF import uses poppler's `pdftotext` if it's installed (it ships with Git for Windows), or `pip install pypdf`.

**Only import what you may redistribute:** US federal works, documents marked "Distribution A: approved for public release", or openly licensed works whose terms you follow. `sources/sources.json` lists vetted documents and notes the ones left out deliberately:

- TC 3-25.26 (2013) is restricted (Distribution C).
- OpenStax University Physics is CC BY-NC-SA and forbids feeding its text to language models.
- *Where There Is No Doctor* needs Hesperian's permission for digital redistribution.

## Make a release

```bash
python release.py              # modules, catalog.json (with SHA-256), Lantern.exe (PyInstaller), source zip -> dist/
python release.py --publish    # also creates the GitHub release with gh
```

Publishing a release starts the **Mac build** GitHub Action (`.github/workflows/mac.yml`). It builds Lantern on Apple Silicon and Intel Macs, tests each build against the release's own modules, and attaches `Lantern-mac-apple-silicon.zip` and `Lantern-mac-intel.zip` to the release. To add Mac builds to an existing release, run the action by hand with the release's tag.

The app's Modules page reads `catalog.json` from the latest release. It checks each download's checksum before installing it. Set `LANTERN_REPO=owner/name` or `LANTERN_CATALOG=<url>` to point Lantern at another catalog.

## API (for scripts and agents)

`GET /api/modules`, `/api/search?q=&module=&grade=&kind=`, `/api/article/<id>`, `/api/graph/<id>`, `/api/browse?module=&kind=`, `/api/catalog` and `/api/tiles/<map>/<z>/<x>/<y>`.

`POST /api/ask {"q": "..."}` and `/api/install`, `/api/remove {"id": "..."}`. POST requests need a JSON content type, and requests from other web origins are refused. Lantern listens only on 127.0.0.1 unless you choose otherwise.

## Copyright

Copyright © 2026 marckaz. All rights reserved. You may download and use the official releases for personal, non-commercial purposes; any other use needs permission. See `LICENSE` for the details. Imported articles reproduce US government works, which are in the public domain.
