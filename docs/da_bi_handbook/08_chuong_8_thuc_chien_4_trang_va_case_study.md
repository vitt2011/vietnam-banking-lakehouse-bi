# Chương 8 · Thực Chiến 5 Trang & Case Study Xuyên Suốt Kỳ `2026Q3`

## 8.1. Cách đọc nhanh và chọn điểm nhấn trên 4 trang lõi (`P1, P2, P3, P6`) + bối cảnh `P4`

Khi mở một hệ thống có tới 19 thẻ biểu đồ trước mặt — dù để tự phân tích mỗi mùa báo cáo tài chính hay để trình bày trước người nghe — sai lầm dễ mắc nhất là **đọc lan man mọi con số hiện trên màn hình**. Đọc như vậy vừa mệt người nghe, vừa làm chìm mất phát hiện quan trọng nhất.

Kỹ năng của một chuyên viên DA–BI nằm ở chỗ biết **chọn đúng một điểm nhấn cho mỗi trang** và dùng câu hỏi nảy sinh ở cuối trang này làm cầu nối mở sang trang tiếp theo:

- **Trên `P1 Toàn cảnh`:** Đừng đọc tên cả 27 ngân hàng. Chỉ chốt bức tranh phân hóa giữa nhóm dẫn đầu và các vùng cảnh báo rủi ro (`NPL > 3%`, `LLR < 50%`, hoặc `ROE` âm), rồi đặt câu hỏi: *trong bức tranh phân hóa đó, những ngân hàng nào vừa định giá hợp lý vừa không dính bẫy rủi ro?* → Mở sang `P2`.
- **Trên `P2 Sàng lọc`:** Đừng giải thích từng thanh trượt nhỏ. Chỉ chỉ rõ vị trí trên ma trận `P/B – ROE`, chạy một bộ lọc chiến lược cụ thể (`Rẻ & An toàn`) để thấy nó loại được mã bẫy nào và giữ lại một vài ứng viên đáng xem xét tiếp nào, rồi đặt câu hỏi: *đặt các ứng viên đó cạnh nhau và cạnh chuẩn mực phòng thủ đầu ngành, ai thắng ở trụ cột nào?* → Mở sang `P3`.
- **Trên `P3 So sánh`:** Đừng đọc hết từng ô trong bảng đối đầu. Chỉ đọc biểu đồ phân vị CAMELS (cột nhóm cho 3–4 mã, hoặc Radar khi chọn 2 mã) để chỉ ra **thế mạnh riêng và điểm đánh đổi** của từng mã, kiểm tra phong độ lịch sử 11 quý gần nhất xem có bền không, rồi đặt câu hỏi: *đằng sau các tỷ số đó, dòng lợi nhuận lõi và 5 nhóm nợ trong thuyết minh của từng mã có sạch không?* → Mở sang `P6`.
- **Trên `P6 Phân tích chuyên sâu ngân hàng`:** Tập trung vào đúng ba điểm kiểm toán cuối cùng: tỷ lệ trích dự phòng trên `PPOP`, quy mô nợ nhóm 2 / trái phiếu doanh nghiệp / cho vay BĐS kỳ `2026Q3`, và nhãn trạng thái `Thuyết minh`.
- **Trên `P4 Bối cảnh Thị trường & Thông tin` (trang bổ trợ):** Chỉ dùng để đối chiếu thêm diễn biến giá cổ phiếu, bảng nhiệt hiệu suất, tin tức/sự kiện và bối cảnh lãi suất – tỷ giá đồng thời (*không dùng để suy ra quan hệ nhân quả hay mở rộng sang phân tích kỹ thuật*).

Bây giờ, hãy áp dụng chính nhịp điệu bốn bước đó vào một **Case Study hoàn chỉnh bằng 100% số liệu thật kỳ `2026Q3`**.

---

## 8.2. Case Study xuyên suốt kỳ `2026Q3`: Ai cân bằng được giữa Sinh lời, An toàn và Định giá?

> **Câu hỏi phân tích trung tâm:** *"Trong kỳ `2026Q3`, giữa 27 ngân hàng niêm yết Việt Nam, những ngân hàng nào vừa cân bằng tốt giữa hiệu quả sinh lời và bộ đệm rủi ro, vừa có mức định giá `P/B` hợp lý so với mặt bằng ngành?"*

---

### Bước 1 (`P1 Toàn cảnh`): Nhìn bức tranh phân hóa ngành & nhận diện sớm các vùng rủi ro

Mở trang **`P1 Toàn cảnh`** kỳ `2026Q3`, bức tranh của 27 ngân hàng lập tức cho thấy sự phân hóa rất mạnh theo cả quy mô (`3` ngân hàng `STATE_BIG4`, `6` ngân hàng `TIER1_PRIVATE`, `9` ngân hàng `TIER2_MIDCAP` và `9` ngân hàng `TIER3_SMALL`) lẫn sức khỏe bảng cân đối.

Nhìn vào thẻ **`Ngân hàng nào vừa sinh lời dày vừa an toàn (hoặc vận hành gọn nhất)?`** và **`Bảng xếp hạng Toàn cảnh 27 Ngân hàng (Chọn 1 dòng để phân tích chuyên sâu)`**, ta nhận diện được một số ngoại lệ rủi ro tiêu biểu cần đánh dấu trước khi sàng lọc (bảng dưới chỉ nêu các trường hợp nổi bật, không phải danh sách đầy đủ):

| Mã | Nhóm | `P/B` | `ROE` | `NIM` | `CIR` | `NPL` | `LLR` | Tín hiệu cảnh báo ngay trên `P1` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `VPB` | `TIER1_PRIVATE` | 1.17x | 16.45% | 5.09% | 21.77% | **3.12%** | **53.99%** | `NIM` cao nhất ngành nhưng `NPL > 3%`, `LLR` mới phủ hơn một nửa, `LDR` lên tới `152.85%`. |
| `STB` | `TIER1_PRIVATE` | **2.03x** | **2.46%** | 2.48% | 27.36% | **7.33%** | **34.83%** | Nợ xấu cao nhất toàn ngành, dự phòng mỏng và lợi nhuận bị bào mòn, nhưng `P/B` vẫn trên `2x`. |
| `SGB` | `TIER3_SMALL` | 1.09x | **-0.76%** | 1.90% | **75.28%** | **3.06%** | **34.74%** | Ngân hàng duy nhất có `ROE` âm trong kỳ, chi phí vận hành ngốn hơn `75%` tổng thu nhập. |
| `HDB` | `TIER1_PRIVATE` | 1.63x | 22.31% | 3.92% | 24.79% | **3.42%** | **45.99%** | Sinh lời rất cao (`ROE > 22%`) nhưng nợ xấu vượt `3.4%` và bộ đệm dự phòng dưới `50%`. |
| `NVB` | `TIER3_SMALL` | **1.88x** | **5.51%** | 2.08% | 33.77% | **4.87%** | **25.49%** | Tỷ lệ bao phủ nợ xấu thấp nhất ngành (`25.49%`) trong khi `NPL` gần `5%`. |

*Bảng 8.1: Các vùng tín hiệu rủi ro nổi bật phát hiện ngay ở Bước 1 trên `P1 Toàn cảnh` (`2026Q3`).*

Ở chiều ngược lại, bảng xếp hạng `P1` cho thấy một nhóm ngân hàng có các chỉ số nhìn chung cân bằng hơn như `CTG`, `MBB`, `VCB`, `TCB`, `ACB`, cùng những mã có `ROE` cao nhưng cần kiểm tra kỹ hơn về định giá hay bộ đệm như `LPB` (`ROE 25.96%`, `P/B 2.33x`, `LLR 62.82%`) hay `KLB` (`ROE 22.04%`, `P/B 0.79x`, `CASA 5.98%`, `CIR 51.55%`).

Câu hỏi chuyển sang Bước 2: **nếu đặt đồng thời thước đo định giá `P/B – ROE` và màng lọc an toàn nhiều tiêu chí lên toàn bộ 27 mã, nhóm ứng viên sẽ rút gọn về những cái tên nào?**

---

### Bước 2 (`P2 Sàng lọc`): Áp bộ lọc `Rẻ & An toàn` & loại bẫy biên lãi cao

Chuyển sang trang **`P2 Sàng lọc`**, ta quan sát đồng thời thẻ **`Ngân hàng nào đang định giá rẻ so với khả năng sinh lời? (P/B vs ROE)`** và thẻ **`Ngân hàng nào vượt nhiều tiêu chí nhất mà không dính rủi ro ẩn?`** với bộ lọc chiến lược **`Rẻ & An toàn` (`value_safe`)** gồm 8 tiêu chuẩn rõ ràng (`ROE >= 15%`, `P/B <= 1.6x`, `OLS residual <= -5%`, `NIM >= 3.0%`, `CASA >= 20%`, `NPL <= 2.2%`, `LLR >= 80%`, `LDR <= 95%`).

Hai kết quả rất rõ nét hiện ra ngay trên màng lọc `P2`:

1. **Loại trừ thẳng "bẫy biên lãi cao" mang tên `VPB`:** Trên riêng biểu đồ `P/B vs ROE`, `VPB` (`P/B 1.17x`, `ROE 16.45%`) trông vẫn nằm gọn trong vùng định giá thấp hơn `1.2x` và có `NIM 5.09%` cao nhất thị trường. Nhưng khi đối chiếu qua các ngưỡng đơn lẻ của bộ lọc `Rẻ & An toàn`, `VPB` lập tức lộ bốn điểm yếu về an toàn và nguồn vốn: `NPL = 3.12%` (vượt trần `2.2%`, kèm nợ nhóm 2 `3.68%`), `LLR = 53.99%` (dưới sàn `80%`), `CASA = 13.61%` (dưới sàn `20%`) và `LDR = 152.85%`. Trên bảng chấm điểm tự động của giao diện (`apps/dashboard/services/rule_pass_engine.py`), `VPB` chỉ đạt **`4/8`** tiêu chí: nhờ `NIM 5.09%` nên qua được cổng kết hợp `r4` (`NIM >= 3.0% OR CASA >= 20.0%`), nhưng trượt cả bốn cổng `r1` (`OLS residual +2.57% > -5%`), `r5` (`NPL 3.12%` / nợ nhóm 2 `3.68%`), `r6` (`LLR 53.99%`) và `r7` (`LDR 152.85%`). Tương tự, `SHB` (`P/B 0.66x`, `ROE 18.56%`) có mức giá thấp nhất thị trường nhưng trượt `NPL` (`2.22%`, nhỉnh hơn trần `2.2%`), `NIM` (`2.22%`), `CASA` (`7.08%`) và `LDR` (`103.70%`).
2. **Rút gọn về hai ứng viên cân bằng nổi bật nhất đặt cạnh chuẩn phòng thủ đầu ngành:**
   - **`CTG` (`P/B = 1.19x`, `ROE = 21.94%`):** Nằm trong Vùng Kim Cương ở cả hai chuẩn ngưỡng SQL (`ROE` vượt cả `15%` lẫn `18%`, còn `P/B` chỉ sát dưới mốc `1.2x`), đạt các ngưỡng đơn lẻ `ROE`, `P/B`, `CASA` (`23.38%`), `NPL` (`1.20%`) và `LLR` (`160.40%`), chỉ chưa đạt `NIM` (`2.81%` so với `3.0%`) và `LDR` thuần BCTC (`110.14%` so với trần `95%`). Trên bảng chấm điểm trực tiếp của `apps/dashboard/services/rule_pass_engine.py`, `CTG` đạt **`7/8`** tiêu chí vì vượt cả `r1` (`OLS residual = -11.34% <= -5%`) lẫn cổng `r4` (`NIM >= 3.0% OR CASA >= 20.0%` nhờ `CASA 23.38%`), chỉ trượt duy nhất cổng `r7` (`LDR 110.14%`).
   - **`MBB` (`P/B = 1.23x`, `ROE = 21.25%`):** `P/B` chỉ cao hơn mốc `1.20x` đúng `0.03` điểm (và vẫn thấp hơn trần `1.6x` của bộ lọc `Rẻ & An toàn`). `MBB` đạt các tiêu chí sinh lời – định giá – nguồn vốn – an toàn (`ROE 21.25%`, `P/B 1.23x`, `NIM 3.92%`, `CASA 34.24%`, `NPL 1.67%`, `LLR 84.67%`) cùng `OLS residual = -6.42% <= -5%` — đạt **`7/8`** tiêu chí trên `apps/dashboard/services/rule_pass_engine.py` và chỉ trượt duy nhất ở `r7` `LDR` thuần BCTC (`129.59%` so với trần `95%`).
   - Kiểm tra nhanh trên thẻ thứ ba (**máy tính Gordon** với mặc định giao diện `Ke = 14%, g = 6%`): mức `P/B` hợp lý của `CTG` là `1.99x` (so với thực tế `1.19x`) và của `MBB` là `1.91x` (so với thực tế `1.23x`) — cả hai đều đang giao dịch thấp hơn nhiều so với mức mô hình suy ra từ `ROE` hiện tại. Đây là kết quả của một mô hình rất nhạy với giả định `Ke`, `g` và với việc `ROE` hiện tại có duy trì được hay không, nên nó chỉ là một góc nhìn để đối chiếu chứ không phải kết luận về giá trị.

Để không bị thiên lệch bởi yếu tố "giá rẻ", ta chủ động đưa thêm **`VCB`** (`P/B = 1.78x`, `ROE = 17.34%`, `NPL = 0.71%`, `LLR = 243.17%`) — chuẩn mực an toàn cao nhất toàn ngành — vào cùng nhóm để đưa ba cái tên **`CTG – MBB – VCB`** sang vòng đối đầu trực diện ở `P3`.

---

### Bước 3 (`P3 So sánh`): Đối đầu trực diện `CTG – MBB – VCB` qua Phân vị CAMELS, Bảng thắng – thua và Chuỗi 11 quý

Mở trang **`P3 So sánh`** và chọn bộ ba **`CTG`, `MBB`, `VCB`**, bốn lớp bằng chứng lập tức phơi bày rõ thế mạnh riêng và sự đánh đổi của từng ngân hàng:

| Chỉ tiêu (`2026Q3`) | `CTG` (`STATE_BIG4`) | `MBB` (`TIER1_PRIVATE`) | `VCB` (`STATE_BIG4`) | Ngân hàng dẫn đầu bộ ba |
| :--- | ---: | ---: | ---: | :---: |
| `P/B` *(thấp hơn = rẻ tương đối hơn)* | **1.19x** | 1.23x | 1.78x | **`CTG`** |
| `P/E` *(thấp hơn)* | 5.76x | **5.47x** | 10.81x | **`MBB`** |
| `ROE (TTM)` *(cao hơn)* | **21.94%** | 21.25% | 17.34% | **`CTG`** |
| `NIM (TTM)` *(cao hơn)* | 2.81% | **3.92%** | 2.90% | **`MBB`** |
| `CIR` *(thấp hơn = gọn hơn)* | **25.08%** | 26.17% | 31.57% | **`CTG`** |
| `CASA` *(cao hơn = vốn rẻ hơn)* | 23.38% | **34.24%** | 33.07% | **`MBB`** |
| `NPL` *(thấp hơn = sạch hơn)* | 1.20% | 1.67% | **0.71%** | **`VCB`** |
| `LLR` *(cao hơn = đệm dày hơn)* | 160.40% | 84.67% | **243.17%** | **`VCB`** |
| `CAR` *(cao hơn = vốn tự có dày hơn)* | 10.29% | 11.10% | **12.01%** | **`VCB`** |
| `% Nợ nhóm 2` *(Thuyết minh PDF)* | 1.08% | 1.32% | **0.28%** | **`VCB`** |
| `% TPDN / Dư nợ` *(Thuyết minh PDF)* | 9.62% | 14.77% | **0.37%** | **`VCB`** |

*Bảng 8.2: Bảng đối đầu trực diện và rủi ro thuyết minh của bộ ba `CTG – MBB – VCB` kỳ `2026Q3`.*

Nhìn vào thẻ **`Mỗi ngân hàng đang mạnh và yếu ở trụ cột CAMELS nào? (Phân vị 0–100)`** và **`Bảng đối đầu trực diện: Mã nào thắng ở nhiều chỉ tiêu nhất? (Tô xanh ô Thắng)`**, cấu trúc đánh đổi giữa ba mã hiện ra khá rõ:
- **`MBB` là nhà vô địch về cấu trúc nguồn vốn và biên lãi trong nhóm:** `CASA = 34.24%` (phân vị `100.0` toàn ngành) kéo `NIM` lên `3.92%` (vượt hơn `1` điểm phần trăm so với hai ngân hàng quốc doanh). Đổi lại, bộ đệm dự phòng `LLR = 84.67%` mỏng hơn nhiều so với `CTG` và `VCB`, còn trên thẻ **`Đối chiếu các khoản mục rủi ro từ Thuyết minh BCTC (%)`**, tỷ trọng trái phiếu doanh nghiệp của `MBB` đạt `14.77%` và cho vay BĐS đạt `13.96%` — hai điểm cần theo dõi sát.
- **`CTG` là điểm giao cân bằng nhất giữa hiệu suất, chi phí, dự phòng và định giá:** Dẫn đầu bộ ba ở cả `ROE` (`21.94%`), `CIR` (`25.08%`) lẫn mức định giá `P/B` thấp nhất (`1.19x`), trong khi vẫn giữ được bộ đệm dự phòng `LLR = 160.40%` (phân vị `96.2`, đứng thứ hai toàn ngành) và `NPL = 1.20%`. Điểm hạn chế tương đối của `CTG` nằm ở `CAR` (`10.29%`) và `NIM` (`2.81%`).
- **`VCB` có bộ đệm an toàn dày nhất trong bộ ba:** Dẫn đầu bộ ba ở mọi thước đo an toàn (`NPL 0.71%`, `LLR 243.17%`, `CAR 12.01%`, nợ nhóm 2 `0.28%`, `TPDN 0.37%`); riêng `NPL` và `LLR` còn là mức tốt nhất của cả 27 ngân hàng. Cái giá đi kèm là mức `P/B = 1.78x` cao hơn `CTG` gần `50%` và cao hơn `MBB` khoảng `45%`, với `ROE` khiêm tốn hơn (`17.34%`).

Tiếp theo, ta kiểm chứng tính bền vững trên thẻ **`Phong độ tài chính 35 quý qua có bền vững hay chỉ đột biến 1 quý? (2018Q1–2026Q3)`** (lưu ý nếu kéo dài toàn chuỗi 35 quý, bảng tỷ số bị khuyết `23/27` ngân hàng tại `2021Q2`; nên phần đối chiếu chi tiết bên dưới tập trung vào quỹ đạo 11 quý liên tục gần nhất `2024Q1–2026Q3`):
- **`CTG`** cho thấy xu hướng cải thiện rõ rệt nhất: `ROE` tăng gần như đều từ `16.17%` (`2024Q1`) → `18.48%` (`2024Q4`) → `21.09%` (`2025Q4`) → `21.94%` (`2026Q3`), trong khi `NPL` giảm từ `1.57%` (`2024Q2`) về `1.20%` và `LLR` luôn trên `100%` (dao động `113.77%–176.48%`). Đáng chú ý, dù nền tảng sinh lời đi lên liên tục, `P/B` của `CTG` lại điều chỉnh từ đỉnh `1.91x` (`2025Q3`) về `1.19x` (`2026Q3`).
- **`MBB`** có kết quả khá ổn định: suốt cả 11 quý `ROE` không quý nào xuống dưới `19.38%` (dao động `19.38%–21.69%`), `CASA` luôn giữ vững trên `33%` (`33.12%–39.30%`), và `NPL` đã hạ từ `2.49%` (`2024Q1`) về `1.67%`. Tuy nhiên, cần lưu ý quỹ đạo `NIM` của `MBB` đã dịu dần từ `4.66%` (`2024Q1`) xuống `3.92%` (`2026Q3`).
- **`VCB`** giữ được vị thế phòng thủ ổn định: `NPL` có xu hướng giảm từ `1.22%` (`2024Q1`) xuống `0.58%` (`2025Q4`) rồi nhích lên `0.71%` (`2026Q3`), còn `LLR` dao động từ khoảng `200%` đến `279.28%`. Trong lúc `ROE` giảm nhẹ từ `19.97%` (`2024Q1`) về `17.34%` (`2026Q3`), `P/B` của `VCB` cũng co hẹp mạnh từ `2.82x` (`2024Q1`, và `2.85x` ở `2025Q3`) về `1.78x`.

---

### Bước 4 (`P6 Phân tích chuyên sâu ngân hàng`): Kiểm chứng dòng chảy lợi nhuận, 5 nhóm nợ và nhãn `Thuyết minh`

Trước khi chốt bất kỳ nhận định nào, ta mở từng mã trên **`P6 Phân tích chuyên sâu ngân hàng`** để kiểm tra tận gốc ba thẻ biểu đồ chuyên sâu (`Sức khỏe CAMELS & Quỹ đạo Nợ xấu – Dự phòng 35 Quý`, `Cơ cấu dư nợ 5 nhóm TT11 & Giải trình biến động LNST (Thuyết minh BCTC)` — ảnh chụp 1 kỳ `2026Q3` — và `Dòng chảy Thu nhập TOI → PBT & Cân đối Tín dụng / Huy động`):

1. **Kiểm chứng `CTG`:**
   - *Dòng chảy thu nhập `2026Q3`:* `TOI = 28.65` nghìn tỷ → trừ `OPEX 7.19` nghìn tỷ tạo `PPOP = 21.46` nghìn tỷ → chủ động trích `Dự phòng 7.78` nghìn tỷ (`36.25%` của `PPOP`) → giữ lại `PBT = 13.69` nghìn tỷ và `NPAT = 10.87` nghìn tỷ. Việc lãi ròng cao nhất trong ba mã **không** đến từ việc cắt xén dự phòng, mà đến từ sức tạo `PPOP` rất lớn.
   - *Cơ cấu 5 nhóm nợ & kiểm toán:* Nợ nhóm 1 `2,092,613.8` tỷ, nhóm 2 `23,062.7` tỷ (`1.08%`), nhóm 3 `7,522.9` tỷ, nhóm 4 `2,957.0` tỷ, nhóm 5 `15,301.3` tỷ (`% NPL PDF = 1.20%`, khớp tuyệt đối với bảng tỷ số). Đơn vị kiểm toán là Công ty TNHH Kiểm toán Deloitte Việt Nam với ý kiến chấp nhận toàn phần (`UNQUALIFIED`). Nhãn `Thuyết minh`: **`✓ 2026Q3`**.
2. **Kiểm chứng `MBB`:**
   - *Dòng chảy thu nhập `2026Q3`:* `TOI = 21.09` nghìn tỷ → trừ `OPEX 5.52` nghìn tỷ tạo `PPOP = 15.57` nghìn tỷ → trích `Dự phòng 5.24` nghìn tỷ (`33.65%` của `PPOP`) → đạt `PBT = 10.33` nghìn tỷ và `NPAT = 8.25` nghìn tỷ. Tỷ trọng trích dự phòng trên `PPOP` thấp hơn một chút so với `CTG` và `VCB`, chênh lệch không lớn nên chưa đủ để kết luận gì về chất lượng lợi nhuận.
   - *Cơ cấu 5 nhóm nợ & điểm lưu ý:* Nợ nhóm 1 `1,249,640.6` tỷ, nhóm 2 `17,013.5` tỷ (`1.32%`), nhóm 3 `7,230.9` tỷ, nhóm 4 `4,778.3` tỷ, nhóm 5 `9,465.1` tỷ (`% NPL PDF = 1.67%`). Kiểm toán KPMG (`UNQUALIFIED`). Tuy nhiên, trên cột trạng thái thuyết minh, `MBB` mang nhãn **`Đang rà soát`**, đồng thời `TPDN/Dư nợ = 14.77%` cao hơn rõ rệt so với `CTG` (`9.62%`) và `VCB` (`0.37%`); cho vay BĐS của `MBB` là `13.96%` (hai ngân hàng quốc doanh chưa có số liệu này trong thuyết minh). Nhãn `Đang rà soát` chỉ cho biết có chênh lệch nhỏ giữa thuyết minh PDF và số tổng hợp tự động, nên đây là điểm cần mở báo cáo PDF gốc kiểm tra thêm chứ chưa phải kết luận về chất lượng tín dụng.
3. **Kiểm chứng `VCB` (và đối chứng lại `VPB`):**
   - `VCB` tạo `TOI = 25.43` → `PPOP = 17.40` → trích `Dự phòng 6.18` (`35.52%` của `PPOP`) → `PBT = 11.22` nghìn tỷ; nợ nhóm 2 chỉ vỏn vẹn `4,994.5` tỷ (`0.28%`), kiểm toán Ernst & Young Việt Nam (`UNQUALIFIED`), nhãn **`✓ 2026Q3`**.
   - Nhìn đối chứng lại `VPB` trên `P6`: dù `PPOP = 17.27` nghìn tỷ gần ngang `VCB`, `VPB` có nợ nhóm 2 tới `43,181.6` tỷ (`3.68%`), cho vay BĐS `24.01%`, kiểm toán KPMG Việt Nam có đoạn nhấn mạnh (`EMPHASIS_OF_MATTER`) và nhãn **`Đang rà soát`** — củng cố thêm lý do `VPB` không nằm trong nhóm cân bằng ở Bước 2. Riêng nhãn `Đang rà soát` chỉ phản ánh độ lệch dữ liệu thuyết minh, còn lý do chính vẫn là `NPL`, `LLR`, nợ nhóm 2 và ý kiến kiểm toán.

---

### Chốt 3 phát hiện (Insights) khách quan từ Case Study `2026Q3`

Sau khi đi trọn phễu bốn bước `P1 → P2 → P3 → P6`, ta thu được ba kết luận khách quan có đầy đủ dẫn chứng số liệu (dừng đúng ở ranh giới mô tả dữ liệu, không phải khuyến nghị giao dịch):

1. **Phát hiện 1 — Lời giải đáp cho nghịch lý `VPB – VCB` từ Chương 1:** Biên lãi thuần dẫn đầu ngành (`VPB: NIM 5.09%, CIR 21.77%`) không tự động đồng nghĩa với chất lượng tài sản an toàn khi đi kèm `NPL = 3.12%`, `LLR = 53.99%`, nợ nhóm 2 `3.68%`, tỷ trọng cho vay BĐS `24.01%` và báo cáo kiểm toán có đoạn nhấn mạnh. Ngược lại, mức định giá `P/B = 1.78x` của `VCB` đi cùng vị thế phòng thủ dẫn đầu toàn ngành về `NPL` và `LLR` (`NPL 0.71%`, `LLR 243.17%`, nợ nhóm 2 `0.28%`, `TPDN 0.37%`).
2. **Phát hiện 2 — Sự đánh đổi rõ nét trong nhóm ứng viên cân bằng (`CTG – MBB – VCB`):** Tại kỳ `2026Q3`, **`CTG`** có hồ sơ cân bằng nhất trong bộ ba theo bốn trục đã chọn: `ROE` cải thiện qua 11 quý (từ `16.17%` lên `21.94%`), vận hành gọn (`CIR 25.08%`), bộ đệm dự phòng dày thứ hai ngành (`LLR 160.40%`, `NPL 1.20%`) và định giá thấp hơn đáng kể mặt bằng Gordon (`P/B 1.19x`, thuyết minh `✓ 2026Q3`). **`MBB`** có lợi thế nguồn vốn rẻ nhất ngành (`CASA 34.24%`, `NIM 3.92%`, `ROE 21.25%` ở `P/B 1.23x`) nhưng đòi hỏi người phân tích theo dõi sát hơn bộ đệm `LLR 84.67%`, tỷ trọng `TPDN 14.77%`, cho vay BĐS `13.96%` và trạng thái `Đang rà soát`.
3. **Phát hiện 3 — Giá trị của phễu 4 bước kết hợp dữ liệu "hộp trắng":** Nếu chỉ nhìn một bảng số duy nhất, người xem dễ bị cuốn theo `NIM 5.09%` của `VPB` hoặc `P/B 0.66x` của `SHB`. Chỉ khi ghép đủ bốn bước — quét ngành (`P1`), sàng lọc đa tiêu chí (`P2`), đối đầu lịch sử 11 quý (`P3`) và kiểm chứng dòng `PPOP` cùng 5 nhóm nợ thuyết minh (`P6`) — các điểm mạnh thực chất lẫn các vùng rủi ro ẩn mới lộ diện đầy đủ.

---

## Thực hành tự chạy Case Study mới & Cầu nối sang Chương 9

Để chắc chắn bạn đã làm chủ hoàn toàn phễu 4 bước chứ không chỉ nhớ thuộc lòng bộ `CTG – MBB – VCB`, hãy mở Dashboard và tự chạy lại đúng quy trình `P1 → P2 → P3 → P6` cho một cặp khác thuộc nhóm `TIER1_PRIVATE` kỳ `2026Q3`: **`ACB` vs `TCB`**.

Dưới đây là một vài mốc số liệu thật kỳ `2026Q3` để bạn tự đối chiếu sau khi bấm trên màn hình:
- **`ACB`:** `P/B = 1.14x`, `ROE = 16.23%`, `NIM = 2.92%`, `CIR = 31.17%`, `NPL = 1.19%`, `LLR = 90.94%`, `CASA = 19.94%`, `CAR = 10.97%`; Thuyết minh: nợ nhóm 2 `0.95%`, `TPDN/Dư nợ = 0.20%`, cho vay BĐS chỉ `2.37%`, nhãn `Đang rà soát`.
- **`TCB`:** `P/B = 1.22x`, `ROE = 15.22%`, `NIM = 3.65%`, `CIR = 31.92%`, `NPL = 1.27%`, `LLR = 107.10%`, `CASA = 32.53%`, `CAR = 15.83%`; Thuyết minh: nợ nhóm 2 `0.94%`, `TPDN/Dư nợ = 11.40%`, cho vay BĐS `25.12%`, nhãn `✓ 2026Q3 (NH Mẹ)`.

Hãy tự trả lời ba câu hỏi sau khi chạy xong cặp này: *(1) Giữa hai ngân hàng có `P/B` và `ROE` gần sát nhau, các chỉ số nào cho thấy cấu trúc nguồn vốn và biên lãi của `TCB` khác `ACB`? (2) Điểm rủi ro khẩu vị tín dụng khác biệt lớn nhất trong thuyết minh giữa `ACB` và `TCB` là gì? (3) Ý nghĩa của nhãn `✓ 2026Q3 (NH Mẹ)` ở `TCB` khác gì với `Đang rà soát` ở `ACB`?*

Đến lúc này, bạn đã đi trọn hành trình của một người làm DA–BI: hiểu bài toán thực tế, nắm chắc nghiệp vụ ngân hàng, hiểu kiến trúc dữ liệu và SQL tầng Gold, thiết kế và thực hành trên 4 trang Dashboard. Nhưng tất cả kiến thức đó sẽ chỉ phát huy hết giá trị trong buổi bảo vệ Đồ án II nếu bạn **đóng gói được thành một bài trình bày mạch lạc đúng 12 phút và trả lời thẳng thắn, vững vàng trước những câu hỏi xoáy của hội đồng**.

Đó là chặng cuối cùng của cuốn sách: **Chương 9 · Khoanh Phạm Vi, Kịch Bản Thuyết Trình 12 Slide & 20 Câu Hỏi Phản Biện**.
