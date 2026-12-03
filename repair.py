"""Vòng sửa lỗi: cho model xem LÝ DO FAIL của verifier rồi thử lại, tối đa R vòng.

Điểm xuất phát: các lượt FAIL đã có trong data/rejected.jsonl (do filter.py ghi).
Với mỗi lượt FAIL ta dựng hội thoại: [system, đề, câu trả lời cũ của model, phản hồi] rồi để model sửa.

PHẢN HỒI KHÔNG ĐƯỢC LỘ ĐÁP ÁN ĐÚNG. Lý do FAIL gốc có `expected=...` (đáp án của test ẩn), nên
`feedback()` cắt bỏ phần đó: model chỉ thấy đầu vào, đầu ra của chính nó, hoặc thông báo lỗi.
Kết quả ghi vào data/repair/raw.jsonl (mỗi dòng là một vòng sửa), KHÔNG trộn vào dữ liệu chính.

Dùng:  python repair.py --rounds 3
Chạy lại được: lượt đã sửa xong hoặc đã đủ số vòng thì bỏ qua.
"""
import argparse
import json
import os
import re

from generate import DEFAULT_BASE, STYLES, chat_messages, extract_code, load_env
from verifier import load_tasks, verify


def feedback(reason: str) -> str:
    """Biến lý do FAIL thành phản hồi cho model, KHÔNG chứa đáp án mong đợi."""
    kind = reason.split(":")[0].split(" ")[0]
    if kind == "wrong_answer":
        m = re.search(r"args=(.*?) got=(.*) expected=", reason, re.S)
        if m:
            return ("Your function was run on a hidden test and returned a wrong answer.\n"
                    f"Input arguments: {m.group(1)[:300]}\nYour output: {m.group(2)[:300]}\n"
                    "The expected output is not shown. Fix the function and reply with ONE complete ```python code block.")
    if kind == "exception":
        m = re.match(r"exception: test \d+: (.*)", reason, re.S)
        return ("Your function raised an exception on a hidden test: "
                f"{(m.group(1) if m else reason)[:300]}\nFix the function and reply with ONE complete ```python code block.")
    if kind == "timeout":
        return "Your function took too long (timeout) on a hidden test. Fix it and reply with ONE complete ```python code block."
    return f"Your code failed: {reason[:300]}\nFix it and reply with ONE complete ```python code block."


def hardcode_suspect(task, code):
    """Dấu hiệu thô: đầu vào của một test ẩn xuất hiện nguyên văn trong code (có thể là hardcode)."""
    for t in task["tests"]:
        for a in t["args"]:
            lit = json.dumps(a, ensure_ascii=False)
            if len(lit) >= 6 and (lit in code or repr(a) in code):
                return True
    return False


def main():
    load_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="data/rejected.jsonl")
    ap.add_argument("--out", default="data/repair/raw.jsonl")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--model", default=None)
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--style", choices=list(STYLES), default="code", help="phải trùng kiểu prompt đã dùng khi sinh lượt gốc")
    args = ap.parse_args()
    SYSTEM = STYLES[args.style]
    model = args.model or os.environ.get("MODEL", "")
    key = os.environ.get("API_KEY", "")
    base = os.environ.get("API_BASE_URL") or DEFAULT_BASE
    if not (key and model):
        raise SystemExit("Thiếu API_KEY hoặc MODEL trong .env")

    tasks = load_tasks()
    src = [json.loads(l) for l in open(args.src, encoding="utf-8")]
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    state = {}  # (task, sample) -> (đã xong?, vòng cuối)
    if os.path.exists(args.out):
        for l in open(args.out, encoding="utf-8"):
            r = json.loads(l)
            k = (r["task_id"], r["sample"])
            state[k] = (r["passed"] or r["round"] >= args.rounds, r["round"])

    with open(args.out, "a", encoding="utf-8") as out:
        for r0 in src:
            tid, smp = r0["task_id"], r0["sample"]
            if state.get((tid, smp), (False, 0))[0]:
                continue
            task = tasks[tid]
            msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task["prompt"]},
                    {"role": "assistant", "content": r0["response"]}]
            reason = r0["reason"]
            start = state.get((tid, smp), (False, 0))[1]
            if start:  # tiếp tục dở dang: bỏ qua, chạy lại từ đầu cho đơn giản và tái lập
                pass
            for rnd in range(1, args.rounds + 1):
                fb = feedback(reason)
                msgs.append({"role": "user", "content": fb})
                text, usage = chat_messages(base, key, model, msgs, args.temperature, 1000 + smp + 100 * rnd, args.max_tokens)
                code = extract_code(text)
                ok, reason = verify(task, code)
                rec = {"task_id": tid, "sample": smp, "round": rnd, "model": model, "feedback": fb,
                       "response": text, "code": code, "passed": ok, "reason": reason, "usage": usage,
                       "hardcode_suspect": hardcode_suspect(task, code) if ok else False}
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                out.flush()
                print(f"{tid} #{smp} vòng {rnd}: {'PASS' if ok else 'FAIL'}", flush=True)
                if ok:
                    break
                msgs.append({"role": "assistant", "content": text})


if __name__ == "__main__":
    main()
