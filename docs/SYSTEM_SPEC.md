# Đặc tả Kỹ thuật & Kiến trúc Hệ thống — Vietnam Banking Lakehouse BI

> **Tài liệu chuẩn hóa trong kho mã nguồn (`docs/SYSTEM_SPEC.md`)**  
> **Phạm vi:** 27 Ngân hàng Thương mại niêm yết Việt Nam (`2018Q1–2026Q3`, giá giao dịch `2006–11/12/2026`, thuyết minh PDF `2026Q3`/`2026H1`).  
> **Bản triển khai trực tuyến:** https://vietnam-banking-lakehouse-bi.streamlit.app/

---

## 1. Bài toán & Phạm vi Hệ thống

Hệ thống giải quyết đồng thời hai vấn đề cốt lõi khi phân tích nhóm cổ phiếu ngân hàng Việt Nam:

1. **Phân mảnh dữ liệu đa nguồn & đa định dạng:** Giá cổ phiếu cập nhật theo phiên, báo cáo tài chính công bố theo quý, chi tiết chất lượng nợ (5 nhóm nợ theo Thông tư 31/2024, lãi dự thu, trái phiếu doanh nghiệp, cho vay BĐS) nằm rời rạc trong tệp PDF thuyết minh, trong khi cơ cấu cổ đông – sở hữu chéo và tin tức vĩ mô nằm ở nhiều nguồn riêng biệt.
2. **Thiếu công cụ kiểm định thống kê độ nhạy vĩ mô:** Cần phương pháp định lượng để đo lường tác động của các yếu tố vĩ mô (*DXY, dầu Brent, vàng, lợi suất Mỹ 10Y*) lên toàn bộ 27 ngân hàng và tách tín hiệu có ý nghĩa thống kê khỏi biến động ngẫu nhiên.

---

## 2. Kiến trúc Dữ liệu (Medallion Lakehouse + Dual-Mode Serving)

Hệ thống tách biệt lớp lưu trữ dữ liệu (`DataLake`) và lớp mã nguồn xử lý/phục vụ theo kiến trúc 3 tầng Medallion:

- **Tầng `01_bronze` (Dữ liệu gốc):**
  - **Cấu trúc (`01_structured/`):** OHLCV ngày (`71.806` dòng, `2006-07-12 → 2026-12-11`), BCTC quý (`945` dòng, 35 quý `2018Q1–2026Q3`), chỉ số vĩ mô (`5.709` dòng gồm VN-Index, VNFINLEAD, VNREAL, lãi suất NHNN, USD/VND, DXY, US10Y, dầu Brent, vàng COMEX), quản trị & sở hữu (`1.289` bản ghi cổ đông, `88` công ty con, ban lãnh đạo, `1.410` sự kiện doanh nghiệp).
  - **Phi cấu trúc (`02_unstructured/`):** Tin tức ngành ngân hàng RSS (`19.461` bài), công bố thông tin chính thức (`22.429` văn bản) và **65 tệp PDF BCTC gốc** (`27` BCTC Q3/2026, `27` BCTC soát xét 6T/2026, `10` công văn giải trình lợi nhuận Q3/2026, `1` tệp phụ trợ).
- **Tầng `02_silver` (Làm sạch, Chuẩn hóa & Cách ly DQ):**
  - Chuẩn hóa khóa đại diện `bank_sk` và danh mục chuẩn 27 ngân hàng (`config/business_reference/bank_registry.yaml`, chia 4 nhóm quy mô: *Quốc doanh niêm yết (3 NH: BID, VCB, CTG)*, *TMCP Lớn (6 NH)*, *TMCP Trung bình (9 NH)*, *TMCP Nhỏ (9 NH)*).
  - Áp dụng **3 cổng kiểm soát chất lượng (DQ1/DQ2/DQ3)** và vùng cách ly `_quarantine/`:
    - **DQ1 (Giá & Lịch giao dịch):** Cách ly `77` nến OHLCV lỗi lịch sử (`2007–2022`); vá triệt để 4 mã bị vấp giá chia tách (`TCB`, `HDB`, `ABB`, `BID`) bằng chuỗi điều chỉnh đầy đủ từ VCI.
    - **DQ2 (Cân đối kế toán & Dấu khoản mục):** Tách rạch ròi `provision_expense_signed` (giữ đúng dấu hoàn nhập dự phòng như trường hợp `VAB 2026Q3`: `PPOP = 349,48 tỷ`, hoàn nhập `-16,81 tỷ` → `PBT = 366,30 tỷ`, sai số `0,0 tỷ`); chuẩn hóa dấu dương cho `CIR`/`LLR`; lưu cờ `car_is_carried_forward_bronze` để minh bạch các mã CAR mang sang từ kỳ bán niên.
    - **DQ3 (Đối chứng Thuyết minh PDF 27 NH):** Trích xuất cấu trúc JSON từ PDF gốc và đối chiếu tự động tổng dư nợ với BCTC chính: `21` NH `VERIFIED`, `4` NH `WARNING` (`MBB`, `VAB`, `ACB`, `VPB`), `1` NH `H1_FALLBACK` (`OCB` — dùng BCTC soát xét 6T/2026 thay vì Q3 lỗi đơn vị) và `1` NH `BANK_ONLY` (`TCB` — tách riêng dư nợ ngân hàng mẹ khỏi margin TCBS).
- **Tầng `03_gold` & Lớp Phục vụ Hai chế độ (Dual-Mode Serving):**
  - **Local Production:** PostgreSQL 16 (8 schema, hệ thống bảng Fact/Dimension theo mô hình Star Schema và các SQL Analytical Views trong `sql/`).
  - **Cloud Snapshot Mode:** 20 tệp Snappy Parquet nén (`data_snapshot/`, tổng `10,87 MB`) xây từ `scripts/build_cloud_snapshot.py`, giúp `apps/dashboard/services/query_service.py` tự động chuyển đổi giữa PostgreSQL cục bộ và Streamlit Community Cloud mà không cần cấu hình cơ sở dữ liệu.

---

## 3. Quy tắc Nghiệp vụ & Minh bạch Dữ liệu (`apps/dashboard/services/bi_rules.py`)

Mọi biểu đồ và bảng số liệu trên 5 trang đều tuân thủ thống nhất 6 quy tắc:

1. **Đơn vị & Trung vị ngành:** Luôn ghi rõ *27 ngân hàng niêm yết*, dùng **Trung vị** kèm quy mô mẫu `(n/27 NH)`; không tính trung vị/phân hạng nội nhóm cho nhóm nhỏ hơn 5 mã (*Quốc doanh niêm yết — 3 NH*).
2. **Xử lý kỳ khuyết `2021Q2`:** Kỳ `2021Q2` khuyết `23/27` ngân hàng trên chuỗi `ratios_quarterly`; mọi biểu đồ chuỗi thời gian đặt `connectgaps=False` và đánh dấu rõ dải khuyết.
3. **Thác lợi nhuận không cộng trùng (`TOI → PPOP → PBT`):**
   - `other_true = TOI − NII − NFI − net_gain_fx − net_gain_securities`
   - `PPOP = TOI − |OPEX|`
   - `provision_signed = TOI − |OPEX| − PBT` (bảo đảm khớp tuyệt đối cả trường hợp hoàn nhập dự phòng âm).
4. **An toàn dữ liệu Thuyết minh PDF:** Bắt buộc dùng các cột `effective_*`; loại `OCB` (`[6T/2026]`) và `TCB` (`[NH Mẹ]`) khỏi trung vị & phân vị cờ rủi ro Q3/2026; ô thiếu thuyết minh ghi `N/A (Không TM)` thay cho `0%`.
5. **Pháp lý & Mốc định giá:** Phân loại 5 nhóm nợ theo **Thông tư 31/2024/TT-NHNN**; tỷ lệ `ldr_simple` tính trực tiếp từ BCTC (tách biệt với công thức điều tiết Thông tư 50/2026/TT-NHNN); hiển thị rõ hai mốc độc lập: ngày chốt giá phiên (`11/12/2026`) và mốc định giá P/B quý `2026Q3` (`11/11/2026`).
6. **Bảo vệ chuỗi vĩ mô bị đứng (`ffill`):** Tự động phát hiện ngày biến động thật cuối cùng (`_find_last_real_change_date`) và cắt bỏ phần đuôi lặp giá trị (ví dụ `VNREAL` cắt `39` phiên sau `16/10/2026`; `USD/VND` cắt `45` phiên sau `08/10/2026`) trước khi chạy hồi quy.

---

## 4. Kiến trúc 5 Trang Dashboard BI (`apps/dashboard/`)

| Trang | Tệp mã nguồn | Trọng tâm & Các khối hiển thị chính |
| :--- | :--- | :--- |
| **Trang 1 · Tin tức Ngành Ngân hàng** | `pages/page1_news.py` | Dải chỉ số đầu ngày (`VN-Index`, `VNFINLEAD`, lãi suất NHNN, `USD/VND`); bộ lọc luồng tin (Báo chí / Công bố chính thức có PDF), mã NH, thời gian, từ khóa; tin nổi bật & dòng thẻ tin; cột phải gồm top NH được nhắc 30 ngày và lịch sự kiện cổ tức. |
| **Trang 2 · Toàn cảnh & Mạng lưới Sở hữu** | `pages/page2_overview_network.py` | **Tab 2.1:** 4 thẻ KPI toàn ngành, chuỗi chu kỳ 8 năm (dư nợ, lợi nhuận, ROE, NPL), bản đồ định vị `P/B – ROE` 4 góc phần tư (bấm điểm để mở hồ sơ), bảng Ngân hàng Cần chú ý (kèm công tắc lọc 21 NH `VERIFIED`).<br>**Tab 2.2:** Đồ thị mạng lưới tương tác 3 góc nhìn (Sở hữu chéo NH–NH `VCB → EIB/MBB` + Nhà nước + Đối tác ngoại + Tập đoàn; Quỹ/Tổ chức nắm chéo; Hệ sinh thái 88 công ty con) kèm chế độ lọc tiêu điểm từng ngân hàng. |
| **Trang 3 · Sàng lọc & So sánh** | `pages/page3_screener_compare.py` | 4 bộ lọc tiêu chí + bộ lọc nâng cao; bảng sàng lọc 27 NH; chọn trực tiếp 2–4 NH đối chiếu trên 3 tab: **3A (Hiệu quả & Vị thế 9 chỉ tiêu)**, **3B (Rủi ro & Nợ xấu BCTC + PDF)**, **3C (Lịch sử 8 năm & Diễn biến giá so với VN-Index)**. |
| **Trang 4 · Chi tiết Ngân hàng** | `pages/page4_bank_detail.py` | Tóm tắt điểm mạnh / điểm cần lưu ý so với 26 NH còn lại; **Tab 4.1** (Thác lợi nhuận `TOI → PPOP → PBT` + công văn giải trình Q3); **Tab 4.2** (5 nhóm nợ Thông tư 31/2024, lãi dự thu, TPDN, cho vay BĐS, ý kiến kiểm toán & liên kết PDF gốc); **Tab 4.3** (Vùng định giá P/B lịch sử 8 năm, diễn biến giá gắn sự kiện cổ tức, công bố thông tin & cơ cấu cổ đông/công ty con/ban lãnh đạo). |
| **Trang 5 · Kiểm chứng Độ nhạy Vĩ mô** | `pages/page5_interactive_lab.py` & `services/lab_engine.py` | **2 tầng tương tác:**<br>• **Tầng 1 (Quét tổng quan):** Ma trận độ nhạy 6 yếu tố vĩ mô (`DXY`, `Dầu Brent`, `Vàng COMEX`, `US10Y`, `USD/VND`, `VNREAL`; tùy chọn gộp `VN-Index`) × (`TB 27 NH` + `27` mã xếp theo 4 nhóm quy mô) chạy trong `~230ms` bằng NumPy Newey–West HAC (khớp tuyệt đối `0.000000` với `statsmodels`), tự làm nhạt ô nhiễu và chuyển nhanh sang chế độ **Xếp hạng 27 NH**.<br>• **Tầng 2 (Bấm 1-click kiểm chứng sâu):** Tự đồng bộ cặp `(X, Y)`, hiển thị 4 thẻ KPI (`k`, `β`, `p_Bonf`, `Win-rate & độ bền`) và 3 biểu đồ: phản ứng theo độ trễ `k`, phân bố thực tế Scatter `Z(X) vs ΔY`, và tương quan trượt + kiểm tra cùng dấu 2 nửa giai đoạn. |

---

## 5. Phương pháp Thống kê trên Trang 5 (`services/lab_engine.py`)

1. **Chuỗi dừng:** Chuyển sang `%` thay đổi theo phiên/tuần (`pct_change`), riêng `US10Y` dùng sai phân bậc 1 (`diff` theo điểm `%`).
2. **Chuẩn hóa cú sốc ($Z$-score):** $Z_{X,t-k} = (\Delta X_{t-k} - \overline{\Delta X}) / \text{SD}(\Delta X)$ để đặt mọi yếu tố vĩ mô về cùng đơn vị độ lệch chuẩn.
3. **Hồi quy độ trễ $k$:** $\Delta Y_t = \alpha + \beta \cdot Z_{X,t-k} + \varepsilon_t$ với mặc định $k \in \{1, 3, 5, 10, 20\}$ phiên (hoặc $\{1, 2, 4\}$ tuần) nhằm tránh nhầm biến động cùng phiên ($k = 0$) với quan hệ đi trước – theo sau.
4. **Kiểm định khắt khe:** Sai số chuẩn bền vững tự tương quan **Newey–West HAC** (hạt nhân Bartlett, $L = 5$ ngày / $L = 2$ tuần) + hiệu chỉnh đa độ trễ **Bonferroni** $p_{\text{Bonf}} = \min(1, p_{\text{HAC}} \times m)$.
5. **Kiểm tra độ bền ngoài mẫu nội bộ:** Tỷ lệ đúng chiều khi có cú sốc lớn ($|Z| \ge 1$), tương quan trượt (60 phiên / 26 tuần) và đối chiếu dấu $\beta$ giữa **Nửa đầu** vs **Nửa sau** giai đoạn.
6. **Kết quả thực nghiệm tiêu biểu (`5Y`, theo ngày, $k \ge 1$, `168` cặp):** Ghi nhận `25` cặp đạt tín hiệu rõ (`★★`, $p_{\text{Bonf}} < 0{,}05$ — `25/25` giữ cùng dấu qua 2 nửa) và `45` cặp tín hiệu yếu (`★`), nổi bật nhất là **DXY (USD)** với `17/28` mã/nhóm phản ứng âm có ý nghĩa thống kê ngay tại độ trễ `1D` (`TB 27 NH: β = −0,176%, p_Bonf = 0,0004`), trong khi `USD/VND` có `0` tín hiệu rõ.

---

## 6. Kiểm thử & Vận hành

- **Từ điển chỉ tiêu hợp đồng:** `config/contracts/metrics_dictionary.yaml` (`24` chỉ tiêu chuẩn).
- **Bộ kiểm thử tự động (`tests/`):**
  - `tests/unit/` — Công thức tài chính, đường trung bình, tin tức & đồng bộ phiên.
  - `tests/data_quality/test_domain_sanity.py` — Bất biến nghiệp vụ (khớp `bank_sk`, dấu `CIR/LLR`, phương trình `TOI − OPEX − Provision = PBT`, không có link PDF giả).
  - `tests/integration/test_modules_render.py` & `tests/integration/test_dashboard_full.py` — Kiểm thử nạp module và `AppTest` xuyên suốt cả 5 trang Dashboard BI.
- **Lịch chạy tự động cục bộ:** 4 tác vụ Windows Task Scheduler (`scripts/05_setup_windows_scheduler.ps1` → `scripts/run_scheduled_job.ps1` → `scripts/03_run_pipeline.py`).
