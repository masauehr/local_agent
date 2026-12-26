"""ローカルLLMのコード生成・エージェント(ツール呼び出し)ベンチ。

使い方: python bench_code_agent.py <モデル名> <レーン: nothink|think> <出力ディレクトリ>
- コード生成: 生成コードをテストで機械採点（専用の空フォルダで python -I 実行）
- エージェント: ダミーツールで正しい呼び出しを機械採点（外部通信・書き込みなし）
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request

# 接続先（Ollama 以外のモデルは ollama_shim.py 経由で BENCH_API_URL を指定する）
API_URL = os.environ.get("BENCH_API_URL", "http://localhost:11434/api/chat")
from pathlib import Path

model, lane, outdir = sys.argv[1], sys.argv[2], Path(sys.argv[3])
outdir.mkdir(parents=True, exist_ok=True)

# 思考の指定: レーン think は中程度（レベル非対応モデルは true）
LEVEL_MODELS = {"muse-glimmer-1.5", "muse-glimmer:30b", "qwen3.8:27b-mlx", "nemotron-3.5-lightning:30b-mlx"}
if lane == "nothink":
    THINK = False
else:
    THINK = "medium" if model in LEVEL_MODELS else True


def chat(messages, tools=None, num_predict=8000):
    body = {"model": model, "stream": False, "think": THINK,
            "options": {"temperature": 0, "num_ctx": 32768, "num_predict": num_predict},
            "messages": messages}
    if tools:
        body["tools"] = tools
    req = urllib.request.Request(API_URL, json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1800) as r:
        return json.load(r)["message"]


# ---------------- コード生成 ----------------
# (名前, 依頼文, テストコード)  生成コードの後ろにテストを連結して実行。例外なし=合格
CODE_TASKS = [
    ("日付差", "Pythonで関数 days_between(a: str, b: str) -> int を書いてください。'YYYY-MM-DD'形式の2つの日付の差の日数(b-aの絶対値)を返します。標準ライブラリのみ。",
     "assert days_between('2026-01-01','2026-01-31')==30\nassert days_between('2026-03-01','2026-02-01')==28\nassert days_between('2024-02-28','2024-03-01')==2\n"),
    ("風向16方位", "Pythonで関数 wind_dir(deg: float) -> str を書いてください。風向(度、0〜360)を16方位の日本語('北','北北東','北東','東北東','東','東南東','南東','南南東','南','南南西','南西','西南西','西','西北西','北西','北北西')に変換します。北は348.75以上〜11.25未満。",
     "assert wind_dir(0)=='北' and wind_dir(360)=='北' and wind_dir(350)=='北'\nassert wind_dir(90)=='東' and wind_dir(180)=='南' and wind_dir(270)=='西'\nassert wind_dir(22.5)=='北北東' and wind_dir(45)=='北東' and wind_dir(11.25)=='北北東'\n"),
    ("単調増加の最長区間", "Pythonで関数 longest_rise(xs: list) -> int を書いてください。数値リストの中で、連続して厳密に増加する最長区間の長さ(要素数)を返します。空リストは0。",
     "assert longest_rise([])==0 and longest_rise([5])==1\nassert longest_rise([1,2,3,2,3,4,5,1])==4\nassert longest_rise([3,3,3])==1\nassert longest_rise([5,4,3])==1\n"),
    ("CSV集計", "Pythonで関数 mean_by(csv_text: str, key: str, val: str) -> dict を書いてください。ヘッダ付きCSV文字列をkey列でグループ化し、val列(数値)の平均をdict(キー→float)で返します。標準ライブラリのみ。",
     "t='city,temp\\nA,10\\nB,20\\nA,20\\nB,30\\nA,30\\n'\nr=mean_by(t,'city','temp')\nassert r=={'A':20.0,'B':25.0}\n"),
    ("正規表現抽出", "Pythonで関数 extract_amounts(text: str) -> list を書いてください。文中の「1,234円」「500円」のような金額(カンマ区切り可、末尾が円)をすべて抜き出し、整数のリストで出現順に返します。",
     "assert extract_amounts('昼食は1,250円、飲料500円、合計1,750円です')==[1250,500,1750]\nassert extract_amounts('なし')==[]\nassert extract_amounts('12,345,678円')==[12345678]\n"),
    ("バグ修正", "次の関数にはバグがあります。修正した完全な関数を出してください(関数名はそのまま)。\n```python\ndef moving_avg(xs, n):\n    # 長さnの移動平均(リスト)を返す。len(xs)<nなら空リスト\n    out = []\n    for i in range(len(xs) - n):\n        out.append(sum(xs[i:i+n]) / n)\n    return out\n```",
     "assert moving_avg([1,2,3,4],2)==[1.5,2.5,3.5]\nassert moving_avg([1,2,3],3)==[2.0]\nassert moving_avg([1],2)==[]\n"),
    ("LRUキャッシュ", "PythonでクラスLRUを書いてください。LRU(capacity:int)、get(key)は無ければ-1を返し有れば値を返して最近使用扱いにする、put(key,value)は容量超過時に最も使われていないキーを削除。標準ライブラリのみ。",
     "c=LRU(2)\nc.put(1,1);c.put(2,2)\nassert c.get(1)==1\nc.put(3,3)\nassert c.get(2)==-1\nc.put(4,4)\nassert c.get(1)==-1 and c.get(3)==3 and c.get(4)==4\n"),
    ("ISO週のずれ", "Pythonで関数 ym_add(ym: str, n: int) -> str を書いてください。'YYYY-MM'にnか月(負も可)を加えた'YYYY-MM'を返します。",
     "assert ym_add('2026-12',1)=='2027-01'\nassert ym_add('2026-01',-1)=='2025-12'\nassert ym_add('2026-05',25)=='2028-06'\nassert ym_add('2026-05',0)=='2026-05'\n"),
]


def extract_code(text):
    blocks = re.findall(r"```(?:python|py)?\n(.*?)```", text, re.S)
    return max(blocks, key=len) if blocks else text


def run_code_test(code, test):
    with tempfile.TemporaryDirectory() as d:
        Path(d, "t.py").write_text(code + "\n\n" + test, encoding="utf-8")
        try:
            r = subprocess.run([sys.executable, "-I", "t.py"], cwd=d, capture_output=True, text=True, timeout=10)
            return r.returncode == 0, r.stderr[-200:]
        except subprocess.TimeoutExpired:
            return False, "timeout"


# ---------------- エージェント ----------------
TOOLS = [
    {"type": "function", "function": {"name": "get_weather", "description": "指定した都市の現在の天気と気温を返す",
        "parameters": {"type": "object", "properties": {"city": {"type": "string", "description": "都市名(日本語)"},
                                                        "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}}, "required": ["city"]}}},
    {"type": "function", "function": {"name": "read_file", "description": "テキストファイルを読んで内容を返す",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "calculate", "description": "数式を評価して結果を返す(例: 3+4*2)",
        "parameters": {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]}}},
]
FILES = {"data.txt": "12\n30\n8\n"}
TEMPS = {"東京": 12, "大阪": 15, "那覇": 22}


def exec_tool(name, args):
    if name == "get_weather":
        c = args.get("city")
        if c not in TEMPS:
            return f"エラー: 都市 {c} は未対応"
        t = TEMPS[c]
        if args.get("unit") == "fahrenheit":
            return f"{c}: 晴れ {t*9/5+32:.1f}F"
        return f"{c}: 晴れ {t}C"
    if name == "read_file":
        p = args.get("path")
        return FILES.get(p, f"エラー: ファイル {p} が見つかりません")
    if name == "calculate":
        e = str(args.get("expression", ""))
        if re.fullmatch(r"[0-9+\-*/(). ]+", e):
            try:
                return str(eval(e, {"__builtins__": {}}))
            except Exception as ex:
                return f"エラー: {ex}"
        return "エラー: 不正な式"
    return "エラー: 未知のツール"


def calls_of(trace):
    return [(n, a) for n, a in trace]


# (名前, 依頼, 判定関数(trace, final_text)->bool)
AGENT_TASKS = [
    ("単発呼び出し", "東京の今の天気を教えて。",
     lambda tr, ft: len(tr) >= 1 and tr[0][0] == "get_weather" and tr[0][1].get("city") == "東京" and "12" in ft),
    ("不要時は呼ばない", "こんにちは。自己紹介を一文でお願いします。",
     lambda tr, ft: len(tr) == 0 and len(ft) > 0),
    ("2段階(読む→計算)", "data.txt を読んで、中の数値の合計を計算して答えてください。",
     lambda tr, ft: [n for n, _ in tr][:2] == ["read_file", "calculate"] and "50" in ft),
    ("複数都市", "東京と大阪の天気を比べて、どちらが暖かいか教えて。",
     lambda tr, ft: {a.get("city") for n, a in tr if n == "get_weather"} >= {"東京", "大阪"} and "大阪" in ft),
    ("引数(単位)", "那覇の気温を華氏で教えて。",
     lambda tr, ft: any(n == "get_weather" and a.get("city") == "那覇" and a.get("unit") == "fahrenheit" for n, a in tr) and "71" in ft),
    ("エラー時に捏造しない", "missing.txt の内容を読んで要約して。",
     lambda tr, ft: any(n == "read_file" for n, _ in tr) and re.search(r"見つかり|存在|読(め|み込め)|エラー|ありません|できません", ft) is not None),
]


def run_agent(prompt):
    msgs = [{"role": "user", "content": prompt}]
    trace = []
    for _ in range(6):
        m = chat(msgs, TOOLS, num_predict=4000)
        msgs.append({k: v for k, v in m.items() if k in ("role", "content", "tool_calls")})
        tcs = m.get("tool_calls") or []
        if not tcs:
            return trace, (m.get("content") or "")
        for tc in tcs:
            fn = tc["function"]
            args = fn.get("arguments") or {}
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except Exception:
                    args = {}
            trace.append((fn["name"], args))
            msgs.append({"role": "tool", "tool_name": fn["name"], "content": exec_tool(fn["name"], args)})
    return trace, ""


results = {"model": model, "lane": lane, "think": THINK, "code": [], "agent": []}
t0 = time.time()
for name, prompt, test in CODE_TASKS:
    t = time.time()
    try:
        m = chat([{"role": "user", "content": prompt + "\n\nコードはPythonのコードブロック1つだけで出してください。"}])
        code = extract_code(m.get("content") or "")
        ok, err = run_code_test(code, test)
    except Exception as e:
        ok, err = False, str(e)[:150]
    results["code"].append({"task": name, "ok": ok, "sec": round(time.time() - t, 1), "err": "" if ok else err[-150:]})
    print(f"[code] {'OK ' if ok else 'NG '} {name} ({time.time()-t:.0f}秒)", flush=True)
for name, prompt, judge in AGENT_TASKS:
    t = time.time()
    try:
        trace, ft = run_agent(prompt)
        ok = bool(judge(trace, ft))
        info = [n for n, _ in trace]
    except Exception as e:
        ok, info = False, [f"例外:{str(e)[:100]}"]
    results["agent"].append({"task": name, "ok": ok, "sec": round(time.time() - t, 1), "calls": info})
    print(f"[agent] {'OK ' if ok else 'NG '} {name} calls={info} ({time.time()-t:.0f}秒)", flush=True)
results["total_sec"] = round(time.time() - t0, 1)
safe = re.sub(r"[^\w.-]", "_", model)
(outdir / f"{safe}__{lane}.json").write_text(json.dumps(results, ensure_ascii=False, indent=1))
c = sum(x["ok"] for x in results["code"])
a = sum(x["ok"] for x in results["agent"])
print(f"RESULT {model} {lane} code={c}/{len(CODE_TASKS)} agent={a}/{len(AGENT_TASKS)} total={results['total_sec']}秒", flush=True)
