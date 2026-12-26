#!/usr/bin/env python3
"""markdown-ebook-compiler-lite: Zero-dependency Markdown folder -> print-ready HTML eBook."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

WPM = 220


def strip_frontmatter(raw: str) -> Tuple[Dict[str, str], str]:
    """Remove leading YAML frontmatter block if present and extract simple key: value pairs."""
    lines = raw.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, raw
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            meta: Dict[str, str] = {}
            for row in lines[1:idx]:
                if ":" in row:
                    k, v = row.split(":", 1)
                    meta[k.strip().lower()] = v.strip().strip('"').strip("'")
            return meta, "\n".join(lines[idx + 1 :])
    return {}, raw


def clean_wikilinks(text: str) -> str:
    """Convert Obsidian [[Target|Alias]] or [[Target]] into plain readable text."""
    def _sub(match: re.Match[str]) -> str:
        inner = match.group(1).strip()
        if "|" in inner:
            return inner.split("|", 1)[1].strip()
        return inner.split("#", 1)[0].strip()
    return re.sub(r"\[\[([^\[\]]+)\]\]", _sub, text)


def inline_to_html(text: str) -> str:
    """Render basic inline Markdown (**bold**, *italic*, inline code, links) to safe HTML."""
    cleaned = clean_wikilinks(text)
    escaped = html.escape(cleaned, quote=False)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2">\1</a>',
        escaped,
    )
    return escaped


def markdown_to_html_body(md: str) -> Tuple[str, str]:
    """Convert lightweight Markdown body to HTML and return (first_h1_or_empty, html_body)."""
    lines = md.splitlines()
    out: List[str] = []
    first_h1 = ""
    in_ul = False
    in_code = False
    code_buf: List[str] = []

    def close_ul() -> None:
        nonlocal in_ul
        if in_ul:
            out.append("</ul>")
            in_ul = False

    for line in lines:
        s = line.strip()
        if s.startswith("```"):
            close_ul()
            if not in_code:
                in_code = True
                code_buf = []
            else:
                in_code = False
                out.append("<pre><code>" + html.escape("\n".join(code_buf)) + "</code></pre>")
            continue
        if in_code:
            code_buf.append(line)
            continue
        if not s:
            close_ul()
            continue
        h_match = re.match(r"^(#{1,4})\s+(.+)$", s)
        if h_match:
            close_ul()
            lvl = len(h_match.group(1))
            heading_text = clean_wikilinks(h_match.group(2).strip())
            if lvl == 1 and not first_h1:
                first_h1 = heading_text
                continue
            tag = f"h{min(lvl + 1, 4)}"
            out.append(f"<{tag}>{inline_to_html(heading_text)}</{tag}>")
            continue
        if s.startswith("> "):
            close_ul()
            out.append(f"<blockquote>{inline_to_html(s[2:].strip())}</blockquote>")
            continue
        if re.match(r"^[-*]\s+", s):
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_to_html(re.sub(r'^[-*]\s+', '', s))}</li>")
            continue
        close_ul()
        out.append(f"<p>{inline_to_html(s)}</p>")

    close_ul()
    return first_h1, "\n".join(out)


def compile_folder(input_dir: Path, output_html: Path, title: str, author: str) -> Dict[str, object]:
    """Compile all .md files in input_dir into one zero-CDN print-ready HTML eBook."""
    if not input_dir.is_dir():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")
    md_files = sorted(input_dir.glob("*.md"), key=lambda p: p.name.lower())
    if not md_files:
        raise FileNotFoundError(f"No .md files found in {input_dir}")

    chapters_meta: List[Dict[str, object]] = []
    toc_items: List[str] = []
    sections_html: List[str] = []
    total_words = 0

    for idx, md_path in enumerate(md_files, 1):
        raw = md_path.read_text(encoding="utf-8", errors="replace")
        fm, body = strip_frontmatter(raw)
        h1, body_html = markdown_to_html_body(body)
        ch_title = fm.get("title") or h1 or re.sub(r"^\d+[_-]*", "", md_path.stem).replace("_", " ").title()
        words = len(re.findall(r"\b[0-9A-Za-z]+\b", body))
        total_words += words
        anchor = f"chapter-{idx}"
        toc_items.append(f'<li><a href="#{anchor}">{idx}. {html.escape(ch_title)}</a> <span>({words} words)</span></li>')
        sections_html.append(
            f'<section id="{anchor}" class="chapter">'
            f'<div class="kicker">Chapter {idx:02d}</div>'
            f'<h2>{idx}. {html.escape(ch_title)}</h2>'
            f'{body_html}</section>'
        )
        chapters_meta.append({"index": idx, "file": md_path.name, "title": ch_title, "words": words})

    reading_minutes = max(1, round(total_words / WPM))
    doc_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
body{{font-family:Georgia,"Times New Roman",serif;max-width:780px;margin:40px auto;padding:0 24px;color:#1f2937;line-height:1.68}}
.cover{{border-bottom:3px solid #0f172a;padding-bottom:24px;margin-bottom:32px}}
.cover h1{{font-family:system-ui,sans-serif;font-size:34px;margin:0 0 8px;color:#0f172a}}
.meta{{color:#64748b;font-family:system-ui,sans-serif;font-size:14px}}
.toc{{background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:18px 24px;margin-bottom:36px}}
.toc h2{{font-family:system-ui,sans-serif;font-size:18px;margin-top:0}}
.toc ol{{padding-left:20px}} .toc li{{margin:6px 0}} .toc a{{color:#0f172a;text-decoration:none;font-weight:600}}
.toc span{{color:#64748b;font-size:13px}}
.chapter{{margin-top:40px;padding-top:16px;border-top:1px solid #e2e8f0;page-break-before:always}}
.kicker{{font-family:system-ui,sans-serif;font-size:12px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#059669}}
h2,h3,h4{{font-family:system-ui,sans-serif;color:#0f172a}}
code{{background:#f1f5f9;padding:2px 5px;border-radius:4px;font-size:90%}}
pre{{background:#0f172a;color:#f8fafc;padding:14px;border-radius:8px;overflow-x:auto}}
pre code{{background:none;color:inherit;padding:0}}
blockquote{{border-left:3px solid #059669;margin:14px 0;padding:8px 16px;background:#f8fafc;color:#475569}}
@media print{{body{{margin:0;max-width:none}}.toc{{page-break-after:always}}}}
</style>
</head>
<body>
<header class="cover">
  <h1>{html.escape(title)}</h1>
  <div class="meta">By {html.escape(author)} &middot; {len(md_files)} Chapters &middot; {total_words:,} Words &middot; ~{reading_minutes} min read</div>
</header>
<nav class="toc"><h2>Table of Contents</h2><ol>{"".join(toc_items)}</ol></nav>
<main>{"".join(sections_html)}</main>
</body>
</html>
"""
    output_html.parent.mkdir(parents=True, exist_ok=True)
    output_html.write_text(doc_html, encoding="utf-8")
    return {
        "title": title,
        "author": author,
        "chapters": len(md_files),
        "total_words": total_words,
        "reading_minutes": reading_minutes,
        "output_html": str(output_html),
        "chapter_list": chapters_meta,
    }


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compile a folder of Markdown notes into a zero-CDN print-ready HTML eBook (stdlib-only).",
    )
    parser.add_argument("--input", "-i", required=True, help="Folder containing .md chapter files")
    parser.add_argument("--out", "-o", required=True, help="Output HTML file path")
    parser.add_argument("--title", default="Compiled Markdown eBook", help="Book title")
    parser.add_argument("--author", default="Independent Author", help="Author name")
    parser.add_argument("--json", action="store_true", help="Print build summary as JSON")
    args = parser.parse_args(argv)

    summary = compile_folder(Path(args.input), Path(args.out), args.title, args.author)
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Compiled {summary['chapters']} chapters -> {summary['output_html']}")
        print(f"Total words: {summary['total_words']:,} | Estimated reading time: ~{summary['reading_minutes']} min")
        for ch in summary["chapter_list"]:
            print(f"  {ch['index']:02d}. {ch['title']} ({ch['words']} words)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
