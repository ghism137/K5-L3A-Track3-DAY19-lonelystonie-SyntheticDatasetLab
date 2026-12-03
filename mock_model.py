"""Model GIẢ giả lập endpoint Ollama /api/chat, chỉ để kiểm đường ống generate -> filter.
KHÔNG dùng số liệu từ đây cho bài nộp (đây không phải model thật).

Hành vi theo seed (1000 + i), i = số thứ tự lượt:
  i%4==0  trả lời ĐÚNG (lời giải tham chiếu), trong khối ```python
  i%4==1  SAI: hàm trả None
  i%4==2  ĐÚNG nhưng không có khối ``` (kiểm extract_code dự phòng)
  i%4==3  LỖI CÚ PHÁP
=> với k=4: mỗi đề đúng 2/4 PASS. Kỳ vọng biết trước nên so được với filter.py.

Chạy:  python mock_model.py   (cổng 11435)
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from verifier import load_tasks

TASKS = load_tasks()
BY_PROMPT = {t["prompt"]: t for t in TASKS.values()}


def answer(task, i):
    ref, entry = task["reference"], task["entry_point"]
    m = i % 4
    if m == 0:
        return "```python\n%s```" % ref
    if m == 1:
        return "```python\ndef %s(*args):\n    return None\n```" % entry
    if m == 2:
        return ref
    return "```python\ndef %s(:\n    return 1\n```" % entry


class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        prompt = body["messages"][-1]["content"]
        i = body["options"]["seed"] - 1000
        text = answer(BY_PROMPT[prompt], i)
        out = json.dumps({"message": {"role": "assistant", "content": text}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("mock model tại http://localhost:11435")
    HTTPServer(("127.0.0.1", 11435), H).serve_forever()
