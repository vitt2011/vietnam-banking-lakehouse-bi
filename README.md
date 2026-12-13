# Vietnam Banking Lakehouse BI & Macro Sensitivity Lab

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit%20Cloud-FF4B4B?logo=streamlit&logoColor=white)](https://vietnam-banking-lakehouse-bi.streamlit.app/)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PostgreSQL 16](https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Tests](https://img.shields.io/badge/Automated%20Tests-22%2F22%20Passing-10B981.svg)](#6-kiểm-thử-tự-động--đối-chứng-dữ-liệu)

> **Hệ thống thu thập dữ liệu đa nguồn (cấu trúc + PDF thuyết minh), kho dữ liệu Lakehouse và 5 màn hình BI tương tác cho toàn bộ 27 Ngân hàng Thương mại niêm yết Việt Nam (`2018Q1–2026Q3`, dữ liệu giá đến `11/12/2026`), tích hợp công cụ kiểm chứng độ nhạy vĩ mô 1-click.**
>
> 🔗 **Trải nghiệm trực tuyến:** **https://vietnam-banking-lakehouse-bi.streamlit.app/**  
> 📐 **Đặc tả kỹ thuật hệ thống:** [docs/SYSTEM_SPEC.md](docs/SYSTEM_SPEC.md)

---

## 1. Tổng quan Kiến trúc Hệ thống

Hệ thống tách biệt lưu trữ và tính toán theo kiến trúc **Medallion Lakehouse (`Bronze → Silver → Gold`)** kết hợp lớp phục vụ hai chế độ (**Dual-Mode Serving**: PostgreSQL 16 cục bộ & Parquet Snapshot nén `10,87 MB` trên Cloud):

```mermaid
flowchart LR
    S["6 Nguon Du lieu: OHLCV, BCTC, Vi mo, Co dong, RSS, 65 PDF"] --> B["01_bronze: Du lieu goc Parquet, JSON, PDF"]
    B -->|DQ1: Schema va cach ly 77 nen loi| SV["02_silver: Chuan hoa bank_sk va boc PDF"]
    SV -->|DQ2 Ke toan & DQ3 Doi chung 27 PDF| G["03_gold: PostgreSQL 16 + 20 Parquet 10.87 MB"]
    G -->|Cache TTL| UI["Streamlit BI: 5 Trang + Kiem chung Vi mo 1-Click"]
```

### Các bài toán Kỹ thuật Dữ liệu & Thống kê đã xử lý thực tế
- **Làm sạch chuỗi giá lịch sử (DQ1):** Vá 4 cú rơi giá giả do chia tách cổ phiếu (`TCB`, `HDB`, `ABB`, `BID`) bằng chuỗi điều chỉnh đầy đủ từ VCI và cách ly `77` nến OHLCV bất thường (`2007–2022`) vào `_quarantine/`.
- **Chuẩn hóa kế toán & hoàn nhập dự phòng (DQ2):** Tách biệt `provision_expense_signed` giữ đúng dấu âm/dương để thác lợi nhuận `TOI → PPOP → PBT` khớp tuyệt đối `0,0 tỷ` trên cả `27/27` ngân hàng (bao gồm trường hợp hoàn nhập dự phòng `-16,81 tỷ` của `VAB 2026Q3`); ngắt nét minh bạch kỳ khuyết `2021Q2` (`connectgaps=False`).
- **Đối chứng Thuyết minh PDF 27 Ngân hàng theo Thông tư 31/2024 (DQ3):** Trích xuất dữ liệu 5 nhóm nợ, lãi dự thu, trái phiếu doanh nghiệp và cho vay BĐS từ `65` tệp PDF gốc, đối chiếu tự động với BCTC chính (`21 VERIFIED`, `4 WARNING`, `1 H1_FALLBACK` cho `OCB`, `1 BANK_ONLY` cho `TCB`) và loại ngoại lệ khỏi trung vị Q3/2026.
- **Động cơ Kiểm định Vĩ mô hiệu năng cao (`lab_engine.py`):** Cài đặt trực tiếp hồi quy OLS + sai số chuẩn **Newey–West HAC** (hạt nhân Bartlett) bằng NumPy, quét đồng thời **`168` cặp** (`6` yếu tố vĩ mô × `TB 27 NH + 27 NH`) × `5` độ trễ trong `~230 ms`, khớp tuyệt đối **`0.000000`** với `statsmodels`, kèm tự động cắt đuôi chuỗi vĩ mô bị đứng (`ffill`).

---

## 2. Năm Trang Dashboard BI Tương tác

| Trang | Trọng tâm nghiệp vụ & Chức năng chính |
| :--- | :--- |
| **1. 📰 Tin tức Ngành Ngân hàng** | Dải chỉ số đầu ngày (`VN-Index`, `VNFINLEAD`, lãi suất NHNN, `USD/VND`), lọc tách biệt tin báo chí và văn bản công bố chính thức có tệp PDF, top ngân hàng nổi bật 30 ngày & lịch sự kiện cổ tức. |
| **2. 📊 Toàn cảnh & Mạng lưới Sở hữu** | **Tab 2.1:** 4 thẻ KPI ngành, chu kỳ tài chính 8 năm, bản đồ định vị `P/B – ROE` 4 góc phần tư, bảng ngân hàng cần chú ý (`≥ 2` cờ).<br>**Tab 2.2:** Đồ thị mạng lưới sở hữu có hướng có trọng số gồm **sở hữu chéo NH–NH** (`VCB → EIB 4,51%`, `VCB → MBB 4,28%`), Nhà nước, đối tác chiến lược ngoại, tập đoàn, quỹ nắm chéo và `88` công ty con. |
| **3. ⚖️ Sàng lọc & So sánh** | 4 bộ lọc tiêu chí + bộ lọc nâng cao cho 27 NH; so sánh trực tiếp 2–4 ngân hàng qua 3 góc nhìn: Hiệu quả & Vị thế 9 chỉ tiêu (`3A`), Rủi ro & Nợ xấu BCTC + PDF (`3B`), Lịch sử 8 năm & Giá cổ phiếu (`3C`). |
| **4. 🏛️ Chi tiết Ngân hàng** | Tóm tắt điểm mạnh / điểm cần theo dõi so với 26 NH còn lại; thác lợi nhuận `TOI → PPOP → PBT` kèm công văn giải trình (`4.1`); 5 nhóm nợ Thông tư 31/2024, rủi ro từ PDF thuyết minh & mở PDF gốc (`4.2`); vùng định giá `P/B` lịch sử 8 năm, giá gắn sự kiện cổ tức & cơ cấu quản trị (`4.3`). |
| **5. 🧪 Kiểm chứng Độ nhạy Vĩ mô** | **Tầng 1:** Ma trận độ nhạy `6 yếu tố vĩ mô × 27 NH` (làm nhạt ô nhiễu `p_HAC ≥ 0,05`, nổi bật `★★` đạt chuẩn Bonferroni) + chế độ xếp hạng 27 NH theo 1 yếu tố.<br>**Tầng 2 (Bấm 1-click):** Bấm thẳng vào bất kỳ ô màu nào để tự động chạy 4 thẻ KPI + 3 biểu đồ: phản ứng theo độ trễ `k`, phân bố thực tế Scatter và kiểm tra độ bền qua 2 nửa giai đoạn. |

---

## 3. Hình ảnh Giao diện Thực tế

| Trang 1 · Tin tức & Công bố Ngành Ngân hàng | Trang 2.1 · Toàn cảnh 27 NH & Bản đồ P/B – ROE |
| :---: | :---: |
| ![Trang 1 Tin tức](docs/images/page1_news.png) | ![Trang 2 Toàn cảnh](docs/images/page2_overview.png) |

| Trang 2.2 · Đồ thị Mạng lưới Sở hữu chéo (Tiêu điểm VCB) | Trang 3 · Sàng lọc & So sánh Trực diện (VCB · TCB · MBB) |
| :---: | :---: |
| ![Trang 2 Đồ thị Sở hữu](docs/images/page2_network.png) | ![Trang 3 So sánh](docs/images/page3_compare.png) |

| Trang 4 · Chi tiết Ngân hàng & Thác Lợi nhuận (MBB) | Trang 5 · Ma trận Độ nhạy Vĩ mô × 27 NH (1-Click Kiểm định) |
| :---: | :---: |
| ![Trang 4 Chi tiết](docs/images/page4_bank_detail.png) | ![Trang 5 Kiểm chứng Vĩ mô](docs/images/page5_macro_lab.png) |

---

## 4. Cấu trúc Kho mã nguồn & Công nghệ

- **Kỹ thuật dữ liệu & Lưu trữ:** Python 3.12, Pandas, PyArrow (Apache Parquet / Snappy), PostgreSQL 16 (`psycopg2`, `SQLAlchemy`)
- **Thống kê & Kinh tế lượng:** NumPy, SciPy, Statsmodels (Newey–West HAC, Bonferroni, Split-Half Robustness)
- **Trực quan hóa & Ứng dụng:** Streamlit, Plotly, `AppTest`

```text
vietnam-banking-lakehouse-bi/
├── streamlit_app.py                   # Entrypoint triển khai Streamlit Community Cloud
├── requirements.txt                   # Thư viện Python cho Cloud & Local
├── data_snapshot/                     # 20 tệp Parquet nén (10,87 MB) phục vụ Cloud Demo không cần DB
├── config/
│   ├── settings.yaml                  # Cấu hình đường dẫn & SLA
│   ├── business_reference/            # bank_registry.yaml (27 NH), coa_mapping.yaml
│   └── contracts/                     # metrics_dictionary.yaml (24 chỉ tiêu), schemas.yaml
├── sql/
│   ├── migrations/                    # DDL PostgreSQL 16 (Star Schema)
│   └── views/                         # Các Analytical SQL Views tầng Gold
├── src/stock_analysis/
│   ├── common/                        # Đường dẫn tập trung, kết nối DB, lịch giao dịch
│   ├── ingestion/                     # Thu thập OHLCV, BCTC, vĩ mô, quản trị, tin tức RSS & PDF
│   ├── transformation/                # bronze_to_silver/ (kèm bóc tách PDF) & silver_to_gold/
│   ├── sql_serving_loader/            # Nạp Upsert vào PostgreSQL 16
│   ├── governance/                    # Cổng DQ1/DQ2/DQ3, lineage & quarantine
│   └── pipeline/                      # Điều phối cập nhật định kỳ hàng ngày/quý
├── apps/dashboard/
│   ├── app.py                         # Bộ định tuyến 5 trang
│   ├── components/                    # Thanh điều hướng, theme, chart_card, hộp thoại Hướng dẫn & Dữ liệu
│   ├── pages/                         # page1_news .. page5_interactive_lab
│   └── services/                      # query_service (Dual-Mode), bi_rules, lab_engine
├── docs/
│   ├── SYSTEM_SPEC.md                 # Đặc tả kỹ thuật & kiến trúc chuẩn của hệ thống
│   └── images/                        # 6 ảnh chụp giao diện thực tế
├── scripts/                           # Script chạy dashboard cục bộ, build snapshot, lịch Windows Task Scheduler
└── tests/                             # Unit tests, Domain Sanity (Data Quality) & AppTest Integration
```

---

## 5. Hướng dẫn Chạy Cục bộ (Quick Start)

### Chạy nhanh bằng Parquet Snapshot (không cần cài PostgreSQL)
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

### Chạy đầy đủ với PostgreSQL 16 & Pipeline cập nhật tự động
1. Tạo `.env` từ `.env.example` (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASS`, `GEMINI_API_KEY`).
2. Khởi tạo bảng và view trong PostgreSQL 16 từ thư mục `sql/migrations/` và `sql/views/`.
3. Chạy cập nhật dữ liệu & tái tạo snapshot:
```bash
python scripts/03_run_pipeline.py --mode daily
python scripts/build_cloud_snapshot.py
```

---

## 6. Kiểm thử Tự động & Đối chứng Dữ liệu

Chạy trọn bộ **22 bài kiểm thử tự động** (công thức tài chính, bất biến nghiệp vụ 27 NH, kiểm tra khớp tuyệt đối `0.000000` giữa NumPy HAC và `statsmodels`, kiểm thử chế độ Parquet không cần `psycopg2`, và `AppTest` toàn bộ 5 trang):

```bash
set PYTHONPATH=src;.;apps
set DATA_SOURCE_MODE=snapshot
python -m unittest tests/data_quality/test_domain_sanity.py tests/integration/test_modules_render.py tests/integration/test_dashboard_full.py tests/unit/test_unit_models.py tests/unit/test_ma_suite.py tests/unit/test_news_and_session_sync.py tests/unit/test_quant_service.py -v
```
