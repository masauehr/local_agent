# 生成AI週次ダイジェスト（12/12〜12/19）

## 1. 国産AI7モデルが政府向けに選定、OpenAI依存回避へ
デジタル庁は、政府機関向けの国産AIとして7つのモデルを選定しました。選定されたのは、NTTの「tsuzumi」、ソフトバンクの「Sarashina」、富士通の「Takane」、Preferred Networks/Elementsの「PLaMo」、サイバーエージェントの「CC Gov-LLM」、ELYZAの「ELYZA-japanese-Llama」、東京工業大学の「Llama-3-Swallow」です。
この選定は、OpenAIへの依存を回避し、行政特化やコスト削減を目的としています。2027年度には本導入に向けた絞り込みが行われる予定です。また、2024年に始動した「GENIAC」プロジェクトも支えとなり、実装推進が重要視されています。
- 情報源: [国産AI7モデルが政府向けに選定、OpenAI依存回避へ](https://note.com/anpan8268/n/n80df3e2f6605)

## 2. 主要テック企業が量子耐性暗号への移行を要請、ビットコインが一時下落
Anthropic、Microsoft、OpenAI、Amazon、Apple、Google、Oracleが合同声明を発表し、NSAの警告を受け、AI技術が既存暗号を脅かす可能性があると指摘しました。これにより、量子耐性暗号への移行を急ぐよう要請しています。
この発表を受け、ビットコインは一時14%下落し$52,702となりました。NCSCとNSAは直ちに深刻な脅威ではないとしつつ、2030年末および2031年1月1日の期限遵守を強調しています。企業側も「今が課題」と危機感を示しており、セキュリティ強化が急務となっています。
- 情報源: [Microsoft, Google, Apple, Anthropic, Open AI joint statement urge to switch to advanced encryption（主要テック企業が量子耐性暗号への移行を要請）](https://www.theguardian.com/technology/2026/dec/03/microsoft-google-apple-anthropic-open-ai-joint-statement-urge-to-switch-to-advanced-encryption)

## 3. 動画生成AIに「スタイルプリセット」や「ストーリーボード」機能搭載
動画生成AIに、「バルーンワールド」などの効果を付ける「スタイルプリセット」機能や、日本語プロンプトでストーリーを構成する「ストーリーボード」機能が搭載されました。また、AIがCaptionを自動最適化する「Expand caption」機能も便利です。
「柴犬がサーフィン。後半でエアリアル」といった簡易な入力で動画生成が可能となり、タイミングズレはあるものの手軽さが魅力です。これにより、より直感的で効率的な動画制作が期待されています。
- 情報源: [動画生成AIに「スタイルプリセット」や「ストーリーボード」機能搭載](https://xtech.nikkei.com/atcl/nxt/column/18/03041/121900006/?P=2)

## 4. 生成AIによるバナー制作革新、制作時間90%削減
生成AIはバナー制作を革新しています。CanvaやAdobe Firefly、Midjourney、DALL-E 2などのツールが注目を集め、2023年の導入企業42%から2025年にはクリエイティブ業務30%超へ拡大予測されています。
制作時間は最大90%削減（2〜3日→5〜15分）、費用も1.5万〜3万円から0〜3千円に圧縮されています。スキル不要でも高品質バナーが生成できる一方、著作権や微調整は課題です。今後はデザイナーの役割がAI活用とクリエイティブディレクションへシフトする見込みです。
- 情報源: [生成AIによるバナー制作革新、制作時間90%削減](https://momocri.jp/column/column-647/)

## 5. IntelのLLM加速ライブラリ「ipex-llm」が70モデルを最適化
IntelのLLM加速ライブラリ「ipex-llm」はGPU・NPU・CPUに対応し、LlamaやDeepSeek、Qwenなど70モデルを最適化しています。FP8/INT4推論や自己予測デコーディング（約30%高速化）をサポートしています。
2025年5月にFlashMoEでDeepSeek V3/R1 671BやQwen3MoE 235BをArc GPUで実行可能となり、v2.2.0（2025年4月）はPyTorch 2.6/Gemma3に対応しています。これにより、Intel GPUでのLLM実行がより効率的になりました。
- 情報源: [IntelのLLM加速ライブラリ「ipex-llm」が70モデルを最適化](https://github.com/intel/ipex-llm)

## 6. ローカルLLM実行ツール「Ollama」が月間約890万人利用
Ollama（Ollama Inc.）はGemma 4やQwen、gpt-ossをコマンド1つで動かす無料OSSです。2026年7月にシリーズBで6,500万ドルを調達し、月間約890万人が開発者利用しています。
最新版v0.40.22は2026年12月5日に公開され、ローカルは無料・データ不流出です。クラウド「Ollama Cloud」はトークン課金で、OpenAI互換APIに対応しています。これにより、ローカルでのLLM実行がより容易になりました。
- 情報源: [ローカルLLM実行ツール「Ollama」が月間約890万人利用](https://ai-revolution.co.jp/media/what-is-ollama/)

## 7. Qwen3.5がApache 2.0ライセンスで商用無料、Alibaba Cloud APIが破格
Qwen3.5はApache 2.0ライセンスで商用無料です。Ollamaでローカル実行、Hugging FaceでInference API利用が可能です。Alibaba Cloud APIは1Mトークン$0.18と破格（GPT-5.2の約100分の1）です。
ツールコールやRAGに対応し、VPN07のIEPL1000Mbps回線で接続を安定化し、ChatGPT API費用を大幅削減できます。これにより、コストを抑えたLLM利用が可能になりました。
- 情報源: [Qwen3.5がApache 2.0ライセンスで商用無料、Alibaba Cloud APIが破格](https://vpn07.com/jp/blog/2026-qwen35-api-muryou-ollama-huggingface-guide.html)

## 8. 天秤AIがChatGPT、Claude、Geminiを並べて比較・評価
天秤AIはChatGPT、Claude、Geminiを並べて比較・評価できるサービスです。Standardプランは1IDあたり月額1,400円（年払い16,800円）、月払い1,900円です。2週間無料トライアル付きで、チーム管理やセキュリティ機能も備えています。
Google連携・MCPコネクタ対応により業務効率化を支援します。これにより、複数のLLMを効率的に比較・評価できるようになりました。
- 情報源: [天秤AIがChatGPT、Claude、Geminiを並べて比較・評価](https://tenbin.ai/)

## 9. 1bit LLM「BitNet」がFP16同等性能を実現、推論速度2.71倍高速化
Hongyu Wangら（2025年/JMLR）の「BitNet」は、LLMを1bit/1.58bit重みで最初から学習する技術です。FP16同等性能（3BでPPL 9.91、精度50.2%）を実現し、推論速度2.71倍高速化・GPUメモリ3.55倍削減です。
後処理量子化ではなく低ビット前提設計がRAGやローカル推論のコスト最適化に有効です。これにより、リソース制約下でのAI展開が加速します。
- 情報源: [1bit LLM「BitNet」がFP16同等性能を実現、推論速度2.71倍高速化](https://abeam.tech/media/ai-papers/2026-06-07-bitnet-1bit-pretraining/)

## 10. マイクロソフトリサーチが20億パラメータのネイティブ1ビットLLM「BitNet b1.58 2B4T」を開発
マイクロソフトリサーチは、20億パラメータのネイティブ1ビットLLM「BitNet b1.58 2B4T」を開発しました。4兆トークン学習でメモリ0.4GB、推論速度29ms、消費電力0.028Jを実現し、高精度モデル同等性能を達成しています。
GPU用CUDAカーネルとCPU用「bitnet.cpp」をオープンソース公開し、リソース制約下でのAI展開を加速します。これにより、より効率的なLLM実行が可能になりました。
- 情報源: [マイクロソフトリサーチが20億パラメータのネイティブ1ビットLLM「BitNet b1.58 2B4T」を開発](https://note.com/ainest/n/n05f62533b370)