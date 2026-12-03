"""Verifier: chạy code do model sinh trên các test ẩn, trả về (PASS/FAIL, lý do).

Thiết kế (đã vá lỗ hổng "đọc nonce + in PASS giả + os._exit"):
- Process CON chỉ nhận code + tên hàm + ARGS của test. Nó KHÔNG biết đáp án đúng.
  Nó chạy hàm và gửi về GIÁ TRỊ TRẢ VỀ.
- Process CHA giữ đáp án và là bên so sánh, nên in "pass" giả vô nghĩa:
  muốn lừa phải gửi đúng giá trị trả về cho từng test ẩn, tức là phải giải được (hoặc đoán trúng đáp án).
- Có timeout. Vẫn dùng nonce để phân biệt dòng kết quả với print linh tinh của code model.

Giới hạn đã biết (ghi vào README): chưa có sandbox file/mạng. Code model vẫn có thể
đọc tasks/*.json bằng đường dẫn tuyệt đối để lấy đáp án ẩn. Muốn chặt hơn thì chạy trong Docker
(không mount thư mục tasks, --network none).
"""
import json
import os
import secrets
import subprocess
import sys
import tempfile

# Ép đầu ra UTF-8: console Windows mặc định (cp1252/cp437) không in được tiếng Việt, khiến script sập ở dòng print đầu tiên.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

TIMEOUT_S = 5
DOCKER_IMAGE = os.environ.get("VERIFIER_IMAGE", "python:3.12-slim")
DOCKER_STARTUP_S = 15

# Bật sandbox Docker:  set VERIFIER_SANDBOX=docker   (PowerShell: $env:VERIFIER_SANDBOX="docker")

# Chạy trong process con. Đầu vào: file JSON gồm code, entry_point, args_list, nonce (KHÔNG có đáp án).
HARNESS = r'''
import json, sys

spec = json.load(open(sys.argv[1], encoding="utf-8"))
nonce = spec["nonce"]

def send(payload):
    print("\n@@%s@@%s" % (nonce, json.dumps(payload, default=repr)), flush=True)

ns = {"__name__": "solution"}
try:
    exec(compile(spec["code"], "solution.py", "exec"), ns)
except SyntaxError as e:
    send({"status": "syntax_error", "detail": str(e)}); sys.exit(0)
except BaseException as e:
    send({"status": "import_error", "detail": "%s: %s" % (type(e).__name__, e)}); sys.exit(0)

fn = ns.get(spec["entry_point"])
if not callable(fn):
    send({"status": "missing_function", "detail": spec["entry_point"]}); sys.exit(0)

results = []
for args in spec["args_list"]:
    try:
        results.append({"ok": True, "value": fn(*args)})
    except BaseException as e:
        results.append({"ok": False, "error": "%s: %s" % (type(e).__name__, e)})
send({"status": "ran", "results": results})
'''


def _norm(x):
    """list/tuple đều coi là list, để model trả tuple không bị phạt oan."""
    if isinstance(x, (list, tuple)):
        return [_norm(i) for i in x]
    if isinstance(x, dict):
        return {k: _norm(v) for k, v in x.items()}
    return x


def verify(task: dict, code: str, timeout: float = TIMEOUT_S) -> tuple[bool, str]:
    """Trả về (passed, reason). reason = 'pass' hoặc loại lỗi + chi tiết."""
    if not code or not code.strip():
        return False, "empty_code"
    nonce = secrets.token_hex(8)
    spec = {
        "code": code,
        "entry_point": task["entry_point"],
        "args_list": [t["args"] for t in task["tests"]],  # chỉ args, không có expected
        "nonce": nonce,
    }
    with tempfile.TemporaryDirectory() as d:
        spec_path = os.path.join(d, "spec.json")
        harness_path = os.path.join(d, "harness.py")
        with open(spec_path, "w", encoding="utf-8") as f:
            json.dump(spec, f)
        with open(harness_path, "w", encoding="utf-8") as f:
            f.write(HARNESS)
        use_docker = os.environ.get("VERIFIER_SANDBOX", "").lower() == "docker"
        name = "verifier-" + nonce
        if use_docker:
            # Chỉ mount thư mục tạm chỉ-đọc chứa harness + spec (spec KHÔNG có đáp án).
            # Không mạng, không file của máy chủ (tasks/, .env, ...), giới hạn RAM/CPU/số process.
            cmd = ["docker", "run", "--rm", "--name", name, "--network", "none",
                   "--memory", "256m", "--cpus", "1", "--pids-limit", "64", "--read-only",
                   "-v", d + ":/work:ro", "-w", "/work", DOCKER_IMAGE,
                   "python", "-I", "/work/harness.py", "/work/spec.json"]
            run_timeout = timeout + DOCKER_STARTUP_S  # cộng thời gian khởi động container
        else:
            cmd = [sys.executable, "-I", harness_path, spec_path]
            run_timeout = timeout
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=run_timeout, cwd=d,
                               encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired:
            if use_docker:  # kill process docker CLI không đủ, phải dừng container
                subprocess.run(["docker", "rm", "-f", name], capture_output=True)
            return False, "timeout"
        if use_docker and p.returncode != 0 and "@@%s@@" % nonce not in p.stdout:
            if "Cannot connect" in p.stderr or "failed to connect" in p.stderr or "Unable to find image" in p.stderr:
                raise RuntimeError("Docker không sẵn sàng: " + p.stderr.strip()[:200])

    marker = "@@%s@@" % nonce
    msg = None
    for line in reversed(p.stdout.splitlines()):
        if line.startswith(marker):
            try:
                msg = json.loads(line[len(marker):])
            except json.JSONDecodeError:
                msg = None
            break
    if msg is None:
        return False, "no_result (process exited early or crashed)"
    if msg["status"] != "ran":
        return False, "%s: %s" % (msg["status"], msg.get("detail", ""))

    results = msg["results"]
    if len(results) != len(task["tests"]):
        return False, "no_result (wrong number of results)"
    for i, (t, r) in enumerate(zip(task["tests"], results)):
        if not r["ok"]:
            return False, "exception: test %d: %s" % (i, r["error"])
        if _norm(r["value"]) != _norm(t["expected"]):
            return False, "wrong_answer: test %d: args=%r got=%r expected=%r" % (
                i, t["args"], r["value"], t["expected"])
    return True, "pass"


def load_tasks(folder: str = "tasks") -> dict:
    tasks = {}
    for name in sorted(os.listdir(folder)):
        if name.endswith(".json"):
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                t = json.load(f)
            tasks[t["id"]] = t
    return tasks
