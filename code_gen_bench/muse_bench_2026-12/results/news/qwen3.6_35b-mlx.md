# 生成AI週次ダイジェスト（12/12〜12/19）

## 1. 主要AI企業合同声明：量子耐性暗号への移行を加速
Anthropic、Microsoft、OpenAI、Amazon、Apple、Google、Oracleの主要7社が合同声明を発表し、AI技術が既存の暗号体系を脅かす可能性について警告した。NSAからの指摘を受け、これらの企業はNIST基準に影響はないものの即時の脅威ではないとしつつも、量子耐性暗号（Post-Quantum Cryptography）への移行を加速させるよう要請した。主要システムへの対応を2027年上半期へ前倒す方針であり、早期発見は防御者へ対応時間を提供する正当な手法としてセキュリティ強化を実施するとしている。(出典: https://www.anthropic.com/news/joint-statement-cryptography)
- 情報源: [Joint Statement on Cryptography](https://www.anthropic.com/news/joint-statement-cryptography)

## 2. 日本国内動向：デジタル庁が政府向け国産AI7モデルを選定
デジタル庁は、政府機関向けの国産LLM（大規模言語モデル）7モデルを選定したと発表した。選定されたのは「tsuzumi」（NTT）、「Sarashina」（ソフトバンク）、「Takane」（富士通）、「PLaMo」（Preferred Networks/Elements）、「CC Gov-LLM」（サイバーエージェント）、「ELYZA-japanese-Llama」（ELYZA）、そして「Llama-3-Swallow」（東京工業大）である。OpenAIへの依存回避、行政特化による精度向上、コスト削減を目的としており、2027年度には本導入へ絞り込む方針だ。また、2025年3月に公表された生成AI調達・活用ガイドライン案に基づき、リスク管理のもと機密情報学習の禁止やCAIO（Chief AI Officer）設置を推進し、行政サービスの効率化向上を目指す。(出典: https://note.com/anpan8268/n/n80df3e2f6605)
- 情報源: [デジタル庁が政府向け国産AI7モデルを選定](https://note.com/anpan8268/n/n80df3e2f6605)

## 3. ローカルLLMの進化：BitNet技術とQwen3.5の最適化
1bit量子化技術「BitNet」が注目されている。マイクロソフトリサーチが開発した「BitNet b1.58 2B4T」は、20億パラメータながらメモリ0.4GB、推論速度29msという驚異的な効率を実現し、高精度モデル同等の性能を達成した。また、AlibabaのQwenチームが公開した「Qwen3.5」はApache 2.0ライセンスで商用無料であり、Ollamaでのローカル実行やHugging Face APIの利用が可能だ。Unslothを用いたファインチューニングではVRAM使用量が70%削減され、16GB VRAMでQwen3-14Bの動作も可能となっている。(出典: https://note.com/ainest/n/n05f62533b370)
- 情報源: [Microsoft Research develops native 1-bit LLM](https://note.com/ainest/n/n05f62533b370)

## 4. バナー制作の革新：生成AIによるコスト・時間削減
Canva、Adobe Firefly、Midjourneyなどのツールを用いたバナー制作において、生成AIの導入が急速に拡大している。2023年の導入企業は42%に達し、2025年にはクリエイティブ業務の30%超へ拡大する予測だ。制作時間は最大90%削減（2〜3日→5〜15分）され、費用も1.5万〜3万円から0〜3千円に圧縮される。スキルがなくても高品質なバナーが生成できる一方、著作権や微調整は課題として残るものの、デザイナーの役割はAI活用とクリエイティブディレクションへシフトしていくと見られる。(出典: https://momocri.jp/column/column-647/)
- 情報源: [生成AIによるバナー制作の革新](https://momocri.jp/column/column-647/)

## 5. Googleの次世代モデル公開：Gemini 4とGenie 4
Googleは2026年11月、Gemini 4（Neon/Carbon/Hydrogen）を公開した。100万トークンのコンテキスト長を持ち、SearchやTasksに導入される。動画生成モデル「Genie 4」は720p/24fpsの生成に対応し、「Omni 1.2 Flash」は15秒動画と30%のコスト削減を実現した。TPU第8世代によるインフラ強化やAlphaGenome 2による解析加速など、Google/Apple/Samsung製品への統合も進んでいる。(出典: https://blog.google/innovation-and-ai/technology/ai/google-ai-updates-november-2026/)
- 情報源: [Google AI Updates November 2026](https://blog.google/innovation-and-ai/technology/ai/google-ai-updates-november-2026/)

## 6. ローカルLLM実行ツールOllamaの動向とベンチマーク
Ollama, Inc.が公開するローカルLLM実行ツールは、OpenAI/Anthropic互換APIに対応しオフライン利用に適している。2026年11月のNVIDIA H200測定では、AlibabaやGoogleのQwen3.5 27B、Gemma 4 26Bが96%超のスコアを記録し最高性能を示した。また、DeepSeek-R1 14Bは外国語混入の問題が見られたものの、MicrosoftのPhi-4 14BやLLM-jp-4 8Bも93%超えと健闘した。Ollama Cloudは月額$0〜$100で提供され、開発者利用が月間約890万人に達している。(出典: https://ai-media.co.jp/local-llm-benchmark/)
- 情報源: [Local LLM Benchmark Results](https://ai-media.co.jp/local-llm-benchmark/)

## 7. AI動画生成の利便性向上：スタイルプリセットとストーリーボード
AI動画生成ツールにおいて、「バルーンワールド」などの効果を付ける「スタイルプリセット」機能や、日本語プロンプトでストーリーを構成する「ストーリーボード」機能が搭載された。AIがCaptionを自動最適化する「Expand caption」機能も活用できる。簡易な入力（例：「柴犬がサーフィン。後半でエアリアル」）で動画生成が可能となり、タイミングズレはあるものの手軽さが魅力だ。(出典: https://xtech.nikkei.com/atcl/nxt/column/18/03041/121900006/?P=2)
- 情報源: [AI動画生成の利便性向上](https://xtech.nikkei.com/atcl/nxt/column/18/03041/121900006/?P=2)

## 8. AIアシスタントの進化：ChatGPT Dots展開と音声翻訳強化
OpenAIはChatGPT Plusで「Dots」を全世界展開し、反復作業の継続的支援へ移行した。Googleは「Gemini 4 Live」と「Gemini 4 Live Translate」で音声翻訳を強化している。AnthropicのClaudeは格子暗号の理論的脆弱性を発見したが実害はないと報告された。2026年12月2日付の記事は、AIがアシスタントや音声ツールへ進化しセキュリティ研究にも参画する傾向を示しており、自動化には限界があり人間の検証が不可欠であるとしている。(出典: https://autonomous0.blog/2026/12/02/ai-news-openai-google-anthropic-updates/)
- 情報源: [AI News: OpenAI, Google, Anthropic Updates](https://autonomous0.blog/2026/12/02/ai-news-openai-google-anthropic-updates/)