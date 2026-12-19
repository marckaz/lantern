**Lantern is an offline search engine for practical knowledge.** It runs on your own computer, opens in your browser, and works with no internet at all.

- **Instant:** searching all 533 articles takes about 12 milliseconds and an Ask answer about 6, because the search index and the network of linked articles are built ahead of time.
- **No AI in search or answers:** there's no language model inside, and nothing is generated while you use it. Every answer is stored text, shown exactly as written, with its sources.
- **Fully offline:** download the modules once and it never needs the internet again. No accounts, no tracking, and nothing leaves your computer.

### Install (Mac)
1. Download **Lantern-mac-apple-silicon.zip** (M1 and newer) or **Lantern-mac-intel.zip** (older Intel Macs) below, unzip it, and move the Lantern folder to Documents.
2. Double-click **Lantern**. A Terminal window opens and Lantern opens in your browser.
3. The first time, macOS says it can't verify Lantern (the app isn't signed by Apple). Click **Done**, then **System Settings → Privacy & Security → Open Anyway**, and double-click Lantern again.
4. Click **Get modules → Install all** (about 5 MB). To stop Lantern, close its Terminal window.

### Install (Windows)
1. Download **Lantern.exe** below and put it in its own folder.
2. Double-click it. If Windows SmartScreen warns you, click **More info → Run anyway** (the app is not code-signed).
3. Your browser opens. Click **Get modules → Install all**. That's about 5 MB, and after it everything works offline.

Already using Lantern? Replace your old Lantern.exe with this one. Your installed modules keep working; open **Modules** if any show **Update**.

On Linux, or anywhere with Python 3.9+, download **Lantern-0.2.3-source.zip** and run `start.sh` or `start.bat`.

### New in 0.2.3
- **Lantern now runs on Mac**, with downloads for Apple Silicon (M1 and newer) and Intel Macs, macOS 11 or later. Each Mac build is tested on a real Mac before it's attached to the release.

### From 0.2.2
- **Ask no longer uses AI at all.** The optional local AI (Ollama) has been removed. Ask now looks your question up in the library's index and shows the best matching passage in full, with its source, evidence grade and a link to the article, then the next-best passages. Answers appear in milliseconds on any computer.
- **Better answers to questions.** Ranking now weighs the important words in a question more than generic ones ("burn" matters more than "treat"), prefers articles whose title or topics match, ignores filler words like "need" or "without", and no longer matches "arm" inside "army". Searches are also faster.

### From 0.2.1
- A one-time medical notice on first launch, and a "Not medical advice" banner on every first aid and survival-medicine article.
- An About page, linked from the footer.

The modules are the same as in 0.2.0: 533 articles across six modules.

> Lantern is general reference information, not medical advice, and not a substitute for training or professional care. The medical articles follow current published guidance but have not yet been reviewed by a clinician. Articles labelled "imported · unreviewed" are copied from US government documents; the US Army first aid manual is written for military settings.
