"""Sinh dữ liệu: cho model chạy k lượt trên mỗi task, lưu OUTPUT THÔ vào data/raw.jsonl.

Chưa chấm ở đây. Chấm nằm ở filter.py, nên có thể chấm lại bất cứ lúc nào
(vd sau khi vá verifier) mà không phải gọi lại model.

Cấu hình đọc từ .env (không in key ra màn hình):
  API_KEY, API_BASE_URL (mặc định https://api.openai.com/v1), MODEL

Dùng:
  python generate.py --k 4 --limit-tasks 2     # chạy thử nhỏ để đo tốn kém trước
  python generate.py --k 4                      # chạy đủ
  python generate.py --backend ollama --url http://127.0.0.1:11435/api/chat --out data_mock/raw.jsonl   # mock/Ollama

Chạy lại được: lượt nào đã có trong raw.jsonl thì bỏ qua (an toàn khi bị ngắt giữa chừng).
"""
import argparse
import json
import os
import re
import time
import urllib.error
import urllib.request

from verifier import load_tasks

# Các kiểu prompt hệ thống. "code" là mặc định (dữ liệu chính). "plan" chỉ dùng cho thí nghiệm so sánh, KHÔNG trộn vào dữ liệu chính.
STYLES = {
    "code": "You are a Python programmer. Reply with ONLY one ```python code block containing the complete function. No explanation.",
    "stages": ("You are a Python programmer. Structure the solution as several small helper functions, one per stage of the "
               "problem (for example: split/parse the input, apply the core logic, format the result), each doing one thing, "
               "and a main function with the required name that calls them in order. Put ALL the functions in ONE "
               "```python code block. No explanation."),
    "plan": ("You are a Python programmer. First write a short numbered plan (at most 8 lines, NO code in the plan) that lists "
             "the rules and edge cases of the task and the steps of your algorithm. Then write the complete function in ONE "
             "```python code block. Write nothing after the code block."),
}
SYSTEM = STYLES["code"]
OLLAMA_URL = "http://localhost:11434/api/chat"
DEFAULT_BASE = "https://api.openai.com/v1"


def load_env(path=".env"):
    """Đọc KEY=VALUE vào os.environ (không ghi đè biến đã có sẵn)."""
    if not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def extract_code(text: str) -> str:
    m = re.search(r"```(?:python|py)?\s*\n(.*?)```", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    return text.strip()


def _post(url, body, headers, timeout=120):
    req = urllib.request.Request(url, json.dumps(body).encode(), headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def chat_messages(base, key, model, messages, temperature, seed, max_tokens):
    """Trả về (text, usage). Tự thử lại khi 429/5xx; bỏ temperature nếu model không nhận."""
    url = base.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": "Bearer " + key}
    body = {
        "model": model, "seed": seed, "max_completion_tokens": max_tokens, "temperature": temperature,
        "messages": messages,
    }
    for attempt in range(6):
        try:
            d = _post(url, body, headers)
            return d["choices"][0]["message"]["content"] or "", d.get("usage", {})
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:300]
            if e.code == 400 and "temperature" in msg and "temperature" in body:
                del body["temperature"]  # vd model reasoning chỉ nhận temperature mặc định
                continue
            if e.code in (429, 500, 502, 503, 504):
                wait = 2 ** attempt * 2
                print(f"  HTTP {e.code}, chờ {wait}s rồi thử lại", flush=True)
                time.sleep(wait)
                continue
            raise SystemExit(f"Lỗi API {e.code}: {msg}")  # không bao giờ in header/key
        except (urllib.error.URLError, TimeoutError) as e:
            time.sleep(2 ** attempt)
    raise SystemExit("API lỗi liên tục, dừng. Chạy lại lệnh để tiếp tục từ chỗ dở.")


def chat_openai(base, key, model, prompt, temperature, seed, max_tokens):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]
    return chat_messages(base, key, model, msgs, temperature, seed, max_tokens)


def chat_ollama(url, model, prompt, temperature, seed, max_tokens):
    body = {
        "model": model, "stream": False,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
        "options": {"temperature": temperature, "seed": seed, "num_predict": max_tokens},
    }
    d = _post(url, body, {"Content-Type": "application/json"}, timeout=600)
    return d["message"]["content"], {}


def main():
    load_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["openai", "ollama"], default="openai")
    ap.add_argument("--model", default=None, help="mặc định lấy MODEL trong .env")
    ap.add_argument("--k", type=int, default=4, help="số lượt mỗi task")
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--style", choices=list(STYLES), default="code", help="kiểu prompt hệ thống (plan = lập kế hoạch trước khi viết code)")
    ap.add_argument("--limit-tasks", type=int, default=0, help="chỉ chạy N task đầu (chạy thử)")
    ap.add_argument("--tasks", default="", help="chỉ chạy các task này, tiền tố id cách nhau bằng dấu phẩy, vd t026,t029")
    ap.add_argument("--out", default="data/raw.jsonl")
    ap.add_argument("--url", default=OLLAMA_URL, help="chỉ cho backend ollama/mock")
    args = ap.parse_args()
    global SYSTEM
    SYSTEM = STYLES[args.style]

    model = args.model or os.environ.get("MODEL", "")
    key = os.environ.get("API_KEY", "")
    base = os.environ.get("API_BASE_URL") or DEFAULT_BASE
    if args.backend == "openai" and not (key and model):
        raise SystemExit("Thiếu API_KEY hoặc MODEL trong .env")

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    done = set()
    if os.path.exists(args.out):
        with open(args.out, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                done.add((r["task_id"], r["sample"]))

    tasks = list(load_tasks().items())
    if args.tasks:
        wanted = tuple(x.strip() for x in args.tasks.split(",") if x.strip())
        tasks = [(tid, t) for tid, t in tasks if tid.startswith(wanted)]
    if args.limit_tasks:
        tasks = tasks[:args.limit_tasks]
    total_tok = 0
    with open(args.out, "a", encoding="utf-8") as out:
        for tid, t in tasks:
            for i in range(args.k):
                if (tid, i) in done:
                    continue
                t0 = time.time()
                seed = 1000 + i
                if args.backend == "openai":
                    text, usage = chat_openai(base, key, model, t["prompt"], args.temperature, seed, args.max_tokens)
                else:
                    text, usage = chat_ollama(args.url, model or "qwen2.5-coder:1.5b", t["prompt"],
                                              args.temperature, seed, args.max_tokens)
                total_tok += usage.get("total_tokens", 0)
                rec = {
                    "task_id": tid, "sample": i, "model": model, "backend": args.backend,
                    "temperature": args.temperature, "seed": seed, "style": args.style,
                    "usage": usage, "response": text, "code": extract_code(text),
                }
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                out.flush()
                print(f"{tid} #{i} {time.time() - t0:.1f}s", flush=True)
    print(f"xong. tổng token lượt này: {total_tok}")


if __name__ == "__main__":
    main()
