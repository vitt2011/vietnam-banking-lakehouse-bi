# Chương 5 · Tư Duy Kiến Trúc Medallion, Star Schema & Quản Trị Chất Lượng Dữ Liệu

## 5.1. Tư duy Kiến trúc Medallion (Bronze – Silver – Gold) ở mức thiết kế

Ở các chương trước, chúng ta nhìn thấy những con số rất gọn gàng trên màn hình Dashboard: `CTG` có `ROE = 21.94%`, `VCB` có `NPL = 0.71%` và `LLR = 243.17%`, còn `OCB` hiển thị nhãn thuyết minh `6T/2026 (Soát xét)`. Với người dùng cuối, những con số đó trông như tự nhiên có sẵn. Nhưng với người làm phân tích dữ liệu (**DA–BI**), câu hỏi quan trọng nhất là: **làm thế nào để dữ liệu thô từ nhiều nguồn khác nhau — gồm BCTC 35 quý, dữ liệu giao dịch hằng ngày và 27 tập tin PDF thuyết minh — đi qua hệ thống mà không làm sai lệch chỉ số và luôn có thể truy vết ngược về bản gốc?**

Nếu đổ thẳng dữ liệu thô vừa kéo về vào màn hình biểu đồ, chỉ cần một ngân hàng đổi tên dòng khoản mục, một file PDF bóc nhầm cột, hoặc một nguồn tin báo lỗi kết nối là toàn bộ Dashboard sẽ hiển thị số sai mà không ai phát hiện kịp. Ngược lại, nếu sửa trực tiếp lên dữ liệu gốc để vá lỗi, bạn sẽ mất sạch dấu vết đối chiếu khi cần kiểm toán lại.

Lấy nền tảng từ tư duy **phân tầng dữ liệu (Bronze – Silver – Gold)** chạy cục bộ trên `Python`, `Parquet` và `PostgreSQL 16` *(hệ thống phân tích dữ liệu với kiến trúc lưu trữ và xử lý phân tầng, chưa triển khai cụm Lakehouse phân tán như Spark/Delta/Iceberg)*:

```mermaid
flowchart LR
    S["Nguồn dữ liệu thô (BCTC, Giá OHLCV, Thuyết minh PDF)"] --> B["Tầng Bronze: Lưu nguyên bản bất biến để đối chiếu"]
    B --> V["Tầng Silver: Chuẩn hóa COA, lọc nhiễu & kiểm định chất lượng"]
    V --> G["Tầng Gold: Star Schema, SQL Views & 16 file Parquet Snapshot"]
    G --> BI["Dashboard BI (P1 -> P2 -> P3 -> P6)"]
```

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **Kiến trúc Medallion (Bronze – Silver – Gold)** là mô hình tổ chức dữ liệu theo ba mức độ tinh chế tăng dần, giúp tách bạch trách nhiệm giữa lưu trữ gốc, làm sạch kỹ thuật và phục vụ phân tích nghiệp vụ:
>   1. **Tầng Bronze (Dữ liệu thô nguyên bản):** Lưu trữ đúng cấu trúc và nội dung gốc lấy từ nguồn (JSON, CSV, PDF gốc), mang tính bất biến (*append-only / raw archive*) để làm bằng chứng đối chiếu và có thể chạy lại quy trình bất cứ lúc nào khi phát hiện lỗi logic ở tầng sau.
>   2. **Tầng Silver (Dữ liệu chuẩn hóa & kiểm định):** Áp dụng ánh xạ hệ thống tài khoản (`config/business_reference/coa_mapping.yaml`), chuẩn hóa kiểu dữ liệu, đồng bộ khóa ngân hàng (`bank_sk`), tách biệt các bản ghi không đạt cổng kiểm tra chất lượng (*quarantine*) trước khi cho phép đi tiếp.
>   3. **Tầng Gold (Dữ liệu sẵn sàng cho phân tích — Analytics-Ready):** Tổ chức theo mô hình bảng **Star Schema** (`dim_*`, `fact_*`) và các **SQL Views** tính sẵn các góc nhìn nghiệp vụ (ma trận Gordon `P/B – ROE`, Radar CAMELS, phân rã `TOI → PPOP → PBT`) để tầng BI đọc nhanh, nhất quán và không lặp lại logic tính toán trên từng biểu đồ.

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Hãy hình dung quá trình làm một báo cáo tài chính tổng hợp cho 27 ngân hàng giống như quy trình một phòng thí nghiệm lưu mẫu: **Bronze** là tủ lưu nguyên vẹn toàn bộ hồ sơ gốc có đóng dấu để khi cần tranh luận vẫn mở ra kiểm chứng được; **Silver** là bàn sơ chế nơi mọi đơn vị tiền tệ (triệu đồng, tỷ đồng), dấu âm/dương và tên khoản mục khác nhau được quy về đúng một chuẩn chung và gắn cờ cảnh báo nếu có sai lệch; còn **Gold** là bộ bảng biểu thành phẩm đã sẵn sàng đặt lên bàn họp cho người ra quyết định.

### Một kiến trúc phục vụ đồng thời hai chế độ vận hành

Một điểm thực tế trong thiết kế tầng Gold của dự án này là khả năng phục vụ **hai chế độ lưu trữ song song**:

1. **Chế độ PostgreSQL 16 cục bộ:** Toàn bộ các bảng Dimension, Fact và các **SQL Views tầng Gold** (nằm trong thư mục `sql/migrations/` và `sql/views/`) vận hành trên PostgreSQL 16, cho phép thực thi truy vấn quan hệ chuẩn xác, kiểm tra ràng buộc khóa chính/khóa ngoại (`PK`, `UNIQUE`) và tách biệt các schema nghiệp vụ (`master_data`, `mart_camels`, `mart_valuation`, `mart_technical`).
2. **Chế độ Parquet Snapshot (`data_snapshot/`):** Từ tầng Gold đã kiểm định, hệ thống kết xuất thành **16 tập tin `.parquet` gọn nhẹ** (như `dim_bank.parquet` 27 dòng, `financials_quarterly.parquet` 945 dòng tương ứng `27 × 35` quý, `ratios_quarterly.parquet` 881 dòng, `pdf_financial_notes.parquet` 27 dòng, `ohlcv_daily.parquet` 71,536 dòng, `news_articles_hub.parquet` 19,372 dòng, `disclosures_feed.parquet` 22,493 dòng). Nhờ có lớp snapshot dạng cột (columnar) này, Dashboard có thể tải dữ liệu tức thì và chạy độc lập trên môi trường đám mây hoặc máy cá nhân mà không bắt buộc máy chủ PostgreSQL lúc nào cũng phải chạy ngầm.

> **Ghi chú ranh giới vai trò cho người làm DA–BI:** Trong thực tế dự án và khi trao đổi chuyên môn, bạn cần nhìn rõ vị trí của mình trong dòng chảy 3 tầng này: người làm **DA–BI** tham gia thiết kế luồng dữ liệu 3 tầng ở mức *tư duy kiến trúc (tại sao cần tách 3 tầng và quy tắc nghiệp vụ mỗi tầng là gì)*, và **làm chủ trực tiếp tầng Gold + BI** (mô hình Star Schema, viết SQL Views, quản trị từ điển chỉ số `config/contracts/metrics_dictionary.yaml`, đối chiếu chất lượng số liệu và thiết kế trực quan hóa). Các phần kỹ thuật thuần túy như viết crawler thu thập dữ liệu hay lập lịch chạy ngầm đóng vai trò hạ tầng đầu vào.

---

## 5.2. Tư duy Star Schema cho DA–BI: `dim_*`, `fact_*` và Độ mịn (`Granularity`)

Khi đã bước vào tầng Gold, câu hỏi thiết kế quan trọng nhất không phải là "dùng phần mềm nào vẽ biểu đồ", mà là **tổ chức các bảng dữ liệu như thế nào để vừa không trùng lặp thông tin, vừa tránh tính sai tổng khi ghép bảng?** Câu trả lời kinh điển trong thế giới Business Intelligence là **Mô hình Lược đồ Hình Sao (Star Schema)**.

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **Star Schema (Lược đồ Hình sao)** tổ chức kho dữ liệu phân tích xoay quanh hai loại bảng rõ rệt:
>   - **Bảng Chiều (`dim_*` — Dimension Table):** Lưu thông tin mô tả ngữ cảnh ("Ai?", "Khi nào?", "Thuộc nhóm nào?") với số lượng dòng nhỏ và ít biến động — trong dự án là `master_data.dim_bank` (27 ngân hàng) và `master_data.dim_date` (lịch ngày giao dịch).
>   - **Bảng Sự kiện (`fact_*` — Fact Table):** Lưu các con số định lượng đo lường theo thời gian và đối tượng (tài sản, lợi nhuận, tỷ số CAMELS, dư nợ 5 nhóm, giá đóng cửa) kèm các khóa ngoại trỏ về bảng chiều.
> - **Khóa thay thế (`bank_sk` — Surrogate Key) vs Khóa nghiệp vụ (`ticker`):** `bank_sk` là số nguyên tự định danh nội bộ của kho dữ liệu, tách biệt khỏi mã chứng khoán `ticker` (chuỗi ký tự có thể đổi khi ngân hàng sáp nhập, chuyển sàn hoặc viết sai chữ hoa/thường giữa các nguồn). Mọi phép `JOIN` ở tầng Gold nối qua `bank_sk` giúp tốc độ nhanh hơn và an toàn hơn.
> - **Độ mịn (`Granularity`):** Là câu trả lời chính xác cho câu hỏi *"Một dòng trong bảng này đại diện cho đơn vị gì?"*. Quy tắc sống còn của DA–BI là **không bao giờ `JOIN` trực tiếp hai bảng Fact khác độ mịn** (ví dụ bảng giá theo **ngày** với bảng BCTC theo **quý**) mà không gom nhóm hoặc chốt mốc thời gian trước — nếu làm vậy, mỗi con số lợi nhuận quý sẽ bị nhân bản lên bằng số phiên giao dịch trong quý (lỗi *fan-out*).

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Hãy coi `dim_bank` giống như danh bạ hồ sơ cố định của 27 ngân hàng (tên đầy đủ, tên viết tắt, mã số thuế, sàn niêm yết, phân nhóm `STATE_BIG4` / `TIER1_PRIVATE`). Thay vì chép đi chép lại tên đầy đủ `"Ngân hàng Thương mại Cổ phần Công thương Việt Nam"` vào cả `945` dòng BCTC và `71,536` dòng giá cổ phiếu, các bảng Fact chỉ cần giữ một con số ngắn gọn là `bank_sk`. Khi cần hiển thị tên hay lọc theo nhóm quy mô, ta chỉ cần ghép về `dim_bank`.

### Năm bảng lõi phân tích cơ bản (trong tổng số 21 bảng PostgreSQL) + bảng giá thị trường tham chiếu

Hệ thống CSDL PostgreSQL hoàn chỉnh gồm **9 schemas và 21 bảng** (bao gồm các bảng quản trị, tin tức, vĩ mô và `5` bảng vận hành/siêu dữ liệu `ops.*`, `metadata.*`). Khi học luồng phân tích cơ bản, ta tập trung vào **5 bảng lõi Star Schema** cùng bảng giá thị trường tham chiếu sau:

| Bảng (`schema.table`) | Loại | Khóa chính / Duy nhất | Độ mịn (`Granularity`) | File tạo bảng (`sql/migrations/`) |
| :--- | :--- | :--- | :--- | :--- |
| `master_data.dim_bank` | Dimension | PK `bank_sk`, UNIQUE `ticker` | 1 dòng / ngân hàng (`27` dòng) | `002_create_master_tables.sql` |
| `master_data.dim_date` | Dimension | PK `date_sk`, UNIQUE `full_date` | 1 dòng / ngày lịch & giao dịch | `002_create_master_tables.sql` |
| `mart_camels.fact_quarterly_financial_statements` | Fact | PK `fact_id`, UNIQUE `(bank_sk, fiscal_year, fiscal_quarter)` | 1 ngân hàng × 1 quý BCTC (`945` dòng) | `003_create_mart_facts.sql` |
| `mart_camels.fact_quarterly_banking_ratios` | Fact | PK `fact_id`, UNIQUE `(bank_sk, fiscal_year, fiscal_quarter)` | 1 ngân hàng × 1 quý tỷ số (`881` dòng) | `003_create_mart_facts.sql` |
| `mart_camels.fact_pdf_financial_notes` | Fact | PK `(bank_sk, fiscal_year, fiscal_quarter)` | 1 ngân hàng × 1 kỳ thuyết minh PDF | `005_create_pdf_notes_and_periodic_market.sql` |
| `mart_technical.fact_daily_market_ohlcv` | Fact *(giá tham chiếu)* | PK `fact_id`, UNIQUE `(bank_sk, date_sk)` | 1 ngân hàng × 1 phiên giao dịch (`71,536` dòng) | `003_create_mart_facts.sql` |

*Bảng 5.1: Cấu trúc khóa và độ mịn của 5 bảng lõi phân tích cơ bản cùng bảng giá thị trường tham chiếu trong tầng Gold.*

Nhìn vào sơ đồ quan hệ thực thể (ERD) dưới đây, bạn sẽ thấy rõ cách hai bảng Dimension làm trục neo cho toàn bộ các bảng Fact ở hai độ mịn khác nhau (**quý** vs **ngày**):

```mermaid
erDiagram
    DIM_BANK {
        int bank_sk PK
        string ticker UK
        string short_name
        string tier_group
        string listing_exchange
    }
    DIM_DATE {
        int date_sk PK
        date full_date UK
    }
    FACT_QUARTERLY_FINANCIAL_STATEMENTS {
        int fact_id PK
        int bank_sk FK
        int fiscal_year
        int fiscal_quarter
        int period_date_sk FK
        numeric total_operating_income
        numeric provision_expense
        numeric net_profit_after_tax
    }
    FACT_QUARTERLY_BANKING_RATIOS {
        int fact_id PK
        int bank_sk FK
        int fiscal_year
        int fiscal_quarter
        numeric pb_ratio
        numeric roe
        numeric npl_ratio
        numeric loan_loss_reserve_to_npls
    }
    FACT_PDF_FINANCIAL_NOTES {
        int bank_sk PK,FK
        int fiscal_year PK
        int fiscal_quarter PK
        string dq_status
        numeric group_1_bn
        numeric group_2_bn
    }
    FACT_DAILY_MARKET_OHLCV {
        int fact_id PK
        int bank_sk FK
        int date_sk FK
        numeric close_price
    }

    DIM_BANK ||--o{ FACT_QUARTERLY_FINANCIAL_STATEMENTS : "bank_sk"
    DIM_BANK ||--o{ FACT_QUARTERLY_BANKING_RATIOS : "bank_sk"
    DIM_BANK ||--o{ FACT_PDF_FINANCIAL_NOTES : "bank_sk"
    DIM_BANK ||--o{ FACT_DAILY_MARKET_OHLCV : "bank_sk"
    DIM_DATE ||--o{ FACT_DAILY_MARKET_OHLCV : "date_sk"
    DIM_DATE ||--o{ FACT_QUARTERLY_FINANCIAL_STATEMENTS : "period_date_sk"
```

Chú ý một chi tiết thực tế nhỏ nhưng đáng giá ở Bảng 5.1: `financials_quarterly.parquet` có đúng `945` dòng (`27 × 35` quý từ `2018Q1` đến `2026Q3`), trong khi `ratios_quarterly.parquet` có `881` dòng — tức thiếu `64` dòng. Đối chiếu trực tiếp hai bảng cho thấy `41` dòng thiếu nằm rải rác ở giai đoạn `2018–2020` (mỗi quý thiếu `3–6` ngân hàng ở các mã như `ABB`, `OCB`, `MSB`, `PGB`), và **riêng quý `2021Q2` bị thiếu tới `23/27` ngân hàng**. Nguyên nhân cụ thể của khoảng trống `2021Q2` chưa được ghi nhận trong repo (cần kiểm tra lại nguồn kéo tỷ số gốc), nhưng thực tế này giải thích trực tiếp vì sao chuỗi tỷ số 35 quý có điểm đứt tại `2021Q2` và vì sao ở Chương 6, khi ghép bảng BCTC với bảng tỷ số trong View `08`, ta phải dùng **`LEFT JOIN`** thay vì `INNER JOIN` để không làm mất các quý lịch sử của báo cáo tài chính.

---

## 5.3. Thực tế dữ liệu bẩn & Cách hệ thống giao tiếp trung thực với người dùng

Trong sách giáo khoa, dữ liệu lúc nào cũng sạch và đủ 100%. Ngoài đời thực khi làm việc với 27 ngân hàng Việt Nam, dữ liệu luôn có vết xước. Chất lượng của một hệ thống BI không nằm ở việc giả vờ mọi con số đều sạch bóng, mà nằm ở việc **xử lý đúng các lỗi hệ thống và giao tiếp trung thực những chỗ còn độ lệch để người đọc biết đường kiểm chứng**.

Trong dự án này, ba bài toán chất lượng dữ liệu (Data Quality) rất thực tế đã được giải quyết rõ ràng:

### Bài toán 1: Đồng bộ khóa `bank_sk` và chặn bản ghi rác

Khi gộp dữ liệu từ báo cáo tài chính, bảng tỷ số, giá thị trường và file PDF thuyết minh, rủi ro dễ gặp nhất là sai lệch định danh (ví dụ một nguồn ghi mã ngân hàng kèm ký tự trắng, hoặc chèn dòng tổng hợp thị trường không thuộc ngân hàng nào). Hệ thống chốt `master_data.dim_bank` làm nguồn chuẩn duy nhất cho 27 ngân hàng, ánh xạ mọi bảng Fact về khóa số nguyên `bank_sk`, đồng thời một số SQL Views tầng Gold (như `08` và `10`) áp điều kiện `WHERE b.bank_sk > 0` để loại khóa mặc định hay bản ghi kỹ thuật khỏi biểu đồ. Các view `01` và `02` không có điều kiện này, chúng chỉ dựa vào phép `JOIN` với `dim_bank`.

### Bài toán 2: Tách bạch dòng tiền trong kỳ (`Flow`) với số dư tích lũy (`Stock`) của dự phòng

Như ta đã chạm tới ở Chương 2, hai khoản mục mang chữ "dự phòng" dễ bị trộn lẫn nhất là **Chi phí dự phòng rủi ro tín dụng trong quý (`IS_13` — Flow)** nằm trên Báo cáo KQKD và **Quỹ dự phòng rủi ro cho vay khách hàng tích lũy (`BS_105` — Stock)** nằm trên Bảng Cân đối kế toán. Nếu sơ suất lấy `IS_13` làm tử số tính tỷ lệ bao phủ nợ xấu `LLR`, kết quả sẽ thấp hơn thực tế nhiều lần (với `CTG` kỳ `2026Q3`, chi phí dự phòng `7.78` nghìn tỷ so với quỹ dự phòng tích lũy `BS_105` khoảng `41.35` nghìn tỷ — khớp `LLR 160.40%` trên `25.78` nghìn tỷ nợ xấu); ngược lại, nếu lấy `BS_105` đem trừ vào `PPOP`, lợi nhuận trước thuế `PBT` sẽ âm nặng sai hoàn toàn bản chất. Lớp chuẩn hóa của hệ thống tách hai trường này thành hai cột tách bạch hoàn toàn trong bảng BCTC (`provision_expense` ứng với `IS_13` cho luồng `TOI → PPOP → PBT`, và `provision_for_credit_losses` — khóa COA `loan_loss_reserves` ứng với `BS_105` — cho tính toán `LLR`).

### Bài toán 3: Đối chiếu và xử lý sai lệch Thuyết minh PDF kỳ `2026Q3`

Đây là bài toán khó nhất nhưng cũng thể hiện rõ nhất triết lý **"hộp trắng"** của hệ thống. Lưu ý quan trọng về phạm vi thời gian: dữ liệu thuyết minh PDF trong `pdf_financial_notes.parquet` hiện chỉ có **1 kỳ duy nhất (`2026Q3`, 27 dòng)** — tức bảng 5 nhóm nợ là ảnh chụp cắt ngang tại `2026Q3`, không phải chuỗi biến động nhiều quý. Mỗi quý, báo cáo thuyết minh PDF của 27 ngân hàng có định dạng bảng biểu khác nhau, thậm chí có ngân hàng chỉ công bố kịp thuyết minh riêng lẻ Ngân hàng Mẹ trước bản hợp nhất, hoặc bảng bóc tách tự động có độ chênh nhỏ so với tổng dư nợ trên Bảng cân đối kế toán (`loan_diff_pct`).

Thay vì bỏ qua sai lệch hoặc xóa trắng cả ngân hàng khỏi bảng xếp hạng, hệ thống đánh giá chất lượng từng bản ghi thuyết minh theo hai lớp: trạng thái thô **`dq_status`** và trạng thái hiệu lực sau cơ chế dự phòng an toàn **`effective_dq_status`**. Kết quả thực tế trên toàn bộ 27 ngân hàng kỳ `2026Q3` trong `pdf_financial_notes.parquet` như sau:

- **21 ngân hàng** đạt chuẩn **`VERIFIED`** (`effective_period = 2026Q3`): số liệu thuyết minh khớp chuẩn đối chiếu (gồm `CTG`, `VCB`, `LPB`, `HDB`, `SHB`, `BID`, `STB`, v.v.).
- **4 ngân hàng** ở trạng thái **`WARNING`** (`MBB`, `VPB`, `ACB`, `VAB`): có sai lệch nhỏ giữa thuyết minh PDF bóc tách và số liệu tổng hợp tự động (như trường hợp `VPB` có `% NPL PDF = 3.22%` so với `NPL` tổng hợp `3.12%`). Hệ thống vẫn hiển thị để tham chiếu nhưng nhắc người dùng đối chiếu thêm.
- **1 ngân hàng** là **`TCB`** mang trạng thái **`VERIFIED_BANK_ONLY_SCOPE`**: số liệu thuyết minh `2026Q3` đã kiểm chứng chuẩn nhưng thuộc phạm vi **Ngân hàng Mẹ riêng lẻ** thay vì hợp nhất, nên phải ghi rõ phạm vi để người đọc không so nhầm quy mô.
- **1 ngân hàng** là **`OCB`**: thuyết minh gốc kỳ `2026Q3` không qua cổng kiểm tra chất lượng nên bị cách ly ở trạng thái thô **`QUARANTINED`**; thay vì hiển thị dữ liệu lỗi hoặc để trống, hệ thống áp cơ chế dự phòng an toàn (**`VERIFIED_H1_FALLBACK`**) lùi về kỳ báo cáo bán niên soát xét gần nhất là **`2026H1`**.

### Giao tiếp trung thực nhưng dễ hiểu: Bảng ánh xạ nhãn `Thuyết minh` tiếng Việt

Ở phiên bản đầu, nếu đưa thẳng các từ khóa kỹ thuật tiếng Anh như `QUARANTINED`, `WARNING` hay `VERIFIED_H1_FALLBACK` lên bảng xếp hạng, người dùng cuối rất dễ hiểu nhầm rằng ngân hàng `OCB` hay `MBB` đang gặp "sự cố tài chính" hoặc bị "cách ly" trên thị trường!

Để vừa giữ nguyên hợp đồng kỹ thuật chặt chẽ bên dưới tầng dữ liệu, vừa giao tiếp văn minh và chính xác với người đọc trên giao diện, hàm `format_pdf_note_label` trong `apps/dashboard/components/theme.py` ánh xạ toàn bộ các trạng thái kỹ thuật sang sáu nhãn tiếng Việt minh bạch:

| Trạng thái kỹ thuật (`effective_dq_status` / `dq_status`) | Nhãn tiếng Việt trên UI | Ý nghĩa nghiệp vụ & cách người đọc sử dụng |
| :--- | :--- | :--- |
| `VERIFIED` (`effective_period = '2026Q3'`) | `✓ 2026Q3` | Số liệu thuyết minh BCTC kỳ `2026Q3` khớp chuẩn đối chiếu (`21` ngân hàng). |
| `VERIFIED_BANK_ONLY_SCOPE` (`TCB`) | `✓ 2026Q3 (NH Mẹ)` | Dữ liệu đã kiểm chứng đúng theo phạm vi Ngân hàng Mẹ riêng lẻ (`1` ngân hàng). |
| `VERIFIED_H1_FALLBACK` (`OCB`, từ `QUARANTINED`) | `6T/2026 (Soát xét)` | Quý mới chưa đạt cổng kiểm tra, hệ thống tự động dùng kỳ bán niên soát xét gần nhất (`1` ngân hàng). |
| `WARNING` (`MBB`, `VPB`, `ACB`, `VAB`) | `Đang rà soát` | Có chênh lệch nhỏ giữa thuyết minh PDF và tổng hợp tự động, cần xem đối chiếu thêm (`4` ngân hàng). |
| `QUARANTINE` / `QUARANTINED` *(khi chưa có fallback)* | `Chưa có TM` | Chưa có bản thuyết minh đạt chuẩn để hiển thị trực tiếp. |
| `None` / rỗng / `HISTORICAL` *(trước 2026)* | `Kỳ lịch sử` | Các kỳ trước năm 2026 không có lớp bóc tách PDF thuyết minh chi tiết. |

*Bảng 5.2: Quy ước ánh xạ cột `Thuyết minh` từ tầng kỹ thuật lên giao diện người dùng (`theme.py`).*

---

## Thực hành đối chiếu & Cầu nối sang Chương 6

Hãy mở trang **`P1 Toàn cảnh`** trên Dashboard và kéo xuống thẻ **`Bảng xếp hạng Toàn cảnh 27 Ngân hàng (Chọn 1 dòng để phân tích chuyên sâu)`**:

1. Quan sát cột **`Thuyết minh`** của đúng bốn ngân hàng đại diện cho bốn trạng thái hiện có trong kỳ `2026Q3`:
   - **`CTG`** → hiển thị `✓ 2026Q3` (đã khớp chuẩn hợp nhất kỳ mới nhất).
   - **`TCB`** → hiển thị `✓ 2026Q3 (NH Mẹ)` (kiểm chứng theo phạm vi Ngân hàng Mẹ riêng lẻ).
   - **`OCB`** → hiển thị `6T/2026 (Soát xét)` (đã lùi an toàn về báo cáo soát xét 6 tháng đầu năm 2026).
   - **`MBB`** → hiển thị `Đang rà soát` (gợi ý người đọc kiểm tra đối chiếu thêm trên báo cáo gốc).
2. Bấm chọn dòng `OCB` hoặc `TCB` để mở sang `P6 Phân tích chuyên sâu ngân hàng`, tự kiểm tra xem giao diện thuyết minh có nêu rõ phạm vi kỳ dữ liệu hay không.

Đến đây, bạn đã nhìn thấu cách dữ liệu đi từ tầng thô qua tầng chuẩn hóa để nằm gọn gàng trong **5 bảng lõi Star Schema** ở tầng Gold. Nhưng bảng Fact tự nó mới chỉ là những kho hàng được xếp ngay ngắn trên kệ. Để biến những bảng đó thành **ma trận 4 góc phần tư Gordon**, **điểm phân vị CAMELS 0–100** (cho biểu đồ cột nhóm 2–4 ngân hàng hoặc Radar khi chọn 2 mã trên `P3`), hay **bảng dòng chảy thu nhập `TOI → PPOP → PBT`**, chúng ta cần ngôn ngữ mạnh nhất của người làm DA–BI: **SQL phân tích**.

Hãy bước sang **Chương 6** để mổ xẻ trực tiếp các câu lệnh SQL thật đang chạy ở tầng Gold của dự án.
