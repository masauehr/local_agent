"""ローカルLLMのニュース記事作成ベンチ（検索・commitなし、同一入力）。

使い方: python bench_news.py <モデル名> <出力ディレクトリ>
入力: input/prefetch_2026-1219.txt（ai_newsの事前収集データの写し）
"""
import json
import os
import re
import sys
import time
import urllib.request

# 接続先（Ollama 以外のモデルは ollama_shim.py 経由で BENCH_API_URL を指定する）
API_URL = os.environ.get("BENCH_API_URL", "http://localhost:11434/api/chat")
from pathlib import Path

model, outdir = sys.argv[1], Path(sys.argv[2])
outdir.mkdir(parents=True, exist_ok=True)
prefetch = (Path(__file__).parent / "input/prefetch_2026-1219.txt").read_text(encoding="utf-8")

SYSTEM = f"""あなたは生成AI情報まとめライターです。
下の「事前収集済み情報」だけを材料に、週次記事を1本書いてください。検索やファイル保存はできません。記事本文のMarkdownだけを出力します。
事前収集に無い事実・URLは絶対に書かないこと（URLは事前収集にあるものだけを使う）。

# 記事フォーマット（必ず守ること）
- タイトル行: `# 生成AI週次ダイジェスト（12/12〜12/19）`
- 最低 5 トピック以上（日本国内動向を必ず 1 件以上含める）
- 各トピックに「## 番号. 見出し」、本文、最後に情報源のURLを `- 情報源: [タイトル](URL)` 形式で記載
- 日本語で記述（技術用語・モデル名は原語のまま）
- 英語タイトルのリンクには日本語訳を併記 例: `[Introducing GPT-5（GPT-5の発表）](URL)`

# 事前収集済み情報
{prefetch}
"""

body = {
    "model": model, "stream": False, "think": False,
    "options": {"temperature": 0, "num_ctx": 32768, "num_predict": int(os.environ.get("NEWS_NUM_PREDICT", "6000"))},
    "messages": [{"role": "system", "content": SYSTEM},
                 {"role": "user", "content": "週次記事を書いてください。"}],
}
t0 = time.time()
req = urllib.request.Request(API_URL, json.dumps(body).encode(),
                             {"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=1800) as r:
    res = json.load(r)
sec = time.time() - t0
text = res["message"]["content"]
safe = re.sub(r"[^\w.-]", "_", model)
(outdir / f"{safe}.md").write_text(text, encoding="utf-8")

urls = re.findall(r"https?://[^\s)>\]]+", text)
src = set(re.findall(r"https?://[^\s)>\]]+", prefetch))
norm = lambda u: u.rstrip(".,、。)」")
bad = [u for u in urls if norm(u) not in {norm(s) for s in src}]
topics = len(re.findall(r"^##\s", text, re.M))
info = {
    "model": model, "sec": round(sec, 1), "chars": len(text), "topics": topics,
    "urls": len(urls), "urls_not_in_input": len(bad), "bad_examples": bad[:3],
    "title_ok": text.lstrip().startswith("# 生成AI週次ダイジェスト"),
    "eval_tokens": res.get("eval_count"), "tok_per_s": round(res.get("eval_count", 0) / (res.get("eval_duration", 1) / 1e9), 1),
}
(outdir / f"{safe}.json").write_text(json.dumps(info, ensure_ascii=False, indent=1))
print(json.dumps(info, ensure_ascii=False))
