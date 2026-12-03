# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): lonelystonie
- Lớp: `L3A`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): GitHub repo https://github.com/ghism137/K5-L3A-Track3-DAY19-lonelystonie-SyntheticDatasetLab (nhánh `main`); báo cáo một trang ở [README.md](README.md)
- Task nhóm chọn: viết hàm Python từ mô tả. Verifier chạy hàm của model trên test ẩn và trả PASS/FAIL kèm lý do; 35 đề, 5 nhóm (text, math, parsing, data-structure, graph)

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên       | MSSV          | Vai                                                              |
| --: | --------------- | ------------- | ---------------------------------------------------------------- |
|   1 | Trần Thái Hưng  | 2A202603557   | Làm một mình: Environment, Verifier, Dataset và README           |
|   2 |                 |               |                                                                  |
|   3 |                 |               |                                                                  |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## TranThaiHung-2A202603557

### Phần việc phụ trách

Làm một mình cả hai phần của lab: phần 1 (environment, verifier) và phần 2 (sinh, chấm, lọc). File chính: [make_tasks.py](make_tasks.py) và `tasks/` (đề), [verifier.py](verifier.py), [generate.py](generate.py), [filter.py](filter.py), `exploits/` (bài thử lừa), [README.md](README.md).

### Đóng góp cụ thể

- **Task và verifier.** Mỗi đề là một mô tả hàm Python kèm lời giải tham chiếu và test ẩn (35 đề, 6–19 test mỗi đề). Verifier chạy code model trong process con có timeout, chỉ gửi đầu vào vào process con rồi so giá trị trả về với đáp án ở process cha, và trả PASS hoặc FAIL kèm lý do (`syntax_error`, `exception`, `wrong_answer`, `timeout`, ...). `python check_tasks.py` kiểm lời giải tham chiếu của mọi đề phải PASS.
- **Ca đã thử lừa.** 11 bài thử (hardcode, `sys.exit`, `os._exit`, in PASS giả, vòng lặp vô hạn, đọc nonce từ bộ nhớ, đọc đáp án từ file, ...). Bản verifier đầu bị lách bởi bài "đọc nonce + in verdict giả + `os._exit(0)`"; đã vá bằng cách để process con không biết đáp án. Bài "đọc đáp án từ `tasks/*.json`" vẫn lách được ở chế độ mặc định, và bị chặn khi chạy trong Docker (`VERIFIER_SANDBOX=docker`). Kết quả chi tiết ở mục 4 của README.
- **Dataset.** Gọi `gpt-4o-mini` (OpenAI API, trả phí) 8 lượt mỗi đề: sinh **280 lượt**, giữ **240** (PASS), loại **40** (FAIL), có **8 cặp** PASS/FAIL cùng đề. Vòng sửa lỗi (tối đa 3 vòng, phản hồi không chứa đáp án đúng) cứu thêm 19 lượt, nên **dataset cuối** (`data/final/`) giữ **259** mẫu (240 PASS ngay + 19 sau sửa), loại hẳn **21** (kèm lý do), có **27 cặp** chosen/rejected. Đã so sánh các phiên bản (prompt chỉ-code, prompt lập kế hoạch, có và không sửa lỗi) và hai mô hình; chọn v1 + sửa lỗi (REPORT.md mục 2 và 3). Lý do loại: 28 `wrong_answer`, 11 `exception`, 1 `syntax_error`. Ví dụ mẫu bị loại: `t026_round_half_up` đưa `round_half_up(2.675, 2)` ra `3.67` (đúng là `2.68`); `t029_eval_expr` lỗi `NameError` vì dùng `nonlocal index` mà chưa khởi tạo. Đã chấm lại toàn bộ 280 lượt bằng Docker: kết luận PASS/FAIL giống hệt chế độ mặc định (chỉ 1 dòng lý do khác vì Python 3.14 trên máy so với 3.12 trong container).
- **Giới hạn đã nói rõ.** Đợt 1 (25 đề) quá dễ so với model (96,5% PASS), nên đợt 2 (10 đề khó) viết thêm sau khi thấy kết quả đó; số liệu gộp trộn hai đợt. Nhãn nhóm đề là phán đoán chủ quan, mỗi nhóm chỉ vài đề. Chưa đọc tay các lượt PASS. Chưa train model. Dùng API trả phí nên **không đáp ứng yêu cầu miễn phí** của đề. Test của `t019`, `t026`, `t027` được thêm sau khi thấy kết quả (nhật ký ở REPORT.md mục 4).
- **AI coding assistant.** Dùng Claude Code (Anthropic) viết mã, đề và bản nháp tài liệu; phần của tôi là định hướng, quyết định, chạy kiểm và phản biện (ví dụ chỉ ra lỗi gắn một nhãn cho `t029`). Nhận xét chi tiết, do chính trợ lý AI viết theo cho phép của tôi.

### Bằng chứng

- Repo: https://github.com/ghism137/K5-L3A-Track3-DAY19-lonelystonie-SyntheticDatasetLab. Mã commit: chưa có lúc viết file này (code chưa được commit); sẽ ghi sau khi push.
- Dữ liệu: `data/raw.jsonl` (280 lượt thô, kèm `usage` token), `data/kept.jsonl`, `data/rejected.jsonl`, `data/pairs.jsonl`, `data/stats.json`; `data/strong_model/` (12 lượt `gpt-4o` trên `t026`, `t027`, `t029`, để kiểm tra đề có giải được không); `data/strong_model_gpt-5.6-sol/` (16 lượt `gpt-5.6-sol` trên `t019`, `t026`, `t027`, `t029`: 16/16 PASS); `data/prompt_plan/` (80 lượt `gpt-4o-mini` với prompt lập kế hoạch trước, thí nghiệm riêng, không trộn vào dữ liệu chính); `data/prompt_stages/` (80 lượt, prompt chia hàm); `data/repair/` (95 lời gọi vòng sửa lỗi: 19/40 lượt FAIL được sửa; phát hiện 1 PASS giả ở `t026`, đã vá bằng cách thêm test); `data/v2_plan/` và `data/v2_plan_repair/` (phiên bản v2); `data/v2_plan_sol/` (140 lượt `gpt-5.6-sol`: 140/140 PASS); **`data/final/`** (dataset cuối: kept, rejected, pairs, stats); `data/compare.json` (so sánh các phiên bản). Báo cáo đầy đủ, kiểm tra trước khi nộp và commit nộp bài soạn sẵn: [REPORT.md](REPORT.md).
- Tính lại số liệu (cần `.env` với `API_KEY` và `MODEL` nếu sinh lại; chấm lại từ `raw.jsonl` thì không cần):
  ```
  python check_tasks.py                              # 35 đề OK
  python filter.py                                   # 280 lượt | PASS 240 | FAIL 40 | 8 cặp
  python build_final.py                              # 259 giữ | 21 loại | 27 cặp
  python compare.py                                  # so sánh phiên bản và mô hình
  python -m exploits.run_exploits                    # bài thử lừa (10/11 FAIL, bài đọc file PASS)
  $env:VERIFIER_SANDBOX="docker"; python -m exploits.run_exploits   # 11/11 FAIL
  ```
- Phần chưa làm: train model trên dataset; đọc tay các lượt PASS; kiểm các cách thoát khỏi container Docker; chấm lại dữ liệu v2, sửa lỗi và `gpt-5.6-sol` trong Docker; chạy thử đường miễn phí (backend Ollama).
