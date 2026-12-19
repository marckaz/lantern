**Lantern is an offline search engine for practical knowledge.** It runs on your own computer, opens in your browser, and works with no internet at all.

- **Instant:** searching all 533 articles takes about 10 milliseconds, because the search index and the network of linked articles are built ahead of time.
- **No AI in search or answers:** there's no language model inside, and nothing is generated while you use it. Every answer is stored text, shown exactly as written, with its sources. An optional local AI for the Ask box is available only if you install Ollama yourself.
- **Fully offline:** download the modules once and it never needs the internet again. No accounts, no tracking, and nothing leaves your computer.

### Install (Windows)
1. Download **Lantern.exe** below and put it in its own folder.
2. Double-click it. If Windows SmartScreen warns you, click **More info → Run anyway** (the app is not code-signed).
3. Your browser opens. Click **Get modules → Install all**. That's about 3 MB, and after it everything works offline.

Already on 0.1.0? Download the new Lantern.exe, replace the old one, then open **Modules** and click **Update** on each module.

On Linux or macOS, or on Windows with Python 3.9+, download **Lantern-0.2.0-source.zip** and run `start.sh` or `start.bat`.

### New in 0.2.0
- **533 articles, up from 92.**
  - **77 original articles** (19 new): fractures and sprains, seizures, low blood sugar, poisoning, floods, earthquakes, wildfire and smoke, cooking with little fuel, sprouting, food shelf life, changing a tyre, plumbing repairs, battery care, breadboards, transistor switches, power supplies, HTML and CSS, regular expressions, and JSON and CSV.
  - **456 imported articles** from public-domain government manuals, with page-numbered citations: the US Army *Survival* manual (ATP 3-50.21), the US Army first aid manual (ATP 4-02.11, 2026), and FEMA's *Are You Ready?*
- **An Ask bar on every page:** type a question anywhere and the answer drops down without leaving the page.
- **Better search ranking:** results favour articles that cover all of your words, and original articles rank above imported ones.
- **A smarter importer:** it handles running headers, chapter titles, run-together bullets, figure captions and icon glyphs in real government PDFs.

> Lantern is a reference, not a substitute for training or professional care. The medical content follows current published guidance but has not yet had clinical review. Articles labelled "imported · unreviewed" were converted automatically from their source documents. The Army first aid manual is written for military settings; civilians should follow their local emergency services' guidance.
