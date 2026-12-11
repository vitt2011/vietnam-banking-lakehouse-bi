# Phụ Lục A · Cheat Sheet Tra Cứu Công Thức & Ngưỡng Trong 1 Trang

> **Mục đích:** Tờ tra cứu nhanh toàn bộ chỉ số chuẩn hóa trong `config/contracts/metrics_dictionary.yaml`, quy ước ngưỡng của tầng SQL / UI và bộ số liệu neo kỳ `2026Q3` để ôn nhanh trong 5 phút trước giờ bảo vệ.

---

## 1. Bảng Công Thức Chuẩn, Nguồn COA & Bẫy Đọc Nhầm

| Chỉ số (Trụ) | Công thức chuẩn (KaTeX) | Nguồn `coa_mapping` / Bảng | Ngưỡng tham chiếu | Bẫy đọc nhầm cần tránh |
| :--- | :--- | :--- | :---: | :--- |
| **`CAR`** *(C — An toàn vốn)* | $\dfrac{\text{Vốn tự có (Tier 1 + Tier 2)}}{\text{Tổng Tài sản có rủi ro (RWA)}}$ | Công bố theo TT41/2016/TT-NHNN (`ratios_quarterly`) | `>= 8.0%` | Đánh đồng `RWA` với Tổng tài sản `BS_100` (`VBB` kỳ `2026Q3` là `N/A`). |
| **`NPL`** *(A — Chất lượng TS)* | $\dfrac{\text{Nợ Nhóm 3} + \text{Nhóm 4} + \text{Nhóm 5}}{\text{Tổng dư nợ cho vay KH (BS\_104)}}$ | `NOTE_LG_3..5` / `BS_104` | `<= 3.0%` | Quên soi thêm **Nợ Nhóm 2 (`NOTE_LG_2`)** — "hàng chờ" dễ trượt thành nợ xấu. |
| **`LLR`** *(A — Bao phủ nợ xấu)* | $\dfrac{\text{Số dư quỹ dự phòng (BS\_105)}}{\text{Nợ Nhóm 3} + \text{Nhóm 4} + \text{Nhóm 5}}$ | `BS_105` (Stock) / `NOTE_LG_3..5` | `>= 100%` | Lấy nhầm chi phí dự phòng trong kỳ `IS_13` (Flow) thay vì số dư tích lũy `BS_105` (Stock). |
| **`CIR`** *(M — Quản trị chi phí)* | $\dfrac{\lvert \text{Tổng chi phí hoạt động (IS\_11)} \rvert}{\text{Tổng thu nhập hoạt động TOI (IS\_10)}}$ | `IS_11` / `IS_10` | `<= 35%` | Hiểu nhầm `CIR` đã trừ chi phí dự phòng `IS_13` (`CIR` chỉ đo `OPEX / TOI`). |
| **`PPOP`** *(Lợi nhuận lõi)* | $\text{TOI (IS\_10)} - \lvert \text{OPEX (IS\_11)} \rvert$ | `IS_12` (`view_earnings_quality_breakdown`) | Càng dày so với dự phòng càng bền | Chỉ nhìn `PBT` mà không biết ngân hàng tăng lãi do cắt giảm trích lập `IS_13`. |
| **`NIM (TTM)`** *(E — Biên lãi thuần)* | $\dfrac{\text{Thu nhập lãi thuần 4 quý (NII}_{\text{TTM}}\text{)}}{\text{Tài sản sinh lãi bình quân}}$ | `IS_03` trượt 4 quý / TS sinh lãi BQ | `>= 3.5%` | Thấy `NIM` cao liền kết luận tốt mà không ghép với `NPL`, `LLR` và `CASA` (ví dụ `VPB` `5.09%`). |
| **`ROAE (TTM)`** *(E — Sinh lời vốn)* | $\dfrac{\sum_{i=0}^{3} \text{NPAT}_{Q_{-i}}}{\frac{1}{4}\sum_{i=0}^{3} \text{Equity}_{Q_{-i}}}$ | `IS_15` trượt 4 quý / TB cộng 4 quý `BS_300` | `>= 15%` | Bị sốc khi lệch nhẹ vài chục bps với trang ngoài (do khác quy ước mẫu số 2 điểm vs 4 điểm). |
| **`CASA`** *(L — Nguồn vốn rẻ)* | $\dfrac{\text{Tiền gửi KKH} + \text{Tiền gửi ký quỹ}}{\text{Tổng tiền gửi khách hàng (BS\_203)}}$ | Thuyết minh tiền gửi / `BS_203` | `>= 20%` | Nhầm rằng `CASA` hiện sẵn trên bảng CĐKT chính (thực tế phải bóc từ thuyết minh). |
| **`LDR`** *(L — Thanh khoản tham chiếu)* | $\dfrac{\text{Cho vay khách hàng (BS\_104)}}{\text{Tiền gửi khách hàng (BS\_203)}}$ | `BS_104` / `BS_203` | Tham chiếu (`<= 95%` ở preset `value_safe`) | Nhầm **LDR thuần BCTC** (có thể `> 100%` vì chưa tính `BS_204`) với **LDR TT22 NHNN** (trần `85%`). |
| **`NIM Sensitivity`** *(S — Nhạy lãi suất)* | $\dfrac{\text{NIM}_{\text{TTM}}}{0.035}$ *(chuẩn hóa dải `2.0%–5.5%`)* | `CAMELS_S_NIM_SENSITIVITY` | `>= 3.5%` | Xem nhẹ áp lực co biên lãi khi chi phí huy động tăng ở các ngân hàng có `CASA` mỏng. |
| **`P/B`** *(Hệ số định giá)* | $\dfrac{\text{Giá thị trường mỗi cổ phiếu}}{\text{Giá trị sổ sách mỗi cổ phiếu (BVPS)}}$ | Giá thị trường / `BS_300` trên số CP lưu hành | Đối chiếu cùng `ROE` | Thấy `P/B < 1.0x` liền gọi là rẻ mà không kiểm tra bẫy giá trị (`ROE` < $k_e$, `NPL` cao). |
| **`Gordon P/B`** *(Định giá hợp lý)* | $\text{P/B}_{\text{hợp lý}} = \dfrac{\text{ROE} - g}{k_e - g}$ *(với $k_e > g$)* | `VALUATION_GORDON_PB` | `Ke=13%, g=6%` *(YAML)* · `Ke=14%, g=6%` *(UI)* | Quên 3 điểm nhiễu: $k_e \le g$, `ROE` đột biến ngắn hạn, hoặc nợ xấu làm "ảo" vốn sổ sách. |

---

## 2. Quy Ước Ngưỡng Đồng Nhất Trong Repo (Chống Trả Lời Mâu Thuẫn)

| Thành phần trong Repo | Ngưỡng / Tham số chính xác | Ghi chú khi trình bày |
| :--- | :--- | :--- |
| `sql/views/01_view_gordon_pb_roe_matrix.sql` | `ROE >= 18%` (`0.18`), `P/B <= 1.2x` cho Vùng Kim Cương | Ngưỡng lọc chặt (`CTG` đạt; `VCB` `17.34%` nằm dưới `18%`). |
| `sql/views/10_view_valuation_regime_matrix.sql` | `ROE >= 15%` (`0.15`), `P/B <= 1.2x` cho Vùng Kim Cương; `P/B <= 1.0x` cho Bẫy Giá trị | Ngưỡng tiêu chuẩn khớp mục tiêu CAMELS (`ROE >= 15%`). |
| `config/contracts/metrics_dictionary.yaml` | Gordon mặc định: **`Ke = 13.0%`**, **`g = 6.0%`** | `MBB` (`21.25%`) → `2.18x`; `CTG` (`21.94%`) → `2.28x`; `VCB` (`17.34%`) → `1.62x`. |
| `apps/dashboard/app.py` (`P2 Sàng lọc`) | Thanh trượt mặc định: **`MBB`**, **`Ke = 14.0%`**, **`g = 6.0%`** | `MBB` → `1.91x` (kéo lên `Ke = 15%` hạ về `1.69x`). |
| `apps/dashboard/services/rule_pass_engine.py` — `value_safe` (*Rẻ & An toàn*) | `ROE >= 15%`, `P/B <= 1.6x`, `OLS <= -5%`, `NIM >= 3.0%`, `CASA >= 20%`, `NPL <= 2.2%`, `LLR >= 80%`, `LDR <= 95%` | `CTG` & `MBB` đạt `7/8` (chỉ trượt `LDR`); `VPB` chỉ đạt `4/8` (trượt `OLS residual`, `NPL/nhóm 2`, `LLR`, `LDR`; riêng `CASA 13.61%` cũng dưới `20%` dù qua cổng kép `r4` nhờ `NIM 5.09%`). |
| `apps/dashboard/services/rule_pass_engine.py` — `growth_quality` (*Tăng trưởng Chất lượng*) | `ROE >= 18%`, `P/B <= 2.2x`, `OLS <= 10%`, `NIM >= 3.5%`, `CASA >= 22%`, `NPL <= 2.0%`, `LLR >= 90%`, `LDR <= 98%` | Nhắm nhóm tăng trưởng cao, chất lượng chặt *(hai bộ `value_safe` và `growth_quality` là trọng tâm; preset thứ ba ở bản cũ được bỏ khỏi phạm vi chính)*. |

---

## 3. Bộ Số Liệu Neo Nhanh Kỳ `2026Q3` (6 Mã Hay Bị Hỏi Nhất)

| Mã | `P/B` | `ROE` | `NIM` | `CIR` | `NPL` | `LLR` | `CASA` | `CAR` | Nhóm 2 (%) | TPDN (%) | BĐS (%) | Nhãn `Thuyết minh` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`CTG`** | 1.19x | 21.94% | 2.81% | 25.08% | 1.20% | 160.40% | 23.38% | 10.29% | 1.08% | 9.62% | N/A | `✓ 2026Q3` |
| **`MBB`** | 1.23x | 21.25% | 3.92% | 26.17% | 1.67% | 84.67% | 34.24% | 11.10% | 1.32% | 14.77% | 13.96% | `Đang rà soát` |
| **`VCB`** | 1.78x | 17.34% | 2.90% | 31.57% | 0.71% | 243.17% | 33.07% | 12.01% | 0.28% | 0.37% | N/A | `✓ 2026Q3` |
| **`VPB`** | 1.17x | 16.45% | 5.09% | 21.77% | 3.12% | 53.99% | 13.61% | 13.81% | 3.68% | 3.08% | 24.01% | `Đang rà soát` |
| **`TCB`** | 1.22x | 15.22% | 3.65% | 31.92% | 1.27% | 107.10% | 32.53% | 15.83% | 0.94% | 11.40% | 25.12% | `✓ 2026Q3 (NH Mẹ)` |
| **`STB`** | 2.03x | 2.46% | 2.48% | 27.36% | 7.33% | 34.83% | 19.30% | 9.69% | 2.53% | 9.80% | 4.82% | `✓ 2026Q3` |

*(Ghi nhớ nhanh các điểm trung thực khi bảo vệ: `OCB` mang nhãn `6T/2026 (Soát xét)` do fallback từ `QUARANTINED`; `SGB` là mã duy nhất có `ROE` âm `-0.76%` với `CIR 75.28%`; `STATE_BIG4` chỉ gồm `3` mã niêm yết `BID`, `VCB`, `CTG`; `pdf_financial_notes` chỉ có **1 kỳ `2026Q3`** (`21/4/1/1`); bảng tỷ số thiếu `23/27` mã tại `2021Q2`; PostgreSQL gồm `21` bảng chạy cục bộ theo kiến trúc phân tầng — không gọi là Lakehouse phân tán; CAMELS là bộ điểm tự xây dựng tham chiếu.)*
