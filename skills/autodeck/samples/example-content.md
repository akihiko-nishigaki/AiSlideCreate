# サンプル: マークダウン/表形式コンテンツ例

## パイプ区切り (マークダウンテーブル)

| タイトル | 内容 | レイアウト | 備考 |
|---------|------|----------|------|
| AI副業の始め方 | 月30万を目指すロードマップ | cover | 表紙 |
| 本日のアジェンダ | ①基礎 ②選び方 ③実践 ④まとめ | agenda | 目次 |
| 成功する3つの戦略 | ①ターゲット選定 ②ツール活用 ③収益化 | cards-3col | 3カラム |
| Before/After | 従来:手作業3時間 vs AI:30分 | before-after | 対比 |
| 今すぐ無料相談 | 月30万を目指すあなたへ | cta-action | 締め |

このマークダウンテーブルをそのまま `content_parser.py` に渡せます。

## 使い方

```bash
# 表ファイルから直接デッキ生成
python scripts/generate_deck.py \
    --content-file samples/example-content.tsv \
    --reference samples/blue-info.jpg \
    --output-dir output/example/

# または マークダウンファイルから
python scripts/generate_deck.py \
    --content-file samples/example-content.md \
    --reference samples/blue-info.jpg \
    --output-dir output/example/
```
