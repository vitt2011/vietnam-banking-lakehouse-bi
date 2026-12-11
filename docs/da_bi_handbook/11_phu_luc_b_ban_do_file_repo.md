# Phụ Lục B · Bản Đồ File Repo Tra Cứu Trong 10 Giây

> **Mục đích:** Khi hội đồng yêu cầu *"mở mã nguồn cho thầy xem chỗ này viết ở đâu"*, bạn tra đúng bảng dưới đây để mở chính xác đường dẫn file và số dòng trong kho mã nguồn `vietnam-banking-lakehouse-bi` trong vòng 10 giây.

---

## 1. Từ Điển Nghiệp Vụ & Chuẩn Hóa Kế Toán (`config/`)

| Thầy/Cô hỏi mục nào? | Đường dẫn file trong Repo | Dòng trọng tâm | Nội dung chứng minh ngay khi mở file |
| :--- | :--- | :--- | :--- |
| Công thức chuẩn 7 chỉ số CAMELS & Gordon (`Ke=13%, g=6%`) | `config/contracts/metrics_dictionary.yaml` | `L4` (`CAR`), `L13` (`NPL`), `L22` (`LLR`), `L31` (`CIR`), `L40` (`NIM`), `L49` (`ROE`), `L59` (`CASA`), `L77` (`Gordon`) | Nguồn sự thật duy nhất của công thức, ngưỡng mục tiêu và độ mịn (`bank_sk x fiscal_year x fiscal_quarter`). |
| Bảng ánh xạ khoản mục BCTC theo Thông tư 49 & TT11 | `config/business_reference/coa_mapping.yaml` | `L8` (`BS_100`), `L45` (`BS_104`), `L92` (`BS_203`), `L140` (`NOTE_LG_1`), `L190` (`IS_10`), `L198` (`IS_12`), `L202` (`IS_13`) | Quy chiếu toàn bộ tên dòng biến thể về 1 mã chuẩn COA và 1 key nội bộ duy nhất. |
| Danh mục chuẩn 27 ngân hàng & phân nhóm `tier_group` | `config/business_reference/bank_registry.yaml` | Toàn file | Khai báo cố định 27 mã (`STATE_BIG4`, `TIER1_PRIVATE`, `TIER2_MIDCAP`, `TIER3_SMALL`). |
| Hợp đồng cấu trúc bảng & cấu hình hệ thống | `config/contracts/schemas.yaml` · `config/settings.yaml` | Toàn file | Quy định schema dữ liệu và tham số cấu hình chung của nền tảng. |

---

## 2. Tầng Gold SQL: Star Schema (trong 21 Bảng PostgreSQL) & SQL Views (`sql/`)

| Thầy/Cô hỏi mục nào? | Đường dẫn file trong Repo | Dòng trọng tâm | Nội dung chứng minh ngay khi mở file |
| :--- | :--- | :--- | :--- |
| Tạo 2 bảng chiều `dim_bank` và `dim_date` | `sql/migrations/002_create_master_tables.sql` | `L7` (`dim_bank`), `L24` (`dim_date`) | Khóa chính thay thế `bank_sk`, `date_sk` và ràng buộc `UNIQUE(ticker)`, `UNIQUE(full_date)`. |
| Tạo các bảng Fact BCTC quý, Tỷ số quý và Giá ngày | `sql/migrations/003_create_mart_facts.sql` | `L7` (`fact_daily_market_ohlcv`), `L37` (`fact_quarterly_financial_statements`), `L69` (`fact_quarterly_banking_ratios`) | Ràng buộc `UNIQUE(bank_sk, fiscal_year, fiscal_quarter)` vs `UNIQUE(bank_sk, date_sk)` minh chứng Granularity. |
| Tạo bảng Fact Thuyết minh PDF 5 nhóm nợ & kiểm toán | `sql/migrations/005_create_pdf_notes_and_periodic_market.sql` | `L9` (`fact_pdf_financial_notes`) | Khóa chính `(bank_sk, fiscal_year, fiscal_quarter)`, lưu `dq_status` và 5 nhóm nợ TT11. |
| Tạo 5 bảng quản trị siêu dữ liệu & nhật ký pipeline (`ops.*`, `metadata.*`) | `sql/migrations/004_create_ops_and_metadata.sql` | Toàn file | Ghi nhận lịch sử chạy `pipeline_runs`, `data_catalog`, `data_quality_log` (nằm trong tổng `21` bảng PostgreSQL). |
| View `01` — Ma trận Gordon `P/B – ROE` (ngưỡng `18%`) | `sql/views/01_view_gordon_pb_roe_matrix.sql` | Toàn file | `NULLIF(r.pb_ratio, 0)` chống chia 0 & `CASE WHEN` phân 4 góc phần tư (`ROE >= 0.18`). |
| View `02` — Chuẩn hóa cột Radar CAMELS | `sql/views/02_view_camels_radar_ranking.sql` | Toàn file | Lớp ngữ nghĩa đặt tên cột theo 5 chữ cái `c_car`, `a_npl`, `a_llr`, `m_cir`, `e_roe`, `e_nim`, `l_ldr`, `l_casa`. |
| View `08` — Phân rã chất lượng lợi nhuận `TOI → PBT` | `sql/views/08_view_earnings_quality_breakdown.sql` | Toàn file | `JOIN dim_bank` + `LEFT JOIN fact_quarterly_banking_ratios` + `COALESCE` chống `NULL` + `WHERE b.bank_sk > 0`. |
| View `10` — Ma trận định giá chuẩn CAMELS (ngưỡng `15%`) | `sql/views/10_view_valuation_regime_matrix.sql` | Toàn file | Ngưỡng `ROE >= 0.15`, `P/B <= 1.2` cho Vùng Kim Cương và `P/B <= 1.0` cho Bẫy Giá trị. |

---

## 3. Giao Diện Dashboard 5 Trang (19 Thẻ), UX & Dịch Vụ Truy Vấn (`apps/dashboard/`)

| Thầy/Cô hỏi mục nào? | Đường dẫn file trong Repo | Dòng trọng tâm | Nội dung chứng minh ngay khi mở file |
| :--- | :--- | :--- | :--- |
| Điểm khởi chạy app & tham số mặc định máy tính Gordon (`MBB`, `Ke = 14.0%`) | `apps/dashboard/app.py` | `L44–L45` | Khởi tạo session state `p2_gordon_ticker = "MBB"` và `p2_gordon_ke = 14.0` *(tham số Gordon sẽ thống nhất một mốc khi đóng gói bản 5 trang)*. |
| Nút `💡 Chi tiết` dạng Popover 2 Tab & cảnh báo trung lập | `apps/dashboard/components/chart_card.py` | `L11` (`render_chart_card`), `L35` (`st.popover("💡 Chi tiết")`) | Cơ chế Progressive Disclosure tách hướng dẫn đọc nhanh 10 giây và công thức KaTeX. |
| Ánh xạ nhãn `Thuyết minh` tiếng Việt (`✓ 2026Q3`, `6T/2026 (Soát xét)`, `Đang rà soát`) | `apps/dashboard/components/theme.py` | `L427` (`def format_pdf_note_label`) | Chuyển trạng thái kỹ thuật `QUARANTINED`/`WARNING`/`VERIFIED_BANK_ONLY_SCOPE` thành nhãn dễ hiểu cho người dùng cuối. |
| Bộ lọc chiến lược (`Rẻ & An toàn`, `Tăng trưởng Chất lượng`) | `apps/dashboard/services/rule_pass_engine.py` | `L13–L39` (`STRATEGY_PRESETS`), `L55–L59` (`PRESET_LABELS`) | Ngưỡng tiêu chí và nhãn tiếng Việt cho 2 preset cốt lõi `value_safe`, `growth_quality` *(kèm tiêu chí `max_ols_residual`)*. |
| Lớp đọc song song PostgreSQL 16 & Parquet Snapshot | `apps/dashboard/services/query_service.py` | `L58` (`get_active_data_mode`), `L463` (`get_quarter_panel`), `L742` (`get_bank_360_bundle`) | Tự động chọn chế độ dữ liệu và cung cấp dữ liệu hợp nhất cho hệ thống Dashboard. |
| 4 thẻ lõi trang `P1 Tổng quan` | `apps/dashboard/pages/p1_overview.py` | `L178`, `L285`, `L429`, `L537` | 4 thẻ giữ lại (Treemap tài sản, nhóm quy mô, phân tán, bảng 27 NH chọn dòng sang `P6`; bỏ thẻ biến động 1 phiên). |
| 3 thẻ lõi trang `P2 Sàng lọc` | `apps/dashboard/pages/p2_screener.py` | `L388`, `L489`, `L574` | Ma trận `P/B vs ROE` kèm OLS, bảng chấm điểm 2 preset và chu kỳ lịch sử + hộp thoại Gordon. |
| 4 thẻ lõi trang `P3 So sánh` | `apps/dashboard/pages/p3_compare.py` | `L314`, `L401`, `L497`, `L607` | Grouped Bar / Radar CAMELS `0–100`, chuỗi 35 quý, bảng đối đầu tô xanh ô Thắng và rủi ro thuyết minh *(chuyển Rebased sang `P4`)*. |
| 3 thẻ lõi trang `P6 Phân tích chuyên sâu ngân hàng` | `apps/dashboard/pages/p6_bank_360.py` | `L281`, `L398`, `L481` | Quỹ đạo nợ xấu – dự phòng 35 quý, cơ cấu 5 nhóm nợ TT11 (kỳ `2026Q3`) và dòng chảy `TOI → PBT`. |
| Trang bổ trợ `P4 Bối cảnh Thị trường & Thông tin` (gộp `P0`) | `apps/dashboard/pages/p4_market_macro.py` · `apps/dashboard/pages/p0_news_hub.py` | `L250`, `L342`, `L405`, `L492` | Nến + khối lượng, bảng nhiệt 27 NH, giá vs lãi suất/tỷ giá, Rebased từ `P3` và hợp nhất tin tức/công bố/cổ tức. |

---

## 4. Dữ Liệu Snapshot & Bằng Chứng Kiểm Thử Human-in-the-Loop (`data_snapshot/`, `tests/`, `src/`)

| Thầy/Cô hỏi mục nào? | Đường dẫn file trong Repo | Dòng trọng tâm | Nội dung chứng minh ngay khi mở file |
| :--- | :--- | :--- | :--- |
| Kho 16 file Parquet Snapshot tầng Gold | `data_snapshot/dim_bank.parquet` · `data_snapshot/financials_quarterly.parquet` · `data_snapshot/ratios_quarterly.parquet` · `data_snapshot/pdf_financial_notes.parquet` · `data_snapshot/ohlcv_daily.parquet` | File nhị phân cột | Dữ liệu thật `27` ngân hàng, `945` dòng BCTC, `881` dòng tỷ số, `27` bản thuyết minh `2026Q3`, `71,536` dòng giá ngày. |
| Sửa lỗi khớp nhầm từ khóa `"Vibrant HCMC"` / `"Bộ Công Thương"` | `src/stock_analysis/ingestion/fetch_macro_banking_rss.py` | Bộ lọc từ khóa ngân hàng | Dẫn chứng thực nghiệm sinh viên phát hiện lỗi domain khi Manual QA và siết luật khớp theo tên đầy đủ. |
| Unit test chống tái diễn lỗi khớp nhầm từ khóa tin tức | `tests/unit/test_news_and_session_sync.py` | `L23` (`test_classify_banking_relevance_rejects_false_positives`), `L46` | Khóa kiểm thử tự động đảm bảo bài viết không liên quan không bao giờ gán nhầm mã `VIB`/`CTG`. |
| Kiểm định bất biến kế toán, `bank_sk` & liên kết PDF thật | `tests/data_quality/test_domain_sanity.py` | `L23` (`test_unscrambled_bank_sk_ohlcv`), `L32` (`test_accounting_signs_and_pb_equation`), `L45` (`test_macro_unit_and_real_pdf_links`) | Bằng chứng lớp kiểm định thứ 3 ngăn rò rỉ nhãn kỹ thuật và sai lệch dấu kế toán. |
| Bộ 38 test tự động toàn hệ thống (`14 unit`, `2 contracts`, `12 data_quality`, `10 integration`) | `tests/contracts/test_contracts.py` · `tests/data_quality/test_data_quality.py` · `tests/data_quality/test_quality_gateways.py` · `tests/integration/test_dashboard_full.py` | Toàn thư mục `tests/` | Khóa hồi quy toàn diện từ hợp đồng schema, cổng chất lượng dữ liệu đến render Dashboard. |

---

## 5. Lệnh Khởi Chạy & Kiểm Chứng Nhanh Trước Giờ Bảo Vệ

```powershell
# 1. Di chuyển về thư mục gốc repo
Set-Location 'd:\Do_an_II\vietnam-banking-lakehouse-bi'

# 2. Khởi chạy Dashboard trực tiếp (hoặc bấm đúp scripts/01_run_dashboard.bat)
.\scripts\01_run_dashboard.bat

# 3. Chạy toàn bộ 38 test tự động bằng unittest tích hợp sẵn trong Python .venv (không cần pytest)
$env:PYTHONPATH = "src;."; $env:DATA_SOURCE_MODE = "snapshot"
D:\Do_an_II\Stock_Analysis\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -q

# 4. Chạy kiểm toán độ phủ dữ liệu nếu cần đối chiếu lại số dòng
D:\Do_an_II\Stock_Analysis\.venv\Scripts\python.exe scripts\audit_all_data.py
```
