"""Chẩn đoán một task: mỗi lượt model đúng/sai Ở TỪNG TEST (verify() chỉ báo test sai đầu tiên).

Dùng:  python diagnose.py t029_eval_expr
Ra một ma trận: hàng = lượt (sample), cột = test; "." = đúng, "X" = sai/lỗi.
Dùng để thấy model sai ở đâu (vd chỉ sai khi có toán tử một ngôi) thay vì chỉ thấy "FAIL".
"""
import json
import sys

from verifier import load_tasks, verify


def main(task_id, raw="data/raw.jsonl"):
    task = load_tasks()[task_id]
    rows = [json.loads(l) for l in open(raw, encoding="utf-8")]
    rows = [r for r in rows if r["task_id"] == task_id]
    n = len(task["tests"])
    print(f"{task_id}: {len(rows)} lượt x {n} test.  . = đúng, X = sai/lỗi\n")
    for i, t in enumerate(task["tests"]):
        print(f"  test {i:2d}: {json.dumps(t['args'], ensure_ascii=False)[:70]} -> {json.dumps(t['expected'], ensure_ascii=False)[:40]}")
    print("\nlượt  " + "".join(f"{i % 100:>3d}" for i in range(n)) + "   đúng/tổng")
    col_ok = [0] * n
    for r in sorted(rows, key=lambda r: r["sample"]):
        marks = []
        for i in range(n):
            single = {**task, "tests": [task["tests"][i]]}
            ok, _ = verify(single, r["code"])
            marks.append(ok)
            col_ok[i] += ok
        print(f"#{r['sample']:<4d} " + "".join("  ." if m else "  X" for m in marks) + f"   {sum(marks)}/{n}")
    print("đúng  " + "".join(f"{c:>3d}" for c in col_ok) + f"   (trên {len(rows)} lượt)")


if __name__ == "__main__":
    main(sys.argv[1], *(sys.argv[2:3] or ["data/raw.jsonl"]))   # tuỳ chọn: python diagnose.py <task> <raw.jsonl>
