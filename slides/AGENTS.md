# スライド作成の指示

## 作成手順

1. `slides/このプロジェクトについて/` を、表示したいタイトルと同じ名前の新しいディレクトリへコピーする。
2. `index.html` の `title`、`meta description`、`meta date`、本文を更新する。日付は `YYYY-MM-DD` にする。
3. 各ページを `section[data-slide]` とし、連番の `id`、重複しない見出しID、`aria-labelledby` を付ける。移動後のフォーカス用に見出しの `tabindex="-1"` を残す。
4. サイト共通のヘッダーとフッターは置かない。16:9のデッキと、`data-slide-footer` を持つスライド内フッターを維持する。一覧リンク・ページ送り・全画面ボタンは共通JSが生成する。
5. 1ページの内容はスクロールなしで枠内に収める。要素間の余白には既存のflex/gridの `gap` を使う。
6. `python3 scripts/update_indexes.py --section slides` を実行する。

## 画像の挿入

個別スライドの画像は、そのスライドディレクトリ内の `images/` に置く。`landscape` または `portrait` と、`small`、`medium`、`large` のサイズを組み合わせる。

```html
<figure class="content-image content-image--landscape content-image--medium">
  <img src="images/example.webp" alt="画像の内容">
  <figcaption>必要な場合だけ付ける説明</figcaption>
</figure>
```

- 横長：`content-image--landscape`
- 縦長：`content-image--portrait`
- 小・中・大：`content-image--small`、`content-image--medium`、`content-image--large`
- `figcaption` が不要なら省略する。
- スライドでは画像を含めて1ページの枠内に収める。収まらない場合はサイズを下げるか、別のスライドへ分ける。

## 任意のフッター情報

フッター要素の属性で指定する。不要な属性は省略する。

```html
<footer
  class="slide-footer"
  data-slide-footer
  data-index-href="../index.html"
  data-event="イベント名"
  data-date="2026-09-20"
  data-affiliation-logo="画像への相対パス"
  data-affiliation-name="所属名"
></footer>
```

所属ロゴを指定するときは、代替テキスト用の `data-affiliation-name` も指定する。

## 確認基準

利用できるブラウザツールで次を確認する。ブラウザを操作できない場合は、HTML構造・参照先・ローカルHTTPサーバーの応答を確認し、表示とキー操作が未確認であることを作業結果に明記する。

- 前後ボタン、左右矢印、Home / End、F / Esc、URLハッシュが動作する。
- 先頭と末尾で該当ボタンが無効になる。
- 通常表示と全画面表示で16:9を維持し、内容がはみ出さない。
