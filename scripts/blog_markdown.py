"""ブログ用の基本的なMarkdownを、公開用のHTMLへ変換する。"""

from __future__ import annotations

import html
import re
from datetime import date
from pathlib import Path
from string import Template
from urllib.parse import urlsplit

GENERATED_NOTICE = "<!-- Generated from index.md by scripts/update_indexes.py -->"
TEMPLATE = Path(__file__).with_name("blog_article.html")
METADATA_NAMES = ("description", "date", "keywords", "series", "series-order")
INLINE = re.compile(
    r"(?P<escape>\\[!-/:-@\[-`{-~])"
    r"|(?P<code_marker>`+)(?P<code>.+?)(?<!`)(?P=code_marker)(?!`)"
    r"|(?P<image>!)?\[(?P<label>[^\[\]\n]*)\]\((?P<url><[^<>\n]+>|[^\s()<>]+)\)"
    r"|(?P<strong_marker>\*\*|__)(?P<strong>\S(?:.*?\S)?)(?P=strong_marker)"
    r"|(?P<em_marker>\*|(?<!\w)_)(?P<em>\S(?:.*?\S)?)(?P=em_marker)"
)
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
HEADING = re.compile(r" {0,3}(#{1,6})[ \t]+(.+)")
RULE = re.compile(r" {0,3}(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,})")
QUOTE = re.compile(r" {0,3}>[ \t]?(.*)")
LIST_ITEM = re.compile(r" {0,3}(?P<marker>[-+*]|[0-9]{1,9}[.)])[ \t]+(?P<text>.*)")


def render_inline(text: str, *, allow_links: bool = True) -> str:
    parts = []
    position = 0
    for match in INLINE.finditer(text):
        parts.append(html.escape(text[position:match.start()]))
        position = match.end()
        if match["escape"]:
            parts.append(html.escape(match["escape"][1:]))
        elif match["code"] is not None:
            parts.append(f'<code>{html.escape(match["code"])}</code>')
        elif match["url"]:
            url = match["url"].removeprefix("<").removesuffix(">").strip()
            try:
                scheme = urlsplit(url).scheme
            except ValueError:
                scheme = None
            schemes = ("", "http", "https") if match["image"] else ("", "http", "https", "mailto")
            if (
                not url
                or not allow_links
                or scheme not in schemes
                or re.search(r"[\\\x00-\x1f\x7f]", url)
            ):
                parts.append(html.escape(match[0]))
            elif match["image"]:
                parts.append(
                    f'<img src="{html.escape(url)}" alt="{html.escape(match["label"])}" loading="lazy">'
                )
            else:
                label = render_inline(match["label"], allow_links=False)
                parts.append(f'<a href="{html.escape(url)}">{label}</a>')
        elif match["strong"]:
            parts.append(f'<strong>{render_inline(match["strong"], allow_links=allow_links)}</strong>')
        else:
            parts.append(f'<em>{render_inline(match["em"], allow_links=allow_links)}</em>')
    parts.append(html.escape(text[position:]))
    return "".join(parts)


def render_blocks(lines: list[str]) -> str:
    output = []
    paragraph = []

    def flush_paragraph() -> None:
        if paragraph:
            output.append(f'<p>{render_inline(" ".join(paragraph))}</p>')
            paragraph.clear()

    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        if not line.strip():
            flush_paragraph()
        elif opening := FENCE.fullmatch(line):
            flush_paragraph()
            fence = opening[1]
            closing = re.compile(rf" {{0,3}}{fence[0]}{{{len(fence)},}}[ \t]*")
            code = []
            while index < len(lines) and not closing.fullmatch(lines[index]):
                code.append(lines[index])
                index += 1
            if index < len(lines):
                index += 1
            language = opening[2].strip().split(maxsplit=1)
            code_class = (
                f' class="language-{language[0]}"'
                if language and re.fullmatch(r"[a-zA-Z0-9_+.-]+", language[0])
                else ""
            )
            code_text = html.escape("\n".join(code) + ("\n" if code else ""))
            output.append(f"<pre><code{code_class}>{code_text}</code></pre>")
        elif heading := HEADING.fullmatch(line):
            flush_paragraph()
            level = len(heading[1])
            title = re.sub(r"[ \t]+#+[ \t]*$", "", heading[2]).strip()
            output.append(f"<h{level}>{render_inline(title)}</h{level}>")
        elif RULE.fullmatch(line):
            flush_paragraph()
            output.append("<hr>")
        elif quote := QUOTE.fullmatch(line):
            flush_paragraph()
            quoted_lines = [quote[1]]
            while index < len(lines) and (quote := QUOTE.fullmatch(lines[index])):
                quoted_lines.append(quote[1])
                index += 1
            output.append(f"<blockquote>\n{render_blocks(quoted_lines)}\n</blockquote>")
        elif item := LIST_ITEM.fullmatch(line):
            flush_paragraph()
            marker = item["marker"]
            ordered = marker[0].isdigit()
            tag = "ol" if ordered else "ul"
            start = int(marker[:-1]) if ordered else 1
            start_attribute = f' start="{start}"' if start != 1 else ""
            output.append(f"<{tag}{start_attribute}>")
            output.append(f'<li>{render_inline(item["text"])}</li>')
            while index < len(lines) and not RULE.fullmatch(lines[index]):
                next_item = LIST_ITEM.fullmatch(lines[index])
                if not next_item or next_item["marker"][0].isdigit() != ordered:
                    break
                output.append(f'<li>{render_inline(next_item["text"])}</li>')
                index += 1
            output.append(f"</{tag}>")
        else:
            paragraph.append(line.strip())
    flush_paragraph()
    return "\n".join(output)


def render_markdown_page(source: Path) -> str:
    lines = source.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError(f"{source} の先頭に --- で囲んだメタデータを指定してください。")
    end = lines.index("---", 1)
    metadata = {}
    for line_number, line in enumerate(lines[1:end], start=2):
        if not line.strip():
            continue
        key, separator, value = line.partition(":")
        key = key.strip()
        if not separator or key not in METADATA_NAMES or key in metadata:
            raise ValueError(f"{source}:{line_number} のメタデータ項目が不明、重複、または書式不正です。")
        metadata[key] = value.strip()
    for name in ("description", "date"):
        if not metadata.get(name):
            raise ValueError(f"{source} のメタデータに {name} を指定してください。")
    try:
        if date.fromisoformat(metadata["date"]).isoformat() != metadata["date"]:
            raise ValueError
    except ValueError:
        raise ValueError(f"{source} の date を YYYY-MM-DD 形式で指定してください。") from None
    series_order = metadata.get("series-order", "")
    if bool(metadata.get("series")) != bool(series_order) or (
        series_order and not re.fullmatch(r"[1-9][0-9]*", series_order)
    ):
        raise ValueError(
            f"{source} の series と series-order は、シリーズ名と1以上の整数をセットで指定してください。"
        )

    metadata_html = "\n".join(
        f'  <meta name="{name}" content="{html.escape(metadata[name])}">'
        for name in METADATA_NAMES if metadata.get(name)
    )
    stylesheet = ""
    if source.with_name("style.css").is_file():
        stylesheet = '  <link rel="stylesheet" href="style.css">\n'
    template = Template(TEMPLATE.read_text(encoding="utf-8"))
    return template.substitute(
        generated_notice=GENERATED_NOTICE,
        title=html.escape(source.parent.name),
        description=html.escape(metadata["description"]),
        metadata=metadata_html,
        stylesheet=stylesheet,
        article_body=render_blocks(lines[end + 1:]),
    )
