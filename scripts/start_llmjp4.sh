#!/bin/bash
# llm-jp-4 用 llama-server 起動スクリプト
# Cursor / Continue.dev のバックエンドとして使う
#
# 使い方:
#   start_llmjp4.sh        … 4.1 の 32B-A3B（従来どおり・ポート8088）
#   start_llmjp4.sh 4.2    … 4.2 の 8B（公式GGUF Q4_K_M・ポート8089・文脈32768）
#     4.2 の GGUF は事前に取得しておく（Hugging Face: llm-jp/llm-jp-4.2-8b-thinking-GGUF）

if [ "$1" = "4.2" ]; then
    # Hugging Face のキャッシュから公式GGUFを探す（無ければ中止）
    GGUF=$(ls "$HOME"/.cache/huggingface/hub/models--llm-jp--llm-jp-4.2-8b-thinking-GGUF/snapshots/*/llm-jp-4.2-8b-thinking-Q4_K_M.gguf 2>/dev/null | head -1)
    if [ -z "$GGUF" ]; then
        echo "4.2 の GGUF が見つかりません。先に取得してください（llm-jp/llm-jp-4.2-8b-thinking-GGUF の Q4_K_M）"
        exit 1
    fi
    ALIAS="llm-jp-4.2-8b"
    PORT=8089
    CTX=32768
else
    GGUF="$HOME/.ollama/models/blobs/sha256-ca8e85cb7cea96362beee30f500c2d810e95606dac81ec8d10fd7a1b5cc3a768"
    ALIAS="llm-jp-4"
    PORT=8088
    CTX=16384
fi
LOG="/tmp/llama-server-llmjp4-$PORT.log"
# 注意: 2026-12-26 に測定用の GGUF は削除済み（4.1 32B-A3B は Ollama の blob も削除）。使う前に取得し直すこと

# すでに起動中なら何もしない
if curl -s "http://127.0.0.1:$PORT/health" | grep -q '"ok"'; then
    echo "$ALIAS は起動済みです (port $PORT)"
    exit 0
fi

echo "$ALIAS を起動中..."
llama-server \
    -m "$GGUF" \
    --alias "$ALIAS" \
    --jinja \
    --host 127.0.0.1 --port "$PORT" \
    -c "$CTX" -t 8 \
    > "$LOG" 2>&1 &

echo "PID: $! / ログ: $LOG"

# 起動待ち（最大30秒）
for i in $(seq 1 30); do
    if curl -s "http://127.0.0.1:$PORT/health" | grep -q '"ok"'; then
        echo "起動完了 → http://127.0.0.1:$PORT"
        exit 0
    fi
    sleep 1
done

echo "タイムアウト: ログを確認してください → $LOG"
exit 1
