# Markdown eBook Compiler Lite

> **Stop paying $10–$15/month to cloud eBook builders or wrestling with 2GB LaTeX/Pandoc installs just to compile your Markdown notes.**

`markdown-ebook-compiler-lite` is a **100% Python standard-library** (zero `pip install`, zero external CDN) CLI that compiles a folder of `.md` chapters—stripping YAML frontmatter and cleaning Obsidian `[[wikilinks]]`—into a single clean, print-ready HTML eBook with an automatic Table of Contents, word count, and reading time summary.

## Quick Start (Zero `pip install`)

```bash
git clone https://github.com/jessjcccc-cloud/markdown-ebook-compiler-lite.git
cd markdown-ebook-compiler-lite
python3 md_ebook_lite.py --input sample_chapters --out book.html --title "Plain-Text Publishing Guide" --author "Jess Dev Tools"
```

### Real CLI Output

```text
Compiled 3 chapters -> book.html
Total words: 164 | Estimated reading time: ~1 min
  01. Getting Started with Plain-Text Publishing (49 words)
  02. Writing Clean Chapters in Obsidian (46 words)
  03. Pre-Publish Verification Checklist (69 words)
```

Add `--json` to print structured build stats for scripts and CI pipelines.

## Run Unit Tests

```bash
python3 -m unittest discover -s tests -v
```

## Free Lite vs. Full Pro Studio ($21 One-Time)

| Feature | Free Lite (This Repo) | Full Pro Studio ($21 One-Time) |
| --- | :---: | :---: |
| 100% Local Offline Execution (Zero Cloud) | Yes | Yes |
| Multi-Chapter `.md` Folder Compiler | Yes | Yes |
| YAML Frontmatter Stripping & `[[wikilink]]` Cleanup | Yes | Yes |
| Print-Ready Zero-CDN HTML Output | Yes | Yes (QA Report) |
| **Native Branded PDF eBook Engine (`reportlab`, Zero LaTeX/Pandoc/Chrome)** | No | **Yes** |
| **3 Built-In Publication Themes (`executive`, `editorial`, `minimal`)** | No | **Yes** |
| **Full Branded Cover Page + Running Headers/Footers** | No | **Yes** |
| **Two-Pass Accurate Table of Contents with Real Page Numbers** | No | **Yes** |
| **Obsidian Callouts (`[!NOTE]`, `[!TIP]`, `[!WARNING]`, `[!IMPORTANT]`)** | No | **Yes** |
| **Styled Markdown Pipe Tables & Language-Badged Code Blocks** | No | **Yes** |
| **Automatic Notion 32-Char Hex UUID Filename & Heading Cleaner** | No | **Yes** |
| **Offline Interactive QA & Broken `[[wikilink]]` Auditor HTML Report** | No | **Yes** |
| **One-Click Windows `.bat` & macOS/Linux `.sh` Launchers + Bilingual Docs** | No | **Yes** |

## Upgrade to Full Pro Studio ($21 One-Time)

Ready to ship publication-grade PDF eBooks, technical manuals, and B2B reports directly from your Obsidian vault or Notion exports—with zero monthly fees?

Get **Local Markdown, Obsidian & Notion-to-PDF eBook & Report Studio v1.0** on **Jess Dev Tools**:
**https://jess-dev-tools.myshoppex.io/product/local-markdown-obsidian-notion-to-pdf-ebook-report-studio-v1-0**

- **$21 USD one-time** (lifetime license, free v1.x updates — beats $9.99–$14.99/mo SaaS forever)
- **Instant download** with **BTC / LTC / SOL / USDT** (no KYC required)

## License

MIT License — Copyright (c) 2026 Jess Dev Tools. See [LICENSE](LICENSE).
