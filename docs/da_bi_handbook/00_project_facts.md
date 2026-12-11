# 00 · Hồ Sơ Sự Thật Nguồn Dự Án (`00_project_facts.md`)

> **Mục đích:** Đây là **Nguồn Sự Thật Duy Nhất (Single Source of Truth)** được trích xuất tự động từ mã nguồn, SQL Views và `data_snapshot/*.parquet` trong repo `vietnam-banking-lakehouse-bi`.
> Mọi tác giả (`Role B1`, `Role B2`, `Role B3`, `Role C`) và kiểm định viên (`Role D`) **bắt buộc** đối chiếu mọi con số, công thức, tên bảng, tên cột, tên biểu đồ từ tài liệu này — **tuyệt đối không tự bịa số liệu**.

---

## 1. Tổng Quan Hệ Thống & Phạm Vi Dữ Liệu

- **Phạm vi ngành:** Toàn bộ **27 ngân hàng thương mại niêm yết Việt Nam**.
- **Độ dài chuỗi thời gian:** **35 quý** liên tục (`2018Q1 – 2026Q3`), tổng `881` dòng trong `ratios_quarterly.parquet` và `945` dòng trong `financials_quarterly.parquet` (`27 × 35 = 945`).
- **Kiểm thử tự động (`tests/`):** Tổng **38 test cases** (`unit`: 14, `contracts`: 2, `data_quality`: 12, `integration`: 10).

### 1.1. Phân Nhóm 27 Ngân Hàng Theo Quy Mô (`master_data.dim_bank`)

| Nhóm (`tier_group`) | Số lượng | Danh sách mã (`ticker`) |
| :--- | :---: | :--- |
| `STATE_BIG4` | 3 | BID, VCB, CTG |
| `TIER1_PRIVATE` | 6 | VPB, TCB, MBB, ACB, HDB, STB |
| `TIER2_MIDCAP` | 9 | SHB, SSB, MSB, LPB, VIB, OCB, TPB, EIB, NAB |
| `TIER3_SMALL` | 9 | ABB, BAB, NVB, VAB, BVB, VBB, PGB, KLB, SGB |

### 1.2. Danh Mục 16 File Snapshot (`data_snapshot/*.parquet`)

| Tên File Parquet | Số Dòng | Số Cột | Các Cột Đầu Tiêu Biểu |
| :--- | ---: | ---: | :--- |
| `bank_momentum_snapshot.parquet` | 27 | 16 | `bank_sk`, `ticker`, `short_name`, `tier_group`, `trading_date`, `close_price`, `ret_1d_pct`, `ret_1w_pct` |
| `corporate_events.parquet` | 1,410 | 9 | `ticker`, `event_type`, `event_title`, `exright_date`, `record_date`, `payout_date`, `value_per_share`, `exercise_ratio` |
| `data_coverage_audit.parquet` | 27 | 12 | `ticker`, `short_name`, `tier_group`, `listing_exchange`, `expected_quarters`, `actual_quarters`, `missing_quarters`, `coverage_pct` |
| `dim_bank.parquet` | 27 | 10 | `bank_sk`, `ticker`, `bank_name`, `bank_name_en`, `short_name`, `tax_code`, `listing_exchange`, `tier_group` |
| `disclosures_feed.parquet` | 22,493 | 15 | `fact_id`, `full_date`, `ticker`, `short_name`, `tier_group`, `source_type`, `source_url`, `title` |
| `financials_quarterly.parquet` | 945 | 25 | `bank_sk`, `ticker`, `short_name`, `tier_group`, `fiscal_year`, `fiscal_quarter`, `total_assets`, `cash_and_gold` |
| `macro_daily.parquet` | 5,699 | 14 | `trading_date`, `vn30_close`, `vncons_close`, `vnfinlead_close`, `vnfin_close`, `vnindex_close`, `vnind_close`, `vnreal_close` |
| `news_articles_hub.parquet` | 19,372 | 14 | `public_date`, `ticker`, `short_name`, `tier_group`, `source_name`, `source_url`, `title`, `short_content` |
| `news_macro_rss.parquet` | 2,394 | 10 | `public_date`, `published_at`, `title`, `short_content`, `image_url`, `source_name`, `source_url`, `topic` |
| `officers.parquet` | 300 | 5 | `ticker`, `officer_name`, `position_title`, `ownership_pct`, `shares_quantity` |
| `ohlcv_daily.parquet` | 71,536 | 16 | `bank_sk`, `ticker`, `date_sk`, `trading_date`, `open_price`, `high_price`, `low_price`, `close_price` |
| `pdf_financial_notes.parquet` | 27 | 48 | `bank_sk`, `ticker`, `fiscal_year`, `fiscal_quarter`, `period_name`, `dq_status`, `loan_diff_pct`, `group_1_bn` |
| `periodic_market_summary.parquet` | 18,311 | 20 | `bank_sk`, `ticker`, `timeframe`, `period_start`, `period_end`, `open_price`, `high_price`, `low_price` |
| `ratios_quarterly.parquet` | 881 | 43 | `bank_sk`, `ticker`, `short_name`, `tier_group`, `fiscal_year`, `fiscal_quarter`, `pb_ratio`, `pe_ratio` |
| `shareholders.parquet` | 1,289 | 5 | `ticker`, `shareholder_name`, `quantity`, `ownership_pct`, `update_date` |
| `subsidiaries.parquet` | 88 | 3 | `ticker`, `subsidiary_name`, `ownership_pct` |

---

## 2. Bảng Số Liệu Thật Kỳ `2026Q3` Của Toàn Bộ 27 Ngân Hàng

> **Lưu ý dữ liệu thật:** `VBB` không có giá trị `CAR` (`N/A`). Trạng thái thuyết minh PDF (`effective_dq_status`) gồm: `21 VERIFIED`, `4 WARNING`, `1 VERIFIED_H1_FALLBACK` (từ `QUARANTINED` ở quý gốc — mã `OCB`), `1 VERIFIED_BANK_ONLY_SCOPE` (mã `TCB`).

| Mã | Nhóm | P/B | P/E | ROE | NIM | CIR | NPL | LLR | CASA | CAR | LDR | `dq_status` | `effective_dq_status` | `effective_period` | Nhãn `Thuyết minh` (UI) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- | :--- | :--- |
| `LPB` | `TIER2_MIDCAP` | 2.33 | 8.99 | 25.96% | 2.70% | 20.71% | 1.87% | 62.82% | 6.61% | 9.50% | 114.16% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `HDB` | `TIER1_PRIVATE` | 1.63 | 7.57 | 22.31% | 3.92% | 24.79% | 3.42% | 45.99% | 7.78% | 13.94% | 101.51% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `KLB` | `TIER3_SMALL` | 0.79 | 3.86 | 22.04% | 3.78% | 51.55% | 1.98% | 80.90% | 5.98% | 11.86% | 95.89% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `CTG` | `STATE_BIG4` | 1.19 | 5.76 | 21.94% | 2.81% | 25.08% | 1.20% | 160.40% | 23.38% | 10.29% | 110.14% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `ABB` | `TIER3_SMALL` | 1.11 | 5.31 | 21.76% | 2.68% | 32.09% | 1.42% | 86.77% | 8.84% | 9.87% | 88.02% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `MBB` | `TIER1_PRIVATE` | 1.23 | 5.47 | 21.25% | 3.92% | 26.17% | 1.67% | 84.67% | 34.24% | 11.10% | 129.59% | `WARNING` | `WARNING` | `2026Q3` | Đang rà soát |
| `NAB` | `TIER2_MIDCAP` | 1.00 | 5.50 | 19.30% | 2.05% | 35.51% | 1.61% | 66.94% | 5.14% | 10.96% | 105.49% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `SHB` | `TIER2_MIDCAP` | 0.66 | 3.77 | 18.56% | 2.22% | 25.45% | 2.22% | 81.66% | 7.08% | 12.61% | 103.70% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `BID` | `STATE_BIG4` | 1.27 | 7.10 | 18.09% | 2.10% | 34.42% | 1.85% | 73.43% | 20.61% | 9.48% | 108.53% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `VCB` | `STATE_BIG4` | 1.78 | 10.81 | 17.34% | 2.90% | 31.57% | 0.71% | 243.17% | 33.07% | 12.01% | 101.93% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `TPB` | `TIER2_MIDCAP` | 0.86 | 4.96 | 17.27% | 2.98% | 31.87% | 2.10% | 57.02% | 20.09% | 13.72% | 110.78% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `VPB` | `TIER1_PRIVATE` | 1.17 | 7.02 | 16.45% | 5.09% | 21.77% | 3.12% | 53.99% | 13.61% | 13.81% | 152.85% | `WARNING` | `WARNING` | `2026Q3` | Đang rà soát |
| `ACB` | `TIER1_PRIVATE` | 1.14 | 7.36 | 16.23% | 2.92% | 31.17% | 1.19% | 90.94% | 19.94% | 10.97% | 128.39% | `WARNING` | `WARNING` | `2026Q3` | Đang rà soát |
| `VIB` | `TIER2_MIDCAP` | 1.05 | 6.79 | 15.95% | 3.08% | 29.44% | 3.20% | 41.77% | 11.50% | 11.81% | 127.65% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `TCB` | `TIER1_PRIVATE` | 1.22 | 8.00 | 15.22% | 3.65% | 31.92% | 1.27% | 107.10% | 32.53% | 15.83% | 131.31% | `VERIFIED_BANK_ONLY_SCOPE` | `VERIFIED_BANK_ONLY_SCOPE` | `2026Q3` | ✓ 2026Q3 (NH Mẹ) |
| `MSB` | `TIER2_MIDCAP` | 1.29 | 9.65 | 14.04% | 3.20% | 38.63% | 2.70% | 47.17% | 21.73% | 11.65% | 107.15% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `VAB` | `TIER3_SMALL` | 0.73 | 5.65 | 13.47% | 2.49% | 43.48% | 1.38% | 54.85% | 6.65% | 9.11% | 90.20% | `WARNING` | `WARNING` | `2026Q3` | Đang rà soát |
| `OCB` | `TIER2_MIDCAP` | 0.88 | 7.20 | 12.81% | 3.05% | 34.74% | 3.99% | 58.13% | 12.20% | 13.72% | 144.60% | `QUARANTINED` | `VERIFIED_H1_FALLBACK` | `2026H1` | 6T/2026 (Soát xét) |
| `VBB` | `TIER3_SMALL` | 1.08 | 8.67 | 12.17% | 1.85% | 51.77% | 2.28% | 62.36% | 5.35% | N/A | 106.53% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `BVB` | `TIER3_SMALL` | 0.88 | 9.29 | 9.33% | 2.57% | 58.05% | 2.88% | 46.26% | 8.79% | 14.20% | 96.10% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `BAB` | `TIER3_SMALL` | 0.86 | 9.95 | 8.83% | 2.20% | 80.51% | 1.19% | 127.33% | 3.88% | 10.01% | 106.58% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `PGB` | `TIER3_SMALL` | 0.84 | 9.70 | 8.82% | 2.32% | 45.58% | 3.93% | 30.55% | 22.87% | 10.68% | 96.75% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `SSB` | `TIER2_MIDCAP` | 1.20 | 15.86 | 7.79% | 2.42% | 36.90% | 2.28% | 70.98% | 14.03% | 13.27% | 131.46% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `NVB` | `TIER3_SMALL` | 1.88 | 37.71 | 5.51% | 2.08% | 33.77% | 4.87% | 25.49% | 10.53% | 9.11% | 81.36% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `STB` | `TIER1_PRIVATE` | 2.03 | 85.16 | 2.46% | 2.48% | 27.36% | 7.33% | 34.83% | 19.30% | 9.69% | 90.32% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `EIB` | `TIER2_MIDCAP` | 1.13 | 157.85 | 0.72% | 2.27% | 71.33% | 2.62% | 41.39% | 14.19% | 12.09% | 95.94% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |
| `SGB` | `TIER3_SMALL` | 1.09 | N/A | -0.76% | 1.90% | 75.28% | 3.06% | 34.74% | 8.42% | 16.25% | 86.43% | `VERIFIED` | `VERIFIED` | `2026Q3` | ✓ 2026Q3 |

### Thống kê nhanh `dq_status` vs `effective_dq_status` (`pdf_financial_notes.parquet`)

- **Raw `dq_status`:** `VERIFIED`: 21, `WARNING`: 4, `QUARANTINED`: 1, `VERIFIED_BANK_ONLY_SCOPE`: 1
- **`effective_dq_status`:** `VERIFIED`: 21, `WARNING`: 4, `VERIFIED_H1_FALLBACK`: 1, `VERIFIED_BANK_ONLY_SCOPE`: 1

---

## 3. Hồ Sơ Chi Tiết Bộ Case Study (`CTG`, `MBB`, `VCB`, `VPB`, `TCB`) & Mã Đối Chiếu

### 3.1. Chuỗi Lịch Sử Tỷ Số 2024Q1–2026Q3 (`ratios_quarterly.parquet`)

#### `CTG` (VietinBank · `STATE_BIG4`)

| Kỳ | P/B | ROE | NIM | CIR | NPL | LLR | CASA | CAR |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024Q1 | 1.33 | 16.17% | 2.91% | 25.21% | 1.35% | 150.85% | 22.18% | 8.94% |
| 2024Q2 | 1.43 | 15.74% | 2.93% | 25.83% | 1.57% | 113.77% | 22.77% | 9.54% |
| 2024Q3 | 1.42 | 16.20% | 2.92% | 27.81% | 1.45% | 153.01% | 23.15% | 9.54% |
| 2024Q4 | 1.37 | 18.48% | 2.89% | 27.53% | 1.22% | 174.68% | 24.85% | 9.54% |
| 2025Q1 | 1.56 | 17.82% | 2.76% | 26.98% | 1.55% | 136.82% | 24.35% | 9.54% |
| 2025Q2 | 1.80 | 19.83% | 2.65% | 27.95% | 1.31% | 134.76% | 24.90% | 10.29% |
| 2025Q3 | 1.91 | 20.96% | 2.57% | 26.76% | 1.09% | 176.48% | 25.11% | 10.29% |
| 2025Q4 | 1.53 | 21.09% | 2.62% | 30.42% | 1.10% | 158.83% | 25.54% | 10.29% |
| 2026Q1 | 1.35 | 21.71% | 2.59% | 24.94% | 1.02% | 167.19% | 24.85% | 10.29% |
| 2026Q2 | 1.15 | 21.76% | 2.69% | 24.09% | 1.20% | 133.95% | 23.50% | 10.29% |
| 2026Q3 | 1.19 | 21.94% | 2.81% | 25.08% | 1.20% | 160.40% | 23.38% | 10.29% |

#### `MBB` (MBBank · `TIER1_PRIVATE`)

| Kỳ | P/B | ROE | NIM | CIR | NPL | LLR | CASA | CAR |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024Q1 | 1.24 | 21.48% | 4.66% | 29.25% | 2.49% | 80.06% | 36.65% | 11.28% |
| 2024Q2 | 1.37 | 21.64% | 4.52% | 31.78% | 1.64% | 101.74% | 38.64% | 11.10% |
| 2024Q3 | 1.23 | 20.70% | 4.29% | 29.57% | 2.23% | 68.77% | 36.54% | 11.10% |
| 2024Q4 | 1.25 | 21.18% | 4.19% | 30.69% | 1.62% | 92.25% | 39.30% | 11.10% |
| 2025Q1 | 1.38 | 21.69% | 4.22% | 25.78% | 1.84% | 75.26% | 35.90% | 11.10% |
| 2025Q2 | 1.78 | 20.49% | 4.10% | 28.74% | 1.60% | 88.89% | 37.90% | 11.10% |
| 2025Q3 | 1.72 | 19.38% | 4.05% | 29.14% | 1.87% | 79.21% | 36.96% | 11.10% |
| 2025Q4 | 1.57 | 20.67% | 3.89% | 29.07% | 1.29% | 93.75% | 37.76% | 11.10% |
| 2026Q1 | 1.38 | 20.07% | 3.87% | 24.94% | 1.42% | 92.24% | 33.12% | 11.10% |
| 2026Q2 | 1.24 | 20.69% | 3.90% | 27.54% | 1.45% | 93.63% | 34.61% | 11.10% |
| 2026Q3 | 1.23 | 21.25% | 3.92% | 26.17% | 1.67% | 84.67% | 34.24% | 11.10% |

#### `VCB` (Vietcombank · `STATE_BIG4`)

| Kỳ | P/B | ROE | NIM | CIR | NPL | LLR | CASA | CAR |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024Q1 | 2.82 | 19.97% | 3.08% | 29.25% | 1.22% | 199.82% | 34.70% | 11.21% |
| 2024Q2 | 2.81 | 19.51% | 2.98% | 30.57% | 1.20% | 212.11% | 35.42% | 12.01% |
| 2024Q3 | 2.69 | 19.39% | 2.96% | 34.52% | 1.22% | 204.65% | 34.78% | 12.01% |
| 2024Q4 | 2.56 | 18.73% | 2.87% | 33.58% | 0.96% | 223.31% | 36.72% | 12.01% |
| 2025Q1 | 2.55 | 17.56% | 2.78% | 32.74% | 1.03% | 216.11% | 35.41% | 12.01% |
| 2025Q2 | 2.47 | 17.22% | 2.69% | 33.72% | 1.00% | 213.84% | 36.97% | 12.01% |
| 2025Q3 | 2.85 | 16.77% | 2.60% | 33.44% | 1.03% | 201.86% | 35.56% | 12.01% |
| 2025Q4 | 2.23 | 16.72% | 2.64% | 34.84% | 0.58% | 258.29% | 35.42% | 12.01% |
| 2026Q1 | 2.11 | 16.06% | 2.66% | 32.50% | 0.62% | 253.36% | 34.21% | 12.01% |
| 2026Q2 | 1.89 | 17.92% | 2.75% | 32.04% | 0.61% | 279.28% | 33.93% | 12.01% |
| 2026Q3 | 1.78 | 17.34% | 2.90% | 31.57% | 0.71% | 243.17% | 33.07% | 12.01% |

#### `VPB` (VPBank · `TIER1_PRIVATE`)

| Kỳ | P/B | ROE | NIM | CIR | NPL | LLR | CASA | CAR |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024Q1 | 1.09 | 8.86% | 5.44% | 25.85% | 4.84% | 53.44% | 14.43% | 13.85% |
| 2024Q2 | 1.23 | 8.73% | 5.69% | 20.64% | 5.08% | 48.08% | 17.92% | 15.56% |
| 2024Q3 | 1.05 | 9.37% | 5.91% | 24.90% | 4.81% | 50.70% | 14.13% | 15.56% |
| 2024Q4 | 0.94 | 10.99% | 5.92% | 23.03% | 4.20% | 56.17% | 14.15% | 15.56% |
| 2025Q1 | 1.14 | 11.13% | 5.89% | 24.89% | 4.74% | 47.42% | 13.90% | 15.56% |
| 2025Q2 | 1.76 | 11.74% | 5.59% | 26.64% | 3.97% | 52.19% | 13.94% | 13.81% |
| 2025Q3 | 1.52 | 13.54% | 5.45% | 21.99% | 3.51% | 55.05% | 14.27% | 13.81% |
| 2025Q4 | 1.29 | 14.65% | 5.57% | 24.96% | 3.33% | 55.39% | 14.45% | 13.81% |
| 2026Q1 | 1.21 | 15.50% | 5.26% | 21.69% | 3.58% | 52.80% | 13.93% | 13.81% |
| 2026Q2 | 1.37 | 16.62% | 5.24% | 19.65% | 3.28% | 56.17% | 12.75% | 13.81% |
| 2026Q3 | 1.17 | 16.45% | 5.09% | 21.77% | 3.12% | 53.99% | 13.61% | 13.81% |

#### `TCB` (Techcombank · `TIER1_PRIVATE`)

| Kỳ | P/B | ROE | NIM | CIR | NPL | LLR | CASA | CAR |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024Q1 | 1.18 | 15.20% | 4.10% | 26.50% | 1.13% | 106.06% | 40.47% | 15.83% |
| 2024Q2 | 1.25 | 16.04% | 4.29% | 29.43% | 1.23% | 101.14% | 37.37% | 15.83% |
| 2024Q3 | 1.16 | 16.36% | 4.27% | 29.19% | 1.29% | 103.49% | 36.54% | 15.83% |
| 2024Q4 | 1.26 | 15.40% | 4.24% | 32.71% | 1.12% | 113.94% | 37.35% | 15.83% |
| 2025Q1 | 1.64 | 14.53% | 4.00% | 28.29% | 1.17% | 111.58% | 35.06% | 15.83% |
| 2025Q2 | 1.83 | 14.01% | 3.78% | 30.06% | 1.26% | 106.50% | 36.39% | 15.83% |
| 2025Q3 | 1.57 | 13.67% | 3.67% | 31.55% | 1.16% | 119.24% | 38.35% | 15.83% |
| 2025Q4 | 1.33 | 15.45% | 3.76% | 30.78% | 1.07% | 128.05% | 35.87% | 15.83% |
| 2026Q1 | 1.29 | 14.71% | 3.67% | 28.29% | 1.09% | 129.39% | 32.65% | 15.83% |
| 2026Q2 | 1.31 | 14.76% | 3.63% | 30.92% | 1.08% | 125.64% | 35.02% | 15.83% |
| 2026Q3 | 1.22 | 15.22% | 3.65% | 31.92% | 1.27% | 107.10% | 32.53% | 15.83% |

### 3.2. Số Liệu BCTC Quý `2026Q3` (Đơn vị: Nghìn tỷ VNĐ — quy đổi từ VNĐ / 1e12)

| Mã | Tổng TS (`BS_100`) | Cho vay KH (`BS_104`) | Tiền gửi KH (`BS_203`) | VCSH (`BS_300`) | NII (`IS_03`) | NFI (`IS_04`) | TOI (`IS_10`) | OPEX (`IS_11`) | Dự phòng (`IS_13`) | PBT (`IS_14`) | NPAT (`IS_15`) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `CTG` | 2,951.84 | 2,141.46 | 1,944.30 | 207.47 | 21.82 | 2.49 | 28.65 | -7.19 | 7.78 | 13.69 | 10.87 |
| `MBB` | 1,837.86 | 1,288.13 | 993.99 | 164.14 | 17.84 | 1.68 | 21.09 | -5.52 | 5.24 | 10.33 | 8.25 |
| `VCB` | 2,682.41 | 1,816.09 | 1,781.70 | 253.76 | 20.39 | 0.90 | 25.43 | -8.03 | 6.18 | 11.22 | 9.04 |
| `VPB` | 1,610.79 | 1,212.14 | 793.05 | 200.08 | 18.16 | 3.09 | 22.08 | -4.81 | 6.24 | 11.03 | 8.86 |
| `TCB` | 1,318.17 | 868.47 | 661.39 | 197.32 | 11.70 | 3.61 | 16.59 | -5.30 | 0.92 | 10.38 | 8.34 |

### 3.3. Chi Tiết Thuyết Minh PDF `2026Q3` (`pdf_financial_notes.parquet`)

| Mã | Nợ Nhóm 1 (Tỷ) | Nhóm 2 (Tỷ) | Nhóm 3 (Tỷ) | Nhóm 4 (Tỷ) | Nhóm 5 (Tỷ) | % Nhóm 2 | % NPL PDF | % TPDN/Dư nợ | % Cho vay BĐS | Kiểm toán & Ý kiến | `effective_dq_status` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| `CTG` | 2,092,613.8 | 23,062.7 | 7,522.9 | 2,957.0 | 15,301.3 | 1.08% | 1.20% | 9.62% | N/A% | Công ty TNHH Kiểm toán Deloitte Việt Nam (UNQUALIFIED) | `VERIFIED` (2026Q3) |
| `MBB` | 1,249,640.6 | 17,013.5 | 7,230.9 | 4,778.3 | 9,465.1 | 1.32% | 1.67% | 14.77% | 13.96% | Công ty TNHH KPMG (UNQUALIFIED) | `WARNING` (2026Q3) |
| `VCB` | 1,798,281.2 | 4,994.5 | 2,571.4 | 1,657.2 | 8,588.9 | 0.28% | 0.71% | 0.37% | N/A% | Công ty Trách nhiệm Hữu hạn Ernst & Young Việt Nam (UNQUALIFIED) | `VERIFIED` (2026Q3) |
| `VPB` | 1,091,298.5 | 43,181.6 | 13,871.9 | 15,176.9 | 8,746.1 | 3.68% | 3.22% | 3.08% | 24.01% | Công ty TNHH KPMG Việt Nam (EMPHASIS_OF_MATTER) | `WARNING` (2026Q3) |
| `TCB` | 795,044.9 | 7,640.7 | 3,235.2 | 2,462.1 | 5,350.9 | 0.94% | 1.36% | 11.40% | 25.12% | Công ty TNHH KPMG (UNQUALIFIED) | `VERIFIED_BANK_ONLY_SCOPE` (2026Q3) |
| `OCB` | 207.0 | 37.4 | 1,408.5 | 1,508.5 | 5,851.7 | 2.37% | 3.49% | 1.55% | 22.74% | KPMG (UNQUALIFIED) | `VERIFIED_H1_FALLBACK` (2026H1) |
| `ACB` | 726,792.6 | 7,094.1 | 2,334.5 | 1,566.8 | 5,193.0 | 0.95% | 1.22% | 0.20% | 2.37% | Công ty TNHH KPMG (UNQUALIFIED) | `WARNING` (2026Q3) |
| `STB` | 631,269.5 | 17,710.5 | 19,359.3 | 9,440.5 | 22,566.7 | 2.53% | 7.33% | 9.80% | 4.82% | Công ty TNHH Ernst & Young Việt Nam (UNQUALIFIED) | `VERIFIED` (2026Q3) |
| `SGB` | 19,310.7 | 1,777.5 | 201.3 | 179.9 | 285.2 | 8.17% | 3.06% | 8.41% | 4.76% | AFC Vietnam Auditing Co., Ltd. (UNQUALIFIED) | `VERIFIED` (2026Q3) |

---

## 4. Từ Điển Công Thức & Bảng Ánh Xạ COA Chuẩn

### 4.1. Công Thức Chuẩn Từ `config/contracts/metrics_dictionary.yaml`

| Mã Chỉ Số | Tên | Mô Tả | Công Thức Quy Ước | Ngưỡng Mục Tiêu | Grain |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `CAMELS_C_CAR` | Capital Adequacy Ratio (CAR) | Tỷ lệ an toàn vốn tối thiểu theo Thông tư 41/2016/TT-NHNN (Basel II) | `Von_Tu_Co_Tier1_Tier2 / Tong_Tai_San_Co_Rui_Ro_RWA` | `>= 0.08` | `bank_sk x fiscal_year x fiscal_quarter` |
| `CAMELS_A_NPL` | Non-Performing Loans Ratio (NPL) | Tỷ lệ nợ xấu (nhóm 3 + nhóm 4 + nhóm 5 trên tổng dư nợ cho vay) | `Tong_No_Xau_Nhom_3_4_5 / Tong_Du_No_Cho_Vay` | `<= 0.03` | `bank_sk x fiscal_year x fiscal_quarter` |
| `CAMELS_A_LLR` | Loan Loss Reserve Coverage (LLR) | Tỷ lệ bao phủ nợ xấu (quỹ dự phòng rủi ro cho vay trên tổng nợ xấu) | `So_Du_Du_Phong_Rui_Ro / Tong_No_Xau_Nhom_3_4_5` | `>= 1.00` | `bank_sk x fiscal_year x fiscal_quarter` |
| `CAMELS_M_CIR` | Cost to Income Ratio (CIR) | Tỷ lệ chi phí hoạt động trên tổng thu nhập hoạt động (TOI) | `Tong_Chi_Phi_Hoat_Dong / Tong_Thu_Nhap_Hoat_Dong_TOI` | `<= 0.35` | `bank_sk x fiscal_year x fiscal_quarter` |
| `CAMELS_E_NIM` | Net Interest Margin (NIM TTM) | Biên lãi thuần 4 quý gần nhất trượt (TTM) | `Thu_Nhap_Lai_Thuan_TTM / Tai_San_Sinh_Lai_Binh_Quan` | `>= 0.035` | `bank_sk x fiscal_year x fiscal_quarter` |
| `CAMELS_E_ROE` | Return on Average Equity (ROAE TTM) | Tỷ suất sinh lời trên vốn chủ sở hữu bình quân 4 quý trượt | `SUM(NPAT_Q0 + NPAT_Q_minus_1 + NPAT_Q_minus_2 + NPAT_Q_minus_3) / AVERAGE(Equity_Q0, Equity_Q_minus_1, Equity_Q_minus_2, Equity_Q_minus_3)` | `>= 0.15` | `bank_sk x fiscal_year x fiscal_quarter` |
| `CAMELS_L_CASA` | Current Account Savings Account Ratio (CASA) | Tỷ lệ tiền gửi không kỳ hạn và ký quỹ trên tổng tiền gửi khách hàng | `(Tien_Gui_Khong_Ky_Han + Tien_Gui_Ky_Quy) / Tong_Tien_Gui_Khach_Hang` | `>= 0.20` | `bank_sk x fiscal_year x fiscal_quarter` |
| `CAMELS_S_NIM_SENSITIVITY` | Sensitivity to Market Risk (NIM Sensitivity / Interest Rate Gap) | Độ nhạy cảm trước rủi ro thị trường và biến động lãi suất, đo lường bằng biên đệm an toàn NIM TTM so với chi phí vốn và khe hở tài sản nhạy cảm lãi suất | `NIM_TTM / 0.035 (chuẩn hóa trên dải 2.0% - 5.5% đối chiếu lãi suất điều hành SBV)` | `>= 0.035` | `bank_sk x fiscal_year x fiscal_quarter` |
| `VALUATION_GORDON_PB` | Gordon Growth Target P/B | Giá trị P/B hợp lý theo mô hình tăng trưởng cổ tức Gordon | `(ROE - g) / (Ke - g)` | `Ke=0.13, g=0.06` | `bank_sk x fiscal_year x fiscal_quarter` |
| `TECHNICAL_RSI_14` | Relative Strength Index 14 Days (RSI) | Chỉ báo sức mạnh giá tương đối chu kỳ 14 phiên | `100 - (100 / (1 + RS))` | `` | `bank_sk x date_sk` |

> **Ghi chú phương pháp ROAE TTM (`CAMELS_E_ROE`):** Mẫu số sử dụng trung bình cộng 4 số dư vốn chủ sở hữu cuối quý gần nhất theo quy ước kế toán quản trị nội bộ của hệ thống; đây là một trong các phương pháp tính chuẩn mực nhưng không phải là phương pháp duy nhất trên thị trường.

### 4.2. Mã Khoản Mục Chuẩn Hóa Từ `config/business_reference/coa_mapping.yaml` (Thông tư 49 & 27)

#### Bảng Cân Đối Kế Toán (`balance_sheet`)

| Mã Chuẩn | Tên Tiếng Việt | Key Nội Bộ |
| :--- | :--- | :--- |
| `BS_100` | Tổng Tài Sản Có | `total_assets` |
| `BS_101` | Tiền mặt, vàng bạc & Tiền gửi tại NHNN | `cash_and_sbv_balances` |
| `BS_102` | Tiền gửi tại và cho vay các TCTD khác | `interbank_placements` |
| `BS_103` | Chứng khoán kinh doanh & đầu tư | `trading_inv_securities` |
| `BS_104` | Cho vay khách hàng (Dư nợ gộp) | `gross_customer_loans` |
| `BS_105` | Dự phòng rủi ro cho vay khách hàng | `loan_loss_reserves` |
| `BS_200` | Tổng Nợ Phải Trả | `total_liabilities` |
| `BS_201` | Các khoản nợ Chính phủ và NHNN | `sbv_borrowings` |
| `BS_202` | Tiền gửi và vay các TCTD khác | `interbank_deposits_borr` |
| `BS_203` | Tiền gửi của khách hàng | `customer_deposits` |
| `BS_204` | Phát hành giấy tờ có giá | `valuable_papers_issued` |
| `BS_300` | Tổng Vốn Chủ Sở Hữu | `total_equity` |
| `BS_301` | Vốn điều lệ | `charter_capital` |
| `BS_302` | Lợi nhuận chưa phân phối | `retained_earnings` |

#### Thuyết Minh Phân Loại Nợ (TT11) (`loan_classification_notes`)

| Mã Chuẩn | Tên Tiếng Việt | Key Nội Bộ |
| :--- | :--- | :--- |
| `NOTE_LG_1` | Nợ Đủ Tiêu Chuẩn (Nhóm 1) | `loan_group_1_standard` |
| `NOTE_LG_2` | Nợ Cần Chú Ý (Nhóm 2) | `loan_group_2_mention` |
| `NOTE_LG_3` | Nợ Dưới Tiêu Chuẩn (Nhóm 3) | `loan_group_3_substd` |
| `NOTE_LG_4` | Nợ Nghi Ngờ (Nhóm 4) | `loan_group_4_doubtful` |
| `NOTE_LG_5` | Nợ Có Khả Năng Mất Vốn (Nhóm 5) | `loan_group_5_loss` |

#### Báo Cáo Kết Quả Kinh Doanh (`income_statement`)

| Mã Chuẩn | Tên Tiếng Việt | Key Nội Bộ |
| :--- | :--- | :--- |
| `IS_01` | Thu nhập lãi và các khoản thu nhập tương tự | `interest_income` |
| `IS_02` | Chi phí lãi và các khoản chi phí tương tự | `interest_expense` |
| `IS_03` | Thu nhập lãi thuần (NII) | `net_interest_income` |
| `IS_04` | Lãi thuần từ hoạt động dịch vụ | `net_fee_commission_inc` |
| `IS_05` | Lãi thuần từ kinh doanh ngoại hối và vàng | `net_fx_trading_inc` |
| `IS_06` | Lãi thuần từ mua bán chứng khoán | `net_sec_investment_inc` |
| `IS_07` | Lãi thuần từ hoạt động khác | `other_operating_inc` |
| `IS_10` | Tổng thu nhập hoạt động (TOI) | `total_operating_income` |
| `IS_11` | Tổng chi phí hoạt động (OPEX) | `operating_expenses` |
| `IS_12` | Lợi nhuận thuần trước chi phí dự phòng rủi ro (PPOP) | `pre_provision_profit` |
| `IS_13` | Chi phí dự phòng rủi ro tín dụng | `provision_expenses` |
| `IS_14` | Tổng lợi nhuận trước thuế (PBT) | `profit_before_tax` |
| `IS_15` | Lợi nhuận sau thuế của ngân hàng mẹ (NPAT) | `net_profit_after_tax` |

---

## 5. Mô Hình Dữ Liệu SQL (5 Bảng Lõi) & Toàn Văn 4 SQL Views Tầng Gold

### 5.1. 5 Bảng Lõi (+1 Bảng Giá Thị Trường) Trong PostgreSQL (`sql/migrations/`)

| Bảng (`schema.table`) | Loại | Khóa Chính / Duy Nhất | Độ Mịn (`Grain`) | Nguồn Migration |
| :--- | :--- | :--- | :--- | :--- |
| `master_data.dim_bank` | Dimension | PK `bank_sk`, UNIQUE `ticker` | 1 dòng / ngân hàng (27 dòng) | `002_create_master_tables.sql` |
| `master_data.dim_date` | Dimension | PK `date_sk`, UNIQUE `full_date` | 1 dòng / ngày lịch & giao dịch | `002_create_master_tables.sql` |
| `mart_camels.fact_quarterly_financial_statements` | Fact | PK `fact_id`, UNIQUE `(bank_sk, fiscal_year, fiscal_quarter)` | 1 ngân hàng × 1 quý BCTC | `003_create_mart_facts.sql` |
| `mart_camels.fact_quarterly_banking_ratios` | Fact | PK `fact_id`, UNIQUE `(bank_sk, fiscal_year, fiscal_quarter)` | 1 ngân hàng × 1 quý tỷ số | `003_create_mart_facts.sql` |
| `mart_camels.fact_pdf_financial_notes` | Fact | PK `(bank_sk, fiscal_year, fiscal_quarter)` | 1 ngân hàng × 1 kỳ thuyết minh PDF | `005_create_pdf_notes_and_periodic_market.sql` |
| `mart_technical.fact_daily_market_ohlcv` | Fact *(tham chiếu giá)* | PK `fact_id`, UNIQUE `(bank_sk, date_sk)` | 1 ngân hàng × 1 phiên giao dịch | `003_create_mart_facts.sql` |

### 5.2. Toàn Văn 4 SQL Views Tầng Gold (`sql/views/`)

#### `sql/views/01_view_gordon_pb_roe_matrix.sql`
```sql
-- ==============================================================================
-- VIEW: mart_valuation.view_gordon_pb_roe_matrix
-- FILE: sql/views/01_view_gordon_pb_roe_matrix.sql
-- ==============================================================================

CREATE OR REPLACE VIEW mart_valuation.view_gordon_pb_roe_matrix AS
SELECT b.bank_sk,
    b.ticker,
    b.short_name,
    b.tier_group,
    r.fiscal_year,
    r.fiscal_quarter,
    r.pb_ratio,
    r.roe,
    (r.roe / NULLIF(r.pb_ratio, (0)::numeric)) AS roe_to_pb_efficiency,
        CASE
            WHEN ((r.roe >= 0.18) AND (r.pb_ratio <= 1.2)) THEN 'VÙNG KIM CƯƠNG (RẺ & TỐT)'::text
            WHEN ((r.roe >= 0.18) AND (r.pb_ratio > 1.2)) THEN 'ĐẮT XẮT RA MIẾNG (TỐT & ĐẮT)'::text
            WHEN ((r.roe < 0.18) AND (r.pb_ratio <= 1.2)) THEN 'BẪY GIÁ RẺ (RẺ & YẾU)'::text
            ELSE 'RỦI RO CAO (YẾU & ĐẮT)'::text
        END AS gordon_quadrant,
        CASE
            WHEN ((r.roe >= 0.18) AND (r.pb_ratio <= 1.2)) THEN 'VÙNG KIM CƯƠNG (RẺ & TỐT)'::text
            WHEN ((r.roe >= 0.18) AND (r.pb_ratio > 1.2)) THEN 'ĐẮT XẮT RA MIẾNG (TỐT & ĐẮT)'::text
            WHEN ((r.roe < 0.18) AND (r.pb_ratio <= 1.2)) THEN 'BẪY GIÁ RẺ (RẺ & YẾU)'::text
            ELSE 'RỦI RO CAO (YẾU & ĐẮT)'::text
        END AS gordon_zone
   FROM (mart_camels.fact_quarterly_banking_ratios r
     JOIN master_data.dim_bank b ON ((r.bank_sk = b.bank_sk)));;
```

#### `sql/views/02_view_camels_radar_ranking.sql`
```sql
-- ==============================================================================
-- VIEW: mart_camels.view_camels_radar
-- FILE: sql/views/02_view_camels_radar_ranking.sql
-- ==============================================================================

CREATE OR REPLACE VIEW mart_camels.view_camels_radar AS
SELECT b.bank_sk,
    b.ticker,
    b.short_name,
    b.tier_group,
    r.fiscal_year,
    r.fiscal_quarter,
    r.capital_adequacy_ratio AS c_capital_car,
    r.capital_adequacy_ratio AS c_car,
    r.npl_ratio AS a_asset_quality_npl,
    r.npl_ratio AS a_npl,
    r.loan_loss_reserve_to_npls AS a_provision_llr,
    r.loan_loss_reserve_to_npls AS a_llr,
    r.cost_to_income_ratio AS m_management_cir,
    r.cost_to_income_ratio AS m_cir,
    r.roe AS e_earnings_roe,
    r.roe AS e_roe,
    r.net_interest_margin AS e_earnings_nim,
    r.net_interest_margin AS e_nim,
    r.loan_to_deposit_ratio AS l_liquidity_ldr,
    r.loan_to_deposit_ratio AS l_ldr,
    r.casa_ratio AS l_liquidity_casa,
    r.casa_ratio AS l_casa
   FROM (mart_camels.fact_quarterly_banking_ratios r
     JOIN master_data.dim_bank b ON ((r.bank_sk = b.bank_sk)));;
```

#### `sql/views/08_view_earnings_quality_breakdown.sql`
```sql
-- ==============================================================================
-- VIEW: mart_camels.view_earnings_quality_breakdown
-- FILE: sql/views/08_view_earnings_quality_breakdown.sql
-- ==============================================================================

CREATE OR REPLACE VIEW mart_camels.view_earnings_quality_breakdown AS
SELECT b.bank_sk,
    b.ticker,
    b.short_name,
    b.tier_group,
    f.fiscal_year,
    f.fiscal_quarter,
    f.period_date_sk,
    f.net_interest_income AS nii,
    f.net_fee_income AS nfi,
    COALESCE(f.net_gain_fx, (0)::numeric) AS net_gain_fx,
    COALESCE(f.net_gain_securities, (0)::numeric) AS net_gain_securities,
    COALESCE(f.other_operating_income_residual, ((f.total_operating_income - f.net_interest_income) - f.net_fee_income)) AS other_operating_income_residual,
    f.total_operating_income AS toi,
    f.general_and_admin_expenses AS opex,
    (f.total_operating_income - f.general_and_admin_expenses) AS ppop,
    COALESCE(f.provision_expense, (0)::numeric) AS provision_expense,
    f.net_profit_before_tax AS pbt,
    f.net_profit_after_tax AS npat,
    r.net_interest_margin AS nim,
    r.cost_to_income_ratio AS cir,
    r.credit_cost_ratio,
    r.roe,
    r.roa
   FROM ((mart_camels.fact_quarterly_financial_statements f
     JOIN master_data.dim_bank b ON ((f.bank_sk = b.bank_sk)))
     LEFT JOIN mart_camels.fact_quarterly_banking_ratios r ON (((f.bank_sk = r.bank_sk) AND (f.fiscal_year = r.fiscal_year) AND (f.fiscal_quarter = r.fiscal_quarter))))
  WHERE (b.bank_sk > 0);;
```

#### `sql/views/10_view_valuation_regime_matrix.sql`
```sql
-- ==============================================================================
-- VIEW: mart_valuation.view_valuation_regime_matrix
-- FILE: sql/views/10_view_valuation_regime_matrix.sql
-- ==============================================================================

CREATE OR REPLACE VIEW mart_valuation.view_valuation_regime_matrix AS
SELECT b.bank_sk,
    b.ticker,
    b.short_name,
    b.tier_group,
    r.fiscal_year,
    r.fiscal_quarter,
    r.period_date_sk,
    r.pb_ratio,
    r.pe_ratio,
    r.roe,
    r.cost_to_income_ratio,
    r.npl_ratio,
    r.loan_loss_reserve_to_npls,
    r.capital_adequacy_ratio,
    r.casa_ratio,
    r.loan_to_deposit_ratio,
    r.ldr_simple,
    r.credit_cost_ratio,
        CASE
            WHEN ((r.roe >= 0.15) AND (r.pb_ratio <= 1.2)) THEN 'VUNG_KIM_CUONG_UNDERVALUED'::text
            WHEN ((r.roe >= 0.15) AND (r.pb_ratio > 1.2)) THEN 'VUNG_TANG_TRUONG_PREMIUM'::text
            WHEN ((r.roe < 0.15) AND (r.pb_ratio <= 1.0)) THEN 'VUNG_BAY_GIA_TRI_VALUE_TRAP'::text
            ELSE 'VUNG_DINH_GIA_CAO_OVERVALUED'::text
        END AS valuation_quadrant
   FROM (mart_camels.fact_quarterly_banking_ratios r
     JOIN master_data.dim_bank b ON ((r.bank_sk = b.bank_sk)))
  WHERE ((b.bank_sk > 0) AND (r.pb_ratio IS NOT NULL) AND (r.roe IS NOT NULL));;
```

### 5.3. Quy Ước Ngưỡng Đồng Nhất (Chống Mâu Thuẫn Giữa Các Chương)

> [!IMPORTANT]
> Trong repo hiện có các ngưỡng mặc định khác nhau giữa lớp SQL View, file cấu hình và thanh lọc động UI — các tác giả phải nêu rõ nguồn khi trích:
> 1. `sql/views/01_view_gordon_pb_roe_matrix.sql`: dùng ngưỡng **`ROE >= 0.18` (18%)** và **`P/B <= 1.2`** cho `'VÙNG KIM CƯƠNG (RẺ & TỐT)'`.
> 2. `sql/views/10_view_valuation_regime_matrix.sql`: dùng ngưỡng **`ROE >= 0.15` (15%)** và **`P/B <= 1.2`** cho `'VUNG_KIM_CUONG_UNDERVALUED'` (và `P/B <= 1.0` cho `'VUNG_BAY_GIA_TRI_VALUE_TRAP'`).
> 3. `config/contracts/metrics_dictionary.yaml`: Gordon mặc định **`Ke = 0.13` (13%)**, **`g = 0.06` (6%)**.
> 4. `apps/dashboard/app.py` (thanh trượt tương tác trên `P2 Sàng lọc`): khởi tạo mặc định **`Ke = 14.0%`**, **`g = 6.0%`**, **`p2_gordon_ticker = 'MBB'`**.
> 5. `apps/dashboard/services/rule_pass_engine.py` — `STRATEGY_PRESETS` (3 bộ lọc động trên `P2`):

| Preset | Tên UI | `min_roe` | `max_pb` | `max_ols_residual` | `min_nim` | `min_casa` | `max_npl` | `min_llr` | `max_ldr` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `value_safe` | Rẻ & An toàn | 15.0% | 1.6x | -5.0% | 3.0% | 20.0% | 2.2% | 80.0% | 95.0% |
| `growth_quality` | Tăng trưởng Chất lượng | 18.0% | 2.2x | 10.0% | 3.5% | 22.0% | 2.0% | 90.0% | 98.0% |
| `deep_discount` | Chiết khấu Sâu | 10.0% | 1.15x | -15.0% | 2.5% | 12.0% | 3.0% | 60.0% | 105.0% |

---

## 6. Danh Mục Chính Xác 4 Trang Lõi vs 3 Trang Phụ & 16 Thẻ Biểu Đồ

- **4 Trang Lõi Trọng Tâm Bảo Vệ DA–BI:** `P1 Toàn cảnh`, `P2 Sàng lọc`, `P3 So sánh`, `P6 Hồ sơ 360°`.
- **3 Trang Ngoài Trọng Tâm Chính (chỉ nhắc ở mức mở rộng):** `P0 Tin tức & Vĩ mô`, `P4 Thị trường & Vĩ mô`, `P5 Kiểm chứng Định lượng (Quant)`.

### 6.1. Tên Chính Xác 16 Thẻ Biểu Đồ (`render_chart_card`) Trên 4 Trang Lõi

#### P1 · Toàn cảnh (`apps/dashboard/pages/p1_overview.py` — 5 cards)
1. `Ngân hàng nào nắm thị phần tài sản lớn nhất ngành? (Nghìn tỷ & ROE)`
2. `Nhóm Quốc doanh, TMCP Lớn hay TMCP Khác đang dẫn đầu? (%)`
3. `Ngân hàng nào tăng/giảm mạnh nhất phiên mới nhất? (% Phiên T)`
4. `Ngân hàng nào vừa sinh lời dày vừa an toàn (hoặc vận hành gọn nhất)?`
5. `Bảng xếp hạng Toàn cảnh {len(sub)} Ngân hàng (Chọn 1 dòng để soi 360°)`

#### P2 · Sàng lọc (`apps/dashboard/pages/p2_screener.py` — 3 cards)
1. `Ngân hàng nào đang định giá rẻ so với khả năng sinh lời? (P/B vs ROE)`
2. `Ngân hàng nào vượt nhiều tiêu chí nhất mà không dính rủi ro ẩn?`
3. `Cổ phiếu đang nằm ở đâu trong chu kỳ định giá lịch sử & mức chiết khấu từng mã?`

#### P3 · So sánh (`apps/dashboard/pages/p3_compare.py` — 5 cards)
1. `Từ đầu kỳ tới nay, 100 triệu vào ngân hàng nào sinh lời cao nhất? (Rebased = 100)`
2. `Mỗi ngân hàng đang mạnh và yếu ở trụ cột CAMELS nào? (Phân vị 0–100)`
3. `Phong độ tài chính 35 quý qua có bền vững hay chỉ đột biến 1 quý? (2018Q1–2026Q3)`
4. `Bảng đối đầu trực diện: Mã nào thắng ở nhiều chỉ tiêu nhất? (Tô xanh ô Thắng)`
5. `Đối chiếu các khoản mục rủi ro từ Thuyết minh BCTC (%)`

#### P6 · Hồ sơ 360° (`apps/dashboard/pages/p6_bank_360.py` — 3 cards)
1. `Sức khỏe CAMELS & Quỹ đạo Nợ xấu – Dự phòng 35 Quý`
2. `Cơ cấu dư nợ 5 nhóm TT11 & Giải trình biến động LNST (Thuyết minh BCTC)`
3. `Dòng chảy Thu nhập TOI → PBT & Cân đối Tín dụng / Huy động`

### 6.2. Bảng Ánh Xạ Nhãn `Thuyết minh` (`format_pdf_note_label` trong `apps/dashboard/components/theme.py`)

| Trạng Thái Kỹ Thuật (`effective_dq_status` / `dq_status`) | Nhãn Tiếng Việt Hiển Thị Trên UI | Ý Nghĩa Nghiệp Vụ |
| :--- | :--- | :--- |
| `VERIFIED` (`effective_period='2026Q3'`) | `✓ 2026Q3` | Số liệu thuyết minh BCTC quý `2026Q3` khớp chuẩn đối chiếu. |
| `VERIFIED_BANK_ONLY_SCOPE` (`TCB`) | `✓ 2026Q3 (NH Mẹ)` | Dữ liệu kiểm chứng theo phạm vi Ngân hàng Mẹ riêng lẻ. |
| `VERIFIED_H1_FALLBACK` (từ `QUARANTINED`, mã `OCB`) | `6T/2026 (Soát xét)` | Quý mới chưa đồng bộ/đạt cổng kiểm tra, dùng thay thế kỳ bán niên soát xét gần nhất. |
| `WARNING` | `Đang rà soát` | Có chênh lệch nhỏ giữa thuyết minh PDF và tổng hợp tự động, cần xem đối chiếu thêm. |
| `QUARANTINE` / `QUARANTINED` (khi chưa có fallback) | `Chưa có TM` | Chưa có thuyết minh đạt chuẩn để hiển thị trực tiếp. |
| `None` / rỗng / `HISTORICAL` (trước 2026) | `Kỳ lịch sử` | Các kỳ trước 2026 không có lớp bóc tách PDF thuyết minh. |

---

## 7. Nhật Ký Rà Soát Thực Nghiệm (Dẫn Chứng Human-in-the-Loop Cho Slide 11)

Trong quá trình phát triển có hỗ trợ của AI, sinh viên trực tiếp thực hiện **kiểm thử người dùng (Manual QA)** và yêu cầu chỉnh sửa các lỗi thực tế sau:
1. **Loại bỏ nguồn tin rỗng & tách luồng Tin Ngân hàng vs Vĩ mô (`P0`):** Phát hiện nhiều đầu báo trên bộ lọc không có bài nào và hai tab bị trộn lẫn; yêu cầu tách riêng Tab Ngân hàng với Tab Vĩ mô & xóa nguồn rỗng.
2. **Chặn lỗi bắt từ khóa nhầm (`fetch_macro_banking_rss.py`):** Phát hiện bài viết *"Vibrant HCMC"* bị gán nhầm cho `VIB` và *"Bộ Công Thương"* bị gán nhầm cho `CTG`; yêu cầu siết lại luật khớp từ khóa theo tên ngân hàng đầy đủ và bổ sung unit test chống tái diễn.
3. **Thay thuật ngữ kỹ thuật gây hoang mang bằng nhãn `Thuyết minh` tiếng Việt (`theme.py`):** Phát hiện các chữ `QUARANTINE`, `WARNING`, `H1 FALLBACK` trên bảng xếp hạng khiến người dùng cuối hiểu nhầm ngân hàng gặp sự cố; yêu cầu chuyển thành `6T/2026 (Soát xét)`, `Đang rà soát`, `✓ 2026Q3 (NH Mẹ)` nhưng giữ nguyên hợp đồng kỹ thuật bên dưới.
4. **Nâng cấp nút `💡 Chi tiết` thành Popover 2 Tab có KaTeX & Cảnh báo Trung lập (`chart_card.py`):** Yêu cầu viết sâu hướng dẫn đọc 10 giây, công thức chuẩn và gắn ghi chú *thông tin phục vụ học thuật, không phải khuyến nghị mua/bán*.
5. **Khóa chặt chất lượng bằng 38 Test Tự động (`tests/`):** Phủ đủ 4 tầng (`unit`, `contracts`, `data_quality`, `integration`), trong đó có `test_domain_sanity.py` kiểm tra bất biến kế toán và chặn rò rỉ nhãn kỹ thuật lên giao diện.
