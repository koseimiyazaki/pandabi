# Panda BI

授業（兵庫大学 データ可視化）で使う、ブラウザで動くデータ可視化の道具。Tableau に似た操作で、表の項目を列・行・マークに置いてグラフを描く。パンダが手順を案内するチュートリアルと、AI に頼むときのプロンプト文の表示がある。

公開先（どれも Artifact。このリポジトリから組み立てて公開する）：

| 名前 | 中身 | URL |
|---|---|---|
| main | Panda BI（本体） | https://claude.ai/artifact/T8JngcuKPMTnfCojz8EKGJ |
| ex | Panda BI データ活用演習 | https://claude.ai/artifact/DBELwoCApL1Nex6vVBoWpz |
| sr | Panda BI 企業研究：サンリオ | https://claude.ai/artifact/SAKdcA1ZRPfiEH8Eiq1y58 |

**作業の決まりは `CLAUDE.md`。** 引き継ぎは `docs/handoff.md`。教案チャット向けの説明は `docs/kyoan.md`。

## 置き場所

```
pandabi/            本体の中身（公開するものそのまま）
  index.html        アプリ全体（1ファイル）
  data/             sample.json（表）・lessons.json（チュートリアル）・japan.json・muni.json（地図の形）
  img/              パンダの顔、案内の絵
variants/
  artifacts.json    公開先（slug・題名）
  ex.json, sr.json  派生版で index.html に当てる置き換え（理由つき）
  ex/data, sr/data  派生版で差し替えるデータ
tools/
  build.py          dist/main・dist/ex・dist/sr を組み立てる
  compare_live.py   公開中の Artifact（list_files の結果）と dist/ を照合する
  test_all.sh       すべての確認
work/
  lessons.py        チュートリアルを作る（教案の内容を書き下し、解説の数字をデータと照合する）
  lessons.live-1204.json   モジュール4の本文（教案チャットが直した版。lessons.py が読み込む）
  test*.py, t*.py   画面操作での確認（Playwright と Chrome）
hist/               これまでの変更スクリプト（書き方の見本）
requests/           教案チャットからの依頼
docs/               引き継ぎ・説明
```

## よく使うコマンド（リポジトリの一番上で）

```
python3 -I work/lessons.py          # lessons.json を作り直す
python3 -I tools/build.py --sha     # 組み立てて、sha256 を表示
python3 -I tools/compare_live.py ex live-ex.json   # 公開中と照合
bash tools/test_all.sh              # すべての確認（10分ほど）
```

テストは Chrome（/usr/bin/google-chrome）と Playwright を使う。cdnjs への通信は止めて走らせる（Excel・CSV の読み込みはテストしていない）。

## 出典

- 都道府県の形：@svg-maps/japan（CC BY 4.0）
- デフォルメ日本地図：chizutodesign「デフォルメ日本地図」（CC0 1.0）
- 各表の出典は、sample.json の各表の source・url に書いてある
