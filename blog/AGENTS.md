# ブログ作成の指示

## 作成手順

1. `blog/GitHub Pagesでサイトを作る/` を、表示したいタイトルと同じ名前の新しいディレクトリへコピーする。
2. `index.html` の `title`、`h1`、導入文、`.article-body` を更新する。
3. 新しい記事には、次の必須メタデータを設定する。日付は `YYYY-MM-DD` にする。

```html
<meta name="description" content="一覧に表示する概要">
<meta name="date" content="2026-09-20">
```

4. `python3 scripts/update_indexes.py --list-metadata` で使用中のタグとシリーズを確認する。
5. タグやシリーズを使う場合だけ、該当する任意メタデータを追加する。

```html
<meta name="keywords" content="タグ1, タグ2">
<meta name="series" content="シリーズ名">
<meta name="series-order" content="1">
```

- `keywords` は任意のカンマ区切り。タグ名にはカンマを含めない。
- 同じ意味のタグやシリーズが既にある場合は、その表記を使う。新しい名前が必要か判断できない場合はユーザーに確認する。
- シリーズに含めない記事では、`series` と `series-order` を両方省略する。
- シリーズ記事では、`series` と1以上の整数の `series-order` を必ずセットで指定する。
- 一覧生成は `description` がない場合に導入文などを代用し、`date` がない場合も継続する。これは既存記事を壊さないための救済処理なので、新しい記事では両方を設定する。

6. 目次に載せる見出しは `.article-body` 内の `h2`・`h3` にする。
7. `AUTO-ARTICLE-META`、`AUTO-SERIES`、`AUTO-RECENT` の各コメントと、その外側のレイアウトを残す。
8. `python3 scripts/update_indexes.py --section blog` を実行する。

## 画像の挿入

記事専用の画像は、その記事ディレクトリ内の `images/` に置く。`landscape` または `portrait` と、`small`、`medium`、`large` のサイズを組み合わせる。

```html
<figure class="content-image content-image--landscape content-image--medium">
  <img src="images/example.webp" alt="画像の内容" loading="lazy">
  <figcaption>必要な場合だけ付ける説明</figcaption>
</figure>
```

- 横長：`content-image--landscape`
- 縦長：`content-image--portrait`
- 小・中・大：`content-image--small`、`content-image--medium`、`content-image--large`
- `figcaption` が不要なら省略する。
- 記事本文中の画像には、原則として `loading="lazy"` を指定する。

## 確認基準

利用できるブラウザツールで次を確認する。ブラウザを操作できない場合は、生成結果・HTML構造・参照先・ローカルHTTPサーバーの応答を確認し、表示と操作が未確認であることを作業結果に明記する。

- 一覧に日付・タグ・シリーズが表示され、各フィルターが動作する。
- 記事の目次、現在のシリーズ順、新着記事へのリンクが正しい。
- PCでは本文と追従サイドバー、狭い画面では1カラムと折りたたみ目次になる。
- ページ固有スタイルが必要な場合だけ個別の `style.css` に追加する。
