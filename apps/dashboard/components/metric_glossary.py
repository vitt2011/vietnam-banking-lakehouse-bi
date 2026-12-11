"""Metric & Formula Glossary modal (`@st.dialog`) aligned 1:1 with Lakehouse & Quant code."""

from __future__ import annotations

import streamlit as st


@st.dialog("📘 Từ điển Chỉ số & Công thức", width="large")
def open_metric_glossary_dialog() -> None:
    """Render 4-tab technical glossary matching the exact pipeline & quant definitions."""
    st.caption(
        "Mọi công thức và quy ước dưới đây đối chiếu trực tiếp từ mã nguồn tầng Gold, "
        "`rule_pass_engine.py`, `compute_camels_percentiles.py` và bộ engine định lượng `quant_service/`."
    )

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "1. Tài chính & Ngân hàng",
            "2. Thuyết minh BCTC (PDF)",
            "3. Định giá & Chấm điểm",
            "4. Thị trường & Kiểm định Định lượng",
        ]
    )

    with tab1:
        st.markdown(
            r"""
| Chỉ tiêu | Công thức tính | Quy ước hệ thống | Ngưỡng tham chiếu VN |
| :--- | :--- | :--- | :--- |
| **ROE (ROAE TTM)** | $\text{ROE} = \frac{\sum_{k=0}^{3}\text{LNST}_{t-k}}{\text{VCSH bình quân}}$ | Tỷ số trượt 4 quý (ROAE TTM) từ BCTC hợp nhất (`load_banking_ratios.py`). | $>15\%$ tốt; $>18\%$ nhóm đầu ngành. |
| **ROA (ROAA TTM)** | $\text{ROA} = \frac{\sum_{k=0}^{3}\text{LNST}_{t-k}}{\text{Tổng tài sản bình quân}}$ | Tỷ số sinh lời trên tổng tài sản trượt 4 quý (ROAA TTM). | $>1.2\%$ tốt; $>1.8\%$ hiệu quả cao. |
| **NIM (TTM)** | $\text{NIM} = \frac{\text{Thu nhập lãi thuần (TTM)}}{\text{Tài sản sinh lời bình quân}}$ | Biên lãi ròng trượt 4 quý liên tiếp. | $>3.0\%$ ổn định; $>3.8\%$ cao. |
| **CIR** | $\text{CIR} = \frac{\text{Chi phí hoạt động (OPEX)}}{\text{Tổng thu nhập hoạt động (TOI)}}$ | Tỷ lệ chi phí vận hành trên tổng thu nhập hoạt động hợp nhất. | $<35\%$ gọn; $>48\%$ kém hiệu quả. |
| **CASA** | $\text{CASA} = \frac{\text{Tiền gửi không kỳ hạn (+ ký quỹ/chuyên dùng)}}{\text{Tổng tiền gửi khách hàng}}$ | Tỷ trọng vốn giá rẻ tại thời điểm cuối quý. | $>20\%$ tốt; $>30\%$ lợi thế lớn về vốn. |
| **NPL (Nhóm 3–5)** | $\text{NPL} = \frac{\text{Nợ nhóm 3 + 4 + 5}}{\text{Tổng dư nợ cho vay KH}}$ | KPI toàn ngành ở Toàn cảnh tính bình quân gia quyền theo dư nợ: $\frac{\sum \text{NPL}_i \cdot \text{Loans}_i}{\sum \text{Loans}_i}$. | $<2.0\%$ an toàn; $>3.0\%$ cảnh báo. |
| **LLR (Bao phủ nợ xấu)** | $\text{LLR} = \frac{\text{Dự phòng rủi ro cho vay KH}}{\text{Tổng nợ xấu (nhóm 3–5)}}$ | Bộ đệm dự phòng trên Bảng cân đối kế toán cuối quý. | $>80\%$ tốt; $>100\%$ dày; $<60\%$ mỏng. |
| **LDR giản đơn** | $\text{LDR}_{\text{simple}} = \frac{\text{Cho vay khách hàng}}{\text{Tiền gửi khách hàng}}$ | Tính trực tiếp từ CĐKT (`load_banking_ratios.py`), **khác** với LDR điều tiết Thông tư 22 (có tính giấy tờ có giá, tiền gửi KBNN). | $\le 95\%$ mức thận trọng thanh khoản. |
| **CAR (An toàn vốn)** | $\text{CAR} = \frac{\text{Vốn tự có (Cấp 1 + Cấp 2)}}{\text{Tổng tài sản có rủi ro (RWA)}}$ | Lọc bỏ giá trị lỗi $\le 1\%$ thành `NaN`, bổ sung từ PDF 2026 nếu có, forward-fill theo từng NH (`compute_camels_percentiles.py`). Nếu vẫn thiếu, trụ C của CAMELS dùng proxy $\text{VCSH}/\text{TTS}$. | Tối thiểu $8.0\%$ theo Thông tư 41. |
| **Thác thu nhập (Chi tiết Ngân hàng)** | $\text{TOI} = \text{NII} + \text{NFI} + \text{Khác}$; $\text{PPOP} = \text{TOI} - \text{OPEX}$; $\text{PBT} = \text{PPOP} - \text{Dự phòng RRTD}$ | Đơn vị nghìn tỷ VNĐ theo quý chọn; `Khác` gồm kinh doanh ngoại hối, chứng khoán và hoạt động khác. | Dự phòng $<35\%\,\text{PPOP}$ là áp lực nhẹ. |
| **Biến động (`YoY`, `QoQ`, `bps`, `đpt`)** | $\text{YoY} = \frac{X_t - X_{t-4}}{\lvert X_{t-4}\rvert}$; $\text{QoQ} = X_t - X_{t-1}$; $100\text{ bps} = 1\text{ đpt} = 1\%$ | `YoY` dùng cho quy mô/LNST để khử mùa vụ; `QoQ` (`bps`/`đpt`) dùng cho các tỷ lệ %. | Xem màu chỉ báo: đỏ/xanh theo chiều tốt/xấu của chỉ tiêu. |
"""
        )

    with tab2:
        st.markdown(
            r"""
| Chỉ tiêu | Công thức tính | Quy ước hệ thống | Ngưỡng tham chiếu VN |
| :--- | :--- | :--- | :--- |
| **Nợ nhóm 2 (Cần chú ý — TT11)** | $\text{Nợ N2 (\%)} = \frac{\text{Dư nợ nhóm 2 (PDF)}}{\text{Tổng dư nợ phân loại (PDF)}} \times 100\%$ | Trích từ bảng chất lượng nợ Thông tư 11 trong thuyết minh PDF; giới hạn DQ hợp lệ $[0\%, 15\%]$. | $<2.0\%$ an toàn; $>2.5\%$ cần theo dõi chuyển nhóm. |
| **Lãi & phí phải thu / TTS** | $\text{Lãi dự thu (\%)} = \frac{\text{Lãi dự thu (PDF)}}{\text{Tổng tài sản (DB)}} \times 100\%$ | Đánh giá rủi ro lợi nhuận đã hạch toán trên sổ sách nhưng chưa thu được tiền thực tế. | $<1.5\%$ an toàn; $>1.8\%$ cảnh báo. |
| **TPDN / Dư nợ** | $\text{TPDN (\%)} = \frac{\text{Trái phiếu doanh nghiệp (PDF)}}{\text{Tổng dư nợ phân loại (PDF)}} \times 100\%$ | Nếu Q3 không thuyết minh tách biệt, bổ sung từ báo cáo soát xét `2026H1` kèm nhãn `(H1)`; nếu không công bố giữ nguyên `Chưa thuyết minh` (không quy về `0%`). | $<5.0\%$ thận trọng; $>8.0\%$ tập trung cao. |
| **Cho vay BĐS / Dư nợ** | $\text{BĐS (\%)} = \frac{\text{Dư nợ kinh doanh BĐS (PDF)}}{\text{Tổng dư nợ theo ngành (hoặc dư nợ PDF)}} \times 100\%$ | Áp dụng cơ chế bổ sung `2026H1` và bảo toàn `NULL` tương tự TPDN (`build_gold_pdf_notes.py`). | Tổng `TPDN + BĐS` $\le 30\%$ dư nợ. |
| **DQ Cross-Check Diff (%)** | $\text{Diff} = \min\!\left(\frac{\lvert \Sigma_{\text{PDF}} - \text{GrossLoans}_{\text{DB}}\rvert}{\text{GrossLoans}_{\text{DB}}},\; \frac{\lvert \Sigma_{\text{PDF}} - \text{NetLoans}_{\text{DB}}\rvert}{\text{NetLoans}_{\text{DB}}}\right) \times 100\%$ | Với $\text{GrossLoans}_{\text{DB}} = \text{NetLoans} + \lvert\text{Dự phòng CĐKT}\rvert$: $\le 2.5\%$ $\rightarrow$ `VERIFIED`; $2.5\%–5\%$ $\rightarrow$ `WARNING`; $2.5\%–12\%$ khớp phạm vi NH mẹ tách công ty con chứng khoán $\rightarrow$ `VERIFIED_BANK_ONLY_SCOPE`; $>5\%$ (ngoài scope) hoặc $>12\%$ $\rightarrow$ `QUARANTINED`. | Chỉ tiêu kiểm soát chất lượng dữ liệu trước khi vào tầng Gold. |
| **Cơ chế `QUARANTINED → H1 Fallback`** | Dùng `effective_* = value(2026H1)` khi `dq_status(2026Q3) == QUARANTINED` và `2026H1` đạt `VERIFIED`. | Giữ nguyên cảnh báo đỏ ở hồ sơ Q3 bị cách ly (`QUARANTINED`), đồng thời dùng số `2026H1` đã kiểm chứng (`VERIFIED_H1_FALLBACK`) cho các bảng sàng lọc để tránh trống dữ liệu sai lệch. | Minh bạch nguồn kỳ hiển thị ngay trên Toàn cảnh, Sàng lọc, So sánh và Chi tiết Ngân hàng. |
"""
        )

    with tab3:
        st.markdown(
            r"""
| Chỉ tiêu | Công thức tính | Quy ước hệ thống | Ngưỡng tham chiếu VN |
| :--- | :--- | :--- | :--- |
| **P/B & P/E** | $\text{P/B} = \frac{\text{Thị giá}}{\text{Giá trị sổ sách / CP (BVPS)}}$; $\text{P/E} = \frac{\text{Thị giá}}{\text{EPS}_{\text{TTM}}}$ | Hệ số định giá cuối quý khớp với giá thị trường và kết quả kinh doanh TTM. | Ngành NH thường giao dịch quanh $0.9\text{x}–2.0\text{x}$ P/B tùy ROE. |
| **Going-Concern OLS (`P/B ~ ROE`)** | $\widehat{\text{P/B}}_i = \max(0.30,\; \alpha + \beta \cdot \text{ROE}_i)$; $R^2 = 1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$ | Khớp hồi quy cắt ngang từng quý **chỉ** trên nhóm NH vận hành chuẩn ($0.2 \le \text{P/B} \le 5.0$, $6\% \le \text{ROE} \le 45\%$, $\text{NPL} \le 4.5\%$); NH tái cơ cấu/ngoại lệ vẫn được tính điểm và đánh dấu kim cương tím (`compute_camels_percentiles.py`). | Tránh làm méo đường định giá ngành bởi các mã ngoại lệ. |
| **OLS Residual (%)** | $\text{Residual}_i = \frac{\text{P/B}_i - \widehat{\text{P/B}}_i}{\widehat{\text{P/B}}_i} \times 100\%$ | Số âm nghĩa là P/B thực tế đang thấp hơn mức lý thuyết tương ứng với ROE của chính NH đó. | $\le -10\%$ là vùng chiết khấu tương đối đáng chú ý. |
| **Gordon Growth `P/B Fair` & `MoS`** | $\text{P/B}_{\text{fair}} = \frac{\text{ROE} - g}{K_e - g}$; $\text{MoS} = \frac{\text{P/B}_{\text{fair}} - \text{P/B}}{\text{P/B}_{\text{fair}}} \times 100\%$ | Chỉ tính khi $\text{ROE} > g$ và $K_e > g + 1\%$; ngoài điều kiện hợp lệ trả về `N/A` (`rule_pass_engine.py`). | Thông lệ VN: $K_e \approx 13\%–15\%$, $g \approx 5\%–7\%$. |
| **CAMELS Percentile (0–100)** | $\text{Score} = \text{rank}_{\text{pct}}(\pm X) \times 100$ trong 27 NH cùng quý (`method="average"`) | 6 trụ cột: **C** (`CAR`, fallback `VCSH/TTS`), **A** (`TB(-NPL, LLR)`), **M** (`TB(-CIR, CASA)`), **E** (`TB(ROE, ROA, NIM)`), **L** (`TB(-LDR, (Tiền mặt+TG NHNN)/TTS)`), **S** (`TB(NIM)` và chênh lệch tăng trưởng TD–HĐ). **Tổng hợp** = trung bình đều 6 trụ. | $>50$ trên trung vị ngành; $<25$ điểm yếu cần kiểm tra. |
| **Rule-Pass Scorecard (`0–8`)** | $\text{Score} = \sum_{r=1}^{8}\mathbb{I}(\text{Đạt quy tắc } r)$ | Đếm boolean trên 4 trụ cột (Định giá R1–R2, Sinh lời R3–R4, Tài sản R5–R6, Thanh khoản & PDF R7–R8), không gán trọng số chủ quan. **NULL-safe:** mục PDF chưa công bố không bị đánh trượt; kỳ $<2026$ chấm trên 7 tiêu chí định lượng lịch sử. | $\ge 6/8$ (hoặc $\ge 5/7$ kỳ lịch sử) đạt ngưỡng ứng viên rút gọn. |
"""
        )

    with tab4:
        st.markdown(
            r"""
| Chỉ tiêu / Mô hình | Công thức tính | Quy ước hệ thống | Ngưỡng đọc kết quả |
| :--- | :--- | :--- | :--- |
| **Chuẩn hóa gốc 100 (`Rebased`)** | $I_t = \frac{P_t}{P_0} \times 100$ | Đưa các cổ phiếu khác thị giá về cùng mốc xuất phát $100$ tại ngày đầu cửa sổ (So sánh & Thị trường). | Đường cao hơn = tích lũy giá tốt hơn trong kỳ. |
| **Sức mạnh tương đối (`RS`)** | $\text{RS}_t = \frac{P_t}{\text{VNI}_t} \times 100$ (chuẩn hóa $100$ đầu kỳ); $\text{RS}_{3M} = R_{3M,\text{NH}} - R_{3M,\text{VNI}}$ | Đo hiệu suất cổ phiếu tương đối so với VN-Index (`build_periodic_market.py`). | $\text{RS}$ hướng lên / $\text{RS}_{3M} > 0$ = khỏe hơn thị trường. |
| **Đột biến thanh khoản (`Vol/20D`)** | $\text{Vol/20D} = \frac{\text{Volume}_t}{\text{SMA}_{20}(\text{Volume})}$ | Tỷ lệ khối lượng phiên so với trung bình 20 phiên/khung gần nhất. | $\ge 1.5\text{x}$ xác nhận dòng tiền; $<0.5\text{x}$ thanh khoản thấp. |
| **Mô hình 1 — Vĩ mô Trễ (Newey-West HAC)** | $R_{\text{EW},t} = \alpha + \beta \cdot Z_{X,t-k} + \varepsilon_t$; $\text{CI}_{95\%} = \hat{\beta} \pm 1.96\,\text{SE}_{\text{HAC}}$ | $R_{\text{EW},t}$ là lợi suất bình quân đều 27 NH (%), $Z_{X,t-k}$ là cú sốc vĩ mô chuẩn hóa $1\text{ SD}$ ở độ trễ $k \in \{1\text{D},3\text{D},5\text{D},1\text{W},2\text{W},4\text{W}\}$; `maxlags=5` (ngày) / `2` (tuần) (`macro_lag_engine.py`). | $\text{CI}_{95\%}$ không cắt qua $0$ và $q_{\text{FDR}} < 0.10$ mới có ý nghĩa. |
| **Kiểm định đa giả thuyết (`FDR-BH`)** | Sắp xếp $p_{(1)} \le \dots \le p_{(m)}$; $q_{(i)} = \min_{j \ge i}\!\left(\min\!\left(1,\; \frac{m}{j}\,p_{(j)}\right)\right)$ | Kiểm soát tỷ lệ dương tính giả Benjamini-Hochberg; giả thuyết chỉ `PASSED` khi $q < 0.10$ **và** thỏa điều kiện ý nghĩa kinh tế (`quant_funnel_builder.py`). | $q < 0.05$ chặt; $q < 0.10$ đạt ngưỡng tham khảo. |
| **Mô hình 2 — Backtest OOS 35Q** | $\text{Fee} = 2 \cdot \text{Turnover}_{\text{1-way}} \cdot 0.0015$; $\text{CAGR} = \left(\frac{\text{NAV}_T}{\text{NAV}_0}\right)^{1/Y} - 1$; $\text{Sharpe} = \frac{\bar{r}_d \cdot 252 - 0.04}{\sigma_d\sqrt{252}}$ | Chạy 6 quy tắc định lượng lịch sử (không dùng PDF 2026), trễ công bố **+45 ngày**, Top 5 Equal-Weight, phí **15 bps/chiều** (`oos_backtest_engine.py`); $\text{Max DD} = \min_t\!\left(\frac{\text{NAV}_t}{\max_{s \le t}\text{NAV}_s} - 1\right)$. | Cần vượt benchmark sau phí giao dịch và giữ Win-rate $\ge 55\%$. |
| **Mô hình 3 — Event Study (`CAAR`)** | $\text{AR}_{i,t} = R_{i,t} - (\hat{\alpha}_i + \hat{\beta}_i R_{m,t})$; $\text{CAR}_i = \sum_{t=a}^b \text{AR}_{i,t}$; $\text{CAAR} \pm 1.96\frac{s}{\sqrt{N}}$ | Market Model ước lượng trên $[-130, -10]$ phiên trước ngày GDKHQ ($t=0$); vẽ trên cửa sổ $[-10, +20]$ phiên, kiểm định $t$-test 1 mẫu + FDR-BH. | Dải $\pm 1.96\,\text{SE}$ tách khỏi $0$ và $q < 0.10$ mới có ý nghĩa. |
| **Ma trận Đồng vận (`Pearson r`)** | $r_{ij} = \frac{\text{Cov}(R_i, R_j)}{\sigma_i \sigma_j}$ | Tương quan lợi suất ngày đồng thời (Lag 0) của 27 NH trong 365 ngày gần nhất (~250 phiên), kèm Welch's $t$-test trong nhóm vs khác nhóm. | $r > 0.65$: đồng vận cao, ít tác dụng phân tán rủi ro khi giữ chung. |
"""
        )

    st.caption(
        "ℹ️ Toàn bộ công thức và ngưỡng tham chiếu trong từ điển chỉ nhằm minh bạch quy ước tính "
        "của hệ thống, không cấu thành khuyến nghị mua/bán."
    )
