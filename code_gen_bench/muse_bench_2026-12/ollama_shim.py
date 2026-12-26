"""Ollama の /api/chat 形式 → llama-server（OpenAI互換 /v1/chat/completions）の変換サーバー。

Ollama に載せられないモデル（例: LLM-jp-4.2。チャットテンプレートが Ollama で動かない）を、
既存ベンチ（bench_easy.py / bench_hard.py / bench_news.py。Ollama 形式で呼ぶ）にそのまま使うための橋渡し。
ベンチ側は環境変数 BENCH_API_URL=http://127.0.0.1:11500/api/chat を付けて実行する。

使い方:
  python ollama_shim.py --map llm-jp-4.2-8b=8089 --map llm-jp-4.1-32b-a3b=8090 [--port 11500]
  （モデル名=llama-serverのポート。ベンチの「モデル名」引数がこの名前になる）

変換の要点:
  - think: False → reasoning_effort=low、それ以外（True / "medium" 等）→ reasoning_effort=high
    （LLM-jp は思考を完全には切れないため、nothink レーンは「思考を最小」にする。公式の評価設定は high）
  - options.temperature / num_predict → temperature / max_tokens（num_ctx は llama-server 起動時の -c が有効）
  - tool_calls の arguments（dict ↔ JSON文字列）と tool_call_id を相互変換
  - 応答の reasoning_content は "thinking" として返す
"""
import argparse
import json
import sys
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT_MAP = {}
STATS = {"structured": 0, "text_fallback": 0}  # ツール呼び出しが構造化されて返った回数 / 本文JSONを補助解釈した回数


def parse_text_tool_call(content, tools):
    """モデルがツール呼び出しを専用チャンネルでなく本文の JSON（例: {"name":..,"arguments":{..}}、
    先頭に `<!-- functions -->` が付くこともある）で出した場合に、tool_calls として解釈する補助。
    宣言済みのツール名と一致するものだけを採用する（誤検出を避ける）。"""
    text = (content or "").replace("<!-- functions -->", "").strip()
    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()
    if not (text.startswith("{") and text.endswith("}")):
        return None
    try:
        d = json.loads(text)
    except ValueError:
        return None
    names = {t["function"]["name"] for t in (tools or [])}
    if isinstance(d, dict) and d.get("name") in names and isinstance(d.get("arguments", {}), dict):
        return [{"function": {"name": d["name"], "arguments": d.get("arguments", {})}}]
    return None


def to_openai_messages(messages):
    """Ollama 形式のメッセージを OpenAI 形式へ（assistant の tool_calls に id を付け、tool 応答と対応づける）。"""
    out, pending, n = [], [], 0
    for m in messages:
        role = m.get("role")
        if role == "assistant" and m.get("tool_calls"):
            tcs = []
            for tc in m["tool_calls"]:
                n += 1
                fn = tc["function"]
                args = fn.get("arguments") or {}
                tcs.append({"id": f"call_{n}", "type": "function",
                            "function": {"name": fn["name"], "arguments": args if isinstance(args, str) else json.dumps(args, ensure_ascii=False)}})
                pending.append((f"call_{n}", fn["name"]))
            out.append({"role": "assistant", "content": m.get("content") or "", "tool_calls": tcs})
        elif role == "tool":
            name = m.get("tool_name")
            idx = next((i for i, (_, nm) in enumerate(pending) if nm == name), 0) if pending else None
            cid = pending.pop(idx)[0] if idx is not None else "call_0"
            out.append({"role": "tool", "tool_call_id": cid, "name": name, "content": m.get("content") or ""})
        else:
            out.append({"role": role, "content": m.get("content") or ""})
    return out


def handle_chat(req):
    model = req["model"]
    port = PORT_MAP[model]
    opts = req.get("options") or {}
    think = req.get("think", False)
    body = {
        "model": model,
        "messages": to_openai_messages(req["messages"]),
        "temperature": opts.get("temperature", 0),
        "max_tokens": opts.get("num_predict", 4096),
        # reasoning_effort（LLM-jp・gpt-oss系）と enable_thinking（Nemotron系）を両方送る
        # 該当しないテンプレートは未知のkwargを無視する
        "chat_template_kwargs": {
            "reasoning_effort": "low" if think is False else "high",
            "enable_thinking": think is not False,
        },
    }
    if req.get("tools"):
        body["tools"] = req["tools"]
    r = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(body).encode(),
                               {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=3600) as resp:
        d = json.load(resp)
    msg = d["choices"][0]["message"]
    out_msg = {"role": "assistant", "content": msg.get("content") or "", "thinking": msg.get("reasoning_content") or ""}
    if msg.get("tool_calls"):
        tcs = []
        for tc in msg["tool_calls"]:
            a = tc["function"].get("arguments") or "{}"
            try:
                a = json.loads(a) if isinstance(a, str) else a
            except ValueError:
                a = {}
            tcs.append({"function": {"name": tc["function"]["name"], "arguments": a}})
        out_msg["tool_calls"] = tcs
    if out_msg.get("tool_calls"):
        STATS["structured"] += 1
    elif req.get("tools"):
        fb = parse_text_tool_call(out_msg["content"], req["tools"])
        if fb:
            out_msg["tool_calls"], out_msg["content"] = fb, ""
            STATS["text_fallback"] += 1
    usage, timings = d.get("usage", {}), d.get("timings", {})
    return {"model": model, "message": out_msg, "done": True,
            "done_reason": d["choices"][0].get("finish_reason"),
            "eval_count": usage.get("completion_tokens", 0),
            "eval_duration": int((timings.get("predicted_ms") or 1) * 1e6)}


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        data = json.dumps(STATS).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        try:
            req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            res = handle_chat(req) if self.path == "/api/chat" else {"error": "unsupported"}
            code = 200
        except Exception as e:  # noqa: BLE001  ベンチ側で例外として記録されるようエラーを返す
            res, code = {"error": f"{type(e).__name__}: {e}"[:300]}, 500
        data = json.dumps(res, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", action="append", required=True, help="モデル名=llama-serverのポート")
    ap.add_argument("--port", type=int, default=11500)
    a = ap.parse_args()
    for kv in a.map:
        k, v = kv.split("=")
        PORT_MAP[k] = int(v)
    print(f"shim 起動: 127.0.0.1:{a.port} → {PORT_MAP}", file=sys.stderr, flush=True)
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()
