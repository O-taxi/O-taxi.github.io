---
description: マークダウンで書いた記事のテスト
date: 2026-11-27
keywords: GitHub Pages, ブログ, markdown
series: 
series-order:
---


テスト
===

## 装飾
*斜体*、**太字**、***太字斜体***  
~~打消し~~  
[リンク](https://o-taxi.github.io/index.html)

## リスト
- リスト
    - インデントリスト

1. 順序付き
    1. 順序付きインデント
    2. 順序付きインデント
2. テスト

- [ ] チェックリスト
- [x] チェック済み

## 画像
![画像テスト](./iamges/favicon.png)

## コード
- インラインコード: `ls -la`
- コードブロック
```python:test.py
import numpy as np
arr = np.array([1,2,3])
```

## 引用

> これは引用です  
> あああああああ

## 表
| 左揃え | 中央揃え | 右揃え |
|:------|:------:|------:|
| 左     | 中央     | 右     |
| 左揃え  | 中央揃え  | 右揃え  |

## mermaid
```mermaid
flowchart TD
    A[開始] --> B{条件を確認}
    B -->|はい| C[処理する]
    B -->|いいえ| D[終了]
    C --> D
```

## HTML
<div style="color: red;">
  これは<em>HTML</em>で書かれた<strong>赤文字</strong>です。
</div>