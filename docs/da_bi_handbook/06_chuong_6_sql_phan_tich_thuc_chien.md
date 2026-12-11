# Chương 6 · SQL Phân Tích Thực Chiến & Mổ Xẻ Các SQL Views Tầng Gold

## 6.1. Năm công cụ SQL xương sống của người làm DA–BI

Rất nhiều người mới học SQL bị choáng bởi danh sách dài hàng trăm hàm và cú pháp trong sách giáo khoa. Nhưng khi bước vào công việc phân tích dữ liệu thực tế — đặc biệt là xây dựng tầng Gold cho một hệ thống BI tài chính — bạn sẽ thấy phần lớn bài toán xoay quanh đúng **năm công cụ SQL cốt lõi**. Hiểu sâu năm công cụ này ngay trên schema `dim_bank` và `fact_quarterly_*` của dự án, bạn đủ nền tảng để đọc các view trong thư mục `sql/views/` và bắt đầu tự viết truy vấn phân tích mới.

### 1. `INNER JOIN` vs `LEFT JOIN` — Ghép bảng mà không đánh rơi dữ liệu

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **`INNER JOIN` (viết tắt là `JOIN`):** Chỉ giữ lại những dòng có khóa ghép khớp nhau ở **cả hai bảng**. Nếu một bản ghi ở bảng trái không tìm thấy dòng tương ứng ở bảng phải, nó sẽ bị loại bỏ khỏi kết quả.
> - **`LEFT JOIN`:** Giữ lại **toàn bộ** các dòng của bảng bên trái; nếu bảng bên phải có dòng khớp thì ghép dữ liệu vào, còn nếu không khớp thì điền `NULL` vào các cột của bảng bên phải.
> - Trong Star Schema, khi ghép bảng Fact với bảng Dimension bắt buộc (`dim_bank`), ta dùng `INNER JOIN` vì mọi dòng sự kiện đều phải thuộc một ngân hàng hợp lệ. Nhưng khi ghép hai bảng Fact có độ phủ quý khác nhau (ví dụ `fact_quarterly_financial_statements` có `945` dòng với `fact_quarterly_banking_ratios` có `881` dòng), bắt buộc dùng **`LEFT JOIN`** để không làm mất `64` dòng BCTC chưa có tỷ số tương ứng.

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Giả sử bạn có danh sách 27 ngân hàng (bảng trái) và danh sách điểm kiểm toán thuyết minh của 26 ngân hàng (bảng phải, thiếu 1 ngân hàng chưa nộp). Dùng `INNER JOIN` sẽ làm biến mất luôn ngân hàng thứ 27 khỏi báo cáo khiến sếp tưởng thị trường chỉ có 26 ngân hàng. Dùng `LEFT JOIN` giữ nguyên đủ 27 dòng và để trống `NULL` ở ngân hàng chưa nộp để bạn thấy rõ ai đang thiếu dữ liệu.

### 2. `CTE` (`WITH ... AS (...)`) — Tách truy vấn dài thành từng bước sạch sẽ

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **CTE (*Common Table Expression*)** dùng từ khóa `WITH` để đặt tên cho một hoặc nhiều bảng kết quả tạm thời ngay đầu câu truy vấn `SELECT`.
> - Thay vì lồng ba, bốn tầng `SELECT` trong ngoặc đơn rối mắt (*nested subqueries*), CTE cho phép viết luồng xử lý từ trên xuống dưới theo đúng trình tự tư duy phân tích: *Bước 1 lọc kỳ `2026Q3` → Bước 2 tính phân vị CAMELS → Bước 3 tính điểm tổng hợp và xếp hạng*.

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Viết truy vấn lồng nhau giống như nhét cả bài toán năm bước vào một dòng biểu thức toán học dày đặc dấu ngoặc đơn. Dùng `CTE` giống như ghi rõ từng bước `Bước 1: đặt x = ...`, `Bước 2: đặt y = ...`, rồi cuối cùng mới tính kết quả từ `x` và `y` — dễ đọc, dễ sửa và rất dễ kiểm tra lỗi từng chặng.

### 3. `GROUP BY` và `HAVING` — Gom nhóm tổng hợp theo phân khúc

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **`GROUP BY`** nén nhiều dòng chi tiết thành một dòng tổng hợp cho mỗi nhóm (ví dụ tính `AVG(roe)`, `AVG(npl_ratio)`, `COUNT(*)` cho từng nhóm quy mô `tier_group`: `STATE_BIG4`, `TIER1_PRIVATE`, `TIER2_MIDCAP`, `TIER3_SMALL`).
> - **Phân biệt `WHERE` vs `HAVING`:** `WHERE` lọc **từng dòng chi tiết trước khi gom nhóm** (ví dụ `WHERE fiscal_year = 2026 AND fiscal_quarter = 3`); `HAVING` lọc **kết quả sau khi đã gom nhóm** (ví dụ `HAVING AVG(roe) >= 0.15`).

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Nếu muốn biết trung bình `ROE` của nhóm `STATE_BIG4` (`BID`, `VCB`, `CTG`) trong kỳ `2026Q3`, bạn lọc riêng quý `2026Q3` bằng `WHERE`, rồi dùng `GROUP BY tier_group` để thu 27 dòng ngân hàng thành đúng 4 dòng đại diện cho 4 nhóm quy mô. Cách tổng hợp theo nhóm quy mô này cùng tinh thần với biểu đồ so sánh nhóm trên `P1 Toàn cảnh`, dù biểu đồ đó có thể dùng cách phân nhóm khác.

### 4. `CASE WHEN`, `NULLIF` và `COALESCE` — Bộ ba phòng thủ & phân loại nghiệp vụ

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **`CASE WHEN ... THEN ... ELSE ... END`:** Cấu trúc rẽ nhánh có điều kiện trong SQL, dùng để phân loại liên tục thành nhãn nghiệp vụ rời rạc (ví dụ gán 4 góc phần tư Gordon dựa trên ngưỡng `ROE` và `P/B`).
> - **`NULLIF(a, b)`:** Trả về `NULL` nếu `a = b`, ngược lại giữ nguyên `a`. Công dụng sống còn trong SQL tài chính là **chống lỗi chia cho `0`** (`Division by zero`): viết `r.roe / NULLIF(r.pb_ratio, 0)` sẽ trả về `NULL` an toàn thay vì làm sập cả câu truy vấn khi gặp một dòng có `pb_ratio = 0`.
> - **`COALESCE(x, 0)`:** Trả về giá trị đầu tiên không phải `NULL` trong danh sách đối số. Trong SQL, mọi phép cộng trừ với `NULL` đều ra `NULL` (`10 + NULL = NULL`); do đó các khoản thu ngoài lãi có thể vắng mặt ở một số ngân hàng hoặc một số kỳ phải bọc `COALESCE(f.net_gain_fx, 0)` để không làm hỏng phép tính tổng.

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Hãy coi `NULLIF` là cầu chì ngắt điện trước khi phép chia cho 0 làm cháy mạch cả câu truy vấn; còn `COALESCE` là thao tác điền số `0` vào các ô trống trên bảng tính Excel trước khi bấm hàm `SUM` để kết quả không bị biến thành ô rỗng.

### 5. Window Functions (`ROW_NUMBER`, `PERCENT_RANK`, `LAG`) — So sánh ngang hàng mà không mất dòng chi tiết

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - Khác với `GROUP BY` nén nhiều dòng thành 1 dòng, **Window Functions** (có mệnh đề `OVER (PARTITION BY ... ORDER BY ...)`) cho phép tính toán trên một "cửa sổ" các dòng liên quan nhưng vẫn **giữ nguyên từng dòng chi tiết** của mỗi ngân hàng:
>   - **`ROW_NUMBER()`:** Đánh số thứ tự `1, 2, 3, ...` duy nhất (ví dụ tìm kỳ báo cáo mới nhất của mỗi ngân hàng).
>   - **`PERCENT_RANK()`:** Tính thứ hạng phân vị liên tục từ `0.0` đến `1.0` theo công thức $\frac{\text{rank} - 1}{N - 1}$ — nhân với `100` ta được thang điểm `0–100` cho biểu đồ phân vị CAMELS trên `P3 So sánh` (cột nhóm cho 2–4 ngân hàng, hoặc Radar khi chọn đúng 2 ngân hàng).
>   - **`LAG(col, 1)`:** Lấy giá trị của dòng đứng trước (ví dụ lấy `npl_ratio` của quý trước để tính mức tăng/giảm nợ xấu theo quý `QoQ`, hoặc `LAG(col, 4)` để so với cùng kỳ năm trước `YoY`).

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Dùng `GROUP BY` giống như gom cả lớp 27 sinh viên lại chỉ để ghi ra một con số "điểm trung bình cả lớp". Dùng Window Function giống như vẫn giữ đủ bảng điểm 27 dòng từng sinh viên, nhưng kẻ thêm một cột bên phải ghi rõ *"bạn này đứng top bao nhiêu phần trăm trong lớp"* (`PERCENT_RANK`) hoặc *"tăng bao nhiêu điểm so với học kỳ trước"* (`LAG`).

---

## 6.2. Mổ xẻ từng khối lệnh của 3 SQL View thật tầng Gold

Trong PostgreSQL, một **View** là một câu truy vấn `SELECT` được đặt tên và lưu lại trong cơ sở dữ liệu như một "bảng ảo". Thay vì mỗi trang trên Dashboard phải tự viết lại phép nối bảng và công thức `CASE WHEN`, tầng Gold đóng gói sẵn logic chuẩn thành các SQL Views để mọi lớp tiêu thụ phía trên đọc cùng một kết quả nhất quán.

Dưới đây là toàn văn và giải phẫu chi tiết **3 SQL Views trọng tâm** trích trực tiếp từ thư mục `sql/views/` của dự án.

### View 1: Ma trận Định giá Gordon `P/B – ROE` (`01_view_gordon_pb_roe_matrix.sql`)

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

**Giải phẫu từng khối lệnh:**
1. **Phép nối lõi (`FROM ... JOIN`):** Nối `fact_quarterly_banking_ratios` (bí danh `r`) với `dim_bank` (bí danh `b`) qua khóa thay thế `bank_sk` để bổ sung ngữ cảnh `ticker`, `short_name` và `tier_group`.
2. **Hiệu suất sinh lời trên định giá (`roe_to_pb_efficiency`):** Phép chia `r.roe / NULLIF(r.pb_ratio, (0)::numeric)` đo xem cứ mỗi `1` lần giá trị sổ sách mà nhà đầu tư trả, ngân hàng tạo ra bao nhiêu phần trăm `ROE` — đồng thời dùng `NULLIF(..., 0)` ép kiểu `numeric` để bảo vệ truy vấn khỏi lỗi chia cho `0` nếu có dữ liệu định giá bằng `0`.
3. **Phân vùng 4 góc phần tư (`CASE WHEN`):** View `01` áp ngưỡng lọc chặt **`ROE >= 0.18` (18%)** và **`P/B <= 1.2`**. Với ngưỡng này ở kỳ `2026Q3`, `CTG` (`ROE 21.94%, P/B 1.19x`) rơi vào `'VÙNG KIM CƯƠNG (RẺ & TỐT)'`, `MBB` (`21.25%, 1.23x`) rơi vào `'ĐẮT XẮT RA MIẾNG (TỐT & ĐẮT)'` (chỉ nhích qua mốc `1.2x` đúng `0.03x`), còn `VCB` (`17.34%, 1.78x`) vì có `ROE` dưới `18%` sẽ bị xếp sang nhánh `ELSE` nếu chỉ nhìn máy móc theo View `01`. Repo có thêm View `10` (`sql/views/10_view_valuation_regime_matrix.sql`) dùng ngưỡng `ROE >= 15%` (trùng ngưỡng mục tiêu `CAMELS_E_ROE` trong `config/contracts/metrics_dictionary.yaml`), nên cùng một ngân hàng có thể rơi vào nhóm khác nhau tùy view; khi trích kết quả phải nêu rõ view nào đang dùng.
4. **Vì sao tồn tại cả hai cột `gordon_quadrant` và `gordon_zone` giống nhau?** Hai cột có biểu thức `CASE` giống hệt nhau. Cách làm này thường là kỹ thuật *tương thích ngược (backward compatibility)*: giữ hai tên cột để nơi gọi tên cũ lẫn tên mới đều không bị lỗi. Đây là suy luận từ cấu trúc view, không có tài liệu nào trong repo xác nhận lý do.

---

### View 2: Chuẩn hóa Trục Radar CAMELS (`02_view_camels_radar_ranking.sql`)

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

**Giải phẫu từng khối lệnh:**
1. **Vai trò lớp ngữ nghĩa (Semantic Layer):** Thay vì để tầng BI phải nhớ tên cột kỹ thuật dài dòng trong bảng vật lý (`loan_loss_reserve_to_npls`, `cost_to_income_ratio`), View `02` gắn tiền tố theo năm trụ cột **C – A – M – E – L** (trụ `S` — độ nhạy thị trường — chưa có cột riêng trong view này) (`c_car`, `a_npl`, `a_llr`, `m_cir`, `e_roe`, `e_nim`, `l_ldr`, `l_casa`). Chỉ cần liếc tên cột, bất kỳ ai cũng biết ngay chỉ số thuộc trụ cột nào của khung CAMELS.
2. **Định danh kép (tên đầy đủ và tên rút gọn):** Tương tự View `01`, mỗi chỉ số xuất hiện với cặp bí danh rõ nghĩa (`a_asset_quality_npl` và `a_npl`) giúp linh hoạt phục vụ cả lớp báo cáo hiển thị lẫn các hàm vẽ biểu đồ phân vị CAMELS (cột nhóm 2–4 NH / Radar 2 NH) trên `P3 So sánh`.
3. **Chưa chuẩn hóa thang điểm `0–100` ngay trong View này:** View `02` giữ nguyên **giá trị thực** của các chỉ số (dạng số thập phân, ví dụ `0.2194` cho `21.94%`), nên tầng phân tích có thể tính phân vị động theo đúng tập ngân hàng và kỳ báo cáo người dùng đang chọn (ví dụ so trong 27 ngân hàng hay so riêng trong nhóm `TIER1_PRIVATE`). Cách viết câu lệnh tính phân vị `0–100` bằng `PERCENT_RANK()` sẽ được trình bày ngay ở Mục 6.3.

---

### View 3: Phân rã Chất lượng Lợi nhuận (`08_view_earnings_quality_breakdown.sql`)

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

**Giải phẫu từng khối lệnh — đây là View chứa nhiều kỹ thuật DA–BI thực chiến nhất:**
1. **Tại sao `JOIN` với `dim_bank` nhưng `LEFT JOIN` với `fact_quarterly_banking_ratios`?**
   - Bảng gốc bên trái là `fact_quarterly_financial_statements` (`f` — chứa đủ `945` dòng BCTC cho 27 ngân hàng × 35 quý). Mọi dòng BCTC đều phải gắn với một ngân hàng thật trong `dim_bank` (`b`), nên ta dùng `JOIN` (`INNER JOIN`) cùng điều kiện `WHERE b.bank_sk > 0` để đảm bảo khóa hợp lệ.
   - Ngược lại, `fact_quarterly_banking_ratios` (`r`) chỉ có `881` dòng, tức thiếu `64` dòng so với bảng BCTC (các dòng thiếu tập trung ở giai đoạn `2018`–`2021` và ở một số mã như `ABB`, `OCB`, `MSB`, `PGB`). Nếu dùng `INNER JOIN` với `r`, ta sẽ **đánh rơi mất `64` dòng dữ liệu BCTC** (`NII`, `TOI`, `PBT`). Dùng `LEFT JOIN` theo bộ 3 khóa `(bank_sk, fiscal_year, fiscal_quarter)` giữ trọn đủ `945` dòng BCTC, còn những quý chưa có tỷ số thì `nim`, `cir`, `roe` chỉ hiển thị `NULL` một cách trung thực.
2. **Bảo vệ số liệu ngoài lãi bằng `COALESCE` và tính phần dư (`residual`):**
   - Các khoản như lãi ngoại hối (`net_gain_fx`), lãi chứng khoán (`net_gain_securities`) hay dự phòng (`provision_expense`) được bọc `COALESCE(..., 0)` để tránh lan truyền `NULL`.
   - Dòng `COALESCE(f.other_operating_income_residual, ((f.total_operating_income - f.net_interest_income) - f.net_fee_income))` xử lý trường hợp nguồn báo cáo không tách chi tiết phần thu nhập ngoài lãi còn lại: tự động lấy `TOI - NII - NFI` để bảo toàn cân đối cộng ngang trên biểu đồ thác nước (*waterfall*) `TOI → PBT`.
3. **Tính `PPOP` và lưu ý kiểm tra quy ước dấu trong kho dữ liệu:**
   - Biểu thức `(f.total_operating_income - f.general_and_admin_expenses) AS ppop` thể hiện công thức `PPOP = TOI - OPEX`, với giả định cột `general_and_admin_expenses` lưu độ lớn **dương**. Giả định này cần kiểm tra, vì trong `data_snapshot/financials_quarterly.parquet` cột này lưu **số âm**: `CTG` kỳ `2026Q3` có `OPEX = -7.19` nghìn tỷ và `TOI = 28.65` nghìn tỷ. Nếu bảng PostgreSQL cũng lưu âm như snapshot, biểu thức `TOI - OPEX` sẽ cho `28.65 + 7.19 = 35.84` thay vì `PPOP = 28.65 - 7.19 = 21.46` nghìn tỷ, tức là cột `ppop` của view sẽ lệch. Thói quen đúng của người làm DA là kiểm tra quy ước dấu giữa kho PostgreSQL và bản xuất Parquet trước khi tin vào một cột tính sẵn, và đối chiếu lại `ppop` với `TOI + OPEX` (khi `OPEX` âm) hoặc `TOI - ABS(OPEX)`. Nội dung này chưa được kiểm chứng trên cơ sở dữ liệu PostgreSQL thật.

---

## 6.3. Ví dụ thực chiến nâng cao: Xếp hạng phân vị `0–100` bằng `CTE + PERCENT_RANK()`

Trên trang **`P3 So sánh`**, biểu đồ **`Mỗi ngân hàng đang mạnh và yếu ở trụ cột CAMELS nào? (Phân vị 0–100)`** đặt những chỉ số có đơn vị và thang đo khác hẳn nhau — như `ROE` (`-0.76%` đến `25.96%`), `NPL` (`0.71%` đến `7.33%`), `LLR` (`25.49%` đến `243.17%`) và `CIR` (`20.71%` đến `80.51%`) — lên cùng một biểu đồ cột nhóm (2–4 ngân hàng, hoặc đồ thị mạng nhện *Radar* khi chọn đúng 2 ngân hàng) ở thang `0–100`. Làm thế nào viết đúng một câu SQL để tạo ra thang điểm chuẩn hóa đó cho toàn bộ 27 ngân hàng kỳ `2026Q3`?

Điểm mấu chốt nằm ở **chiều sắp xếp trong `ORDER BY` của `PERCENT_RANK()`**:
- Với chỉ số **càng cao càng tốt** (`ROE`, `NIM`, `LLR`, `CASA`), ta sắp xếp **`ASC`** (tăng dần) để ngân hàng cao nhất đứng cuối cửa sổ và nhận điểm `100.0`.
- Với chỉ số **càng thấp càng tốt** (`NPL`, `CIR`), ta sắp xếp **`DESC`** (giảm dần) để ngân hàng có nợ xấu thấp nhất hoặc chi phí gọn nhất đứng cuối cửa sổ và nhận điểm `100.0`.

```sql
WITH q3_2026 AS (
    SELECT
        b.ticker,
        b.short_name,
        b.tier_group,
        r.pb_ratio,
        r.roe,
        r.net_interest_margin AS nim,
        r.cost_to_income_ratio AS cir,
        r.npl_ratio AS npl,
        r.loan_loss_reserve_to_npls AS llr,
        r.casa_ratio AS casa
    FROM mart_camels.fact_quarterly_banking_ratios r
    JOIN master_data.dim_bank b
        ON r.bank_sk = b.bank_sk
    WHERE b.bank_sk > 0
      AND r.fiscal_year = 2026
      AND r.fiscal_quarter = 3
),
scored AS (
    SELECT
        ticker,
        tier_group,
        pb_ratio,
        -- Chiều càng CAO càng tốt -> ORDER BY ASC
        ROUND((PERCENT_RANK() OVER (ORDER BY roe ASC)  * 100)::numeric, 1) AS pct_roe,
        ROUND((PERCENT_RANK() OVER (ORDER BY nim ASC)  * 100)::numeric, 1) AS pct_nim,
        ROUND((PERCENT_RANK() OVER (ORDER BY llr ASC)  * 100)::numeric, 1) AS pct_llr,
        ROUND((PERCENT_RANK() OVER (ORDER BY casa ASC) * 100)::numeric, 1) AS pct_casa,
        -- Chiều càng THẤP càng tốt -> ORDER BY DESC
        ROUND((PERCENT_RANK() OVER (ORDER BY npl DESC) * 100)::numeric, 1) AS pct_npl,
        ROUND((PERCENT_RANK() OVER (ORDER BY cir DESC) * 100)::numeric, 1) AS pct_cir
    FROM q3_2026
)
SELECT
    ticker,
    tier_group,
    pb_ratio,
    pct_roe,
    pct_nim,
    pct_cir,
    pct_npl,
    pct_llr,
    pct_casa,
    ROUND(((pct_roe + pct_nim + pct_cir + pct_npl + pct_llr + pct_casa) / 6.0), 1) AS avg_camels_pct
FROM scored
ORDER BY avg_camels_pct DESC;
```

**Đọc kết quả đối chiếu trực tiếp trên số liệu thật `2026Q3` (27 ngân hàng, mẫu số `N - 1 = 26`):**
- Ở trụ an toàn **`NPL`** (`ORDER BY npl DESC`): `VCB` có `NPL = 0.71%` thấp nhất toàn ngành đạt **`100.0`** điểm; `CTG` (`1.20%`, chỉ sau `VCB`, `ACB`, `BAB`) đạt `23 / 26 =` **`88.5`** điểm; trong khi `STB` (`7.33%` cao nhất ngành) nhận **`0.0`** điểm.
- Ở trụ dự phòng **`LLR`** (`ORDER BY llr ASC`): `VCB` (`243.17%`) đứng đỉnh **`100.0`** điểm; `CTG` (`160.40%`, thứ hai toàn ngành) đạt `25 / 26 =` **`96.2`** điểm; `MBB` (`84.67%`) đạt `20 / 26 =` **`76.9`** điểm.
- Ở trụ nguồn vốn **`CASA`** (`ORDER BY casa ASC`): `MBB` (`34.24%`) đứng đầu **`100.0`** điểm, `VCB` (`33.07%`) đạt **`96.2`** điểm, `TCB` (`32.53%`) đạt **`92.3`** điểm, `CTG` (`23.38%`) đạt **`88.5`** điểm.
- Ở trụ sinh lời **`ROE`** (`ORDER BY roe ASC`) và vận hành **`CIR`** (`ORDER BY cir DESC`): `CTG` đạt **`88.5`** điểm ở cả `ROE` (`21.94%`) lẫn `CIR` (`25.08%`), còn `MBB` đạt **`80.8`** điểm ở cả `ROE` (`21.25%`) lẫn `CIR` (`26.17%`).

Một câu truy vấn CTE duy nhất đã đặt sáu chỉ số có thang đo khác nhau của 27 ngân hàng lên cùng thang `0–100`. Lưu ý đây là thứ hạng tương đối trong 27 mã, không phải thước đo tuyệt đối: điểm `100.0` chỉ có nghĩa là đứng đầu nhóm. Câu lệnh cũng giả định các cột không có `NULL` (đúng với `2026Q3`); `PERCENT_RANK()` xếp `NULL` ở cuối khi `ASC`, nên nếu có `NULL` cần lọc trước.

---

## Thực hành tự viết SQL (Kèm đáp án chuẩn) & Cầu nối sang Chương 7

### Đề bài thực hành từ trang trắng

Hãy gấp phần đáp án bên dưới lại và tự viết một câu truy vấn PostgreSQL chạy trên bảng `mart_camels.fact_quarterly_banking_ratios` nối với `master_data.dim_bank` để trả lời câu hỏi nghiệp vụ sau:

> *Trong kỳ `2026Q3`, hãy liệt kê toàn bộ các ngân hàng đạt đồng thời ba điều kiện: **`ROE >= 15%`**, **`NPL <= 2%`**, và **`LLR >= 80%`**. Hiển thị các cột `ticker`, `short_name`, `tier_group`, `pb_ratio`, `roe`, `npl_ratio`, `loan_loss_reserve_to_npls`, `casa_ratio` và sắp xếp theo **`pb_ratio` tăng dần** (từ định giá thấp lên cao).*

*(Gợi ý nhỏ trước khi xem đáp án: nhớ rằng các tỷ lệ phần trăm trong PostgreSQL được lưu ở dạng số thập phân, ví dụ `15%` là `0.15`, `2%` là `0.02`, `80%` là `0.80`.)*

### Đáp án chuẩn

```sql
SELECT
    b.ticker,
    b.short_name,
    b.tier_group,
    r.pb_ratio,
    r.roe,
    r.npl_ratio,
    r.loan_loss_reserve_to_npls AS llr,
    r.casa_ratio AS casa
FROM mart_camels.fact_quarterly_banking_ratios r
JOIN master_data.dim_bank b
    ON r.bank_sk = b.bank_sk
WHERE b.bank_sk > 0
  AND r.fiscal_year = 2026
  AND r.fiscal_quarter = 3
  AND r.roe >= 0.15
  AND r.npl_ratio <= 0.02
  AND r.loan_loss_reserve_to_npls >= 0.80
ORDER BY r.pb_ratio ASC;
```

**Kết quả đối chiếu trên số liệu thật `2026Q3`:** Từ 27 ngân hàng, câu truy vấn trên rút gọn xuống đúng **7 ngân hàng** đạt cả ba tiêu chuẩn, xếp theo `P/B` tăng dần:

| Thứ tự | Mã | Nhóm quy mô | `P/B` | `ROE` | `NPL` | `LLR` | `CASA` |
| :---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| 1 | `KLB` | `TIER3_SMALL` | 0.79x | 22.04% | 1.98% | 80.90% | 5.98% |
| 2 | `ABB` | `TIER3_SMALL` | 1.11x | 21.76% | 1.42% | 86.77% | 8.84% |
| 3 | `ACB` | `TIER1_PRIVATE` | 1.14x | 16.23% | 1.19% | 90.94% | 19.94% |
| 4 | `CTG` | `STATE_BIG4` | 1.19x | 21.94% | 1.20% | 160.40% | 23.38% |
| 5 | `TCB` | `TIER1_PRIVATE` | 1.22x | 15.22% | 1.27% | 107.10% | 32.53% |
| 6 | `MBB` | `TIER1_PRIVATE` | 1.23x | 21.25% | 1.67% | 84.67% | 34.24% |
| 7 | `VCB` | `STATE_BIG4` | 1.78x | 17.34% | 0.71% | 243.17% | 33.07% |

Hãy quan sát bảng kết quả 7 dòng vừa lọc ra: hai mã đứng đầu về `P/B` thấp nhất là `KLB` (`0.79x`) và `ABB` (`1.11x`), nhưng khi nhìn thêm cột `CASA`, cả hai chỉ đạt `5.98%` và `8.84%` (và `KLB` có `CIR` tới `51.55%`), khác hẳn nhóm năm ngân hàng lớn phía dưới (`ACB`, `CTG`, `TCB`, `MBB`, `VCB`) vốn đều có `CASA` quanh `20%–34%`. Bảng này chỉ là kết quả lọc theo ba ngưỡng, dùng để học cách đọc dữ liệu, không phải khuyến nghị giao dịch cổ phiếu.

Nhưng nếu bạn đưa bảng 7 dòng hay 27 dòng toàn chữ số như thế này cho một người không biết SQL, họ sẽ phải căng mắt dò từng cột mới thấy được bức tranh phân hóa. Làm thế nào chuyển hóa các SQL Views tầng Gold thành một hệ thống trực quan hóa **nhìn 10 giây là hiểu ngay câu chuyện**, không bị rối mắt, và dẫn dắt người dùng đi trọn phễu quyết định?

Đó chính là trọng tâm của Phần IV, mở đầu bằng **Chương 7: Tư duy Thiết kế Dashboard BI & Kiến trúc Phễu 4 Bước**.
