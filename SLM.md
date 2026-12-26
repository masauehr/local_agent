# SLM（Small Language Model）実験記録

> 調査日: 2026-04-21 〜 2026-04-23  
> 環境: **MacBook Air / 8GB ユニファイドメモリ**  
> デフォルトモデル: `Bonsai-8B`（llama-server / llama.cpp）

---

## 概要

8GB MacBook AirでのローカルLLM実験記録。メモリ制限によるモデル選択の制約と、その中でいかに精度を改善するかを実験した。

---

## スキル実験（2026-04-21〜）

shi3zblog の記事で言及された「スキル」概念（AI向け専門指示書Markdownファイル）を実装・検証。

### 効果

- スキルによりフォーマット・構造化・中国語漏れ抑制の効果を確認
- `gemma4:e2b` がツール呼び出し・日本語品質ともに最も安定（実験当時）
- `qwen2.5:7b` はシステムプロンプトで言語ルールを明示しないと中国語が混入する

### 追加ツール

- `agent.py` に `write_file` / `list_files` / `run_git` ツールを追加
- `<tool_call>` テキスト形式フォールバックパーサーを実装（モデル非依存）

---

## git操作スキル実験

### 試みたこと

- `git_commit_push` スキル作成（status → add → commit → push の全自動フロー）
- `lagent`（Bonsai-8B / llama-server）で「git関連のskillを読んで、pushまで全部やって」と指示

### 判明した問題と対処

| 問題 | 原因 | 対処 |
|------|------|------|
| `push` 前に確認質問が出る | システムプロンプトに`push`の例がなかった | `agent.py` のシステムプロンプトに例を追記 |
| `git add` がスキップされる | モデルがstepを省略する | スキルに「addをスキップ禁止」を明記・add後のstatus確認を追加 |
| 「追加して」→ `read_file` が呼ばれる | `git add` と `read_file` の区別がつかない | システムプロンプトに `git add` の例を追記 |
| ステップ上限（5回）でpush前に終了 | `run_turn` の上限が低すぎた | 上限を5→10に変更 |
| `git add .` でなく個別ファイルだけaddされる | スキルの指示が弱い | 現在未解決 |

### 結果

- Bonsai-8B（lagent）での「全自動push」は**現時点では不安定**
- `list_files → status → add → status確認 → commit` まで動くが、pushに至らないことが多い
- 多段ツール連鎖はモデル性能に強く依存する

---

## git操作スキル追加実験（2026-04-23）

### 試みたこと

- `agent.py` のデフォルトモデルを `gemma4:e2b` → `Bonsai-8B`（llama-server / ポート8080）に変更
- スキルの大幅簡略化（68行→14行）で Bonsai-8B の指示理解を改善しようとした
- `git_commit_push` を1ステップ専用スキル4つ（`git_status` / `git_add` / `git_commit` / `git_push`）に分割してテスト

### テスト結果

| テスト | 条件 | 結果 |
|---|---|---|
| 全自動（スキル修正前） | `git_commit_push`（長文版） | 全操作を1コマンドにまとめて実行→全部捏造 |
| 全自動（スキル修正後） | `git_commit_push`（`今すぐツール呼び出す`追記） | 各ステップ個別実行→成功（pushのみリモート未設定で失敗） |
| 全自動（リモート設定後） | `git_commit_push`（簡略版） | 変更なしの状態で`log`のみ呼び、ステップ1〜5を捏造 |
| 1ステップ専用スキル | `git_status` / `git_add` / `git_commit` | `git commit`を`-m`なしで呼んでタイムアウト |

### 結論

- **Bonsai-8B での全自動 git 操作は実用レベルに達していない**
- SLM（Small Language Model）は長い指示を読み飛ばし、ツールを呼ばずに架空の出力を捏造する傾向がある
- 多段ツール連鎖はより高性能なモデルが必要
- 1ステップ単純操作（`status` のみ等）なら動作するが、明示的な指示が必要

---

## Mac Book Air 8GBでの推奨構成

| モデル | バックエンド | メモリ使用 | ツール呼び出し | 評価 |
|--------|------------|----------|--------------|------|
| `Bonsai-8B`（1.1GB） | llama-server | 低〜中 | ○ 単発OK・連鎖は不安定 | 8GBでは現実的な選択肢 |
| `gemma4:e2b`（5.1GB） | Ollama | 高 | ◎ 安定 | メモリ余裕が限られる |

---

## モデルの整理（2026-12-26）

MacBook Air 8GB の空き容量を確保するため、使っていないモデルを削除した（合計 約2.6GB）。

| モデル | サイズ | 扱い | 理由 |
|--------|--------|------|------|
| Bonsai-8B **MLX版**（`1bit_LLM/bonsai-demo/models/Bonsai-8B-mlx`） | 約1.3GB | 削除 | `lagent` / `bllama` は GGUF版を使うため不要 |
| `rinna/japanese-gpt2-medium`（Hugging Face キャッシュ） | 約1.3GB | 削除 | 使用しているコードが見つからない |
| Bonsai-8B **GGUF版** | 1.1GB | 残す | `lagent` / `bllama` で使用 |
| `intfloat/multilingual-e5-small` | 466MB | 残す | `RAG_met` の埋め込みモデルとして使用 |

- このMacの Ollama にはモデルが残っていない。`gemma4:e2b` などを使う場合は `ollama pull` で取り直す。
- `bonsai-demo/setup.sh` を再実行すると、MLX版が再ダウンロードされる場合がある。

---

## 次にやること（当時）

- 他のモデルでのツール呼び出し精度を比較
- エージェントにチャット内容をマニュアルとして保存させる実験
