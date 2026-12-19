**Lantern is an offline search engine for practical knowledge.** It runs on your own computer, opens in your browser, and works with no internet at all.

- **Instant:** searching all 533 articles takes about 10 milliseconds, because the search index and the network of linked articles are built ahead of time.
- **No AI in search or answers:** there's no language model inside, and nothing is generated while you use it. Every answer is stored text, shown exactly as written, with its sources. An optional local AI for the Ask box is available only if you install Ollama yourself.
- **Fully offline:** download the modules once and it never needs the internet again. No accounts, no tracking, and nothing leaves your computer.

### Install (Windows)
1. Download **Lantern.exe** below and put it in its own folder.
2. Double-click it. If Windows SmartScreen warns you, click **More info → Run anyway** (the app is not code-signed).
3. Your browser opens. Click **Get modules → Install all**. That's about 5 MB, and after it everything works offline.

Already using Lantern? Replace your old Lantern.exe with this one. Your installed modules keep working; open **Modules** if any show **Update**.

On Linux or macOS, or on Windows with Python 3.9+, download **Lantern-0.2.1-source.zip** and run `start.sh` or `start.bat`.

### New in 0.2.1
- **A medical notice in the app:** a short one-time notice on first launch, and a "Not medical advice" banner on every first aid and survival-medicine article. The banner says whether the article has been reviewed and where its text comes from.
- **A new About page**, linked from the footer, with the full notice, evidence grades, privacy and copyright.
- **Modules page:** the button now says "Update all" when you're updating rather than installing.
- **Fix:** page titles now reset correctly when you move between pages.

The modules are the same as in 0.2.0: 533 articles across six modules.

> Lantern is general reference information, not medical advice, and not a substitute for training or professional care. The medical articles follow current published guidance but have not yet been reviewed by a clinician. Articles labelled "imported · unreviewed" are copied from US government documents; the US Army first aid manual is written for military settings.
