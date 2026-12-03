"""Chấm lại toàn bộ data/raw.jsonl bằng verifier, rồi lọc.

Ra:
  data/kept.jsonl      lượt PASS (prompt + code)  -> dataset SFT
  data/rejected.jsonl  lượt FAIL kèm lý do
  data/pairs.jsonl     cặp (PASS, FAIL) cùng task -> dùng được cho DPO
  in thống kê: mọi số đều tính từ file, người khác chạy lại ra y hệt.
"""
import json
from collections import Counter, defaultdict

from verifier import load_tasks, verify


def fail_kind(reason: str) -> str:
    """Tên lỗi chi tiết: với 'exception: test N: NameError: ...' trả 'NameError'; còn lại trả loại lỗi."""
    head = reason.split(":")[0].split(" ")[0]
    if head == "exception":
        parts = reason.split(":")
        return parts[2].strip() if len(parts) > 2 else "exception"
    return head


def main(raw="data/raw.jsonl", outdir="data"):
    import os
    os.makedirs(outdir, exist_ok=True)
    tasks = load_tasks()
    rows = [json.loads(l) for l in open(raw, encoding="utf-8")]
    kept, rejected = [], []
    by_task = defaultdict(list)
    for r in rows:
        ok, reason = verify(tasks[r["task_id"]], r["code"])
        r = {**r, "passed": ok, "reason": reason}
        by_task[r["task_id"]].append(r)
        (kept if ok else rejected).append(r)

    def dump(path, items):
        with open(path, "w", encoding="utf-8") as f:
            for x in items:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")

    dump(outdir + "/kept.jsonl", [
        {"task_id": r["task_id"], "prompt": tasks[r["task_id"]]["prompt"], "completion": r["code"]} for r in kept])
    dump(outdir + "/rejected.jsonl", rejected)

    pairs = []
    for tid, rs in by_task.items():
        good = [r for r in rs if r["passed"]]
        bad = [r for r in rs if not r["passed"]]
        if good and bad:
            pairs.append({"task_id": tid, "prompt": tasks[tid]["prompt"],
                          "chosen": good[0]["code"], "rejected": bad[0]["code"], "reject_reason": bad[0]["reason"]})
    dump(outdir + "/pairs.jsonl", pairs)

    n_tasks = len(by_task)
    mixed = sum(1 for rs in by_task.values() if 0 < sum(r["passed"] for r in rs) < len(rs))
    all_pass = sum(1 for rs in by_task.values() if all(r["passed"] for r in rs))
    all_fail = sum(1 for rs in by_task.values() if not any(r["passed"] for r in rs))
    print(f"lượt: {len(rows)} | PASS: {len(kept)} | FAIL: {len(rejected)} | pass rate: {len(kept)/max(len(rows),1):.1%}")
    print(f"task: {n_tasks} | toàn PASS: {all_pass} | toàn FAIL: {all_fail} | có cả PASS lẫn FAIL: {mixed}")
    print(f"cặp PASS/FAIL (DPO): {len(pairs)}")
    print("lý do FAIL:", dict(Counter(r["reason"].split(":")[0] for r in rejected)))
    kinds = Counter(fail_kind(r["reason"]) for r in rejected)
    print("kiểu lỗi chi tiết (tên exception nếu có):", dict(kinds.most_common()))

    # Thống kê theo nhãn (`categories` là danh sách trong từng tasks/*.json, nhãn chủ quan).
    # Một đề có nhiều nhãn thì được tính vào MỖI nhóm đó, nên tổng các nhóm có thể lớn hơn tổng đề.
    cats = defaultdict(lambda: {"tasks": 0, "runs": 0, "pass": 0, "all_pass": 0, "all_fail": 0, "mixed": 0})
    for tid, rs in by_task.items():
        p = sum(r["passed"] for r in rs)
        for name in tasks[tid].get("categories") or ["(chưa gắn nhãn)"]:
            c = cats[name]
            c["tasks"] += 1; c["runs"] += len(rs); c["pass"] += p
            if p == len(rs): c["all_pass"] += 1
            elif p == 0: c["all_fail"] += 1
            else: c["mixed"] += 1
    print("\nnhóm              task  lượt  PASS  pass rate  toàn PASS/toàn FAIL/giữa")
    for name, c in sorted(cats.items()):
        print(f"{name:16s}{c['tasks']:6d}{c['runs']:6d}{c['pass']:6d}{c['pass']/c['runs']:10.1%}  "
              f"{c['all_pass']}/{c['all_fail']}/{c['mixed']}")
    print("(đề nhiều nhãn được đếm ở mỗi nhóm; mỗi nhóm chỉ vài đề, chỉ mang tính mô tả)")

    print("\ntask            pass/k")
    for tid in sorted(by_task):
        rs = by_task[tid]
        print(f"{tid:28s}{sum(r['passed'] for r in rs)}/{len(rs)}  {tasks[tid].get('categories', '?')}")

    with open(outdir + "/stats.json", "w", encoding="utf-8") as f:
        json.dump({"runs": len(rows), "pass": len(kept), "fail": len(rejected), "tasks": n_tasks,
                   "all_pass": all_pass, "all_fail": all_fail, "mixed": mixed, "pairs": len(pairs),
                   "fail_reasons": dict(Counter(r["reason"].split(":")[0] for r in rejected)),
                   "fail_kinds": dict(kinds), "by_category": cats}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw.jsonl")
    ap.add_argument("--outdir", default="data")
    a = ap.parse_args()
    main(a.raw, a.outdir)
