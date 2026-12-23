"""eval_historical.py の15事例を、Ollamaのローカルモデルで判定して正答率を比べる（試行用）。

使い方: python eval_ollama.py <モデル名> <出力json>
weather_chart_vlm の EVENTS / SYSTEM / 過去事例の画像を流用する（環境変数 WEATHER_CHART_VLM_DIR で場所を指定、本体は変更しない）。
"""
import base64
import json
import sys
import time
import urllib.request
from pathlib import Path

import os
sys.path.insert(0, os.environ.get("WEATHER_CHART_VLM_DIR", str(Path.home() / "projects/weather_chart_vlm")))
import types
_d = types.ModuleType("dotenv"); _d.load_dotenv = lambda *a, **k: None
sys.modules["dotenv"] = _d  # .env を読まないためのスタブ
sys.modules["anthropic"] = types.ModuleType("anthropic")
import eval_historical as eh  # noqa: E402

model, out_path = sys.argv[1], sys.argv[2]
THINK = sys.argv[3] if len(sys.argv) > 3 else "low"


def classify(img: Path) -> dict:
    body = {
        "model": model,
        "stream": False,
        "think": THINK,
        "format": "json",
        "options": {"temperature": 0},
        "messages": [
            {"role": "system", "content": eh.SYSTEM},
            {"role": "user", "content": "この天気図の気圧配置パターンをJSONで判定してください。",
             "images": [base64.b64encode(img.read_bytes()).decode()]},
        ],
    }
    req = urllib.request.Request("http://localhost:11434/api/chat", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        res = json.load(r)
    return json.loads(res["message"]["content"])


results = []
t0 = time.time()
for y, m, d, truth, headline in eh.EVENTS:
    img = eh.DATA / f"{y}{m:02d}" / f"{d:02d}.png"
    if not img.exists():
        continue
    t = time.time()
    try:
        out = classify(img)
    except Exception as e:  # 失敗も記録して続行
        out = {"pattern": None, "error": str(e)[:200]}
    pred = (out.get("pattern") or "").split("（")[0].split(" (")[0]
    ok = pred == truth
    results.append({"date": f"{y}-{m:02d}-{d:02d}", "truth": truth, "pred": out.get("pattern"),
                    "confidence": out.get("confidence"), "correct": ok, "sec": round(time.time() - t, 1)})
    print(f"{'OK ' if ok else 'NG '} {y}-{m:02d}-{d:02d} 正解={truth} 予測={out.get('pattern')} ({time.time()-t:.0f}秒)", flush=True)

n_ok = sum(r["correct"] for r in results)
print(f"\n正答 {n_ok}/{len(results)}（{n_ok/len(results):.0%}） 合計{time.time()-t0:.0f}秒")
Path(out_path).write_text(json.dumps({"model": model, "n": len(results), "ok": n_ok, "results": results}, ensure_ascii=False, indent=1))
