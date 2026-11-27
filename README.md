# taXy

GitHub Pagesで公開する、個人用の入口ページ・スライド・ブログです。
公開するサイトはHTML・CSS・JavaScriptで構成し、一覧とMarkdown記事のHTMLはローカルで生成します。

## 主な機能

- 16:9表示、ページ送り、全画面表示に対応したスライド
- 目次、タグ、シリーズ、新着記事を備えたブログ
- 文字・日付・タグ・シリーズによる一覧の絞り込みとページング
- コンテンツのディレクトリから一覧を自動生成するPythonスクリプト
- サイト全体で共通するダークテーマ

## 構成

```text
.
├── index.html          # 入口ページ
├── assets/             # サイト全体のCSS・JavaScript・画像
├── slides/             # スライド一覧と各スライド
├── blog/               # ブログ一覧と各記事
└── scripts/            # 一覧生成スクリプト
```

スライドとブログのタイトルにはディレクトリ名を使用します。日本語や空白を含む名前も使用できます。
ブログはHTMLとMarkdownの両方で書けます。Markdown記事は `blog/記事タイトル/index.md` に置き、[uv](https://docs.astral.sh/uv/getting-started/installation/) を使って公開用HTMLと一覧を更新します。初回実行時に本文の変換に必要な `markdown-it-py` が取得されます。

```sh
uv run scripts/update_indexes.py
```

Markdownの書式は [ブログ作成の指示](blog/AGENTS.md#markdownで書く場合) を参照してください。

## ローカル確認

リポジトリのルートでHTTPサーバーを起動します。

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

ブラウザで http://127.0.0.1:8000/ を開いてください。

## Codex向けの指示

エージェント向けの作業手順は、対象に近い `AGENTS.md` に分けています。

- `AGENTS.md`：プロジェクト全体の管理
- `slides/AGENTS.md`：スライドの作成
- `blog/AGENTS.md`：ブログ記事の作成
