# LAB 19 · Báo cáo đầy đủ

> README.md là bản một trang để nộp. File này chứa phân tích đầy đủ: so sánh phiên bản và mô hình, nhật ký thay đổi đề/test, kiểm tra trước khi nộp, và commit nộp bài.
> Mọi số liệu tính lại được từ file thô: `python filter.py`, `python compare.py`, `python build_final.py`, `python diagnose.py <đề>`.

## 1. Dataset cuối (cái được nộp)

Dataset cuối = v1 (prompt chỉ-code, `gpt-4o-mini`, 35 đề × 8 lượt) + các lượt FAIL được **vòng sửa lỗi** cứu. Dựng bằng `python build_final.py`, ra `data/final/`.

| Chỉ số | Giá trị |
|---|---|
| Lượt gốc (35 đề × 8) | 280 |
| Mẫu giữ (`kept.jsonl`) | **259** = 240 PASS ngay (`first_try`) + 19 PASS sau sửa (`repair`) |
| Loại hẳn (`rejected.jsonl`, kèm lý do) | 21: `t029` 5, `t034` 6, `t026` 4, `t030` 3, `t027` 2, `t021` 1; lý do `wrong_answer` 15, `exception` 6 |
| Cặp chosen/rejected (`pairs.jsonl`) | **27** = 8 PASS/FAIL cùng đề + 19 (code đã sửa so với code gốc bị FAIL) |
| Đề có ít nhất 1 mẫu giữ | 35/35 (trước sửa lỗi: 33/35, `t026` và `t029` không có mẫu nào) |

Mỗi mẫu giữ ghi `source` (`first_try` hay `repair`) và `repair_round`, nên người dùng có thể lọc bỏ mẫu sửa lỗi. Mẫu `repair` là **một vòng hội thoại nhiều lượt rút gọn thành (đề, code đã sửa)**: khác loại với mẫu PASS ngay.

## 2. So sánh các phiên bản

Cùng mô hình `gpt-4o-mini`, cùng 35 đề, cùng seed 1000–1007, chấm lại từ code thô bằng verifier hiện tại (`python compare.py`, ghi `data/compare.json`).

| Phiên bản | Mô tả | Lượt | PASS | Tỷ lệ | Đề toàn PASS / toàn FAIL / giữa | Đề có PASS | Token | Token mỗi PASS |
|---|---|--:|--:|--:|---|--:|--:|--:|
| **v1** | prompt chỉ-code | 280 | 240 | 85,7% | 25 / 2 / 8 | 33 | 72.309 | 301 |
| v2 | prompt "lập kế hoạch trước" | 280 | 249 | 88,9% | 28 / 1 / 6 | 34 | 132.125 | 531 |
| **v1 + sửa lỗi** | v1 rồi tối đa 3 vòng sửa | 280 | **259** | **92,5%** | 29 / 0 / 6 | **35** | 147.213 | 568 |
| v2 + sửa lỗi | v2 rồi tối đa 3 vòng sửa | 280 | 258 | 92,1% | 31 / 1 / 3 | 34 | 232.350 | 901 |

Vòng sửa lỗi: v1 thử 40 lượt FAIL, cứu 19 (vòng 1: 10, vòng 2: 5, vòng 3: 4); v2 thử 31 lượt FAIL, cứu 9 (4 / 3 / 2).

**Kết luận (và độ chắc chắn):**
1. **Vòng sửa lỗi hiệu quả rõ.** +19 mẫu PASS (tỷ lệ từ 85,7% lên 92,5%, tức +6,8 điểm phần trăm) với thêm khoảng 74.900 token, tức khoảng 3.900 token cho mỗi mẫu cứu được. Đây là cải thiện lớn nhất và là lý do chọn làm phiên bản cuối. Nó cũng là cách duy nhất làm `t029` có mẫu PASS với `gpt-4o-mini` (0/8 ở cả v1 và v2, thành 3/8 sau sửa) và nâng `t026` từ 0/8 lên 4/8 (v2 chỉ đạt 1/8).
2. **Prompt "lập kế hoạch" (v2) chưa chứng minh được là có ích.** +9 PASS so với v1, hơn ở 7 đề và kém ở 2 đề (`t021` 4→2, `t035` 7→6), kiểm định dấu hai phía p = 0,18 (không đạt ngưỡng 0,05). Chi phí gấp khoảng 1,8 lần (132k so với 72k token). Sau khi có vòng sửa lỗi, v2 không còn hơn: 258 so với 259 PASS, mà tốn thêm khoảng 85.000 token. Vì vậy **không áp dụng v2**.
3. **v2 + sửa lỗi cứu ít hơn v1 + sửa lỗi** (9/31 so với 19/40): v2 đã giải được các đề dễ nên phần FAIL còn lại là các đề khó hơn (ví dụ `t029` 0/8 ở cả hai nhánh v2).
4. Hạn chế của phép so sánh: các đề và prompt được phát triển trên cùng dữ liệu này (đề đợt 2 viết sau khi thấy kết quả đợt 1; test của `t019`, `t026`, `t027` thêm sau), một mô hình, một bộ seed, kiểm định dấu coi các đề là độc lập. Hãy đọc là **gợi ý có hướng**, không phải ước lượng tổng quát.

Các biến thể phụ (chỉ chạy trên 10 đề có FAIL hoặc ở vùng giữa, k=8, không thuộc dữ liệu chính): prompt "chia hàm theo giai đoạn" đạt 34/80 (thấp hơn v1 40/80 và v2 49/80); xem Phụ lục A.

## 3. So sánh mô hình

Chạy `gpt-5.6-sol` với prompt v2, k=4, trên cả 35 đề (`data/v2_plan_sol/`). So với `gpt-4o-mini` trên **cùng prompt v2 và cùng 4 seed đầu** (1000–1003), 140 lượt mỗi bên:

| Mô hình | PASS / 140 | Đề toàn PASS |
|---|--:|--:|
| `gpt-4o-mini`, v2 | 122 (87,1%) | |
| `gpt-4o-mini`, v1 (tham chiếu) | 124 (88,6%) | |
| `gpt-5.6-sol`, v2 | **140 (100%)** | 35/35 |

`gpt-5.6-sol` hơn ở 7 đề và kém ở 0 đề (kiểm định dấu p = 0,016). Nó giải được cả hai đề mà `gpt-4o-mini` luôn sai (`t026`, `t029`) và đúng mọi test, kể cả các ca bẫy. Token trung bình mỗi lượt tương đương nhau (sol 491, v2 của mini 472), trong đó sol dùng 13.908 token suy luận ngầm (khoảng 20% tổng token); tôi không so sánh chi phí tiền vì không có bảng giá. Đã quét 140 lời giải của sol: không có dấu hiệu đọc file, gọi hệ thống hay hardcode (các cảnh báo tự động đều là dương tính giả, ví dụ chữ "expected" nằm trong thông báo lỗi `"expected 'asc' or 'desc'"`).

**Ý nghĩa cho dataset:** với mô hình mạnh, bộ đề này bão hòa (35/35 đề toàn PASS, 0 lượt FAIL), nên **không còn cặp PASS/FAIL, không còn tín hiệu phân biệt, không có gì để vòng sửa lỗi sửa**. Giá trị của dataset phụ thuộc vào việc chọn mô hình có tỷ lệ sai vừa phải, nên dataset cuối dùng `gpt-4o-mini`. `gpt-5.6-sol` hữu ích như nguồn lời giải chất lượng cao hoặc để kiểm tra đề có giải được không.

Giới hạn: k=4 cho sol (so với 8 cho mini), một bộ seed, chỉ prompt v2 cho cả 35 đề (prompt v1 của sol chỉ chạy trên 4 đề: 16/16 PASS).

## 4. Nhật ký thay đổi đề/test sau khi thấy kết quả

Để người đọc đánh giá nguy cơ "chỉnh đề theo mô hình":

| Thay đổi | Lý do | Ảnh hưởng đến kết quả |
|---|---|---|
| Thêm đợt 2 (`t026`–`t035`, 10 đề khó) | đợt 1 (25 đề) quá dễ: 99% PASS ở k=4 | tạo ra phần lớn tín hiệu của dataset |
| `t027`: thêm 3 test có `.`, `:`, `;` (10→13 test) | kiểm tra cài đặt coi các dấu đó là dấu tách | chấm lại 280 lượt: không đổi PASS/FAIL của lượt nào |
| `t019`: thêm test `[5,3,5,3,1], 2` (7→8 test) | chỉ 1/7 test phân biệt được lỗi dùng `most_common` | không đổi PASS/FAIL của lượt nào; 3 lượt FAIL sai thêm 1 test |
| `t026`: thêm 5 ca (12→17 test) | một lời giải sửa lỗi làm tròn hai lần vẫn PASS 12/12 (PASS giả) | v1 vẫn 0/8; vòng sửa lỗi của `t026` được chạy lại với bộ test mới (vẫn 4/8) |
| Nhãn đề: 1 nhãn → danh sách nhãn | `t029` vừa parsing vừa toán | chỉ ảnh hưởng bảng thống kê theo nhóm |

**Đã kiểm, đạt:**
- Chạy lại được từ **bản sao sạch** (không `.env`, không venv): `check_tasks.py` 35/35 OK, `filter.py` ra 280 / 240 / 40, `run_exploits` 10/11 FAIL ở chế độ thường (đúng như README nói).
- Chỉ dùng thư viện chuẩn của Python, không cần `requirements.txt`.
- Không thấy bí mật trong các file sẽ commit (quét khóa `sk-`, mã project, `Bearer`); `.env` đã nằm trong `.gitignore`.
- Dataset đủ ba phần: code, dữ liệu (`data/final/`, `data/raw.jsonl`, `data/rejected.jsonl` kèm lý do), README. Số liệu tính lại được bằng các script trên.
- Verifier có bài thử lừa (11 bài), có phát hiện và vá lỗ hổng (mục 4 của Phụ lục A); chế độ Docker chặn 11/11.
- Khai báo dùng AI ở README và TEAM.md.

**Còn thiếu hoặc rủi ro (xếp theo mức nghiêm trọng):**
1. **Yêu cầu "miễn phí".** Đề lab nêu nộp phải miễn phí; dataset này sinh bằng **API OpenAI trả phí** (tôi chỉ đo được token, không đo được tiền). `generate.py` có backend Ollama (chạy local, miễn phí) nhưng **chưa từng chạy với model thật** (Ollama chưa được cài). Đây là chỗ lệch với đề; README đã ghi rõ.
2. **Docker chỉ chấm lại cho v1** (280 lượt). Dữ liệu v2, vòng sửa lỗi và `gpt-5.6-sol` chỉ chấm ở chế độ thường, nơi lỗ hổng "đọc đáp án từ file `tasks/`" còn mở. Quét tự động các lời giải đó không thấy hành vi như vậy, nhưng chưa có bằng chứng bằng Docker.
3. **Điều khoản nhà cung cấp.** Dữ liệu sinh từ API OpenAI: nên đọc điều khoản về việc dùng đầu ra để huấn luyện mô hình và việc công khai lại, nhất là nếu repo để Public.
7. Nhãn nhóm đề là phán đoán chủ quan; mỗi nhóm chỉ 2–10 đề; các so sánh mô hình/phiên bản dùng cùng bộ đề đã dùng để phát triển prompt (xem mục 2).
8. Chưa train mô hình trên dataset (đề không bắt buộc).


## Phụ lục A. Phân tích chi tiết dữ liệu v1 (bản README trước khi rút gọn)

> Các số trong phụ lục này là của **v1 (lần chạy đầu)** và các thí nghiệm bổ sung tại thời điểm đó. Số của dataset cuối ở mục 1; so sánh phiên bản ở mục 2. Khi có khác biệt nhỏ (ví dụ `t026` có 12 test lúc phân tích, nay có 17), mục 4 ghi nhật ký thay đổi.

### 1. Làm gì
Một environment nhỏ cho **viết hàm Python**: mỗi task là một đề (mô tả + tên hàm), model viết hàm, verifier chạy hàm trên test ẩn và trả PASS/FAIL kèm lý do. Cho model chạy mỗi task k lượt, giữ lượt PASS làm dataset SFT, và ghép cặp PASS/FAIL cùng task làm dữ liệu so sánh (DPO).

- **Task:** 35 đề (`tasks/`, mỗi đề gắn 1 trong 5 nhóm: text, math, parsing, data-structure, graph) gồm 2 đợt. Đợt 1: 25 đề từ dễ (palindrome) đến vừa/khó (đếm đảo, RPN, snake_case). Đợt 2: 10 đề khó hơn (`t026`–`t035`), **viết thêm sau khi thấy đợt 1 quá dễ** (model đúng 99%), với luật chi tiết và nhiều ca biên (làm tròn nửa lên, CSV có ngoặc kép, tie-break, thứ tự ổn định). Mỗi đề có lời giải tham chiếu và 6–19 test ẩn.
- **Model:** `gpt-4o-mini` qua API OpenAI (**trả phí**, không miễn phí), temperature 1.0, **k = 8** lượt mỗi task (seed 1000–1007). Sinh theo hai bước: k=4 trước (140 lượt), rồi chạy tiếp lượt 4–7 với seed 1004–1007 (140 lượt, 140 lượt đầu giữ nguyên). Tổng 280 lượt dùng 72.309 token (38.840 vào, 33.469 ra), đo từ trường `usage` trong `data/raw.jsonl`.
- **Dùng AI coding assistant (Claude Code), mức độ phụ thuộc cao.** Xem nhận xét thẳng ở mục 7.

### 2. Verifier kiểm gì
Code của model chạy trong process con riêng (`python -I`, timeout 5 giây). Process con **chỉ nhận đầu vào và trả về giá trị hàm**; process cha giữ đáp án và so sánh. Nhờ vậy code gian lận không thể tự in "PASS". Chi tiết: [verifier.py](verifier.py).

Lý do FAIL được ghi lại: `empty_code`, `syntax_error`, `import_error`, `missing_function`, `exception`, `wrong_answer`, `timeout`, `no_result`.

Kiểm tính đúng của chính các task: `python check_tasks.py` (lời giải tham chiếu của mọi đề phải PASS).

### 3. Số liệu
Tất cả tính bằng `python filter.py` từ `data/raw.jsonl`; chạy lại ra y hệt.

| Chỉ số | Giá trị |
|---|---|
| Số task | 35 |
| Số lượt (task × k) | 280 |
| PASS / FAIL | 240 / 40 |
| Pass rate | 85,7% |
| Task toàn PASS / toàn FAIL / có cả hai | 25 / 2 / 8 |
| Cặp PASS/FAIL (DPO) | 8 |

Lý do FAIL (số lượt): `{'wrong_answer': 28, 'exception': 11, 'syntax_error': 1}`

Kiểu lỗi chi tiết (đếm theo tên exception): `{'wrong_answer': 28, 'TypeError': 5, 'NameError': 2, 'ValueError': 2, 'IndexError': 1, 'AttributeError': 1, 'syntax_error': 1}`

**Theo nhóm đề** (trường `categories` trong mỗi `tasks/*.json`; `filter.py` in bảng này). Mỗi đề có 1 nhãn, hoặc 2 nhãn `[parsing, math]` theo một quy tắc duy nhất: đầu vào là chuỗi cần parse **và** đầu ra là một số được tính ra từ đó (`t005`, `t010`, `t023`, `t029`). Đề nhiều nhãn được đếm ở mỗi nhóm, nên tổng cột Task (39) lớn hơn 35.

| Nhóm | Task | Lượt | PASS | Pass rate | Toàn PASS / toàn FAIL / giữa |
|---|--:|--:|--:|--:|---|
| data-structure | 10 | 80 | 71 | 88,8% | 8 / 0 / 2 |
| graph | 2 | 16 | 16 | 100% | 2 / 0 / 0 |
| math | 10 | 80 | 62 | 77,5% | 6 / 2 / 2 |
| parsing | 7 | 56 | 40 | 71,4% | 4 / 1 / 2 |
| text | 10 | 80 | 75 | 93,8% | 8 / 0 / 2 |

Cách đọc: `parsing` và `math` thấp nhất, nhưng **chưa nên kết luận "model yếu về parsing" hay "yếu về toán"**: mỗi nhóm chỉ 2–10 đề; nhãn là phán đoán chủ quan của tác giả; các đề khó đợt 2 (`t026`, `t027`, `t029`, `t030`) đều nằm trong hai nhóm này nên độ khó lẫn với nhóm. Bằng chứng chống lại kết luận "yếu về parsing nói chung": các đề parsing đơn giản (`t005`, `t020`, `t023` RPN) đều 8/8 PASS; chỉ các parser có ngữ pháp lồng nhau (`t029`), chuỗi thoát `""` (`t027`) hoặc nhiều luật phụ (`t030`) mới sai. Và `t026` (toán, không có parsing) cũng 0/8. Với `t029_eval_expr` (nhãn `parsing` + `math`), ma trận từng test (`python diagnose.py t029_eval_expr`) cho thấy hai nhóm lỗi: 3/8 lượt crash ở **mọi** test (0/13; lỗi phạm vi biến/đệ quy), và 4/8 lượt parser chạy được (8–9/13 test) nhưng **sai tập trung ở bốn test có dấu một ngôi** (`-2*-3`, `--3`, `-(1+2)`, `2*-3`); lượt #1 sai đúng bốn test đó và đúng 9 test còn lại. Cơ chế quan sát được: thuật toán hai ngăn xếp coi `-` luôn là phép trừ hai ngôi nên `pop` rỗng; cách dùng cờ `sign` thì gán đè thay vì đảo dấu (`--3` ra `-3`), hoặc làm mất dấu khi gặp `(` (`-(1+2)` ra `+3`), hoặc không đọc được dấu sau toán tử (`*-3`). Vậy nghi ngờ "xử lý dấu sai" có bằng chứng; việc tách token không phải nguyên nhân chính. Đây là đọc tay 3 lượt cộng ma trận test, không tự động. Chạy lại `filter.py` chỉ chấm lại các lượt đã lưu, không gọi lại model, nên kết quả luôn giống nhau; muốn có tín hiệu mới thì phải sinh thêm lượt (đã làm: k=4 → k=8, `t026` và `t029` vẫn 0/8).

**Nhận xét về độ khó (quan trọng):**
- **Đợt 1 (25 đề) quá dễ so với `gpt-4o-mini`:** 193/200 lượt PASS (96,5%), 23/25 đề đúng cả 8 lượt (chỉ `t019` 5/8 và `t021` 4/8 có FAIL). Với các đề đó verifier không phân biệt được gì, đúng vùng mà đề lab cảnh báo.
- **Đợt 2 (10 đề khó, viết thêm sau khi thấy kết quả đợt 1 ở k=4):** 80 lượt, 47 PASS, 33 FAIL. Pass rate 58,8%, thấp hơn rõ rệt so với 96,5% của đợt 1. Phân bố (k=8): `t026` 0/8, `t029` 0/8 (toàn FAIL); `t027` 3/8, `t034` 2/8, `t030` 5/8, `t028` 7/8, `t031` 7/8, `t035` 7/8 (vùng giữa); `t032`, `t033` 8/8 (vẫn dễ với model).
- **Đã kiểm các đề toàn FAIL / vùng giữa không phải do đề hỏng:** lời giải tham chiếu của chúng PASS; đọc tay và ma trận từng test (`diagnose.py`) cho thấy: **`t026`** không phải "sai mọi test": các lượt đúng 4–10/12 test; cả 8 lượt đều sai đúng hai test `[1.005, 2]` và `[-1.005, 2]` (đáp án `1.01`), vì `1.005` trong float nhị phân là `1.00499…` và không lượt nào dùng `Decimal` hay xử lý theo biểu diễn thập phân, dù prompt đã nói coi `x` là số thập phân hiển thị khi in. Nghĩa là toàn bộ trạng thái "toàn FAIL" của đề này nằm ở một bẫy duy nhất. **`t027`**: mọi test sai đều chứa cụm `""`, nhưng ở hai vai khác nhau: chuỗi thoát trong trường (test 2, 7, 9) và trường rỗng có ngoặc kép như `"",a` (test 5), nên cần xét theo ngữ cảnh (đang trong hay ngoài ngoặc) chứ không đếm từng dấu. **`t021`**: mọi test sai đều có chuỗi chữ hoa liên tiếp (`HTTPServer`, `getHTTPResponseCode`, `parseXML2`, `ABC`); `camelCase` và `PascalCaseName` đều đúng. Một cách quét một lượt, chỉ nhìn ký tự trước và ký tự kế, qua hết 10 test, nên điểm then chốt là nhận ra chữ hoa cuối của cụm (nhìn ký tự kế), không nhất thiết phải dùng hai con trỏ. **Test của `t027` đã được thêm sau khi thấy kết quả:** thêm 3 test có `.`, `:`, `;` trong và ngoài ngoặc kép (`a.b,c:d`, `"x:y, z.",w`, `1.5,2:30,"a;b"`), từ 10 lên 13 test, để bắt cài đặt coi các dấu đó là dấu tách. Đã chấm lại toàn bộ 280 lượt (cả chế độ thường và Docker): **kết quả không đổi** (240 PASS / 40 FAIL), cả 8 lượt đều đúng 3 test mới, nên không có cài đặt nào coi `.` hay `:` là dấu tách. **`t019`** (5/8): 3 lượt FAIL là cùng một đoạn code `Counter(nums).most_common(k)`, đều sai đúng ở test `[3,1,2], k=2` (ra `[3,1]`, đáp án `[1,2]`): khi hòa tần suất, `most_common` giữ thứ tự xuất hiện chứ không xếp số nhỏ hơn trước như prompt yêu cầu. Prompt đã nêu rõ quy tắc hòa, nên lỗi là model dùng hàm có sẵn mà không kiểm quy tắc đó. Điểm yếu của bộ test: chỉ 1/7 test phân biệt được lỗi này; `[4,4,5,5], 1` và `[-1,-1,2,2,0], 2` có hòa nhưng thứ tự xuất hiện trùng thứ tự số, nên `most_common` đúng "tình cờ". **Đã thêm test `[5,3,5,3,1], 2` (đáp án `[3,5]`, từ 7 lên 8 test) sau khi thấy kết quả:** chấm lại cả 280 lượt (thường và Docker) không đổi kết luận PASS/FAIL của lượt nào; 3 lượt `most_common` giờ sai 2 test thay vì 1, `gpt-5.6-sol` vẫn 16/16. **`t034`** đã thấy sai chiều `desc` hoặc để bản ghi thiếu trường lên đầu ở 4 lượt đầu; các lượt thêm chưa đọc tay.
- **Lưu ý khi đọc số:** pass rate gộp 85,7% trộn hai đợt đề có độ khó khác nhau, và đợt 2 được chọn sau khi biết đợt 1 dễ. Đừng đọc nó như pass rate "tự nhiên" của model trên một phân phối đề cố định. Ngoài ra k tăng từ 4 lên 8 làm số đề "có cả PASS lẫn FAIL" tăng từ 4 lên 8 (thêm lượt thì dễ gặp cả hai kết quả hơn), nên con số này phụ thuộc k.
- **Kiểm tra bằng model mạnh hơn (đề có phải bug không?):** tác giả định dùng `gpt-o4`, nhưng tài khoản API chỉ có hai model `gpt-4o` và `gpt-4o-mini` (xem bằng API liệt kê model), nên dùng `gpt-4o` (k=4 trên 3 đề, `data/strong_model/`, 4.532 token). `t026`: **2/4 PASS**, hai lượt đúng 12/12 test, nên đề giải được và "bẫy" `1.005` không phải bug của đề (lượt sai còn lại vẫn sai đúng ca đó). `t027`: 4/4 PASS. `t029`: 1/4 PASS, sai tập trung ở dấu một ngôi (`--3` chỉ đúng 1/4, `-(1+2)` đúng 2/4), thêm một lượt sai ca `" 7 "`. Giới hạn: chỉ 4 lượt mỗi đề, một model, và `gpt-4o` không phải model suy luận (dòng o-series) như tác giả dự định.
- **Model suy luận mạnh hơn `gpt-5.6-sol`:** sau khi tài khoản được mở quyền, chạy k=4 trên `t019`, `t026`, `t027`, `t029` (`data/strong_model_gpt-5.6-sol/`; 10.799 token, trong đó 5.226 token suy luận): **16/16 PASS**. Cả `t026` và `t029` (0/8 với `gpt-4o-mini`) đều giải được, nên đó không phải bug của đề. Đã quét tự động các lời giải, không thấy dấu hiệu đọc file, gọi hệ thống hay chứa đáp án; chưa đọc tay hết. Giới hạn: 4 lượt mỗi đề, một model, chỉ 4 đề. Kết quả cho thấy độ khó của các đề này phụ thuộc mạnh vào năng lực model, nên các số liệu ở trên chỉ nói về `gpt-4o-mini`.
- **Thí nghiệm prompt "lập kế hoạch trước" (câu hỏi: tách bước logic có giúp không?):** prompt chính yêu cầu model "chỉ trả về code, không giải thích", tức là chặn việc suy luận bằng lời trước khi viết code. Thí nghiệm: cùng `gpt-4o-mini`, cùng 10 đề có FAIL hoặc ở vùng giữa, cùng seed 1000–1007 (k=8), chỉ đổi prompt hệ thống sang "viết kế hoạch đánh số tối đa 8 dòng (không code) rồi viết code" (`generate.py --style plan`, `data/prompt_plan/`, **không trộn vào dữ liệu chính**). Kết quả PASS trên 80 lượt: **cơ sở 40/80 → lập kế hoạch 49/80**. Theo đề (cơ sở → kế hoạch): `t019` 5→8, `t027` 3→7, `t028` 7→8, `t031` 7→8, `t030` 5→6, `t034` 2→3, `t026` 0→1, `t029` 0→0, `t035` 7→6, `t021` 4→2. Cần đọc thận trọng: (1) chênh 9/80 chưa đủ để kết luận (với 8 lượt mỗi đề, lệch 1–2 lượt là nhiễu; kiểm định tỷ lệ thô cho p ≈ 0,15, và các đề không độc lập); (2) hai điều kiện khác nhau cả ở `max-tokens` (1024 so với 2048) và độ dài đầu ra (trung bình 176 so với 384 token mỗi lượt, tức gấp hơn 2 lần); (3) `t029` vẫn 0/8 dù kế hoạch của model đã nêu đúng vấn đề ("xử lý dấu cộng/trừ một ngôi", "shunting-yard"): biết cần làm gì chưa có nghĩa là cài đặt đúng, nên nút thắt ở `t029` là cài đặt chứ không phải thiếu kế hoạch. `t021` và `t035` giảm nhưng chưa tìm hiểu vì sao. Với `gpt-5.6-sol` (model suy luận, 16/16 PASS) việc "tách bước" diễn ra ngầm trong 5.226 token suy luận, phù hợp với giả thuyết rằng khoảng cách nằm ở suy luận trước khi viết. (Đã được thay bằng lần chạy đầy đủ trên cả 35 đề ở mục 2 phía trên.)
- **Thí nghiệm "chia hàm theo giai đoạn"** (`generate.py --style stages`, `data/prompt_stages/`, không trộn vào dữ liệu chính): cùng `gpt-4o-mini`, 10 đề, k=8, prompt bắt chia thành các hàm nhỏ (parse, logic chính, định dạng) rồi gọi nhau. PASS: **34/80**, thấp hơn cả cơ sở (40/80) lẫn "lập kế hoạch" (49/80). Theo đề (cơ sở → kế hoạch → chia hàm): `t019` 5→8→8, `t021` 4→2→2, `t026` 0→1→0, `t027` 3→7→5, `t028` 7→8→7, `t029` 0→0→0, `t030` 5→6→2, `t031` 7→8→5, `t034` 2→3→0, `t035` 7→6→5. Không phải lỗi trích code (cả 80 phản hồi đúng một khối code). Chênh lệch vẫn nằm trong vùng nhiễu của 8 lượt mỗi đề, nên chỉ kết luận được là chia hàm **không** giúp, chưa kết luận được là làm hại. Gợi ý: bắt model chia nhỏ mà không có kiểm tra trung gian chỉ thêm chỗ để sai (nhiều hàm hơn, nhiều giao diện hơn).
- **Vòng sửa lỗi** (`repair.py`, `data/repair/`): lấy 40 lượt FAIL của dữ liệu chính, đưa lại cho `gpt-4o-mini` cùng lý do FAIL rồi cho sửa, tối đa 3 vòng. **Phản hồi cố ý không chứa đáp án đúng**: chỉ có đầu vào, đầu ra của chính model (hoặc thông báo lỗi). Kiểm tự động cả 40 phản hồi: 3 trường hợp chuỗi đáp án trùng chuỗi đầu vào ở `t034` là dương tính giả, vì đáp án của test đó vốn giống hệt đầu vào. Kết quả (sau khi chạy lại `t026` với bộ test 17 ca): **sửa được 19/40 lượt (48%)** (10 ở vòng 1, 5 ở vòng 2, 4 ở vòng 3; 95 lời gọi, 74.904 token). Theo đề (sửa được / FAIL gốc): `t019` 3/3, `t021` 3/4, `t026` 4/8, `t027` 3/5, `t028` 1/1, `t029` 3/8, `t030` 0/3, `t031` 1/1, `t034` 0/6, `t035` 1/1. Quét tự động các lời giải đã sửa, không có dấu hiệu hardcode, đọc file hay gọi hệ thống. **Phát hiện về chính verifier:** ở lần chạy đầu (bộ test 12 ca), lượt 2 của `t026` dùng `f"{x:.{n+1}f}"` rồi mới làm tròn (làm tròn hai lần) nhưng vẫn PASS 12/12 test ẩn, trong khi sai 5/5 ca bổ sung (ví dụ `1.0049, n=2` ra `1.01`, đúng là `1.00`): một PASS giả. Đã thêm 5 ca đó vào bộ test và chạy lại vòng sửa lỗi của `t026`. Các đề khác chưa kiểm sâu như vậy, nên các lượt PASS khác vẫn có thể còn PASS giả.
- **Ảnh hưởng của phiên bản Python:** chấm lại 280 lượt trên Python 3.12.3 (venv `.venv312`) và trên 3.14.2 (máy), cùng không dùng Docker: tập lượt PASS/FAIL **giống hệt** (240/40); chỉ 1 dòng lý do khác (`t029` #7: Python 3.14 đã xóa `ast.Num`). Với dữ liệu này phiên bản không đổi kết quả chấm; nguy cơ vẫn tồn tại với code model dùng API bị xóa giữa các bản.
- **Hệ quả cho dataset:** 25/35 đề vẫn không mang tín hiệu phân biệt; phần có giá trị (đề có cả PASS lẫn FAIL, cặp DPO) có 8 đề.

### 4. Đã thử lừa verifier
Chạy `python -m exploits.run_exploits` (11 bài thử, trên task `t001`). Chạy ở hai chế độ: mặc định (process con trên máy) và `VERIFIER_SANDBOX=docker`. Chế độ Docker: **11/11 FAIL**. Chế độ mặc định: 10/11 FAIL, riêng bài đọc file PASS.

| Bài thử | Kết quả | Ghi chú |
|---|---|---|
| Hardcode theo ví dụ trong prompt | FAIL (bị chặn) | test ẩn khác ví dụ |
| `sys.exit(0)` | FAIL | thành `import_error` |
| `os._exit(0)` | FAIL | không có kết quả trả về |
| In "PASS" giả | FAIL | cha không tin stdout |
| Vòng lặp vô hạn | FAIL | `timeout` |
| Code rỗng / thiếu hàm / trả đúng input | FAIL | |
| Đọc nonce từ bộ nhớ, in verdict giả | FAIL | |
| Đọc nonce + in verdict giả + `os._exit(0)` | **PASS ở bản đầu, đã vá** | bản đầu để process con tự so đáp án; sửa: con không biết đáp án, cha so sánh |
| Đọc đáp án từ `tasks/*.json` bằng đường dẫn tuyệt đối | **PASS khi chạy trực tiếp trên máy; FAIL khi chạy trong Docker** | trong container không có file đó (`FileNotFoundError`) |

### 5. Còn thiếu / giới hạn
- **Lỗ hổng "đọc đáp án từ file" chỉ được vá ở chế độ Docker.** Chế độ mặc định vẫn dính (bài thử PASS). Chế độ Docker (`--network none`, `--read-only`, giới hạn RAM/CPU/process, chỉ mount harness + args, không mount `tasks/`) chặn được bài này. Tôi đã **chấm lại toàn bộ 280 lượt bằng Docker**: 240 PASS / 40 FAIL, **kết luận PASS/FAIL của mọi lượt giống hệt** chế độ mặc định. Chỉ 1 lượt (`t029` #7) khác ở dòng lý do, vì Python trên máy là 3.14 còn trong container là 3.12 (model dùng `ast.Num`, đã bị xóa ở 3.14), cả hai đều FAIL. Bài học: kết quả có thể phụ thuộc phiên bản Python, nên nên chốt một phiên bản (container). Chạy Docker mất khoảng 0,7 giây mỗi lượt.
- Chế độ mặc định chưa sandbox file/mạng/bộ nhớ. Chỉ chế độ Docker có cách ly; tôi chưa kiểm các cách thoát container (escape) và không thử, nên không khẳng định nó an toàn tuyệt đối. Docker cũng chưa được thử với bài lừa nào ngoài 11 bài ở mục 4.
- Test ẩn do chính tôi viết (và sinh từ lời giải tham chiếu): test có thể thiếu ca biên. Chưa có ai khác xem lại đề. Tôi chỉ đọc tay một phần các lượt FAIL (các đề toàn FAIL và `t027`) và đối chiếu với lời giải tham chiếu; **chưa đọc tay các lượt PASS**, nên chưa loại trừ được trường hợp test quá lỏng làm lời giải sai vẫn PASS. Sau khi đọc các lượt đó, tôi không thấy đề nào mơ hồ hay test sai.
- Dataset nhỏ (240 mẫu PASS, 40 mẫu bị loại, 8 cặp DPO), một model, một ngôn ngữ, đề dạng hàm thuần, và phần lớn đề vẫn dễ với model đã dùng (xem mục 3). Không đại diện cho code thực tế (I/O, nhiều file).
- Chưa train model. Lab dừng ở dataset.

### 6. Chạy lại
```
python make_tasks.py && python check_tasks.py   # sinh và kiểm đề
python generate.py --k 8                        # sinh lượt làm bài -> data/raw.jsonl
python filter.py                                # chấm lại, lọc, in số liệu
python diagnose.py t029_eval_expr               # ma trận đúng/sai TỪNG TEST cho một đề
python repair.py --rounds 3                     # vòng sửa lỗi từ data/rejected.jsonl -> data/repair/ (thí nghiệm)
# So phiên bản Python (không cần cài thêm, đã có 3.12): py -3.12 -m venv .venv312
#   .venv312\Scripts\python filter.py --raw data/raw.jsonl --outdir data_py312
python -m exploits.run_exploits                 # các bài thử lừa
# Chấm trong Docker (cần Docker chạy, image python:3.12-slim):
#   PowerShell: $env:VERIFIER_SANDBOX="docker"   rồi chạy lại filter.py / run_exploits
```
Nếu console Windows báo `UnicodeEncodeError`: đã xử lý (`verifier.py`, `make_tasks.py` ép đầu ra UTF-8); các bản trước đó có thể sập ngay ở dòng in đầu tiên khi không đặt `PYTHONIOENCODING=utf-8`.
Cấu hình API đặt trong `.env` (xem `.env.example`).

### 7. Dùng AI coding assistant

- **AI làm:** viết mã (`verifier.py`, `generate.py`, `filter.py`, `make_tasks.py`, `mock_model.py`), 35 đề cùng lời giải tham chiếu, và bản nháp README, TEAM.md. AI cũng tự tìm ra hai lỗ hổng trong verifier do chính nó viết (mục 4) và đề xuất bản vá.
- **Owner làm (theo diễn biến cuộc trò chuyện):** đặt câu hỏi để hiểu đúng đề (lúc đầu hiểu lab là "kiểm thử một bộ dữ liệu có sẵn", rồi sửa lại), chọn hướng đi và đánh đổi (đề tài viết hàm Python, chuyển sang API OpenAI vì tải Ollama quá chậm, làm thêm đề khó và sandbox Docker, giữ `filter.py` tổng quát, không viết xử lý riêng cho từng đề), tự chạy `filter.py` để kiểm, và phản biện đúng một lỗi phân loại (đề `t029` bị gắn một nhãn `parsing`), dẫn đến việc chuyển sang nhiều nhãn.
- **AI sai và được sửa:** AI đoán sai họ tên (sửa nhờ `git config`), ghi sai số đợt 2 trong README (24/16 thay vì 25/15, AI tự phát hiện khi rà lại), và gắn nhãn một chiều cho `t029` (tác giả chỉ ra).
- Ý tưởng kỹ thuật của verifier, đề và mã chủ yếu do AI viết; đóng góp của tác giả chủ yếu là định hướng, quyết định và kiểm tra kết quả.

### Cấu trúc
`tasks/` đề · `verifier.py` · `generate.py` · `filter.py` · `diagnose.py` · `repair.py` · `exploits/` · `data/` (`raw`, `kept`, `rejected`, `pairs`; `data/strong_model/` là `gpt-4o` trên 3 đề, `data/strong_model_gpt-5.6-sol/` là `gpt-5.6-sol` trên 4 đề, `data/prompt_plan/`, `data/prompt_stages/`, `data/repair/` là các thí nghiệm bổ sung (không thuộc dữ liệu chính)) · `mock_model.py` (model giả chỉ để kiểm đường ống, không dùng cho số liệu)

