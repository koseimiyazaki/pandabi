# Panda BI リポジトリ：作業の決まり

このリポジトリにつないだチャットは、作業の前にこのファイルを読む。応答は日本語。末尾に問いかけを添えない。日本語の改行位置（句読点・語句の途中で折らない）に気を配る。

## 正はこのリポジトリ

- 公開中の3つの Artifact（本体・データ活用演習・サンリオ）は、このリポジトリから組み立てて公開する「出口」。**Artifact を直接直さない。**
- 公開先は `variants/artifacts.json`。どれも public なので、公開のたびに shared_live "public" と artifact_title を渡す。

## 分担：ファイルごとに書く人を一人にする

| 何を | 書くのは |
|---|---|
| `pandabi/`（index.html・data・img）、`variants/`、`tools/`、`work/`、`hist/` | **開発チャット**だけ |
| 教案（Artifact「教案（マクドナルド編）」） | **教案チャット**だけ |
| `requests/` に依頼を置く | 教案チャット（開発チャットが読んで取り込む） |

- 教案チャットは、Panda BI のファイルを直さない。チュートリアルの文面・発問・数値、データの追加や修正は、`requests/` に依頼として書く。書き方は `requests/README.md`。
- 例外：授業の直前の誤字だけは、教案チャットが Artifact を直接直してよい。直したら、その日のうちに `requests/` に「直接直した」と書く。開発チャットは、次の公開の前にそれをリポジトリへ取り込む（取り込まずに公開すると、その直しを消す）。

## 教案が正

- チュートリアル（`pandabi/data/lessons.json`）の文面・発問・数値は、教案に合わせる。
- 数値が教案とデータで食い違うときは、データに合わせ、食い違いを教案チャットへ返す（`requests/` の該当ファイルに書き足す）。教案は開発チャットが直さない。

## 開発チャットの手順

1. **始める前**：公開中の3つを `list_files` で読み、結果を保存して `tools/compare_live.py` で照合する（`python3 -I tools/build.py` のあと）。違いがあれば、誰かが Artifact を直接直している。その変更を取り込んでから作業する。
2. **依頼を読む**：`requests/` の未対応のものを確認する。
3. **直す**：
   - `pandabi/data/lessons.json` は手で直さない。`work/lessons.py` を直して `python3 -I work/lessons.py` で出力する（解説の数字をデータと照合し、合わなければ止まる）。
   - 本体の機能を変えたら、派生版にも入る（`tools/build.py` が同じ index.html から組み立てる）。派生版だけを変えたいときは `variants/<名前>.json` に置き換えを足す。範囲の指定があればそれに従う。
   - 原則、Tableau と実装を合わせる。計算フィールドは持たない（必要な指標はデータ側の列にする）。
4. **確かめる**：`bash tools/test_all.sh`（10分ほど。`quick` なら組み立てと lessons の照合だけ）。
5. **コミットして push**：何を・なぜ変えたかをコミットメッセージに書く。
6. **公開**：`python3 -I tools/build.py` → もう一度 `compare_live.py` で公開中が作業前と同じかを確かめる → 違うファイルだけを `publish_files`（mode patch、base_version、shared_live "public"、artifact_title）で送る → 公開後の `list_files` の sha256 が `dist/` と一致するかを確かめる。
7. **記録**：`docs/handoff.md` を更新する（公開中の版、入れたもの、残っていること）。

## 報告は正直に

確かめたことと確かめていないことを分けて書く。公開後のページそのもの、教室のPC、Chrome 以外のブラウザ、タッチの実機は、こちらでは確かめられない。
