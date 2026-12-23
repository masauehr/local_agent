# 生成AI週次ダイジェスト（12/12〜12/19）

## 1. 主要AI企業が「量子耐性暗号」への移行を加速

AnthropicとOpenAIは、モデルのテスト中に暗号の数学的脆弱性を発見したと発表。NIST基準には影響せず即時の脅威はないものの、米政府へ報告し12月2日の合同発表に協力した。両社はポスト量子暗号への移行を加速し、主要システムの移行を2027年上半期へ前倒す方針を示している。

この動きは、NSAの警告を受け、Microsoft・Amazon・Apple・Google・Oracleとも合同で発表。AI技術が既存暗号を脅かす可能性を指摘し、量子耐性暗号への移行を要請した。NCSCとNSAは「直ちに深刻な脅威ではない」としつつ、2030年末および2031年1月1日の期限遵守を強調。発表を受けビットコインは一時14%下落し$52,702となった。

- 情報源: [Joint statement on cryptography（暗号に関する合同声明）](https://www.anthropic.com/news/joint-statement-cryptography)
- 情報源: [Microsoft, Google, Apple, Anthropic, OpenAI urge switch to advanced encryption](https://www.theguardian.com/technology/2026/dec/03/microsoft-google-apple-anthropic-open-ai-joint-statement-urge-to-switch-to-advanced-encryption)

## 2. デジタル庁が政府向け国産AI 7モデルを選定（日本国内動向）

デジタル庁は政府向け国産AI 7モデルを選定した。選定されたのは、tsuzumi（NTT）、Sarashina（ソフトバンク）、Takane（富士通）、PLaMo（Preferred Networks/Elements）、CC Gov-LLM（サイバーエージェント）、ELYZA-japanese-Llama（ELYZA）、Llama-3-Swallow（東京工業大）の7つ。27年度に本導入へ絞り込みを行う。

目的はOpenAI依存回避や行政特化・コスト削減。2024年の「GENIAC」も支えとなっており、実装推進が重要だと指摘されている。またデジタル庁は2025年3月28日には生成AI調達・活用ガイドライン案を公表（2025年5月に正式公開）。リスク管理のもと機密情報学習やCAIO設置を推進し、行政サービスの効率化向上と市民生活への影響が期待されている。

- 情報源: [デジタル庁 政府向け国産AI7モデル選定](https://note.com/anpan8268/n/n80df3e2f6605)
- 情報源: [生成AI調達・活用ガイドライン案の公表](https://note.com/good_fairy858/n/n6ff1b3847445)

## 3. ローカルLLMの低ビット化が熱狂的注目を集める

Microsoftリサーチは2億パラメータのネイティブ1ビットLLM「BitNet b1.58 2B4T」を開発。4トークン学習でメモリ0.4GB、推論速度29ms、消費電力0.028Jを実現し、高精度モデル同等性能を達成。GPU用CUDAカーネルとCPU用「bitnet.cpp」をオープンソース公開した。

これは2025年にJMLRで発表された「BitNet」（Hongyu Wangら）の延長線上に位置する。1bit/1.58bit重みで最初から学習し、FP16同等性能（3BでPPL 9.91）を実現。推論速度2.71倍高速化・GPUメモリ3.55倍削減を達成する。後処理量子化ではなく低ビット前提設計が、RAGやローカル推論のコスト最適化に有効である。PrismMLのBonsaiも全レイヤー1bit化を採用し、約1GBメモリで8Bモデルを動作させる。

- 情報源: [BitNet 1bit prepaper](https://abeam.tech/media/ai-papers/2026-06-07-bitnet-1bit-pretraining/)
- 情報源: [BitNet b1.58 2B4T 開発](https://note.com/ainest/n/n05f62533b370)
- 情報源: [極端な低ビット化の潮流](https://zenn.dev/amasashi/articles/e75ffebff53bb7)

## 4. Ollamaの活用とIntel GPU対応の課題

Ollama（Ollama Inc.）はGemma 4やQwen、gpt-ossをコマンド1つで動かす無料OSS。2026年7月のシリーズBで6,500万ドル調達し、月間約890万人が開発者利用。最新版v0.40.22は2026年12月5日公開。ローカルは無料・データ不流出で、OpenAI互換APIに対応する。

一方、公式ollamaはIntel GPU未対応のため、Intel開発の「ollama-ipex-llm-2.3.0b20250725」をUbuntuで動作させる事例が出ている。ARC B570（VRAM10GB）にてqwen3:8bの動作に成功したが、大規模モデルはVRAM不足でクラッシュするため対策が待たれる。

- 情報源: [Ollamaとは](https://ai-revolution.co.jp/media/what-is-ollama/)
- 情報源: [Intel GPUでのOllama検証](https://toaru-hitorigoto.com/?p=2299)
- 情報源: [Ollama概要（weel）](https://weel.co.jp/media/tech/ollama/)

## 5. Qwen3.5の低コストAPIとUnslothによるファインチューニング

Qwenチームが2025年4月に発表したLLM「Qwen3」は、MoEのQwen3-235B-A22BやQwen3-30B-A3Bなど0.6B〜32Bのモデルを公開。119言語対応とハイブリッド思考モードを採用し、ベンチマークは最先端に匹敵する。

Qwen3.5はApache 2.0ライセンスで商用無料。Alibaba Cloud APIは1Mトークン$0.18と破格（GPT-5.2の約100分の1）で、ツールコールやRAGに対応する。またUnslothはQwen3モデルを公開し、128Kコンテキスト長（元40K）と最先端の推論機能を搭載。ファインチューニングは2倍高速、VRAM70%削減、コンテキスト長8倍化を実現した。

- 情報源: [Qwen3をローカルで実行](https://apidog.com/jp/blog/run-qwen-3-locally-jp-2/)
- 情報源: [Qwen3.5 API利用ガイド](https://vpn07.com/jp/blog/2026-qwen35-api-muryou-ollama-huggingface-guide.html)
- 情報源: [Qwen3のファインチューニング](https://unsloth.ai/docs/jp/moderu/tutorials/qwen3-how-to-run-and-fine-tune)

## 6. バナー制作を生成AIが革新

生成AIはバナー制作を革新。CanvaやAdobe Firefly、Midjourney、DALL-E 2などのツールが注目を集める。2023年導入企業42％、2025年クリエイティブ業務30％超へ拡大予測。制作時間は最大90％削減（2〜3日→5〜15分）、費用も1.5万〜3万円から0〜3千円に圧縮する。

スキル不要でも高品質バナーが生成できる一方、著作権や微調整は課題。今後はデザイナーの役割がAI活用とクリエイティブディレクションへシフトすると見られている。

- 情報源: [生成AIとバナー制作](https://momocri.jp/column/column-647/)

## 7. 動画生成ツールの新機能「スタイルプリセット」

動画に「バルーンワールド」などの効果を付ける「スタイルプリセット」機能や、日本語プロンプトでストーリーを構成する「ストーリーボード」機能が搭載された。AIがCaptionを自動最適化する「Expand caption」も便利で、「柴犬がサーフィン。後半でエアリアル」といった簡易な入力で動画生成が可能だ。タイミングズレはあるものの手軽さが魅力とされる。

- 情報源: [動画生成ツールの新機能](https://xtech.nikkei.com/atcl/nxt/column/18/03041/121900006/?P=2)

## 8. ローカルLLMのベンチマークと選定基準

AlibabaやGoogleのQwen3.5 27B、Gemma 4 26Bが96.4%・96.1%で最高成績。MicrosoftのPhi-4 14BやLLM-jp-4 8Bも93%超える。DeepSeek-R1 14Bは依頼40本のうち15〜20本に外国語混入が確認された（2026年11月8日・12月7日のNVIDIA H200測定）。

VRAM8GB〜12GBは軽量、16GB〜24GBが標準、32GB以上は大規模用。ライセンス（Apache 2.0/MIT）や日本語精度、MoE型アーキテクチャの確認が重要。OllamaやLM Studioで導入容易で、NVIDIAのQwen3.6-35B-A3B・Gemma 4 26B-A4B、MistralaiのMinistral 3なども比較対象となる。

- 情報源: [ローカルLLMベンチマーク](https://ai-media.co.jp/local-llm-benchmark/)
- 情報源: [ローカルLLMモデル一覧と選定](https://voxt-one.advanced-media.co.jp/column/local-llm-model-list/)

## 9. 天秤AIがChatGPT・Claude・Geminiの比較サービスを提供

天秤AIはChatGPT、Claude、Geminiを並べて比較・評価できるサービス。Standardプランは1IDあたり月額1,400円（年払い16,800円）、月払い1,900円。2週間無料トライアル付きで、チーム管理やセキュリティ機能も備える。Google連携・MCPコネクタ対応により業務効率化を支援する。

- 情報源: [天秤AI](https://tenbin.ai/)