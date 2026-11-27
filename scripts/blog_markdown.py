"""ブログのMarkdown記事から公開用のHTMLを生成する。"""

from __future__ import annotations

import html
import re
from datetime import date
from pathlib import Path
from string import Template

from markdown_it import MarkdownIt
from markdown_it.renderer import RendererHTML

GENERATED_NOTICE = "<!-- Generated from index.md by scripts/update_indexes.py -->"
TEMPLATE = Path(__file__).with_name("blog_article.html")
METADATA_NAMES = ("description", "date", "keywords", "series", "series-order")
INLINE_HTML = re.compile(r"</?(?:em|strong|b|i|del|s|mark|sub|sup|kbd|code)>|<br\s*/?>")
DIV_HTML = re.compile(
    r"""<div(?: +style=(["']) *color: *([a-zA-Z]+|#[0-9a-fA-F]{3,8}) *;? *\1)?> *\n"""
    r"([\s\S]*?)^ *</div> *$",
    re.MULTILINE,
)


class BlogRenderer(RendererHTML):
    def fence(self, tokens, idx, options, env):
        token = tokens[idx]
        info = token.info.strip().split(maxsplit=1)
        language, _, filename = info[0].partition(":") if info else ("", "", "")
        if not re.fullmatch(r"[a-zA-Z0-9_+.-]+", language):
            return f"<pre><code>{html.escape(token.content)}</code></pre>\n"
        if language == "mermaid":
            env["has_mermaid"] = True
        code = f'<pre><code class="language-{language}">{html.escape(token.content)}</code></pre>'
        if filename:
            caption = html.escape(filename)
            return f'<figure class="markdown-code"><figcaption>{caption}</figcaption>{code}</figure>\n'
        return code + "\n"

    def image(self, tokens, idx, options, env):
        tokens[idx].attrSet("loading", "lazy")
        return super().image(tokens, idx, options, env)

    def list_item_open(self, tokens, idx, options, env):
        item = super().list_item_open(tokens, idx, options, env)
        return item.replace(
            '<input class="task-list-item-checkbox"',
            '<input class="task-list-item-checkbox" aria-label="タスク"',
            1,
        )

    def table_open(self, tokens, idx, options, env):
        wrapper = '<div class="markdown-table" role="region" aria-label="表" tabindex="0">'
        return wrapper + self.renderToken(tokens, idx, options, env)

    def table_close(self, tokens, idx, options, env):
        return self.renderToken(tokens, idx, options, env) + "</div>\n"

    def html_inline(self, tokens, idx, options, env):
        content = tokens[idx].content
        return content if INLINE_HTML.fullmatch(content) else html.escape(content)

    def html_block(self, tokens, idx, options, env):
        content = tokens[idx].content
        if div := DIV_HTML.fullmatch(content.strip()):
            style = f' style="color: {div[2]}"' if div[2] else ""
            body = MARKDOWN.renderInline(div[3], env)
            return f"<div{style}>{body}</div>\n"
        return html.escape(content)


MARKDOWN = MarkdownIt("gfm-like2", {"html": True}, renderer_cls=BlogRenderer)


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
    render_context = {}
    article_body = MARKDOWN.render("\n".join(lines[end + 1:]), render_context).rstrip("\n")
    mermaid_script = ""
    if render_context.get("has_mermaid"):
        mermaid_script = '  <script type="module" src="../assets/js/mermaid.js"></script>\n'
    template = Template(TEMPLATE.read_text(encoding="utf-8"))
    return template.substitute(
        generated_notice=GENERATED_NOTICE,
        title=html.escape(source.parent.name),
        description=html.escape(metadata["description"]),
        metadata=metadata_html,
        stylesheet=stylesheet,
        mermaid_script=mermaid_script,
        article_body=article_body,
    )
