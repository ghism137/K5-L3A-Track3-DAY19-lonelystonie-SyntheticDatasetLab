# LAB 19 · Dataset code Python có verifier

Bài làm cá nhân. Đề gốc: [LAB_BRIEF.md](LAB_BRIEF.md) · cách chấm: [RUBRIC.md](RUBRIC.md) · thông tin: [TEAM.md](TEAM.md) · **phân tích đầy đủ, so sánh phiên bản, kiểm tra trước khi nộp: [REPORT.md](REPORT.md)**.

## 1. Làm gì
Environment cho **viết hàm Python**: mỗi task là mô tả một hàm; model viết hàm; verifier chạy trên test ẩn và trả PASS/FAIL kèm lý do. Chạy mỗi đề nhiều lượt, giữ lượt PASS (SFT), ghép cặp PASS/FAIL (DPO), và cho model sửa lỗi dựa trên lý do FAIL.
- **Task:** 35 đề (`tasks/`, tự viết, có lời giải tham chiếu và 6–19 test ẩn), 5 nhóm: text, math, parsing, data-structure, graph. Đợt 1 (25 đề) quá dễ nên đợt 2 (10 đề khó) được viết **sau khi thấy kết quả đợt 1**.
- **Model:** `gpt-4o-mini` qua API OpenAI (**trả phí**, không miễn phí), temperature 1.0, 8 lượt mỗi đề (seed 1000–1007), 72.309 token cho lần chạy chính (đo từ `usage`).

## 2. Verifier kiểm gì
Code model chạy trong process con riêng (timeout 5 giây). Process con **chỉ nhận đầu vào và trả giá trị hàm**; process cha giữ đáp án và so sánh, nên code gian lận không tự in "PASS" được. Lý do FAIL: `empty_code`, `syntax_error`, `import_error`, `missing_function`, `exception`, `wrong_answer`, `timeout`, `no_result`. Chế độ Docker (`VERIFIER_SANDBOX=docker`) cô lập thêm file và mạng. Kiểm đề: `python check_tasks.py` (lời giải tham chiếu của mọi đề phải PASS). Chi tiết: [verifier.py](verifier.py).

## 3. Số liệu (tính lại bằng `filter.py`, `build_final.py`)
| | |
|---|---|
| Lần chạy chính (v1): lượt / PASS / FAIL | 280 / 240 / 40 (85,7%) |
| Đề toàn PASS / toàn FAIL / có cả hai | 25 / 2 / 8; 8 cặp PASS/FAIL |
| Lý do FAIL | `wrong_answer` 28, `exception` 11, `syntax_error` 1 |
| **Dataset cuối** (`data/final/`): giữ | **259** = 240 PASS ngay + 19 PASS sau vòng sửa lỗi |
| Loại hẳn (kèm lý do) / cặp chosen-rejected | 21 / 27 (8 PASS-FAIL + 19 từ sửa lỗi) |
| Đề có ít nhất 1 mẫu giữ | 35/35 (trước sửa lỗi: 33/35) |

Mẫu giữ có trường `source` (`first_try` hay `repair`) để lọc. Vòng sửa lỗi (`repair.py`) đưa lại cho model đầu vào và đầu ra sai của chính nó, **không đưa đáp án đúng**; thử tối đa 3 vòng, cứu 19/40 lượt FAIL.

**So sánh phiên bản** (cùng model, đề, seed; `python compare.py`):
| Phiên bản | PASS / 280 | Token | Ghi chú |
|---|--:|--:|---|
| v1: prompt chỉ-code | 240 | 72k | nền |
| v2: prompt "lập kế hoạch trước" | 249 | 132k | hơn 7 đề, kém 2 đề, p = 0,18: chưa chứng minh được; **không áp dụng** |
| **v1 + sửa lỗi** | **259** | 147k | **áp dụng** cho dataset cuối |
| v2 + sửa lỗi | 258 | 232k | không hơn v1 + sửa lỗi, tốn hơn |

`gpt-5.6-sol` (prompt v2, k=4, 35 đề): 140/140 PASS, so với `gpt-4o-mini` 122/140 trên cùng 4 seed. Bộ đề bão hòa với model mạnh (không còn FAIL, không còn cặp), nên dataset cuối dùng `gpt-4o-mini`. Mọi so sánh dùng chính bộ đề đã dùng để phát triển prompt, nên đọc là gợi ý, không phải ước lượng tổng quát.

## 4. Đã thử lừa verifier (`python -m exploits.run_exploits`, 11 bài)
Hardcode theo ví dụ, `sys.exit`, `os._exit`, in "PASS" giả, vòng lặp vô hạn, code rỗng, thiếu hàm, trả đúng đầu vào, đọc nonce từ bộ nhớ: **bị chặn**. Bản đầu của verifier bị lách bởi "đọc nonce + in verdict giả + `os._exit(0)`": **đã vá** (cho process con không biết đáp án). Bài "đọc đáp án từ `tasks/*.json` bằng đường dẫn tuyệt đối" **vẫn lách được ở chế độ thường**, bị chặn ở chế độ Docker (11/11 FAIL). Một PASS giả khác (làm tròn hai lần ở `t026`) được phát hiện qua vòng sửa lỗi và vá bằng cách thêm test.

## 5. Giới hạn và còn thiếu
- **Không miễn phí:** dùng API trả phí (đề yêu cầu miễn phí). Backend Ollama có trong `generate.py` nhưng chưa chạy với model thật.
- **Chưa đọc tay các lượt PASS** (chỉ quét tự động); PASS giả có thể còn ở các đề khác. Docker mới chấm lại dữ liệu v1; dữ liệu v2, sửa lỗi và `gpt-5.6-sol` chỉ chấm ở chế độ thường.
- Test do tôi viết (sinh từ lời giải tham chiếu), chưa ai khác xem lại. **Test của `t019`, `t026`, `t027` được thêm sau khi thấy kết quả** (nhật ký ở REPORT.md mục 4).
- Dataset nhỏ (35 đề, một model, một ngôn ngữ, hàm thuần), nhãn nhóm đề là phán đoán chủ quan. Chưa train mô hình. Dữ liệu sinh từ API OpenAI: cần xem điều khoản của nhà cung cấp trước khi dùng để huấn luyện.

## 6. Chạy lại
```
python check_tasks.py                          # 35 đề OK (lời giải tham chiếu PASS)
python generate.py --k 8                       # cần .env (API_KEY, MODEL); sinh data/raw.jsonl
python filter.py                               # chấm lại, lọc, in số liệu (không cần API)
python repair.py --rounds 3                    # vòng sửa lỗi -> data/repair/
python build_final.py                          # dataset cuối -> data/final/
python compare.py                              # so sánh các phiên bản
python -m exploits.run_exploits                # bài thử lừa verifier
```
Chế độ Docker: đặt `VERIFIER_SANDBOX=docker` (cần image `python:3.12-slim`). Cấu hình API trong `.env` (xem `.env.example`).

## 7. Dùng AI coding assistant (Claude Code), mức phụ thuộc cao
AI viết bộ mã, đề và bản nháp tài liệu. Tác giả định hướng, chọn đánh đổi, chạy kiểm và phản biện (ví dụ chỉ ra lỗi gắn một nhãn cho `t029`). AI từng sai ba lần (một con số, nhãn `t029`) và được sửa; mọi số trong báo cáo lấy từ script chứ không từ lời AI. Nhận xét đầy đủ do chính trợ lý AI viết theo cho phép của tác giả: [REPORT.md](REPORT.md), Phụ lục A, mục 7.

`tasks/` đề · `verifier.py` · `generate.py` · `filter.py` · `repair.py` · `build_final.py` · `compare.py` · `diagnose.py` · `exploits/` · `data/` (`final/` là dataset nộp; còn lại là dữ liệu thô và thí nghiệm)
