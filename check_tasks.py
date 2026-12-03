"""Kiểm chính các task: lời giải tham chiếu của mỗi task phải PASS.
Task nào reference không PASS = task hỏng (đề sai hoặc test sai), sửa trước khi cho model chạy.
"""
from verifier import load_tasks, verify

bad = 0
for tid, t in load_tasks().items():
    ok, reason = verify(t, t["reference"])
    print(("OK  " if ok else "BAD ") + tid + ("" if ok else "  -> " + reason))
    bad += not ok
raise SystemExit(1 if bad else 0)
