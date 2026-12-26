# local_agent

ローカルLLM（Ollama / llama.cpp / mlx_lm）にスキルを与えて、タスク特化型AIエージェントを構築・実験するプロジェクト。

> Hugging Face のモデルを取得して同条件で測る手順は [HF_MODEL_TEST.md](HF_MODEL_TEST.md) を参照。
> 詳しい仕組み・実験結果・トラブルシューティングは [local-llm-agent.md](local-llm-agent.md) を参照。
> モデル実測比較（コード生成 × ツール呼び出し）の公開ページ:
> **<https://masauehr.github.io/local_agent/>**（「ローカルLLM実測比較」2026-08-26）

## プロジェクトの目的

**スキル**（タスク特化のMarkdownファイル）をシステムプロンプトとして渡すことで、ローカルLLMの回答品質・フォーマット・言語制御を向上させる仕組みを実験・改善する。

あわせて、ファイル操作・git操作を自然言語で実行できるエージェント機能も実装済み。

## ドキュメント

| ファイル | 内容 |
|---------|------|
| [CLAUDE.md](CLAUDE.md) | プロジェクト設定・技術スタック・MLXモデル解説 |
| [LLM.md](LLM.md) | ローカルLLM調査まとめ（Mac / Apple Silicon / 64GB向け） |
| [SLM.md](SLM.md) | 小サイズモデル実験記録（MacBook Air 8GB / Bonsai-8B等） |
| [local-llm-agent.md](local-llm-agent.md) | 詳細マニュアル・操作手順・トラブルシューティング |
| [公開ページ: ローカルLLM実測比較](https://masauehr.github.io/local_agent/) | 5機種のコード生成 × Claude Code経由ツール呼び出しを実測比較（2026-08-26）。**2026-12-23に第05章を追記**（muse-glimmer-1.5の追加検証）。再現用リポジトリは [code_gen_bench/](https://github.com/masauehr/local_agent/tree/main/code_gen_bench) |
| [code_gen_bench/muse_bench_2026-12/](code_gen_bench/muse_bench_2026-12/README.md) | muse-glimmer-1.5 追加検証（2026-12-23）: コード生成・エージェント（易/難）・ニュース作成・天気図VLMを、思考なし/あり2レーンで比較。再現スクリプトと生の結果つき。Ollama v0.40.25以上が必須 |
| [tmp_ornith-1.5_memo.md](tmp_ornith-1.5_memo.md) | 調査メモ: Ornith-1.5（自己足場構築型コーディングLLM）の系譜・エージェント連携方法（一時メモ、2026-08-26） |
| [apple_fm_cli_memo.md](apple_fm_cli_memo.md) | 調査メモ: macOS 27 `fm` CLI（Apple on-device Foundation Model）の仕様・知識精度・Ollama/Claude Code連携可否（2026-09-22） |

## ディレクトリ構成

```
local_agent/
├── scripts/
│    ├── agent.py             # インタラクティブエージェント（ツール呼び出し対応）
│    └── skill_loader.py      # スキルファイル読み込みユーティリティ
├── skills/                   # スキルファイル（LLMへの専門指示書）
│    ├── tech_writing_ja.md   # 技術文書作成スキル
│    ├── code_review.md       # コードレビュースキル
│    ├── debug_helper.md      # デバッグ支援スキル
│    ├── commit_message.md    # コミットメッセージ生成スキル
│    ├── regex_explainer.md   # 正規表現解説・生成スキル
│    ├── git_commit_push.md   # git全自動実行（status→add→commit→push）
│    ├── git_status.md        # git status専用（1ステップ）
│    ├── git_add.md           # git add . 専用（1ステップ）
│    ├── git_commit.md        # git commit 専用（1ステップ）
│    ├── git_push.md          # git push 専用（1ステップ）
│    ├── template.md          # 新規スキル作成テンプレート
│    └── README.md            # スキルの書き方ガイド
├── examples/
│    ├── basic_chat.py        # 基本チャットサンプル
│    ├── compare_skills.py    # スキルあり・なしの回答を比較
│    └── tool_use_test.py     # ツール呼び出し動作確認
├── setup/
│    └── install.sh           # 初回セットアップ
├── start.sh                 # Claude Code をローカルLLMで起動
├── CLAUDE.md                # プロジェクト設定・技術スタック
├── LLM.md                   # ローカルLLM調査まとめ（64GB Mac向け）
├── SLM.md                   # SLM実験記録（8GB Mac向け）
└── local-llm-agent.md       # 詳細マニュアル
```

## クイックスタート

### Claude Code をローカルLLMで起動（推奨）

```bash
ollama launch claude --model qwen3.6:35b-mlx
```

または `start.sh`（**推奨**。MCPをjmaのみに絞り込み・Agent/Artifact等の長文ツール説明を除外し、巨大コンテキストによるタイムアウトを防ぐ設定込み）:

```bash
./start.sh qwen3.6:35b-mlx
```

または手動設定:

```bash
export ANTHROPIC_BASE_URL=http://localhost:11434
export ANTHROPIC_API_KEY=ollama
claude --model qwen3.6:35b-mlx
```

> `start.sh` の詳細（`--strict-mcp-config` / `--tools` 絞り込みの理由）は [local-llm-agent.md](local-llm-agent.md) を参照。

### Python エージェント起動

```bash
cd ~/projects/local_agent
source .venv/bin/activate

# デフォルトモデルで起動
python3 scripts/agent.py

# スキルを指定して起動
python3 scripts/agent.py --skill tech_writing_ja

# エージェント一覧を確認
python3 scripts/agent.py --list-skills
```

## 対応モデル・バックエンド

### 64GB Mac 向け（推奨）

| モデル | バックエンド | ツール呼び出し | 日本語品質 |
|--------|------------|--------------|-----------|
| `qwen3.6:35b-mlx`（35B MoE / 3B活性） | Ollama MLX | ◎ 安定・**最新推奨** | ◎ |
| `gemma4:e2b`（31B Gemma系） | Ollama | ◎ 安定 | ◎ |
| `muse-glimmer-1.5`（32.5B・nvfp4・画像/思考対応。**2026-12-23 追加**。要 Ollama v0.40.25 以上） | Ollama MLX | ◎ 対応（曖昧な依頼で確認を返さない弱さあり） | ◎ |
| `muse-glimmer:30b-mlx`（32B Dense・nvfp4） | Ollama MLX | ◎ 対応 | ◎ |
| `muse-glimmer:30b`（28B Dense・GGUF Q4_K_M。**2026-12-23 に Ollama から削除**） | Ollama GGUF/llama.cpp | ◎ 対応 | ◎ |
| `qwen3.8:27b-mlx`（27.78B Dense） | Ollama MLX | ○ `system message`バグはv0.32.14で修正済み・Auto mode下では速度面で要注意 | 未評価 |
| `nemotron-3.5-lightning:30b-mlx`（30B MoE/3B活性。**2026-12-23 に Ollama から削除**） | Ollama MLX | ○ 互換性は良好だが5分タイムアウト頻発 | 未評価 |
| `qwen3.5:397b-cloud` | Ollama Cloud | △ | ○ |

> `muse-glimmer`系はDense構造（全パラメータが毎トークン活性化）のため、MoE構造の`qwen3.6`より応答速度が明確に劣る。同じmuse-glimmerでもGGUF版の方がMLX版より速い場合がある（量子化形式・エンジン成熟度の差）。詳細な速度比較は [local-llm-agent.md](local-llm-agent.md) を参照。
> `qwen3.8`・`nemotron-3.5-lightning`は2026-08-16〜17に導入検証を実施。qwen3.8の`system message must be at the beginning`エラーはOllama側の既知バグ（[Issue #17754](https://github.com/ollama/ollama/issues/17754)）と判明し、v0.32.14で修正済み（`brew upgrade`後は`brew services restart ollama`が必要）。ただしqwen3.8はDense構造のためプリフィル速度が約100〜115 tok/sと遅く、Auto modeの安全性判定がタイムアウトしやすい。nemotronは互換性・プリフィル速度（約850〜1,080 tok/s）は良好だが、Claude Code の Auto mode 下ではデコード側で5分タイムアウトが頻発。両モデルともファイル作成〜git pushの基本操作は問題なく完走。詳細は [local-llm-agent.md](local-llm-agent.md) を参照。

### 実運用での採用・検証

`ornith-1.5:35b` と `nemotron-3.5-lightning:30b-mlx` は、Ollama の tool-calling ループ（Claude Code を介さない、各プロジェクト固有の `local_agent.py`）で週次ダイジェスト記事を生成するエージェントとして2つの本番自動化に投入済み。

| プロジェクト | 用途 | 実行 | 追加日 |
|------------|------|------|--------|
| `weather_digest` | 気象ニュース週次まとめ生成（qwen3.6 / Haiku と4モデル比較・Sonnet評価） | 日曜 ornith 09:30 / muse 10:30（nemotron は2026-12-23終了） | 2026-08-28 |
| `ai_news` | AIニュース週次まとめ生成（`--variant` で比較サブモデル化） | 土曜 ornith 10:00 / muse 11:00（nemotron は2026-12-23終了） | 2026-08 |

いずれも「secondary/variant エンジン」として、自分の記事ファイルと専用アーカイブ一覧だけを更新し、README・トップ index は触らない設計。`weather_digest` の先行テスト実行（2026-08-28、週 `0828`）では ornith が約2分（12ターン）、nemotron が約3分（16ターン）で**記事生成〜git push まで完走**した。`local-llm-agent.md` の該当節（2026-08-28追記）に詳細と公開ページからの引用あり。

### 8GB Mac 向け（SLM実験）

| モデル | バックエンド | ツール呼び出し | 日本語品質 |
|--------|------------|--------------|-----------|
| `gemma4:e2b`（5.1GB） | Ollama | ◎ 安定 | ◎ |
| `Bonsai-8B`（1.1GB） | llama-server | ○ 単発OK・連鎖は不安定 | ○ |
| `qwen2.5:7b`（4.7GB） | Ollama | △ 不安定 | △ 中国語漏れあり |

> 詳細な実験記録と環境別の推奨構成は [SLM.md](SLM.md) を参照。

### MLXモデルについて

Ollamaには2種類のモデル種別がある。`-mlx`と`-cloud`で動作が全く異なるので注意。

| タグ | 実行場所 | 課金 |
|------|---------|------|
| `-mlx`（例: `qwen3.6:35b-mlx`） | **ローカル**（MLX / Apple Silicon最適化） | なし |
| `-cloud`（例: `gemma4:31b-cloud`） | **クラウド API 経由** | **課金あり** |

SIZEが`-`のモデルはローカルにファイルが存在せず、クラウドAPI経由で実行される。`ollama launch claude` で`-cloud`モデルを指定すると課金対象となるので注意。

## スキル機能

スキルとは**LLMへの専門指示書（Markdownファイル）**。システムプロンプトとして渡すことで、以下が向上する：
- 回答のフォーマット・構造化
- 言語制御（中国語漏れの防止等）
- 過剰な回答の抑制

### スキル一覧

| スキル名 | 用途 |
|---------|------|
| `tech_writing_ja` | 技術文書を「一言・詳細・具体例・注意点」の構造で出力 |
| `code_review` | 「重大な問題→改善提案→良い点→修正コード」の形式でレビュー |
| `debug_helper` | エラーから「種類→原因→修正方法→確認手順」を提示 |
| `commit_message` | diffから `feat/fix/refactor` 等のprefixつきコミットメッセージを生成 |
| `regex_explainer` | 正規表現を解説・生成・デバッグ。パーツ表・マッチ例つき |
| `git_commit_push` | status→add→commit→push を全自動実行 |
| `git_status` | git status を呼んで結果を表示（1ステップ専用） |
| `git_add` | git add . → status 確認（1ステップ専用） |
| `git_commit` | status 確認 → commit（メッセージ自動生成）（1ステップ専用） |
| `git_push` | push → log 確認（1ステップ専用） |

### スキルあり・なしの比較実験

```bash
python3 examples/compare_skills.py <モデル名> <スキル名> "<質問>"

# 例
python3 examples/compare_skills.py qwen3.6:35b-mlx tech_writing_ja "DNSとは何ですか"
```

## ツール呼び出し機能

エージェントに自然言語で話しかけると、対応するツールが自動で呼び出される。

| ツール | できること |
|--------|-----------|
| `list_files` | ディレクトリ一覧の取得 |
| `read_file` | テキストファイルの読み込み |
| `write_file` | ファイルの作成・上書き |
| `calculate` | 数式計算 |
| `run_git` | git操作（status/add/commit/push/diff/log/show） |

## デバッグ

```bash
# ツール呼び出しの生出力を確認
AGENT_DEBUG=1 python3 scripts/agent.py
```

---

## バッチ自動化パターン（`batch_call.py`）

launchd などの自動化スクリプトからローカルLLMを呼び出すための汎用CLI。  
Ollama の OpenAI互換エンドポイントを直接使用するため、**ラッパーサーバー不要**。

### 基本的な使い方

```bash
# stdin から読み込み、stdout へ出力
echo "市場分析してください" | python3 scripts/batch_call.py

# ファイルから読み込み、ファイルへ出力
python3 scripts/batch_call.py \
    --model qwen3.6:27b-mlx \
    --prompt-file prompt.txt \
    --output result.md

# システムプロンプトを追加
cat prompt.txt | python3 scripts/batch_call.py \
    --system "あなたは金融アドバイザーです" \
    --model qwen3.6:35b-mlx
```

### 他プロジェクトのシェルスクリプトからの呼び出し

```bash
LOCAL_AGENT_DIR="/Users/masahiro/projects/local_agent"

# レポート生成例（launchd スクリプト内）
RESULT=$(python3 "$LOCAL_AGENT_DIR/scripts/batch_call.py" \
    --model qwen3.6:27b-mlx \
    --prompt-file "$PROMPT_FILE" \
    --timeout 600 \
    2>> "$LOG_FILE")
echo "$RESULT" > output.md
```

### 採用プロジェクト

| プロジェクト | 用途 | 採用日 |
|------------|------|--------|
| `rakuten_margin` | 週次信用取引推奨戦略の自動生成 | 2026-05-24 |

### 設計方針

- **ラッパーサーバー不要**: Ollama の `/v1/chat/completions`（OpenAI互換）を直接呼び出す
- **標準入出力ベース**: Unix パイプと組み合わせやすい設計
- **stderr にログ**: stdout は LLM の応答のみ（シェル変数への代入が容易）
- **環境変数で設定変更**:
  - `OLLAMA_BASE_URL`: エンドポイント変更（デフォルト: `http://localhost:11434`）
  - `BATCH_LLM_MODEL`: デフォルトモデル変更（デフォルト: `qwen3.6:27b-mlx`）

### `agent.py` との使い分け

| | `agent.py` | `batch_call.py` |
|-|------------|-----------------|
| 実行形式 | 対話（REPL） | バッチ（単発） |
| ツール呼び出し | ◎ | ✕ |
| launchd 自動実行 | ✕ 不向き | ◎ |
| ファイル操作 | LLM が自律実行 | シェルスクリプト側で制御 |
| 用途 | 開発・探索 | 定型レポート生成・自動化 |

## Q&Aログ

### 2026-08-13 - Ollamaサーバー再起動の必要性

**質問:** ローカルLLMを使ったClaude Codeを起動し直すには、Ollamaサーバーの再起動が必要か？

**回答:**
いいえ、不要です。`ollama serve` はバックグラウンドで動き続ける常駐サーバーで、Claude Codeはそこに毎回HTTP接続しているだけのクライアントです。

`start.sh` 自体も冒頭で `curl http://localhost:11434/api/tags` により起動確認し、既に起動していればスキップする作りになっています（未起動の場合のみ自動起動）。

Ollamaサーバーの再起動が必要になるのは、次のような場合だけです。
- サーバーがハング・クラッシュしている
- `brew upgrade ollama` 等でOllama本体を更新した直後（新しいバイナリを反映するため）
- `OLLAMA_*` 系の環境変数（例: コンテキスト長設定等）を変更し、それを反映させたい場合

モデルの切り替えやMCP設定変更（今回の `mcp-jma-only.json` 追加など）は、サーバー再起動なしで即時反映されます。

## 更新履歴（セキュリティ・依存更新）

| 日付 | 内容 |
|------|------|
| 2026-10-24 | 実行環境（venv）の依存パッケージを脆弱性点検に基づき更新（pip・setuptools・certifi など）。リポジトリのコードや依存指定の変更なし。週次の自動点検は別の非公開プロジェクトで管理している。 |
