"""So sánh các phiên bản quy trình sinh dữ liệu, chấm lại TỪ CODE THÔ bằng verifier hiện tại.

  v1            prompt chỉ-code                 data/raw.jsonl
  v2            prompt lập-kế-hoạch-trước       data/v2_plan/raw.jsonl
  v1 + sửa lỗi  v1 rồi vòng sửa lỗi (<=3 vòng)  data/repair/raw.jsonl
  v2 + sửa lỗi  v2 rồi vòng sửa lỗi (<=3 vòng)  data/v2_plan_repair/raw.jsonl

Cùng model, cùng 35 đề, cùng k và seed. Mỗi lượt cho tối đa 1 mẫu PASS (PASS ngay, hoặc PASS sau sửa lỗi).
Dùng:  python compare.py        (ghi data/compare.json)
"""
import json
import math
import os
from collections import defaultdict

from verifier import load_tasks, verify

ARMS = [
    ("v1", "data/raw.jsonl", None),
    ("v2", "data/v2_plan/raw.jsonl", None),
    ("v1+sửa", None, ("v1", "data/repair/raw.jsonl")),
    ("v2+sửa", None, ("v2", "data/v2_plan_repair/raw.jsonl")),
    ("sol v2", "data/v2_plan_sol/raw.jsonl", None),            # gpt-5.6-sol, prompt v2, k=4
    ("sol v2+sửa", None, ("sol v2", "data/v2_plan_sol_repair/raw.jsonl")),
]


def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []


def sign_test(a, b):
    """Kiểm định dấu hai phía trên chênh lệch theo đề (bỏ các đề hòa)."""
    wins = sum(1 for x, y in zip(a, b) if y > x)
    loss = sum(1 for x, y in zip(a, b) if y < x)
    n = wins + loss
    if n == 0:
        return wins, loss, 1.0
    p = 2 * sum(math.comb(n, i) for i in range(min(wins, loss) + 1)) / 2 ** n
    return wins, loss, min(1.0, p)


def main():
    tasks = load_tasks()
    tids = sorted(tasks)
    base, usage, calls, fixed = {}, {}, {}, {}
    # chấm lại các arm gốc
    for name, raw, rep in ARMS:
        if raw and os.path.exists(raw):
            rows = load(raw)
            g = {}
            for r in rows:
                ok, _ = verify(tasks[r["task_id"]], r["code"])
                g[(r["task_id"], r["sample"])] = ok
            base[name] = g
            usage[name] = sum(r["usage"].get("total_tokens", 0) for r in rows)
            calls[name] = len(rows)
    # chấm lại các arm sửa lỗi
    for name, raw, rep in ARMS:
        if rep and os.path.exists(rep[1]) and rep[0] in base:
            parent, path = rep
            recs = load(path)
            byk = defaultdict(list)
            for r in recs:
                byk[(r["task_id"], r["sample"])].append(r)
            f = {}
            for k, v in byk.items():
                v.sort(key=lambda r: r["round"])
                f[k] = next((r["round"] for r in v if verify(tasks[k[0]], r["code"])[0]), None)
            base[name] = dict(base[parent])
            for k, rnd in f.items():
                if rnd:
                    base[name][k] = True
            fixed[name] = f
            usage[name] = usage[parent] + sum(r["usage"].get("total_tokens", 0) for r in recs)
            calls[name] = calls[parent] + len(recs)

    res = {}
    for name, g in base.items():
        per = {t: sum(1 for (tt, _), ok in g.items() if tt == t and ok) for t in tids}
        n_runs = {t: sum(1 for (tt, _) in g if tt == t) for t in tids}
        runs, ok = len(g), sum(g.values())
        full = sum(1 for t in tids if n_runs[t] and per[t] == n_runs[t])
        none = sum(1 for t in tids if n_runs[t] and per[t] == 0)
        mixed = sum(1 for t in tids if n_runs[t] and 0 < per[t] < n_runs[t])
        res[name] = {"runs": runs, "pass": ok, "pass_rate": ok / runs if runs else 0, "tasks_all_pass": full,
                     "tasks_all_fail": none, "tasks_mixed": mixed, "tasks_with_a_pass": sum(1 for t in tids if per[t] > 0),
                     "runs_per_task": n_runs, "tokens": usage[name], "api_calls": calls[name],
                     "tokens_per_pass": usage[name] / ok if ok else None, "per_task": per}
        if name in fixed:
            f = fixed[name]
            res[name]["repair"] = {"failed_runs_tried": len(f), "fixed": sum(1 for v in f.values() if v),
                                   "fixed_round1": sum(1 for v in f.values() if v == 1),
                                   "fixed_round2": sum(1 for v in f.values() if v == 2),
                                   "fixed_round3": sum(1 for v in f.values() if v == 3)}

    names = [a[0] for a in ARMS if a[0] in res]
    print(f"{'phiên bản':10s}{'lượt':>6s}{'PASS':>6s}{'tỷ lệ':>8s}{'đề toàn PASS':>13s}{'toàn FAIL':>10s}{'giữa':>6s}{'đề có PASS':>11s}{'token':>10s}{'gọi':>6s}{'token/PASS':>11s}")
    for n in names:
        r = res[n]
        tpp = f"{r['tokens_per_pass']:.0f}" if r["tokens_per_pass"] else "-"
        print(f"{n:10s}{r['runs']:6d}{r['pass']:6d}{r['pass_rate']:8.1%}{r['tasks_all_pass']:13d}{r['tasks_all_fail']:10d}{r['tasks_mixed']:6d}{r['tasks_with_a_pass']:11d}{r['tokens']:10d}{r['api_calls']:6d}{tpp:>11s}")
    for n in names:
        if "repair" in res[n]:
            x = res[n]["repair"]
            print(f"  {n}: thử sửa {x['failed_runs_tried']} lượt FAIL, sửa được {x['fixed']} (vòng 1: {x['fixed_round1']}, vòng 2: {x['fixed_round2']}, vòng 3: {x['fixed_round3']})")
    print("\ntheo đề: số lượt PASS / số lượt (" + " | ".join(names) + ")")
    for t in tids:
        row = [f"{res[n]['per_task'][t]}/{res[n]['runs_per_task'][t]}" for n in names]
        if len(set(row)) > 1 or any(x.split("/")[0] != x.split("/")[1] for x in row):
            print(f"  {t:28s}" + " | ".join(row))
    w, l, p = sign_test([res["v1"]["per_task"][t] for t in tids], [res["v2"]["per_task"][t] for t in tids]) if "v2" in res else (0, 0, 1)
    print(f"\nv2 so với v1 (theo đề, PASS ngay không sửa): v2 hơn ở {w} đề, kém ở {l} đề, kiểm định dấu p = {p:.3f}")
    if "sol v2" in res and "v2" in base:
        sub = lambda g: {t: sum(1 for (tt, sm), ok in g.items() if tt == t and sm < 4 and ok) for t in tids}
        mini4, sol4, mini1 = sub(base["v2"]), sub(base["sol v2"]), sub(base["v1"])
        n_m, n_s = sum(mini4.values()), sum(sol4.values())
        w2, l2, p2 = sign_test([mini4[t] for t in tids], [sol4[t] for t in tids])
        print(f"\nso sánh mô hình, cùng prompt v2, cùng 4 seed đầu (140 lượt mỗi bên): gpt-4o-mini {n_m}/140, gpt-5.6-sol {n_s}/140; "
              f"sol hơn ở {w2} đề, kém ở {l2} đề, kiểm định dấu p = {p2:.4f}")
        print(f"  (gpt-4o-mini v1 trên 4 seed đầu: {sum(mini1.values())}/140)")
        res["_model_compare_first4seeds"] = {"mini_v2_pass": n_m, "sol_v2_pass": n_s, "mini_v1_pass": sum(mini1.values()),
                                             "sol_better": w2, "sol_worse": l2, "sign_p": p2}
    json.dump({"arms": res, "v2_vs_v1_sign_test": {"better": w, "worse": l, "p": p}}, open("data/compare.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
