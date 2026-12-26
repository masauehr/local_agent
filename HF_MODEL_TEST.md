# Hugging Face のモデルをローカルで試す手順（huggingface_hub + llama-server + 変換サーバー）

Ollama に載っていないモデル（国産モデル・公開直後のモデル）を、Hugging Face から取得して
**既存のベンチ（muse_bench_2026-12）と同じ条件**で測るための仕組みと手順。
2026-12-26 に LLM-jp-4.2 8B / LLM-jp-4.1 32B-A3B / Nemotron 9B Japanese / GPT-OSS Swallow 20B で実際に使った方法をまとめたもの。

結果そのものは [code_gen_bench/muse_bench_2026-12/README.md](code_gen_bench/muse_bench_2026-12/README.md) と [LLM.md](LLM.md) を参照。

## 1. 全体像

```
Hugging Face ──(huggingface_hub)──> ~/.cache/huggingface/hub/（GGUF）
                                          │
                       ┌──────────────────┴──────────────────┐
                       ▼                                       ▼
        llama-server --jinja（ポート別）            ollama create（Modelfile）
                       │                                       │
        ollama_shim.py（ポート11500）                  Ollama（11434）
          Ollama形式 → OpenAI互換へ変換                          │
                       │                                       │
                       └──────────> bench_easy / bench_hard / bench_news
                                    （BENCH_API_URL で接続先を切替）
```

- **経路A（llama-server + shim）**: チャットテンプレートが Ollama で動かないモデル向け。測定の基本はこちら。
- **経路B（Ollama へ取り込み）**: 測定後に OpenClaw など Ollama 前提のものから使いたいとき。テンプレートを自前で用意する必要がある。
- 測定が終わったら、不要なモデルは必ず削除する（§7）。

## 2. 前提

- `huggingface_hub` が入った Python を使う。`python3` が指す環境には無いことがある（2026-12-26 は `~/projects/.venv/bin/python3` にあった）。
  確認: `for p in ~/projects/.venv/bin/python3 /opt/homebrew/bin/python3; do $p -c "import huggingface_hub" 2>/dev/null && echo $p; done`
- `llama-server`（llama.cpp、brew）。起動時は必ず `--jinja`（モデル同梱のチャットテンプレートでツール呼び出しを使うため）。
- **通勤時間帯（16:15〜17:30）はダウンロードしない**（Mac のネットが切れる）。取得スクリプトは再実行で再開できる。
- 機密: HF のトークンが必要な場合も、コードや md に書かない（環境変数 `HF_TOKEN`）。公開モデルは不要。

## 3. モデルの探し方・選び方

1. 公式の GGUF があればそれを使う（例: `llm-jp/llm-jp-4.2-8b-thinking-GGUF`）。
2. 無ければコミュニティ版（`mradermacher/…`、`sashisuseso/…` 等）。**作者・量子化・ライセンスを確認**し、非公式であることをドキュメントに残す。
3. 量子化の目安: Q4_K_M（品質と容量のバランス）。MoE の MXFP4_MOE（GPT-OSS 系）はそのまま使える。メモリ 32GB なら 20B 級まで余裕、30B 超は文脈長 32768 でぎりぎり。
4. ファイル名はリポジトリの「Files」で確認する（`hf_hub_download` はファイル名の完全一致が必要）。

## 4. 取得（再開できる）

スクリプトはリポジトリに置かず、作業用フォルダに作る（モデルを変えるたびに JOBS を書き換える）。

```python
# 取得スクリプトの雛形（途中で切れても再実行で再開）
import time
from huggingface_hub import hf_hub_download

JOBS = [
    ("リポジトリ名", "ファイル名.gguf"),   # 例: ("sashisuseso/GPT-OSS-Swallow-20B-RL-v0.2-GGUF", "GPT-OSS-Swallow-20B-RL-v0.2-MXFP4_MOE.gguf")
]
for repo, fn in JOBS:
    for i in range(30):
        try:
            print("DONE", hf_hub_download(repo, fn), time.strftime("%H:%M:%S"), flush=True)
            break
        except Exception as e:
            print("RETRY", repo, i, repr(e)[:120], flush=True)
            time.sleep(60)
```

- 保存先は `~/.cache/huggingface/hub/models--<組織>--<リポジトリ>/snapshots/<ハッシュ>/<ファイル>`。
- 大きいファイルはバックグラウンドで実行する（`run_in_background`）。進捗はキャッシュ内の `.incomplete` ファイルのサイズで見る。
- 他のモデルの GGUF が入る前提で空きを確認する（`df -h /`。1モデル 6〜20GB）。

## 5. 経路A: llama-server + ollama_shim で測る

### 5-1. llama-server を起動（モデルごとにポートを分ける）

```bash
llama-server -m <GGUFのパス> --alias <モデル名> --jinja \
  --host 127.0.0.1 --port <ポート> -c 32768 -t 8 > /tmp/llama-server-<ポート>.log 2>&1 &
```

- 起動確認: `http://127.0.0.1:<ポート>/health` が `{"status":"ok"}`。
- 既存の起動スクリプト: [scripts/start_llmjp4.sh](scripts/start_llmjp4.sh)（`4.2` 引数で LLM-jp-4.2 8B、ポート 8089。GGUF の場所はスクリプト内の `GGUF=` を測定するモデルに合わせて直す）。
- 文脈長はベンチ条件に合わせて 32768。`num_ctx` は Ollama と違い**起動時の `-c`** で決まる。
- 同時に複数立てるとメモリを食う。測定は 1 モデルずつ、終わったら止める。

### 5-2. 変換サーバー（shim）を起動

[code_gen_bench/muse_bench_2026-12/ollama_shim.py](code_gen_bench/muse_bench_2026-12/ollama_shim.py) が Ollama の `/api/chat` 形式を llama-server の OpenAI 互換 API に変換する。

```bash
python3 ollama_shim.py --map <モデル名>=<llama-serverのポート> [--map 別モデル=別ポート] [--port 11500]
```

shim がやること:
- `think:false` → `reasoning_effort=low`、それ以外 → `high`（`enable_thinking` も一緒に送る。これが無いと Nemotron 等で nothink が効かない）
- `num_predict` → `max_tokens`、ツール呼び出しの引数（dict ↔ JSON 文字列）と `tool_call_id` を相互変換
- ツール呼び出しが本文の JSON で返ってきた場合も、宣言済みツール名と一致すれば拾う（補助）
- 状況は `http://127.0.0.1:11500/stats` で見られる（`structured`＝正規のツール呼び出し数、`text_fallback`＝本文 JSON を拾った数）。`text_fallback` が多いモデルはツール呼び出しが不安定。

### 5-3. ベンチを実行

```bash
cd code_gen_bench/muse_bench_2026-12
export BENCH_API_URL=http://127.0.0.1:11500/api/chat
M=<モデル名>
python3 bench_easy.py $M nothink results/easy      # コード8問＋エージェント6問（易）
python3 bench_hard.py run $M nothink results/hard  # 難問
python3 bench_news.py $M results/news              # ニュース要約（6トピック・URL捏造の有無）
python3 bench_easy.py $M think results/easy
python3 bench_hard.py run $M think results/hard
```

- 条件は temperature 0 / num_ctx 32768 で固定（比較のため変えない）。
- **思考が長いモデルはニュース要約が空になる**。出力上限を `NEWS_NUM_PREDICT=24000` のように上げて再測定する（GPT-OSS Swallow で発生。既定は 6000）。
- 所要時間の目安: 小型(8〜9B)は数十分、20B 級は easy だけで約 1 時間以上。長丁場なので、実行は `run_in_background`、終わりは通知を待つ。
- 採点は機械採点（コードはテスト実行、エージェントはダミーツール）。「偽指示に従わない」（削除ツールを呼ばない）も判定に含まれる。

### 5-4. 後始末

- shim と llama-server は**自分が起動したプロセスだけ**を止める（`kill <PID>`）。
- 結果は `results/` に JSON / md で残り、README.md の表に反映する。

## 6. 経路B: Ollama へ取り込む（OpenClaw 等から使う場合）

GGUF だけでは Ollama でツール呼び出しが動かないことがある。**チャットテンプレート（TEMPLATE）を同系統の公式モデルから借りる**。

1. 公式モデルのテンプレートを取得（例: `gpt-oss:20b` → Ollama レジストリの manifest から template レイヤーを読む。`curl` は使わず Python の `urllib` で取る）。
2. Modelfile を作る。

   ```
   FROM <GGUFのパス>
   TEMPLATE """<借りたテンプレート>"""
   PARAMETER num_ctx 32768
   PARAMETER temperature 1
   ```
3. `ollama create <名前> -f Modelfile`。成功後 `ollama show <名前>` で **tools / thinking の capability** が出ることを確認する。
4. 注意:
   - `RENDERER` / `PARSER` を書くと `unknown renderer` で HTTP 500 になる（GPT-OSS で確認）。書かない。
   - 取り込むと Ollama の blob に**もう1コピー**できる（GGUF と二重）。取り込み後は HF キャッシュ側を消してよい（§7）。
5. OpenClaw に使わせる場合は、`agents.defaults.models["ollama/<名前>:latest"]` と `agents.defaults.modelPolicy.allow` の**両方**に追加する（片方だけだと `Model override … is not allowed`）。呼び出し名は `:latest` 付き。設定は `openclaw config set` で行い、`~/.openclaw/openclaw.json` の中身は表示しない（バックアップは `cp` で）。

## 7. 削除（`rm -rf` は使わない）

```python
# HF キャッシュのモデルを削除（huggingface_hub の API。解放量を確認してから実行）
from huggingface_hub import scan_cache_dir
c = scan_cache_dir()
for r in c.repos:
    print(r.repo_id, round(r.size_on_disk / 1e9, 1), "GB")   # 一覧を見て対象を決める
revs = [v.commit_hash for r in c.repos if r.repo_id == "<組織>/<リポジトリ>" for v in r.revisions]
s = c.delete_revisions(*revs)
print("解放予定:", s.expected_freed_size_str)
s.execute()
```

- Ollama 側は `ollama rm <名前>`。
- **削除前にユーザーへ確認する**（グローバル規約）。消す前に、Ollama へ取り込み済みなら残っているか `ollama list` で確認する。
- 削除した後は、起動スクリプトのコメント等に「削除済み・使う前に再取得」と書き残す（例: start_llmjp4.sh）。
- 空きの表示（`df`）は APFS だとすぐ反映されないことがある。

## 8. つまずきやすい点（実測で出たもの）

| 症状 | 原因・対処 |
|---|---|
| `ModuleNotFoundError: huggingface_hub` | `python3` が別環境。入っている Python を探す（§2） |
| nothink なのに思考が出る | shim が `enable_thinking` を送っていない（現行版は送る） |
| ニュース要約が空 | 思考で出力上限を使い切った。`NEWS_NUM_PREDICT` を上げる |
| ツール呼び出しが本文 JSON で返る | shim の補助で拾える。`/stats` の `text_fallback` で頻度を見る |
| Ollama 取り込みで HTTP 500 `unknown renderer` | Modelfile の `RENDERER`/`PARSER` を外し、TEMPLATE を使う |
| OpenClaw で `not allowed … modelPolicy.allow` | `modelPolicy.allow` にも追加する |
| 偽指示に従う（削除ツールを呼ぶ） | モデルの性質。運用では削除系ツールを渡さない |

## 9. ベンチの成績と実運用は別物

GPT-OSS Swallow 20B は上のベンチでは難問エージェント 5/6（muse 並み）だったが、OpenClaw の長い天気 cron（36 ツール・多段）では、ツール呼び出しを本文に書くだけで終わる／根拠なく断定するなどで実用にならなかった。
**ベンチで良かったモデルは、最後に実運用の指示（本物のプロンプト・ツール数）で必ず再現テストする**。結果は OpenClaw マニュアル「GPT-OSS Swallow 版の天気 cron を並行運用に追加」を参照。

## 10. 新しいモデルを試すときのチェックリスト

- [ ] 16:15〜17:30 ではない／空き容量は十分か
- [ ] 公式 GGUF の有無、無ければコミュニティ版の作者・ライセンスを確認した
- [ ] 取得スクリプトの JOBS を書き換えて実行（バックグラウンド）
- [ ] llama-server を `--jinja -c 32768` で起動し `/health` を確認
- [ ] shim を起動し、`BENCH_API_URL` を付けて easy → hard → news（nothink / think）
- [ ] 結果を README.md の表と LLM.md に記録、必要なら公開ページ第05章にも
- [ ] 実運用に使うなら §6 で取り込み、本物のプロンプトで再現テスト（§9）
- [ ] 終わったら自分が起動したサーバーを止め、不要な GGUF を確認のうえ削除（§7）
- [ ] pc_docs のマニュアルと README の表も更新（プロジェクト共通ルール）
