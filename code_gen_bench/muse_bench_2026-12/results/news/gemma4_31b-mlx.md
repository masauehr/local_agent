# 生成AI週次ダイジェスト（12/12〜12/19）

## 1. デジタル庁、政府向け国産AI 7モデルを選定
デジタル庁は、政府向けに導入する国産AIとして7つのモデルを選定しました。選定されたのは、tsuzumi（NTT）、Sarashina（ソフトバンク）、Takane（富士通）、PLaMo（Preferred Networks/Elements）、CC Gov-LLM（サイバーエージェント）、ELYZA-japanese-Llama（ELYZA）、Llama-3-Swallow（東京工業大）です。OpenAIへの依存回避や行政特化の最適化、コスト削減を目的としており、2027年度の本導入に向けて絞り込みが行われます。

- 情報源: [デジタル庁は政府向け国産AI7モデルを選定](https://note.com/anpan8268/n/n80df3e2f6605)

## 2. 主要AI各社が量子耐性暗号への移行を加速
Anthropic、Microsoft、OpenAI、Amazon、Apple、Google、Oracleの7社が合同声明を発表し、AI技術が既存の暗号を脅かす可能性を指摘しました。AnthropicとOpenAIはモデルテスト中に暗号の数学的脆弱性を発見し、米政府に報告しています。即時の脅威はないものの、各社はポスト量子暗号への移行を加速させ、主要システムの移行を2027年上半期へ前倒しする方針です。

- 情報源: [Joint Statement on Cryptography（暗号に関する共同声明）](https://www.anthropic.com/news/joint-statement-cryptography)
- 情報源: [Microsoft, Google, Apple, Anthropic, OpenAI joint statement urge to switch to advanced encryption（マイクロソフト、グーグル、アップル、アンソロピック、オープンAIが高度な暗号化への移行を促す共同声明）](https://www.theguardian.com/technology/2026/dec/03/microsoft-google-apple-anthropic-open-ai-joint-statement-urge-to-switch-to-advanced-encryption)

## 3. Googleが「Gemini 4」シリーズを公開
Googleは2026年11月、Gemini 4（Neon/Carbon/Hydrogen）を公開しました。100万トークンのコンテキストをSearchやTasksに導入したほか、720p/24fpsの動画生成が可能なGenie 4、コストを30%削減したOmni 1.2 Flashなどを展開。Google、Apple、Samsungの各製品に統合されるほか、第8世代TPUによるインフラ強化やAlphaGenome 2による解析加速も図られています。

- 情報源: [Google AI updates November 2026（2026年11月のGoogle AIアップデート）](https://blog.google/innovation-and-ai/technology/ai/google-ai-updates-november-2026/)

## 4. ローカルLLMの効率化：1bit量子化と最適化ライブラリの動向
LLMの軽量化において、学習段階から1bit/1.58bit重みで構築する「BitNet」などの技術が注目されています。マイクロソフトリサーチの「BitNet b1.58 2B4T」は、メモリ0.4GBという極めて低いリソースで高精度な性能を達成しています。また、IntelのLLM加速ライブラリ「ipex-llm」は、LlamaやDeepSeek、Qwenなど70モデルを最適化し、自己予測デコーディングにより約30%の高速化をサポートしています。

- 情報源: [ipex-llm GitHub](https://github.com/intel/ipex-llm)
- 情報源: [BitNet 1-bit pretraining（BitNet 1ビット事前学習）](https://abeam.tech/media/ai-papers/2026-06-07-bitnet-1bit-pretraining/)
- 情報源: [BitNet b1.58 2B4Tの解説](https://note.com/ainest/n/n05f62533b370)

## 5. AIによるクリエイティブ制作の変革とツール活用
バナー制作において、CanvaやAdobe Firefly、Midjourneyなどの活用により、制作時間が最大90%削減（数日から数分へ）され、コストも大幅に圧縮される傾向にあります。また、動画生成分野では、日本語プロンプトでストーリーを構成する「ストーリーボード」機能や、AIがキャプションを最適化する「Expand caption」などの機能が登場し、手軽な動画生成が可能になっています。

- 情報源: [生成AIによるバナー制作の革新](https://momocri.jp/column/column-647/)
- 情報源: [動画生成AIのスタイルプリセットとストーリーボード機能](https://xtech.nikkei.com/atcl/nxt/column/18/03041/121900006/?P=2)

## 6. 注目サービス・ツール：天秤AIとOllama
複数のLLMを比較・評価できる「天秤AI」が、ChatGPT、Claude、Geminiを並べて比較できる機能を提供しています。また、ローカルLLM実行ツールの「Ollama」は、Gemma 4やQwenなどのモデルをコマンド一つで動作させることができ、開発者からの高い支持を得ています。

- 情報源: [天秤AI 公式サイト](https://tenbin.ai/)
- 情報源: [Ollama 解説記事](https://ai-revolution.co.jp/media/what-is-ollama/)