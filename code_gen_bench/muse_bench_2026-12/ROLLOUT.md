# muse-glimmer-1.5 の実運用への展開記録（2026-12-23〜24）

ベンチ結果（[README.md](README.md)）を受けて、muse-glimmer-1.5 を各プロジェクトへ展開した作業の記録。
「何を・どこで・どう変えたか」「実際に動かして分かったこと」「次に確認すること」をまとめる。

## 1. 展開した先

| 対象 | 変更内容 | 実行・確認 |
|---|---|---|
| ai_news（土 11:00） | 比較用サブモデルの nemotron を muse と交代。比較ページを全モデル同一の2列グリッドに統一 | 初回は 12/26 |
| weather_digest（日 10:30） | 同上（`muse_weekly` / `muse_monthly`）。nemotron は終了扱いで過去記事リンクのみ | 初回は 12/27 |
| econ_digest（金 11:00） | qwen3.6 を残し muse を3枚目に追加（Sonnet 採点は2列基準のまま） | 初回は 12/25 |
| weather_chart_vlm | 画面の「こども向け」の隣に muse タブを追加。毎日の更新で Claude 判定の後に muse も判定（約2分・失敗しても Claude は継続） | **12/24 8:46 に自動で成功**（muse 130.5秒、ガードレール NG 0/29） |
| OpenClaw 既定モデル | `ollama/muse-glimmer-1.5:latest`（Slack チャット・Proactive check 等）。フォールバックは Sonnet 5.6 → qwen3.6 | 応答確認済み |
| OpenClaw cron（weather-jp-am・econ-jp-am） | muse 化（思考 low・タイムアウト 900 秒・フォールバック Haiku 5.5） | 試験実行 94秒/80秒で完走。毎日 9:35 に Haiku が評価（`openclaw_setup/scripts/cron_eval.py`） |
| stock_analysis（毎日 9:00） | 主モデルを旧 `muse-glimmer:30b` から muse-glimmer-1.5 へ、フォールバックを nemotron から qwen3.6 へ | 12/24 9:00 は失敗（下記）→ 修正後の手動実行で完走（534秒・6,647文字） |
| agent_orchestrator | `[models.nemotron]` を `[models.muse]` に置換 | 構文確認のみ |

## 2. Claude 側の更新（同時に実施）

- Haiku: 3つのニュースプロジェクトの `HAIKU_MODEL` と `haiku_agent.py` の既定を `claude-haiku-5-5` に。OpenClaw cron も同様。
- Sonnet: CLI 経由は `sonnet` エイリアス（Claude Code 2.1.357 で 5.6 に解決）。API 直呼びで固定 ID が必要なものは `claude-sonnet-5-6` に更新（weather_chart_vlm・solar_curtailment_kyushu・ppt_auto・media_indexer・tonari_no_mago/setup_guide_ext の proxy・orchestrator の API 非常用・OpenClaw のフォールバック）。weather_chart_vlm は 12/24 の日次更新で 5.6 の成功を確認。
- Claude Code を 2.1.282 → 2.1.357 に更新（未認識モデルの警告が解消し、`haiku` エイリアスも 5.5 に解決されるように）。
- OpenClaw を 2026.7.1-2 → 2026.12.18 に更新（`models list` の起動エラーが解消。ゲートウェイ稼働中は `agent --local` 不可に）。

## 3. 削除したもの

- Ollama から `muse-glimmer:30b`・`nemotron-3.5-lightning:30b`・`nemotron-3.5-lightning:30b-mlx` を削除（約65GB解放）。ai_news / weather_digest の nemotron の launchd は停止し `~/Library/LaunchAgents/disabled/` に退避。過去の nemotron 記事・ページは残す。

## 4. 実運用で分かったこと（ベンチでは出なかった点）

1. **Ollama のモデル名は `:latest` まで要る場合がある**: stock_analysis の存在確認が完全一致（`"muse-glimmer-1.5"`）で、`muse-glimmer-1.5:latest` と合わず 12/24 9:00 の実行が失敗した。OpenClaw も自動検出 ID が `muse-glimmer-1.5:latest` で、タグなしだと `Unknown model`。**部品単体の試運転（`batch_call.py`）だけでは見つからず、本番スクリプトの経路まで通して初めて分かった。**
2. **エイリアスと固定 ID の使い分け**: CLI 経由は `haiku`/`sonnet` エイリアスにすれば Claude Code の更新で最新に追随する（旧版では `haiku` は 4.5 に解決されていた）。API 直呼びはエイリアスが使えず、固定 ID の更新が要る。
3. **muse の出力の数字は怪しいことがある**: econ-jp-am の日経平均が文中で食い違い、weather-jp-am は注意報の件数（27）と列挙（28）が不一致だった。Haiku による評価（2026-12-24 初回は両方 NG）で拾えた。1〜2週間のログで、muse のまま続けるか、NG 時に Haiku で再生成する案に進むか判断する。
4. **muse のレポートは旧 muse より長く遅い**: stock_analysis の企業レポートは 6,647 文字（旧 1,274 文字）、534秒（旧 364秒）。
5. **天気図VLM の判定は Claude と分かれることが多い**: 12/22・12/23・12/24 の3日とも、パターン判定が Claude と一致しなかった（muse は日本海低気圧を選びがち）。正解は未確認で、ベンチの 5/15（33%）と整合する。

## 5. 未確認・次の確認

- 12/25（econ）・12/26（ai_news）・12/27（weather）の muse 記事の自動生成（tool-calling ループの完走）。
- 12/25 以降の stock_analysis 9:00 の自動実行（修正後の通し）。
- 毎朝 9:35 の cron 評価（launchd 経由で `openclaw`・`claude` が見つかるか）と、ログ `~/.openclaw/cron_eval/log.jsonl` の蓄積。
- weather_chart_vlm の muse 判定の正誤（正解との突き合わせ）。

詳細は各プロジェクトのマニュアル（`pc_docs/manuals/automation/` の ai-news / weather-digest / econ-digest / weather-chart-vlm / openclaw / stock-monitoring / agent-orchestrator）を参照。

## 6. 国産・非Ollamaモデルの測定（2026-12-26）— 展開は未実施

LLM-jp-4.2 8B・LLM-jp-4.1 32B-A3B・GPT-OSS Swallow 20B v0.2・Nemotron 9B Japanese を同条件で測定した（結果は [README.md](README.md)「国産・非Ollamaモデルの追加検証」）。
**どのプロジェクトにも展開していない**（muse-glimmer-1.5 のまま）。GPT-OSS Swallow 20B v0.2 は日本発でエージェント水準だが、有志版 GGUF であること・ニュース要約に長い出力上限が要ること・Ollama 外（llama-server）での運用になることから、実運用に入れるかは未決定。
