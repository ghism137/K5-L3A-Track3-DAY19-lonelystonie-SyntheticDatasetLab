"""Dựng dataset CUỐI = v1 (chạy lần đầu) + các lượt được vòng sửa lỗi cứu, chấm lại bằng verifier hiện tại.

Vào : data/raw.jsonl (v1, 8 lượt mỗi đề), data/repair/raw.jsonl (vòng sửa lỗi, <= 3 vòng)
Ra  : data/final/kept.jsonl      mẫu PASS: {task_id, sample, prompt, completion, source, repair_round}
                                  source = "first_try" (PASS ngay) hoặc "repair" (PASS sau khi được sửa)
      data/final/rejected.jsonl  lượt chưa bao giờ PASS (kể cả sau sửa), kèm lý do ở vòng cuối
      data/final/pairs.jsonl     cặp (chosen, rejected) cùng prompt:
                                  source="first_try": một lượt PASS và một lượt FAIL của cùng đề
                                  source="repair":    code đã sửa (chosen) và code gốc bị FAIL (rejected)
      data/final/stats.json      số liệu tóm tắt
Dùng: python build_final.py
"""
import json
import os
from collections import defaultdict

from verifier import load_tasks, verify


def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8")]


def main():
    tasks = load_tasks()
    raw = load("data/raw.jsonl")
    rep = defaultdict(list)
    for r in load("data/repair/raw.jsonl"):
        rep[(r["task_id"], r["sample"])].append(r)
    for v in rep.values():
        v.sort(key=lambda r: r["round"])

    kept, rejected, pairs = [], [], []
    by_task = defaultdict(lambda: {"ok": [], "bad": []})
    for r in sorted(raw, key=lambda r: (r["task_id"], r["sample"])):
        k = (r["task_id"], r["sample"])
        t = tasks[r["task_id"]]
        ok, reason = verify(t, r["code"])
        if ok:
            kept.append({"task_id": k[0], "sample": k[1], "prompt": t["prompt"], "completion": r["code"],
                         "source": "first_try", "repair_round": 0})
            by_task[k[0]]["ok"].append(r)
            continue
        by_task[k[0]]["bad"].append(r)
        fixed = None
        last_reason = reason
        for rr in rep.get(k, []):
            good, why = verify(t, rr["code"])
            last_reason = why
            if good:
                fixed = rr
                break
        if fixed:
            kept.append({"task_id": k[0], "sample": k[1], "prompt": t["prompt"], "completion": fixed["code"],
                         "source": "repair", "repair_round": fixed["round"]})
            pairs.append({"task_id": k[0], "sample": k[1], "prompt": t["prompt"], "chosen": fixed["code"],
                          "rejected": r["code"], "source": "repair", "repair_round": fixed["round"]})
        else:
            rejected.append({"task_id": k[0], "sample": k[1], "code": r["code"], "reason": last_reason,
                             "repair_rounds_tried": len(rep.get(k, []))})
    for tid, d in by_task.items():
        if d["ok"] and d["bad"]:
            pairs.append({"task_id": tid, "sample": None, "prompt": tasks[tid]["prompt"], "chosen": d["ok"][0]["code"],
                          "rejected": d["bad"][0]["code"], "source": "first_try", "repair_round": 0})

    os.makedirs("data/final", exist_ok=True)

    def dump(name, rows):
        with open("data/final/" + name, "w", encoding="utf-8") as f:
            for x in rows:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")

    dump("kept.jsonl", kept)
    dump("rejected.jsonl", rejected)
    dump("pairs.jsonl", pairs)
    n_ft = sum(1 for k in kept if k["source"] == "first_try")
    stats = {"runs": len(raw), "kept": len(kept), "kept_first_try": n_ft, "kept_after_repair": len(kept) - n_ft,
             "rejected": len(rejected), "pairs": len(pairs),
             "pairs_first_try": sum(1 for p in pairs if p["source"] == "first_try"),
             "pairs_repair": sum(1 for p in pairs if p["source"] == "repair"),
             "tasks_with_a_kept_sample": len({k["task_id"] for k in kept}), "tasks": len(tasks)}
    json.dump(stats, open("data/final/stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"lượt gốc: {stats['runs']} | giữ: {stats['kept']} (PASS ngay {n_ft}, PASS sau sửa {stats['kept_after_repair']}) | "
          f"loại hẳn: {stats['rejected']}")
    print(f"cặp: {stats['pairs']} (PASS/FAIL cùng đề {stats['pairs_first_try']}, sửa lỗi {stats['pairs_repair']}) | "
          f"đề có ít nhất 1 mẫu giữ: {stats['tasks_with_a_kept_sample']}/{stats['tasks']}")


if __name__ == "__main__":
    main()
