**Lantern is an offline field library that runs on your own computer and opens in your browser.**

- **Instant:** searching the whole library takes about 2 milliseconds, because the search index and the network of linked articles are built ahead of time.
- **Not AI:** there's no language model inside. Everything you read was written by people or copied word for word from a cited source document. An optional local AI for the Ask box is available only if you install Ollama yourself.
- **Fully offline:** download the modules once and it never needs the internet again. No accounts, no tracking, and nothing leaves your computer.

### Install (Windows)
1. Download **Lantern.exe** below and put it in its own folder.
2. Double-click it. If Windows SmartScreen warns you, click **More info → Run anyway** (the app is not code-signed).
3. Your browser opens. Click **Get modules → Install all**. That's about 1.2 MB, and after it everything works offline.

On Linux or macOS, or on Windows with Python 3.9+, download **Lantern-0.1.0-source.zip** and run `start.sh` or `start.bat`.

### What's in 0.1.0
- **6 modules, 92 articles:** First Aid & Medical, Survival & Preparedness, Food, Growing & Foraging, Repair, Power & Skills, Electronics & Circuit Boards, and Coding. 58 are written for Lantern and 34 are imported from FEMA's *Are You Ready?* guide.
- **Evidence grades** (A official, B established practice, C traditional) on every article, with sources and a search filter by grade.
- **8 printable checklists** that remember your ticks, **11 diagrams**, and a **knowledge map** linking related articles.
- **An offline map** for rally points, water and shelters. It works with your own `.mbtiles` maps.
- **Optional local AI** through Ollama that answers only from the library and cites its passages.
- **A Modules page** to install, update and remove modules. Downloads are checked against SHA-256 checksums.
- **Importer** (`import_source.py`) to turn public-domain manuals into graded, cited articles.

### Module files
Each `.lkm` file below is one module. The app downloads them for you. You can also copy them by hand into the `modules` folder next to Lantern.exe, for example from a USB stick.

> Lantern is a reference, not a substitute for training or professional care. The medical content follows current published guidance but has not yet had clinical review. Articles labelled "imported · unreviewed" were converted automatically from their source documents.
