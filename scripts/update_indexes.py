#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown-it-py[linkify]==4.3.0"]
# ///
"""Markdown記事のHTMLを生成し、slides/ と blog/ の一覧を同期する。"""

from __future__ import annotations

import argparse
import html
import json
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

from blog_markdown import GENERATED_NOTICE, render_markdown_page

ROOT = Path(__file__).resolve().parents[1]
START_MARKER = "<!-- AUTO-INDEX:START -->"
END_MARKER = "<!-- AUTO-INDEX:END -->"
ARTICLE_META_START = "<!-- AUTO-ARTICLE-META:START -->"
ARTICLE_META_END = "<!-- AUTO-ARTICLE-META:END -->"
SERIES_START = "<!-- AUTO-SERIES:START -->"
SERIES_END = "<!-- AUTO-SERIES:END -->"
RECENT_START = "<!-- AUTO-RECENT:START -->"
RECENT_END = "<!-- AUTO-RECENT:END -->"
SUMMARY_LENGTH = 96


class ContentParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.description = ""
        self.date_value = ""
        self.slide_count = 0
        self.tags: list[str] = []
        self.series = ""
        self.series_order = ""
        self.intro = ""
        self.first_paragraph = ""
        self._paragraph: list[str] | None = None
        self._paragraph_is_intro = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "meta":
            name = attributes.get("name", "").lower()
            property_name = attributes.get("property", "").lower()
            content = (attributes.get("content") or "").strip()
            if name == "description" and content:
                self.description = content
            if name == "date" or property_name == "article:published_time":
                self.date_value = content
            if name == "keywords":
                self.tags = list(dict.fromkeys(
                    tag.strip() for tag in content.split(",") if tag.strip()
                ))
            if name == "series":
                self.series = content
            if name == "series-order":
                self.series_order = content
        elif tag == "time" and not self.date_value:
            self.date_value = (attributes.get("datetime") or "").strip()
        elif tag == "p":
            self._paragraph = []
            classes = attributes.get("class", "").split()
            self._paragraph_is_intro = "page-intro" in classes

        if "data-slide" in attributes:
            self.slide_count += 1

    def handle_data(self, data: str) -> None:
        if self._paragraph is not None:
            self._paragraph.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag != "p" or self._paragraph is None:
            return
        text = " ".join("".join(self._paragraph).split())
        if text and not self.first_paragraph:
            self.first_paragraph = text
        if text and self._paragraph_is_intro and not self.intro:
            self.intro = text
        self._paragraph = None
        self._paragraph_is_intro = False


@dataclass(frozen=True)
class Entry:
    directory: Path
    title: str
    href: str
    summary: str
    published: date | None
    slide_count: int | None
    tags: tuple[str, ...]
    series: str
    series_order: int | None
    markdown_page: str | None


def shorten(text: str, limit: int = SUMMARY_LENGTH) -> str:
    normalized = " ".join(text.split())
    if len(normalized) <= limit:
        return normalized
    return normalized[:limit].rstrip() + "…"


def read_entry(directory: Path, section: str) -> Entry:
    source = directory / "index.html"
    markdown_page = None
    markdown_source = directory / "index.md"
    if section == "blog" and markdown_source.is_file():
        if source.exists() and not is_generated_article(source):
            raise ValueError(f"{directory} に手書きの index.html と index.md が共存しています。")
        source = markdown_source
        markdown_page = render_markdown_page(source)
    parser = ContentParser()
    parser.feed(markdown_page if markdown_page is not None else source.read_text(encoding="utf-8"))

    published = None
    if parser.date_value:
        try:
            published = date.fromisoformat(parser.date_value[:10])
        except ValueError:
            print(f"警告: {source} の日付を YYYY-MM-DD 形式で解釈できません。", file=sys.stderr)
    else:
        print(f"警告: {source} に日付がありません。", file=sys.stderr)

    series_order = None
    if parser.series_order:
        try:
            series_order = int(parser.series_order)
            if series_order < 1:
                raise ValueError
        except ValueError:
            print(f"警告: {source} の series-order は1以上の整数で指定してください。", file=sys.stderr)
            series_order = None

    summary_source = parser.description or parser.intro or parser.first_paragraph
    if not summary_source:
        summary_source = "概要は未設定です。"
        print(f"警告: {source} に概要として使える文章がありません。", file=sys.stderr)

    return Entry(
        directory=directory,
        title=directory.name,
        href=f"{quote(directory.name, safe='')}/index.html",
        summary=shorten(summary_source),
        published=published,
        slide_count=parser.slide_count if section == "slides" else None,
        tags=tuple(parser.tags) if section == "blog" else (),
        series=parser.series if section == "blog" else "",
        series_order=series_order if section == "blog" and parser.series else None,
        markdown_page=markdown_page,
    )


def format_date(value: date) -> str:
    return f"{value.year}年{value.month}月{value.day}日"


def render_entry(entry: Entry, indent: str) -> list[str]:
    title = html.escape(entry.title)
    title_attribute = html.escape(entry.title, quote=True)
    href = html.escape(entry.href, quote=True)
    summary = html.escape(entry.summary)
    summary_attribute = html.escape(entry.summary, quote=True)
    date_attribute = entry.published.isoformat() if entry.published else ""
    tags_attribute = html.escape(json.dumps(entry.tags, ensure_ascii=False), quote=True)
    series_attribute = html.escape(entry.series, quote=True)
    metadata: list[str] = []
    if entry.published:
        iso_date = entry.published.isoformat()
        metadata.append(
            f'<li><time datetime="{iso_date}">{format_date(entry.published)}</time></li>'
        )
    if entry.slide_count is not None:
        label = f"{entry.slide_count}ページ" if entry.slide_count else "ページ数未設定"
        metadata.append(f"<li>{label}</li>")

    lines = [
        (
            f'{indent}<li class="card" data-index-entry '
            f'data-title="{title_attribute}" data-summary="{summary_attribute}" '
            f'data-date="{date_attribute}" data-tags="{tags_attribute}" '
            f'data-series="{series_attribute}">'
        ),
        f'{indent}  <h2><a href="{href}">{title}</a></h2>',
        f"{indent}  <p>{summary}</p>",
    ]
    if entry.series or entry.tags:
        lines.append(f'{indent}  <div class="card-taxonomy">')
        if entry.series:
            series = html.escape(entry.series)
            series_query = quote(entry.series, safe="")
            order = f"・第{entry.series_order}回" if entry.series_order else ""
            lines.append(
                f'{indent}    <a class="series-badge" href="?series={series_query}">{series}{order}</a>'
            )
        if entry.tags:
            lines.append(f'{indent}    <ul class="tag-list" aria-label="タグ">')
            for tag in entry.tags:
                escaped_tag = html.escape(tag)
                tag_query = quote(tag, safe="")
                lines.append(
                    f'{indent}      <li><a href="?tag={tag_query}">#{escaped_tag}</a></li>'
                )
            lines.append(f"{indent}    </ul>")
        lines.append(f"{indent}  </div>")
    if metadata:
        lines.append(f'{indent}  <ul class="card-meta" aria-label="コンテンツ情報">')
        lines.extend(f"{indent}    {item}" for item in metadata)
        lines.append(f"{indent}  </ul>")
    lines.append(f"{indent}</li>")
    return lines


def replace_generated_block(index_file: Path, entries: list[Entry]) -> str:
    source = index_file.read_text(encoding="utf-8")
    start = source.find(START_MARKER)
    end = source.find(END_MARKER)
    if start < 0 or end < 0 or end < start:
        raise ValueError(f"{index_file} に自動生成マーカーがありません。")

    line_start = source.rfind("\n", 0, start) + 1
    indent = source[line_start:start]
    block_lines = [f"{indent}{START_MARKER}"]
    for entry in entries:
        block_lines.extend(render_entry(entry, indent + "  "))
    block_lines.append(f"{indent}{END_MARKER}")
    block = "\n".join(block_lines)
    end += len(END_MARKER)
    return source[:line_start] + block + source[end:]


def replace_named_block(source: str, start_marker: str, end_marker: str, lines: list[str]) -> str:
    start = source.find(start_marker)
    end = source.find(end_marker)
    if start < 0 or end < 0 or end < start:
        raise ValueError(f"自動生成マーカー {start_marker} / {end_marker} がありません。")
    line_start = source.rfind("\n", 0, start) + 1
    indent = source[line_start:start]
    block = [f"{indent}{start_marker}"]
    block.extend(f"{indent}{line}" if line else "" for line in lines)
    block.append(f"{indent}{end_marker}")
    end += len(end_marker)
    return source[:line_start] + "\n".join(block) + source[end:]


def render_article_meta(entry: Entry) -> list[str]:
    lines = ['<div class="article-meta">']
    if entry.published:
        lines.append(
            f'  <time datetime="{entry.published.isoformat()}">{format_date(entry.published)}</time>'
        )
    if entry.series:
        series = html.escape(entry.series)
        series_query = quote(entry.series, safe="")
        order = f"・第{entry.series_order}回" if entry.series_order else ""
        lines.append(
            f'  <a class="series-badge" href="../index.html?series={series_query}">{series}{order}</a>'
        )
    if entry.tags:
        lines.append('  <ul class="tag-list" aria-label="タグ">')
        for tag in entry.tags:
            escaped_tag = html.escape(tag)
            tag_query = quote(tag, safe="")
            lines.append(
                f'    <li><a href="../index.html?tag={tag_query}">#{escaped_tag}</a></li>'
            )
        lines.append("  </ul>")
    lines.append("</div>")
    return lines


def render_series(entry: Entry, entries: list[Entry]) -> list[str]:
    if not entry.series:
        return []
    members = [candidate for candidate in entries if candidate.series == entry.series]
    members.sort(key=lambda candidate: (
        candidate.series_order if candidate.series_order is not None else sys.maxsize,
        candidate.published or date.max,
        candidate.title.casefold(),
    ))
    lines = [
        '<section class="blog-sidebar__panel blog-series" aria-labelledby="series-heading">',
        f'  <h2 id="series-heading">{html.escape(entry.series)}</h2>',
        '  <ol>',
    ]
    for member in members:
        order = f"第{member.series_order}回" if member.series_order else "番外編"
        label = f"{order}：{html.escape(member.title)}"
        if member.directory == entry.directory:
            lines.append(f'    <li><span aria-current="page">{label}</span></li>')
        else:
            lines.append(f'    <li><a href="../{html.escape(member.href, quote=True)}">{label}</a></li>')
    lines.extend(["  </ol>", "</section>"])
    return lines


def render_recent(entry: Entry, entries: list[Entry], limit: int = 5) -> list[str]:
    recent = [candidate for candidate in entries if candidate.directory != entry.directory][:limit]
    if not recent:
        return []
    lines = [
        '<section class="blog-sidebar__panel blog-recent" aria-labelledby="recent-heading">',
        '  <h2 id="recent-heading">新着記事</h2>',
        '  <ul>',
    ]
    for candidate in recent:
        lines.append(
            f'    <li><a href="../{html.escape(candidate.href, quote=True)}">'
            f'{html.escape(candidate.title)}</a></li>'
        )
    lines.extend(["  </ul>", "</section>"])
    return lines


def render_blog_page(entry: Entry, entries: list[Entry]) -> str:
    source = entry.markdown_page
    if source is None:
        source = (entry.directory / "index.html").read_text(encoding="utf-8")
    source = replace_named_block(
        source, ARTICLE_META_START, ARTICLE_META_END, render_article_meta(entry)
    )
    source = replace_named_block(source, SERIES_START, SERIES_END, render_series(entry, entries))
    return replace_named_block(source, RECENT_START, RECENT_END, render_recent(entry, entries))


def is_generated_article(path: Path) -> bool:
    with path.open(encoding="utf-8") as stream:
        return (
            stream.readline().strip() == "<!doctype html>"
            and stream.readline().strip() == GENERATED_NOTICE
        )


def collect_entries(section: str) -> tuple[list[Entry], list[Path]]:
    entries = []
    stale_articles = []
    for directory in (ROOT / section).iterdir():
        if not directory.is_dir() or directory.name.startswith(".") or directory.name == "assets":
            continue
        page = directory / "index.html"
        if section == "blog" and (directory / "index.md").is_file():
            entries.append(read_entry(directory, section))
        elif page.is_file():
            if section == "blog" and is_generated_article(page):
                stale_articles.append(page)
            else:
                entries.append(read_entry(directory, section))
    entries.sort(key=lambda entry: entry.title.casefold())
    entries.sort(key=lambda entry: entry.published or date.min, reverse=True)
    return entries, stale_articles


def sync_file(path: Path, generated: str, check: bool) -> bool:
    current = path.read_text(encoding="utf-8") if path.exists() else None
    if generated == current:
        print(f"変更なし: {path.relative_to(ROOT)}")
        return False
    if check:
        print(f"要更新: {path.relative_to(ROOT)}")
        return True
    path.write_text(generated, encoding="utf-8")
    print(f"更新: {path.relative_to(ROOT)}")
    return True


def update_section(section: str, check: bool) -> bool:
    entries, stale_articles = collect_entries(section)
    index_file = ROOT / section / "index.html"
    outputs = [(index_file, replace_generated_block(index_file, entries))]
    if section == "blog":
        for entry in entries:
            outputs.append((entry.directory / "index.html", render_blog_page(entry, entries)))
    results = [sync_file(path, generated, check) for path, generated in outputs]
    for path in stale_articles:
        if check:
            print(f"要削除: {path.relative_to(ROOT)}")
        else:
            path.unlink()
            print(f"削除: {path.relative_to(ROOT)}")
    return any(results) or bool(stale_articles)


def list_blog_metadata() -> None:
    entries, _ = collect_entries("blog")
    tags = Counter(tag for entry in entries for tag in entry.tags)
    series = Counter(entry.series for entry in entries if entry.series)

    print("タグ:")
    if tags:
        for name, count in sorted(tags.items(), key=lambda item: item[0].casefold()):
            print(f"- {name} ({count}件)")
    else:
        print("- なし")

    print("\nシリーズ:")
    if series:
        for name, count in sorted(series.items(), key=lambda item: item[0].casefold()):
            print(f"- {name} ({count}件)")
    else:
        print("- なし")


def main() -> int:
    argument_parser = argparse.ArgumentParser(description=__doc__)
    argument_parser.add_argument(
        "--section",
        choices=("all", "slides", "blog"),
        default="all",
        help="更新対象（既定: all）",
    )
    argument_parser.add_argument(
        "--check",
        action="store_true",
        help="ファイルを書き換えず、生成結果が古ければ終了コード1を返す",
    )
    argument_parser.add_argument(
        "--list-metadata",
        action="store_true",
        help="ブログで使用中のタグとシリーズを件数付きで表示する",
    )
    args = argument_parser.parse_args()
    if args.list_metadata:
        list_blog_metadata()
        return 0
    sections = ("slides", "blog") if args.section == "all" else (args.section,)
    results = [update_section(section, args.check) for section in sections]
    changed = any(results)
    return 1 if args.check and changed else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ValueError as error:
        print(f"エラー: {error}", file=sys.stderr)
        raise SystemExit(1)
