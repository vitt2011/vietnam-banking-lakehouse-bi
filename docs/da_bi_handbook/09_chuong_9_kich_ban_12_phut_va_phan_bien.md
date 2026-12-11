# Chương 9 · Khoanh Phạm Vi, Kịch Bản 12 Phút & 20 Câu Hỏi Phản Biện

## 9.1. Khoanh vùng bảo vệ Đồ án II: Phân biệt 4 vai trò & phạm vi làm chủ DA–BI

Một trong những nguyên nhân lớn nhất khiến sinh viên bị hội đồng hỏi khó trong buổi bảo vệ không phải vì sản phẩm làm ít, mà ngược lại: **vì sản phẩm quá nhiều thành phần kỹ thuật nhưng sinh viên không khoanh rõ đâu là phần mình làm chủ cốt lõi**.

Một hệ thống phân tích dữ liệu tài chính hoàn chỉnh trong doanh nghiệp thực tế thường cần tới bốn vai trò nghề nghiệp riêng biệt:

| Vai trò nghề nghiệp | Nhiệm vụ chính trong hệ thống | Trong Đồ án II này nằm ở đâu? | Mức độ làm chủ khi bảo vệ |
| :--- | :--- | :--- | :--- |
| **Data Engineer (DE)** | Xây crawler kéo dữ liệu tự động, lập lịch chạy ngầm, quản trị kho lưu trữ 3 tầng Bronze–Silver–Gold. | `src/stock_analysis/`, `scripts/03_run_pipeline.py`, `scripts/run_scheduled_job.py`, `scripts/build_cloud_snapshot.py`. | **Hiểu ở mức tư duy thiết kế (*Why*):** biết vì sao tách 3 tầng, vì sao xuất 16 file Parquet snapshot; không nhận làm chuyên sâu hạ tầng crawler. |
| **Data Analyst / BI (DA–BI)** | Định nghĩa bài toán nghiệp vụ, chuẩn hóa bộ chỉ số, thiết kế Star Schema tầng Gold, viết SQL Views phân tích, quản trị chất lượng dữ liệu hiển thị và thiết kế Dashboard ra quyết định. | `config/contracts/metrics_dictionary.yaml`, `config/business_reference/coa_mapping.yaml`, `sql/migrations/`, 4 SQL Views (`01`, `02`, `08`, `10`), **5 trang Dashboard (`4` trang lõi `P1, P2, P3, P6` + `1` trang bổ trợ `P4` gộp `P0`)** & Case Study `2026Q3`. | **TRỌNG TÂM LÀM CHỦ 100%:** giải thích sâu nghiệp vụ, tự viết/đọc SQL, vận hành thành thạo 5 trang (19 thẻ) và trả lời trọn vẹn câu hỏi phân tích. |
| **Data Scientist / Quant (DS)** | Kiểm định thống kê, hồi quy chuỗi thời gian, backtest chiến lược định lượng. | Thư mục `src/stock_analysis/quant_service/` và trang `P5` *(đã tách khỏi điều hướng chính của Dashboard)*. | **Ngoài phạm vi bảo vệ chính:** giữ mã nguồn trong repo và ghi nhận ở *Hướng phát triển*. |
| **Web / Frontend Dev** | Xây dựng ứng dụng web thương mại, tối ưu CSS/JS phức tạp, phân quyền người dùng đa phiên. | Giao diện Streamlit (`apps/dashboard/`) + trang bổ trợ `P4 Bối cảnh Thị trường & Thông tin` (gộp `P0`). | **Dùng Streamlit như phương tiện đóng gói BI:** tập trung vào tư duy trực quan hóa và UX giảm tải nhận thức (`💡 Chi tiết`, cross-filtering), không định vị là đồ án lập trình web thuần túy. |

*Bảng 9.1: Phân định ranh giới bốn vai trò và khoanh vùng bảo vệ DA–BI cho Đồ án II.*

**Nguyên tắc vàng khi đứng trước hội đồng:** Chủ động rào phạm vi ngay từ Slide 1 và Slide 3 bằng giọng tự tin, trung thực — *"Trong Đồ án II, em định vị theo mũi nhọn **Data Analyst – Business Intelligence (DA–BI)**: thiết kế luồng dữ liệu 3 tầng ở mức tư duy, và tập trung làm chủ trực tiếp tầng Gold (Star Schema, SQL Views), hệ thống chỉ số CAMELS (tự xây dựng tham chiếu) và Dashboard 5 trang (19 thẻ) gồm 4 trang lõi `P1 → P2 → P3 → P6` cùng trang bổ trợ thị trường `P4`. Phần `P5 Quant` và phần lập lịch thu thập dữ liệu được đưa về hướng mở rộng và đầu vào hạ tầng."* Cách đặt vấn đề này vừa chứng minh tư duy hệ thống, vừa kéo hầu hết câu hỏi phản biện về đúng sân nhà bạn chuẩn bị kỹ nhất.

---

## 9.2. Kịch bản chi tiết trọn bộ 12 Slide (Tổng thời lượng: 12.5 phút)

Khung thời gian bảo vệ chuẩn là **10–15 phút**. Kịch bản 12 slide dưới đây được chia nhịp chính xác ở mốc **12.5 phút** (dư 2.5 phút dự phòng cho thao tác chuyển màn hình hoặc hội đồng ngắt lời hỏi ngắn), lấy **Case Study `2026Q3`** làm sợi chỉ đỏ xuyên suốt.

| Cụm nội dung | Slide | Thời lượng | Mục tiêu chiến lược |
| :--- | :---: | :---: | :--- |
| Mở đầu & Bài toán thực tế | Slide 1 – 2 | `2.0 phút` | Gây chú ý ngay bằng nghịch lý `VPB – VCB` và 3 khoảng trống thị trường. |
| Kiến trúc, Dữ liệu & SQL tầng Gold | Slide 3 – 5 | `3.0 phút` | Chứng minh nền tảng kỹ thuật sạch, minh bạch và khoanh rõ vai trò DA–BI. |
| Thiết kế BI & Demo Case Study 4 bước | Slide 6 – 10 | `5.0 phút` | Phần chính của buổi bảo vệ: dẫn câu chuyện `P1 → P2 → P3 → P6` bằng số thật `2026Q3`. |
| Phương pháp AI Human-in-the-Loop & Kết | Slide 11 – 12 | `2.0–2.5 phút` | Chủ động giải trình cách kiểm soát AI bằng 4 lỗi Manual QA thực tế & 38 tests tự động trước khi hội đồng hỏi xoáy. |

---

### Slide 1 · Trang bìa & Định vị Phạm vi Đồ án II *(0.5 phút)*
- **Nội dung trên Slide:**
  - Tên đề tài: *Xây dựng hệ thống phân tích dữ liệu và báo cáo thông minh (BI) cho nhóm cổ phiếu ngành Ngân hàng Việt Nam*.
  - Định vị chuyên môn: **Data Analyst – Business Intelligence (DA–BI)**.
  - Trọng tâm bảo vệ: Tầng Gold (`Star Schema` + `4 SQL Views`), Bộ chỉ số `CAMELS` + `P/B–ROE` (OLS), và Dashboard **5 trang – 19 thẻ** (`4` trang lõi `P1 → P2 → P3 → P6` + `1` trang bổ trợ thị trường `P4`).
- **Lời thoại tự nhiên:** *"Kính chào quý thầy cô trong hội đồng. Hôm nay em xin trình bày Đồ án II với đề tài Xây dựng hệ thống phân tích dữ liệu và báo cáo thông minh (BI) cho nhóm cổ phiếu ngành Ngân hàng Việt Nam, bao phủ 27 ngân hàng niêm yết trên chuỗi 35 quý từ 2018Q1 đến 2026Q3. Trong buổi bảo vệ 12 phút này, em định vị theo mũi nhọn DA–BI, tập trung vào bốn trục chính: bài toán thực tế, mô hình dữ liệu và SQL tầng Gold, hệ thống Dashboard 5 trang (với 4 trang lõi dẫn dắt phân tích kỳ 2026Q3), và quy trình kiểm chứng chất lượng trong phát triển có hỗ trợ của AI."*
- **Điểm hội đồng chấm:** Tác phong bình tĩnh, khoanh phạm vi rõ ràng ngay từ 30 giây đầu.
- **Kế hoạch B:** Nếu máy chiếu hiển thị lệch tỷ lệ, giữ bình tĩnh trình bày trực tiếp mở bài trong lúc chỉnh chế độ hiển thị, không đọc từng chữ trên bìa.

---

### Slide 2 · Bài toán Thực tế 4 Tầng & Khoảng trống Thị trường *(1.5 phút)*
- **Nội dung trên Slide:**
  - **Tầng 1 (Nghịch lý thật `2026Q3`):** `VPB` có `NIM 5.09%` cao nhất ngành nhưng `P/B = 1.17x`, trong khi `VCB` có `NIM 2.90%` nhưng `P/B = 1.78x`.
  - **Tầng 2 (Câu hỏi quyết định):** Làm sao phân biệt ngân hàng cân bằng bền vững (`CTG`, `MBB`) với bẫy giá trị hay mô hình lãi cao đánh đổi bằng nợ xấu (`NPL 3.12%`, `LLR 53.99%`)?
  - **Tầng 3 (Đặt lên bàn cân thị trường):** `CafeF` / `FireAnt` / `Vietstock` / `SSI iBoard` (nhanh, một số có sẵn screener/so sánh cơ bản nhưng thiếu luồng chuyên sâu ngân hàng kèm đối soát thuyết minh PDF) · `vnstock` (mạnh nhưng đòi hỏi viết code) · `FiinPro` / `WiChart` (sâu nhưng phí tổ chức cao).
  - **Tầng 4 (3 khoảng trống giải quyết + Trung lập):** (1) Chống thiên lệch chỉ số đơn lẻ; (2) Minh bạch "hộp trắng" (`💡 Chi tiết` + nhãn `Thuyết minh`); (3) Khép kín phễu Top-Down miễn phí tự chủ. Cam kết trung lập nghiệp vụ (không tư vấn giao dịch).
- **Lời thoại tự nhiên:** *"Để lý giải vì sao dự án này cần thiết, em xin bắt đầu từ một nghịch lý thật trong số liệu 2026Q3: VPBank có biên lãi thuần 5.09% cao nhất toàn ngành, nhưng thị trường chỉ trả P/B 1.17 lần; trong khi Vietcombank biên lãi chỉ 2.90% lại được trả tới 1.78 lần. Câu trả lời chỉ lộ ra khi ta mở đồng thời nợ xấu, bao phủ dự phòng và thuyết minh BCTC. Trên thị trường hiện không thiếu công cụ: CafeF hay FireAnt rất nhanh để tra cứu lẻ, vnstock mạnh cho người biết lập trình, còn FiinPro hay WiChart rất sâu nhưng chi phí tổ chức cao. Dashboard này đi thẳng vào ba khoảng trống cho người tự học và nhà đầu tư cá nhân: ghép liền mạch định giá – sinh lời – rủi ro, minh bạch công thức và trạng thái thuyết minh kiểu hộp trắng, và khép kín phễu phân tích 4 bước trên nguyên tắc trung lập hoàn toàn."*
- **Điểm hội đồng chấm:** Không chê bai vô lý đối thủ, đặt bài toán sắc từ dữ liệu thật `2026Q3`.
- **Kế hoạch B:** Giữ bảng so sánh 4 dòng thật gọn trên slide; nếu thấy thiếu thời gian, chỉ nêu đúng nghịch lý `VPB – VCB` và 3 khoảng trống cốt lõi.

---

### Slide 3 · Kiến trúc Dữ liệu 3 Tầng Bronze – Silver – Gold (Mức *Why*) *(1.0 phút)*
- **Nội dung trên Slide:**
  - Sơ đồ luồng 3 tầng: **Bronze** (lưu thô nguyên bản bất biến để đối chiếu) → **Silver** (chuẩn hóa `coa_mapping.yaml`, đồng bộ `bank_sk`, kiểm định/quarantine) → **Gold** (Star Schema + SQL Views + **16 file Parquet Snapshot** `data_snapshot/`).
  - Hai chế độ vận hành song song: PostgreSQL 16 cục bộ & Parquet Snapshot gọn nhẹ.
  - Khung ranh giới DA–BI: Thiết kế luồng 3 tầng ở mức *Why* và làm chủ trực tiếp tầng **Gold + BI**.
- **Lời thoại tự nhiên:** *"Để những con số như NPL hay ROE trên màn hình không bị gãy khi nguồn dữ liệu thay đổi, hệ thống tách thành ba tầng Bronze – Silver – Gold. Bronze giữ nguyên bản thô để luôn truy vết ngược được; Silver chuẩn hóa tên khoản mục theo chuẩn Thông tư 49 qua file `coa_mapping.yaml` và lọc bản ghi lệch; còn Gold tổ chức thành Star Schema và các SQL Views phục vụ phân tích. Ngoài PostgreSQL 16 cục bộ, tầng Gold còn xuất ra 16 file Parquet snapshot để Dashboard chạy độc lập, ổn định khi demo hay triển khai đám mây. Em xin nói rõ ranh giới: em thiết kế tư duy 3 tầng và trực tiếp làm chủ tầng Gold cùng lớp BI, còn các script thu thập tự động đóng vai trò đầu vào."*
- **Điểm hội đồng chấm:** Hiểu bản chất kiến trúc (*Why*) thay vì đọc thuộc khái niệm, ranh giới vai trò trung thực.
- **Kế hoạch B:** Chỉ vào đúng 3 hộp Bronze – Silver – Gold trên sơ đồ, không sa đà vào chi tiết thư viện crawler.

---

### Slide 4 · Star Schema 5 Bảng Lõi & Quản trị Dữ liệu Thật `2026Q3` *(1.0 phút)*
- **Nội dung trên Slide:**
  - Sơ đồ ERD 5 bảng lõi phân tích cơ bản *(trong tổng số `21` bảng PostgreSQL ở 9 schemas)*: `dim_bank` (`27` dòng), `dim_date`, `fact_quarterly_financial_statements` (`945` dòng = `27 × 35` quý), `fact_quarterly_banking_ratios` (`881` dòng — lưu ý thiếu `23/27` mã tại `2021Q2`), `fact_pdf_financial_notes` (`27` dòng kỳ `2026Q3`) + bảng giá `fact_daily_market_ohlcv` (`71,536` dòng — minh họa ranh giới **Granularity ngày vs quý**).
  - 3 bài toán dữ liệu bẩn đã xử lý: đồng bộ `bank_sk`, tách Flow (`IS_13`) vs Stock (`BS_105`), và minh bạch trạng thái thuyết minh `2026Q3`: `21` mã `✓ 2026Q3`, `1` mã `✓ 2026Q3 (NH Mẹ)` (`TCB`), `1` mã `6T/2026 (Soát xét)` (`OCB`), `4` mã `Đang rà soát` (`MBB`, `VPB`, `ACB`, `VAB`).
- **Lời thoại tự nhiên:** *"Ở tầng Gold, dữ liệu tổ chức theo Star Schema xoay quanh 5 bảng lõi. Điểm kỹ thuật em đặc biệt giữ chặt là độ mịn Granularity: tuyệt đối không nối thẳng bảng giá 71 nghìn dòng theo ngày với bảng BCTC 945 dòng theo quý để tránh nhân bản số liệu. Ở lớp chất lượng dữ liệu, ngoài việc tách rạch ròi chi phí dự phòng trong kỳ và số dư dự phòng tích lũy, hệ thống còn minh bạch tình trạng thuyết minh PDF kỳ 2026Q3 bằng bốn nhãn tiếng Việt rõ nghĩa: 21 ngân hàng khớp chuẩn, TCB ghi rõ phạm vi Ngân hàng Mẹ, OCB tự động lùi an toàn về báo cáo soát xét 6 tháng đầu năm, và 4 ngân hàng có độ chênh nhỏ được gắn nhãn Đang rà soát thay vì che giấu."*
- **Điểm hội đồng chấm:** Nắm vững Star Schema, Granularity và chứng minh đã chạm tay vào dữ liệu thật chứ không dùng dữ liệu giả định.
- **Kế hoạch B:** Nếu hội đồng hỏi sâu về `881` vs `945` dòng, dẫn ngay sang Slide 5 về `LEFT JOIN` trong View `08`.

---

### Slide 5 · Hệ Thước Đo Nghiệp Vụ & SQL Tầng Gold *(1.0 phút)*
- **Nội dung trên Slide:**
  - Bộ chỉ số chuẩn hóa trong `metrics_dictionary.yaml`: 7 chỉ số CAMELS (`CAR`, `NPL`, `LLR`, `CIR`, `NIM TTM`, `ROAE TTM` mẫu số 4 quý, `CASA`) + Mô hình Gordon $\text{P/B}_{\text{hợp lý}} = \frac{\text{ROE} - g}{k_e - g}$.
  - 3 điểm nhấn kỹ thuật từ 4 SQL Views tầng Gold (`01`, `02`, `08`, `10`):
    - `NULLIF(r.pb_ratio, 0)` chống chia 0 & `CASE WHEN` 4 góc phần tư (`01`, `10`).
    - `LEFT JOIN` giữa BCTC (`945` dòng) và Tỷ số (`881` dòng) + `COALESCE` bảo toàn công thức `TOI → PPOP → PBT` (`08`).
    - `PERCENT_RANK()` phân biệt chiều `ASC` (`ROE`, `LLR`, `CASA`) vs `DESC` (`NPL`, `CIR`) để chuẩn hóa phân vị CAMELS `0–100` trên `P3` (cột nhóm 2–4 NH / Radar 2 NH).
- **Lời thoại tự nhiên:** *"Toàn bộ 7 chỉ số CAMELS và công thức định giá Gordon đều được khóa chuẩn trong file `metrics_dictionary.yaml` rồi đóng gói xuống 4 SQL Views tầng Gold. Ví dụ trong View 01 em dùng `NULLIF` chống lỗi chia 0 cho hệ số định giá; trong View 08 em dùng `LEFT JOIN` thay vì `INNER JOIN` để giữ trọn 945 dòng báo cáo tài chính ngay cả ở những quý đầu chưa đủ cửa sổ 4 quý tính tỷ số trượt; và cho biểu đồ phân vị CAMELS trên trang P3 — hiển thị cột nhóm cho 2 đến 4 ngân hàng hoặc Radar khi so 2 ngân hàng — ta dùng Window Function `PERCENT_RANK` đảo chiều sắp xếp giữa chỉ số càng cao càng tốt với càng thấp càng tốt để đưa mọi trụ cột về cùng thang 0–100."*
- **Điểm hội đồng chấm:** Chứng minh làm chủ cả nghiệp vụ ngân hàng lẫn SQL phân tích thực chiến.
- **Kế hoạch B:** Chuẩn bị sẵn ảnh chụp đoạn SQL gọn của View `01` và View `08` ngay trên slide để chỉ tay giải thích không cần mở IDE.

---

### Slide 6 · Tư Duy Thiết Kế Dashboard & Phễu Top-Down 4 Bước *(0.5 phút)*
- **Nội dung trên Slide:**
  - Sơ đồ **5 trang Dashboard (19 thẻ)**: **4 trang lõi (`14` thẻ)** `P1 Tổng quan` (`4` thẻ · 27 mã) → `P2 Sàng lọc` (`3` thẻ · OLS + 2 preset) → `P3 So sánh` (`4` thẻ · 3–4 mã) → `P6 Phân tích chuyên sâu ngân hàng` (`3` thẻ · 1 mã), cùng **1 trang bổ trợ `P4 Bối cảnh Thị trường & Thông tin` (`5` thẻ)**.
  - 3 nguyên tắc UX: tiêu đề dạng câu hỏi nghiệp vụ, nút `💡 Chi tiết` Popover 2 tab (đọc 10 giây + công thức KaTeX), chọn dòng đồng bộ từ `P1` sang `P6`.
- **Lời thoại tự nhiên:** *"Thay vì nhồi gần hai chục biểu đồ lên một màn hình gây rối mắt, em tách Dashboard thành 5 trang: 4 trang lõi đi theo phễu từ rộng đến sâu — nhìn toàn ngành ở P1, sàng lọc bẫy ở P2, đối đầu trực diện ở P3 và kiểm chứng tận gốc ở P6 — cộng thêm 1 trang bổ trợ P4 để theo dõi bối cảnh giá, vĩ mô và tin tức. Mọi biểu đồ đều mang tiêu đề câu hỏi nghiệp vụ và có nút Chi tiết hai tab để người mới biết cách đọc trong 10 giây, còn người có chuyên môn kiểm tra được ngay công thức gốc. Ngay sau đây em xin chạy trực tiếp một Case Study kỳ 2026Q3 xuyên suốt bốn trang lõi này."*
- **Điểm hội đồng chấm:** Có tư duy thiết kế BI lấy người dùng làm trung tâm, không vẽ biểu đồ tự phát.
- **Kế hoạch B:** Kiểm tra tab trình duyệt Dashboard đã mở sẵn ở chế độ toàn màn hình trước khi bấm chuyển sang Slide 7.

---

### Slide 7 · Demo Case Study `2026Q3` — Bước 1 (`P1 Toàn cảnh`) *(1.5 phút)*
- **Nội dung trên Slide / Màn hình Live:**
  - Mở `P1 Toàn cảnh` (kỳ `2026Q3`, 27 ngân hàng).
  - Chỉ vào thẻ `Ngân hàng nào vừa sinh lời dày vừa an toàn (hoặc vận hành gọn nhất)?` và `Bảng xếp hạng Toàn cảnh 27 Ngân hàng (Chọn 1 dòng để phân tích chuyên sâu)`.
  - Điểm nhấn: phát hiện sớm vùng cảnh báo rủi ro (`VPB` `NIM 5.09%` nhưng `NPL 3.12%`, `LLR 53.99%`; `STB` `NPL 7.33%`, `P/B 2.03x`; `SGB` `ROE -0.76%`, `CIR 75.28%`).
- **Lời thoại tự nhiên:** *"Bắt đầu với câu hỏi: trong 2026Q3, những ngân hàng nào vừa cân bằng giữa sinh lời và bộ đệm rủi ro, vừa có mức P/B hợp lý? Trên trang P1 Toàn cảnh, nhìn ngay vào biểu đồ đánh đổi sinh lời – an toàn và bảng xếp hạng 27 ngân hàng, ta tách được ngay các vùng cần cảnh giác: VPB biên lãi dày nhất ngành 5.09% nhưng nợ xấu 3.12% và bao phủ mới 53.99%; STB nợ xấu lên tới 7.33% trong khi P/B vẫn trên 2 lần; còn SGB ghi nhận ROE âm 0.76% do chi phí chiếm 75% thu nhập. Vậy nếu áp bộ lọc an toàn và định giá lên 27 mã này, ai sẽ đi tiếp? Ta sang trang P2."*
- **Điểm hội đồng chấm:** Thao tác mượt, đọc thẳng insight từ biểu đồ thay vì đọc từng ô số.
- **Kế hoạch B:** Chèn sẵn ảnh chụp màn hình sắc nét của `P1 Toàn cảnh` (có khoanh khung đỏ `VPB`, `STB`, `SGB`) trên Slide 7 để chuyển sang nói ngay nếu mất mạng hoặc lỗi trình duyệt.

---

### Slide 8 · Demo Case Study `2026Q3` — Bước 2 (`P2 Sàng lọc`) *(1.5 phút)*
- **Nội dung trên Slide / Màn hình Live:**
  - Mở `P2 Sàng lọc`: Ma trận `P/B vs ROE` + chọn bộ lọc `Rẻ & An toàn` (`value_safe`) + thử máy tính Gordon (`MBB`, kéo $k_e$ từ `13%` lên `15%`).
  - Điểm nhấn: loại bẫy `VPB` (chỉ đạt `4/8` trên `apps/dashboard/services/rule_pass_engine.py`: trượt `OLS residual`, `NPL/nhóm 2`, `LLR`, `LDR`; riêng `CASA 13.61%` cũng dưới sàn `20%` dù cổng kép `NIM OR CASA` qua nhờ `NIM 5.09%`); rút về 2 ứng viên cân bằng nổi bật **`CTG`** (`P/B 1.19x, ROE 21.94%`) và **`MBB`** (`P/B 1.23x, ROE 21.25%`), ghép thêm chuẩn phòng thủ **`VCB`** (`P/B 1.78x, NPL 0.71%, LLR 243.17%`).
- **Lời thoại tự nhiên:** *"Trên P2 Sàng lọc, chỉ nhìn riêng ma trận P/B – ROE thì VPB trông vẫn ở vùng giá thấp 1.17 lần. Nhưng ngay khi bật bộ lọc Rẻ & An toàn, VPB lập tức lộ rủi ro khi chỉ đạt 4/8 tiêu chí: trượt OLS residual, nợ xấu 3.12% kèm nợ nhóm 2 3.68%, bao phủ dự phòng 53.99% và LDR 152.85% (riêng CASA 13.61% cũng thấp hơn mốc 20%, chỉ qua cổng kép NIM hoặc CASA nhờ NIM 5.09%). Ngược lại, hai cái tên nổi lên rõ nhất về độ cân bằng là CTG ở P/B 1.19 lần với ROE 21.94%, và MBB ở P/B 1.23 lần với ROE 21.25%. Em cũng thử bấm nút Chi tiết để thầy cô thấy công thức Gordon tích hợp sẵn, và khi kéo chi phí vốn Ke trên máy tính Gordon của MBB từ 13% lên 15%, mức P/B hợp lý hạ từ 2.18 về 1.69 lần — cho thấy độ nhạy của mô hình. Tiếp theo, em đưa CTG, MBB cùng chuẩn phòng thủ VCB sang P3 để đối đầu trực diện."*
- **Điểm hội đồng chấm:** Thấy rõ giá trị thực chiến của bộ lọc đa tiêu chí và tính tương tác của máy tính Gordon + nút `💡 Chi tiết`.
- **Kế hoạch B:** Chuẩn bị ảnh chụp ma trận `P/B vs ROE` kèm bảng kết quả bộ lọc `Rẻ & An toàn` và 3 mốc Gordon (`2.18x / 1.91x / 1.69x`) ngay trên Slide 8.

---

### Slide 9 · Demo Case Study `2026Q3` — Bước 3 (`P3 So sánh`) *(1.0 phút)*
- **Nội dung trên Slide / Màn hình Live:**
  - Mở `P3 So sánh` với 3 mã **`CTG`, `MBB`, `VCB`**.
  - Điểm nhấn trên biểu đồ cột nhóm phân vị CAMELS (`0–100`), Bảng đối đầu tô xanh ô Thắng & Lịch sử 11 quý (`2024Q1–2026Q3`):
    - **`MBB` thắng:** `CASA 34.24%` (#1 ngành), `NIM 3.92%`, `P/E 5.47x` — nhưng `TPDN 14.77%`, BĐS `13.96%`, `LLR 84.67%`.
    - **`CTG` thắng:** `ROE 21.94%` (tăng đều từ `16.17%` ở `2024Q1`), `CIR 25.08%`, `P/B 1.19x`, kèm `LLR 160.40%` (#2 ngành).
    - **`VCB` thắng:** toàn bộ trục an toàn (`NPL 0.71%`, `LLR 243.17%`, `CAR 12.01%`, nợ nhóm 2 `0.28%`, `TPDN 0.37%`) ở mức giá `P/B 1.78x`.
- **Lời thoại tự nhiên:** *"Đặt CTG, MBB và VCB lên cùng biểu đồ cột nhóm phân vị CAMELS 0–100 ở P3, ta thấy ngay không có ngân hàng nào hoàn mỹ mọi mặt mà mỗi mã đại diện cho một sự đánh đổi. MBB đứng số một toàn ngành về nguồn vốn rẻ CASA 34.24% giúp giữ NIM 3.92%, nhưng phải lưu ý tỷ trọng trái phiếu doanh nghiệp 14.77% và bao phủ nợ xấu 84.67%. VCB giữ vị thế phòng thủ vững nhất nhóm với NPL 0.71% và LLR 243%, đổi lại P/B cao hơn hai mã kia gần 50%. Nằm ở điểm giao cân bằng nhất là CTG: dẫn đầu bộ ba về ROE 21.94%, chi phí gọn nhất 25.08%, P/B thấp nhất 1.19 lần và bộ đệm dự phòng đứng thứ hai toàn ngành 160.4%. Nhìn chuỗi lịch sử từ 2024Q1 đến 2026Q3, ROE của CTG cải thiện đều qua 11 quý chứ không phải đột biến một quý."*
- **Điểm hội đồng chấm:** Phân tích sắc, công bằng, thấy rõ đánh đổi đa chiều và có kiểm chứng xu hướng thời gian.
- **Kế hoạch B:** Đặt ảnh chụp biểu đồ cột nhóm phân vị CAMELS + Bảng đối đầu 3 mã trên Slide 9 để trình bày trực tiếp nếu live demo chậm.

---

### Slide 10 · Demo Case Study `2026Q3` — Bước 4 (`P6 Phân tích chuyên sâu`) & Chốt 3 Insights *(1.0 phút)*
- **Nội dung trên Slide / Màn hình Live:**
  - Mở `P6 Phân tích chuyên sâu ngân hàng` cho `CTG` (và đối chiếu nhanh `MBB`):
    - Dòng chảy `TOI → PBT`: `CTG` tạo `TOI 28.65` → `PPOP 21.46` → trích dự phòng `7.78` (`36.25%` PPOP) → `PBT 13.69` nghìn tỷ; nợ nhóm 2 chỉ `1.08%` (ảnh chụp 1 kỳ `2026Q3`), kiểm toán Deloitte (`UNQUALIFIED`), nhãn `✓ 2026Q3`.
    - `MBB`: `PPOP 15.57` → trích dự phòng `5.24` (`33.65%` PPOP) → `PBT 10.33` nghìn tỷ, nhưng nhãn `Thuyết minh` là `Đang rà soát` (cần mở PDF gốc kiểm chứng thêm).
  - Chốt **3 Insights khách quan** (không khuyến nghị giao dịch): (1) Giải mã nghịch lý `VPB–VCB`; (2) Sự đánh đổi `CTG–MBB–VCB`; (3) Giá trị kiểm chứng "hộp trắng" trước khi kết luận.
- **Lời thoại tự nhiên:** *"Cuối cùng, trên trang P6 Phân tích chuyên sâu ngân hàng, em kiểm chứng chất lượng lợi nhuận của CTG: lãi trước thuế 13.69 nghìn tỷ hoàn toàn không phải nhờ cắt giảm dự phòng, vì CTG tạo ra tới 21.46 nghìn tỷ PPOP và vẫn chủ động trích 7.78 nghìn tỷ — tương đương 36% PPOP — để giữ bộ đệm LLR trên 160%, nợ nhóm 2 kỳ 2026Q3 chỉ 1.08% và trạng thái thuyết minh khớp chuẩn. Còn với MBB, dù hiệu quả sinh lời duy trì khá ổn định, nhãn Đang rà soát cùng tỷ trọng TPDN 14.77% nhắc người phân tích phải đối chiếu thêm trên báo cáo gốc. Em xin nhấn mạnh ba phát hiện rút ra từ Case Study hoàn toàn dừng ở mô tả khách quan dữ liệu để hỗ trợ người dùng tự ra quyết định."*
- **Điểm hội đồng chấm:** Khép kín vòng lập luận từ nghịch lý Slide 2 về câu trả lời có đầy đủ số liệu kiểm chứng ở Slide 10.
- **Kế hoạch B:** Chèn ảnh thẻ `Dòng chảy Thu nhập TOI → PBT` của `CTG` và hộp tổng kết 3 Insights ngay trên Slide 10.

---

### Slide 11 · Phương pháp Triển khai AI-Assisted (Human-in-the-Loop) & 3 Lớp Kiểm Chứng *(1.5 phút)*
- **Nội dung trên Slide:**
  - Nguyên tắc: **AI hỗ trợ tăng tốc lập trình kỹ thuật — Con người làm chủ nghiệp vụ, kiến trúc và kiểm định (*Human-in-the-Loop*)**.
  - **3 lớp kiểm chứng độ tin cậy:**
    1. *Lớp 1 — Khóa hợp đồng nghiệp vụ:* `coa_mapping.yaml` + `metrics_dictionary.yaml` + 4 SQL Views tầng Gold làm nguồn sự thật duy nhất.
    2. *Lớp 2 — Kiểm thử thủ công thực nghiệm (Manual QA — 4 lỗi thật sinh viên tự phát hiện & yêu cầu sửa):*
       - Xóa đầu báo rỗng & tách riêng Tab Ngân hàng với Tab Vĩ mô (`P0`).
       - Chặn lỗi bắt từ khóa nhầm `"Vibrant HCMC"` → `VIB` và `"Bộ Công Thương"` → `CTG` (`src/stock_analysis/ingestion/fetch_macro_banking_rss.py`) + viết unit test chống tái diễn.
       - Đổi nhãn kỹ thuật gây hoang mang (`QUARANTINE`, `WARNING`, `H1 FALLBACK`) sang nhãn `Thuyết minh` tiếng Việt (`6T/2026 (Soát xét)`, `Đang rà soát`, `✓ 2026Q3 (NH Mẹ)`) trong `apps/dashboard/components/theme.py`.
       - Nâng cấp nút `💡 Chi tiết` thành Popover 2 tab có KaTeX & cảnh báo trung lập (`apps/dashboard/components/chart_card.py`).
    3. *Lớp 3 — Khóa hồi quy bằng **38 Test Tự động (`tests/`)**:* `14 unit`, `2 contracts`, `12 data_quality` (gồm `tests/data_quality/test_domain_sanity.py` kiểm tra bất biến kế toán và chặn rò rỉ nhãn kỹ thuật), `10 integration`.
- **Lời thoại tự nhiên:** *"Thưa quý thầy cô, trong quá trình thực hiện, em có sử dụng AI như một trợ lý lập trình để đẩy nhanh phần code kỹ thuật, nhưng hoàn toàn không giao phó mù quáng mà áp dụng quy trình Human-in-the-Loop qua ba lớp kiểm chứng. Lớp thứ nhất là khóa chuẩn công thức kế toán bằng từ điển YAML và SQL Views. Lớp thứ hai là tự tay em chạy Manual QA trên dữ liệu thật — chính quá trình kiểm tra này đã phát hiện và xử lý những lỗi rất thực tế mà AI hay mắc: ví dụ bài báo chứa chữ 'Vibrant HCMC' bị gán nhầm sang VIB, 'Bộ Công Thương' bị gán nhầm sang CTG; hay các chữ kỹ thuật như QUARANTINE hiện lên bảng làm người đọc hiểu nhầm ngân hàng gặp sự cố, buộc em phải tách thành lớp ánh xạ nhãn tiếng Việt trong `theme.py`. Lớp thứ ba là khóa toàn bộ các luật kiểm tra đó bằng 38 test case tự động trải đủ 4 tầng unit, contracts, data quality và integration để mỗi lần sửa code không làm hỏng lại logic cũ."*
- **Điểm hội đồng chấm:** Đây là slide thể hiện rõ nhất tính trung thực và năng lực kiểm soát kỹ thuật — chủ động trả lời trước câu hỏi nhạy cảm về AI bằng bằng chứng cụ thể trong repo.
- **Kế hoạch B:** Chèn ảnh chụp kết quả chạy bộ 38 test tự động (`unittest discover`) đạt `Ran 38 tests ... OK` ngay góc phải slide làm bằng chứng trực quan.

---

### Slide 12 · Tổng kết, Hạn chế Trung thực & Hướng Phát triển *(0.5 phút)*
- **Nội dung trên Slide:**
  - **Kết quả đạt được:** Hoàn thiện nền tảng phân tích 27 ngân hàng × 35 quý *(kiến trúc lưu trữ và xử lý phân tầng cục bộ)*, Star Schema + SQL Views tầng Gold, Dashboard 5 trang (19 thẻ) minh bạch công thức & 38 test tự động.
  - **4 hạn chế nhìn nhận thẳng thắn:** (1) Thuyết minh PDF mới chỉ có **1 kỳ `2026Q3`** và vẫn cần rà soát ở vài mã khi mẫu bảng thay đổi (`4 WARNING`, `1 fallback`); (2) Bảng tỷ số bị khuyết `23/27` mã tại `2021Q2` (đã giữ trọn 945 dòng BCTC nhờ `LEFT JOIN`); (3) Chưa bóc tách sâu khoản mục ngoại bảng như trái phiếu VAMC hay chi tiết tài sản bảo đảm; (4) Chạy cục bộ ở tần suất cuối quý/cuối phiên, chưa có giao diện quản trị catalog hay đồ thị sở hữu chéo.
  - **Hướng phát triển:** Mở rộng chuẩn hóa thuyết minh PDF đa kỳ, tích hợp các mô hình kiểm chứng định lượng (`P5`) và phân tích đồ thị sở hữu chéo.
- **Lời thoại tự nhiên:** *"Tóm lại, đồ án đã xây dựng hoàn chỉnh một hệ thống phân tích dữ liệu và BI cho toàn bộ 27 ngân hàng niêm yết Việt Nam theo đúng cấu trúc 5 trang và triết lý hộp trắng. Em cũng nhìn nhận thẳng các hạn chế hiện tại như dữ liệu thuyết minh mới phủ 1 kỳ 2026Q3 và bảng tỷ số còn khuyết kỳ 2021Q2, chưa bóc tách sâu ngoại bảng, và hệ thống chạy cục bộ theo dữ liệu cuối quý/cuối ngày. Em xin kết thúc phần trình bày và rất mong nhận được góp ý cùng câu hỏi phản biện từ quý thầy cô."*
- **Điểm hội đồng chấm:** Biết tự phản biện điểm yếu của chính sản phẩm một cách khoa học.
- **Kế hoạch B:** Nếu đồng hồ đã chạm phút 13, tóm gọn Slide 12 trong 20 giây để giữ thời gian rộng rãi cho phần Q&A.

---

## 9.3. Ngân hàng 20 Câu Hỏi Phản Biện Sát Sườn Nhất

Mỗi câu hỏi dưới đây được thiết kế theo cấu trúc ba phần: **Ý đồ giảng viên** (thầy cô đang kiểm tra năng lực gì?), **Khung trả lời 3 bước trung thực** (nói ngắn gọn, trúng đích trong 45–60 giây) và **Điều cấm nói** (những cái bẫy khiến mất điểm nặng).

---

### Nhóm A · Nghiệp vụ Ngân hàng & Định giá (6 câu)

#### Câu 1: *"Vì sao trên báo cáo ngân hàng, tiền khách mang vào gửi lại là Nợ phải trả, còn tiền đem cho vay lại là Tài sản?"*
- **Ý đồ giảng viên:** Kiểm tra xem sinh viên có thật sự hiểu bản chất kế toán ngân hàng hay chỉ kéo số vẽ biểu đồ.
- **Khung trả lời 3 bước:**
  1. *Chốt nguyên lý chuẩn:* Theo Thông tư 49/2014/TT-NHNN, Tài sản là nguồn lực tạo lợi ích kinh tế tương lai mà ngân hàng kiểm soát, còn Nợ phải trả là nghĩa vụ phải hoàn trả.
  2. *Áp vào hai khoản mục:* Tiền gửi khách hàng (`BS_203`) không phải tiền của ngân hàng — ngân hàng có nghĩa vụ trả lại gốc và lãi khi đáo hạn hoặc khi khách rút, nên là Nợ phải trả. Cho vay khách hàng (`BS_104`) trao cho ngân hàng quyền hợp pháp thu hồi gốc và lãi định kỳ, nên là Tài sản sinh lời lớn nhất.
  3. *Liên hệ số thật:* Như ở `CTG` kỳ `2026Q3`, `BS_104` chiếm `2,141.46` nghìn tỷ (gần `73%` tổng tài sản), còn vốn chủ sở hữu chỉ `207.47` nghìn tỷ (~`7%`), tạo ra đòn bẩy cao đặc trưng của ngành.
- **Điều cấm nói:** Không dùng mỗi ví dụ đời thường (như "tiệm cầm đồ") để thay thế định nghĩa kế toán; không trả lời lấp lửng *"do quy định kế toán ngược"*.

#### Câu 2: *"Tại sao em dùng mô hình `P/B – ROE` (Gordon) để định giá ngân hàng thay vì `P/E`? Khi nào mô hình Gordon bị sai?"*
- **Ý đồ giảng viên:** Kiểm tra chiều sâu định giá và khả năng nhận diện giới hạn mô hình.
- **Khung trả lời 3 bước:**
  1. *Lý do ưu tiên `P/B`:* Tài sản ngân hàng chủ yếu là tài sản tài chính sát giá trị tiền tệ và vốn chủ sở hữu quyết định trần tăng trưởng tín dụng (`CAR`), trong khi lợi nhuận (`E`) dễ bị méo mạnh bởi chu kỳ dự phòng (như kỳ `2026Q3`, `STB` có `P/E 85.16x`, `EIB` `157.85x`, `SGB` âm `N/A`, còn `P/B` vẫn so sánh ổn định được cả 27 mã).
  2. *Nêu công thức:* $\text{P/B}_{\text{hợp lý}} = \frac{\text{ROE} - g}{k_e - g}$ — phản ánh trực tiếp quy luật nếu $\text{ROE} > k_e$ thì xứng đáng `P/B > 1`.
  3. *Chỉ 3 điểm gãy:* Mô hình bị nhiễu khi (a) $k_e \le g$ làm mẫu số hỏng, (b) `ROE` tăng đột biến ngắn hạn không bền vững, hoặc (c) nợ xấu chưa trích lập đủ khiến giá trị sổ sách bị "ảo".
- **Điều cấm nói:** Không khẳng định Gordon cho ra "giá trị thực tuyệt đối" hay "cứ `P/B` thực tế thấp hơn Gordon là chắc chắn tăng giá".

#### Câu 3: *"Nhìn bảng của em, `VPB` có `NIM 5.09%` cao nhất ngành mà `P/B` chỉ `1.17x`, còn `VCB` `NIM` chỉ `2.90%` mà `P/B` tới `1.78x`. Giải thích thế nào?"*
- **Ý đồ giảng viên:** Kiểm tra khả năng đọc ghép cặp chỉ số và hiểu quan hệ sinh lời – rủi ro.
- **Khung trả lời 3 bước:**
  1. *Bóc tách nguyên nhân `NIM`:* `NIM 5.09%` của `VPB` phản ánh phân khúc lãi suất đầu ra cao nhưng đi kèm rủi ro tín dụng cao hơn (`NPL 3.12%`, `LLR 53.99%`, nợ nhóm 2 `3.68%`, cho vay BĐS `24.01%`).
  2. *So với `VCB`:* `VCB` giữ `NPL 0.71%` thấp nhất ngành, `LLR 243.17%` cao nhất ngành, nợ nhóm 2 chỉ `0.28%` và `CASA 33.07%`.
  3. *Kết nối về định giá:* Thị trường áp chi phí vốn rủi ro $k_e$ thấp hơn cho `VCB` (phí bảo hiểm an toàn) và áp mức chiết khấu cho rủi ro bảng cân đối còn lại của `VPB` dù `VPB` đã cải thiện `NPL` từ vùng `5%` năm 2024 xuống `3.12%`.
- **Điều cấm nói:** Không phán xét cảm tính kiểu *"do thị trường đánh giá sai VPB"* hoặc *"vì VCB là ngân hàng lớn nên lúc nào cũng đắt"*.

#### Câu 4: *"Hệ thống của em tính `ROE` bằng công thức nào? Nếu con số `ROE` của em hơi lệch so với `CafeF` hay `Vietstock` thì sao?"*
- **Ý đồ giảng viên:** Kiểm tra xem sinh viên có thật sự biết chi tiết tính toán trong `metrics_dictionary.yaml` hay không.
- **Khung trả lời 3 bước:**
  1. *Nêu chính xác quy ước hệ thống:* Trong `metrics_dictionary.yaml` (`CAMELS_E_ROE`), hệ thống tính `ROAE TTM` với tử số là tổng `NPAT` 4 quý gần nhất trượt và mẫu số là **trung bình cộng 4 số dư vốn chủ sở hữu cuối quý gần nhất** (`Q0` đến `Q-3`).
  2. *Giải thích nguyên nhân lệch nhẹ giữa các nguồn:* Trên thị trường tồn tại nhiều quy ước mẫu số khác nhau (trung bình 2 điểm đầu–cuối kỳ, trung bình 5 điểm, hoặc chia vốn cuối kỳ), nên chênh lệch vài chục điểm cơ bản là bình thường.
  3. *Chốt nguyên tắc DA–BI:* Quan trọng nhất là **nhất quán một công thức chuẩn trên toàn bộ 27 ngân hàng** để so sánh công bằng và công khai minh bạch công thức đó ngay trong nút `💡 Chi tiết`.
- **Điều cấm nói:** Không khẳng định *"công thức của em là duy nhất đúng còn các trang khác tính sai"*.

#### Câu 5: *"Tại sao trên bảng của em `LDR` của `VPB` lên tới `152.85%`, `MBB` `129.59%`, `TCB` `131.31%` — ngân hàng nhà nước quy định trần `85%`, số liệu em tính sai à?"*
- **Ý đồ giảng viên:** Câu hỏi bẫy nghiệp vụ kinh điển để kiểm tra độ am hiểu quy định NHNN so với tỷ số BCTC.
- **Khung trả lời 3 bước:**
  1. *Khẳng định số không sai và phân biệt 2 định nghĩa:* Trần `85%` theo Thông tư 22/2019/TT-NHNN là **LDR quy định**, trong đó mẫu số huy động được cộng thêm nhiều nguồn hợp pháp ngoài tiền gửi khách hàng như phát hành giấy tờ có giá (`BS_204`), tiền gửi Kho bạc/định chế, và loại trừ một số khoản mục theo thông tư.
  2. *Nêu định nghĩa trên Dashboard:* Chỉ số `LDR` hiển thị trên bảng dữ liệu công khai là **LDR thuần theo BCTC** (`Cho vay khách hàng BS_104 / Tiền gửi khách hàng BS_203`), vì báo cáo tài chính công bố ra công chúng không đủ chi tiết nội bộ để tính đúng 100% LDR Thông tư 22.
  3. *Giải thích ý nghĩa kinh tế:* `LDR` thuần vượt `100%` như `VPB` (`152.85%`) cho biết ngân hàng dùng thêm nhiều nguồn huy động ngoài tiền gửi truyền thống (giấy tờ có giá, vốn vay quốc tế, vốn chủ sở hữu) để cấp tín dụng.
- **Điều cấm nói:** Không luống cuống nhận *"dạ để em về kiểm tra lại chắc lỗi tính toán"* khi bản chất mình tính đúng định nghĩa BCTC.

#### Câu 6: *"Phân biệt `IS_13` và `BS_105`. Làm sao trên Dashboard em biết được một ngân hàng lãi tăng là do kinh doanh lõi tốt hay do bớt trích dự phòng?"*
- **Ý đồ giảng viên:** Kiểm tra hiểu biết về chất lượng lợi nhuận (`PPOP`) và phân biệt Flow vs Stock.
- **Khung trả lời 3 bước:**
  1. *Phân biệt Flow vs Stock:* `IS_13` trên Báo cáo KQKD là **chi phí dự phòng trích thêm trong riêng quý đó** (dòng chảy — Flow); `BS_105` trên Bảng CĐKT là **số dư quỹ dự phòng tích lũy qua nhiều kỳ** (tồn kho — Stock) dùng làm tử số tính `LLR`.
  2. *Cách soi trên Dashboard:* Mở thẻ `Dòng chảy Thu nhập TOI → PBT` trên `P6 Phân tích chuyên sâu ngân hàng` (nguồn từ View `08`) để tách riêng **PPOP (`IS_12`)** và tỷ lệ `Dự phòng / PPOP`.
  3. *Dẫn chứng số thật `2026Q3`:* `CTG` tạo `PPOP = 21.46` nghìn tỷ và vẫn trích tới `7.78` nghìn tỷ (`36.25%` PPOP) nhưng vẫn lãi trước thuế `13.69` nghìn tỷ và giữ `LLR 160.4%`; trong khi `VPB` cũng trích `6.24` nghìn tỷ (`36.13%` của `PPOP 17.27`) nhưng `LLR` vẫn chỉ `53.99%` do gánh nặng nợ xấu lớn hơn.
- **Điều cấm nói:** Không đánh đồng *"trích dự phòng càng ít càng tốt"* (vì cắt trích dự phòng khi nợ xấu tăng sẽ làm mỏng `LLR` và tạo rủi ro về sau).

---

### Nhóm B · Dữ liệu, Kiến trúc & SQL (5 câu)

#### Câu 7: *"Em định vị làm DA–BI, vậy tại sao trong đồ án vẫn có kiến trúc Medallion 3 tầng Bronze–Silver–Gold và 16 file Parquet? Rốt cuộc em làm chủ phần nào?"*
- **Ý đồ giảng viên:** Thử độ trung thực về phạm vi đóng góp và khả năng tách bạch vai trò.
- **Khung trả lời 3 bước:**
  1. *Giải thích lý do tồn tại 3 tầng (Why):* Đây là hệ thống phân tích dữ liệu với **kiến trúc lưu trữ và xử lý phân tầng (`Bronze – Silver – Gold`) chạy cục bộ** (không nhận là cụm Lakehouse phân tán). Không tách 3 tầng thì dữ liệu tầng Gold cho BI không thể sạch và truy vết được; còn 16 file Parquet snapshot giúp Dashboard đọc nhanh và chạy độc lập khi demo.
  2. *Khoanh thẳng phần làm chủ 100%:* Em thiết kế tư duy phân tầng, làm chủ trực tiếp **tầng Gold + BI**: 5 bảng lõi trong tổng `21` bảng PostgreSQL, 4 SQL Views (`01`, `02`, `08`, `10`), từ điển `coa_mapping.yaml` & `metrics_dictionary.yaml`, đối chiếu chất lượng hiển thị và 5 trang Dashboard (19 thẻ).
  3. *Nêu rõ phần hạ tầng đầu vào:* Các script kéo dữ liệu thô và lập lịch chạy ngầm là hạ tầng kỹ thuật đầu vào được xây dựng có sự hỗ trợ của công cụ lập trình để nuôi dữ liệu cho tầng Gold.
- **Điều cấm nói:** Không nhận bừa *"em tự tay viết từng dòng crawler từ đầu"* nếu không nắm sâu từng chi tiết scraping.

#### Câu 8: *"Tại sao phải tạo khóa `bank_sk` thay vì nối trực tiếp bằng `ticker`? Và tại sao không `JOIN` thẳng bảng giá ngày với bảng BCTC quý?"*
- **Ý đồ giảng viên:** Kiểm tra nền tảng Data Modeling (Surrogate Key & Granularity).
- **Khung trả lời 3 bước:**
  1. *Lý do dùng `bank_sk`:* `bank_sk` là khóa thay thế kiểu số nguyên giúp `JOIN` nhanh, ổn định và không bị gãy khi mã `ticker` có thể thay đổi chữ hoa/thường, thừa khoảng trắng giữa các nguồn hoặc đổi mã khi sáp nhập.
  2. *Lý do về độ mịn (`Granularity`):* Bảng giá `fact_daily_market_ohlcv` có độ mịn theo **ngày giao dịch** (`71,536` dòng), còn bảng BCTC có độ mịn theo **quý** (`945` dòng).
  3. *Hệ quả nếu nối sai:* `JOIN` trực tiếp hai bảng khác độ mịn mà không chốt ngày hoặc gom nhóm sẽ gây lỗi *fan-out*, nhân bản mỗi dòng lợi nhuận quý lên khoảng 60 lần theo số phiên trong quý, làm sai hoàn toàn mọi phép tính `SUM`/`AVG`.
- **Điều cấm nói:** Không trả lời chung chung *"vì Star Schema bắt buộc thế"* mà không giải thích được hậu quả *fan-out*.

#### Câu 9: *"Trong `sql/views/08_view_earnings_quality_breakdown.sql`, tại sao em `JOIN` với `dim_bank` nhưng lại `LEFT JOIN` với `fact_quarterly_banking_ratios`?"*
- **Ý đồ giảng viên:** Kiểm tra xem sinh viên có thật sự đọc hiểu SQL View trong repo hay chỉ chép lại.
- **Khung trả lời 3 bước:**
  1. *Bối cảnh số dòng thật:* Bảng BCTC `fact_quarterly_financial_statements` có đủ `945` dòng (`27 × 35` quý), nhưng bảng tỷ số `fact_quarterly_banking_ratios` chỉ có `881` dòng vì một số quý đầu chưa đủ cửa sổ 4 quý trượt (`TTM`) hoặc ngân hàng mới niêm yết.
  2. *Giải thích từng phép nối:* Nối `dim_bank` bằng `INNER JOIN` (kèm `WHERE b.bank_sk > 0`) để đảm bảo mọi dòng BCTC đều gắn với ngân hàng hợp lệ; nối `fact_quarterly_banking_ratios` bằng **`LEFT JOIN`** theo `(bank_sk, fiscal_year, fiscal_quarter)` để giữ trọn toàn bộ `945` dòng `TOI → PPOP → PBT` không bị rơi mất `64` dòng lịch sử.
  3. *Bổ sung phòng thủ:* Các cột ngoài lãi có thể khuyết cũng được bọc `COALESCE(..., 0)` để không làm `NULL` biểu đồ dòng chảy thu nhập.
- **Điều cấm nói:** Không trả lời mơ hồ *"em dùng LEFT JOIN cho an toàn đỡ mất dòng"* mà không nói rõ tại sao `945` dòng lại nhiều hơn `881` dòng.

#### Câu 10: *"Tại sao View `01` của em đặt ngưỡng `ROE >= 18%`, View `10` lại đặt `ROE >= 15%`, còn `config/contracts/metrics_dictionary.yaml` để `Ke = 13%` nhưng giao diện `apps/dashboard/app.py` để `Ke = 14%`? Có phải làm thiếu nhất quán không?"*
- **Ý đồ giảng viên:** Soi rất sâu vào chi tiết repo để xem sinh viên có kiểm soát được các tham số dự án không.
- **Khung trả lời 3 bước:**
  1. *Thừa nhận thẳng sự khác nhau giữa các lớp:* Dạ đúng là có hai mốc ngưỡng khác nhau theo mục đích sử dụng và em đã ghi rõ quy ước đối chiếu trong tài liệu nguồn.
  2. *Giải thích mục đích từng lớp:* View `01` dùng bộ lọc chặt `ROE >= 18%` để tìm nhóm sinh lời vượt chuẩn cao; View `10` dùng chuẩn mục tiêu CAMELS `ROE >= 15%` để khớp với mặt bằng 27 ngân hàng (đặc biệt để những mã như `VCB` `ROE 17.34%` không bị đẩy sai vùng). Tương tự, `Ke = 13%` là mức chuẩn tham chiếu trong từ điển công thức, còn thanh trượt UI khởi tạo thận trọng hơn ở `Ke = 14%` và cho phép người dùng tự kéo động.
  3. *Hướng cải tiến:* Ở phiên bản tiếp theo, em sẽ tập trung toàn bộ ngưỡng mặc định về một file cấu hình duy nhất để đồng bộ hoàn toàn giữa SQL Views và giao diện.
- **Điều cấm nói:** Không chối cãi hoặc cố bịa lý do phức tạp để che giấu việc tồn tại hai mốc ngưỡng.

#### Câu 11: *"Thuyết minh PDF của 27 ngân hàng rất lộn xộn. Khi dữ liệu quý mới của `OCB` bị lỗi bóc tách hoặc `TCB` chỉ có số Ngân hàng Mẹ thì hệ thống xử lý thế nào?"*
- **Ý đồ giảng viên:** Kiểm tra tư duy quản trị chất lượng dữ liệu thực tế (Data Quality Governance).
- **Khung trả lời 3 bước:**
  1. *Tách 2 lớp trạng thái:* Hệ thống lưu cả `dq_status` gốc và `effective_dq_status` hiệu lực sau cổng kiểm tra đối chiếu dư nợ (`loan_diff_pct`).
  2. *Dẫn chứng cụ thể `2026Q3`:* Với `OCB`, bản gốc `2026Q3` không qua cổng kiểm tra nên bị cách ly (`QUARANTINED`) và hệ thống áp cơ chế dự phòng an toàn (`VERIFIED_H1_FALLBACK`) lùi về kỳ soát xét `2026H1`, hiển thị rõ nhãn `6T/2026 (Soát xét)`. Với `TCB`, phạm vi là Ngân hàng Mẹ nên hiển thị rõ `✓ 2026Q3 (NH Mẹ)`. Với 4 mã có lệch nhẹ (`MBB`, `VPB`, `ACB`, `VAB`), hiển thị `Đang rà soát`.
  3. *Triết lý sản phẩm:* Tuyệt đối không im lặng hiển thị số sai và cũng không xóa trắng ngân hàng khỏi bảng; luôn giữ minh bạch để người dùng biết giới hạn của số liệu.
- **Điều cấm nói:** Không nói *"hệ thống bóc tách PDF chính xác 100% mọi ngân hàng"*.

---

### Nhóm C · Thiết kế Dashboard & Insights (4 câu)

#### Câu 12: *"Hệ thống của em có gì khác `CafeF`, `FireAnt`, `vnstock` hay `FiinPro`? Vì sao người ta phải dùng Dashboard của em?"*
- **Ý đồ giảng viên:** Kiểm tra tư duy sản phẩm và định vị thực tế (Product Thinking).
- **Khung trả lời 3 bước:**
  1. *Ghi nhận công bằng công cụ hiện có:* `CafeF`/`Vietstock` tiện tra cứu nhanh; `FireAnt` và `SSI iBoard` đã có sẵn bộ lọc cổ phiếu và công cụ so sánh chỉ số cơ bản; `vnstock` mạnh cho dân lập trình; `FiinPro`/`WiChart` rất sâu cho định chế nhưng chi phí bản quyền cao.
  2. *Chốt đúng giá trị tích hợp chuyên biệt:* Dashboard này không phát minh lại bảng giá hay bộ lọc nói chung, mà đóng gói trọn quy trình cho riêng **27 ngân hàng**: (a) ghép liền mạch Định giá × Sinh lời × Rủi ro & Thuyết minh 5 nhóm nợ; (b) minh bạch "hộp trắng" với nút `💡 Chi tiết` mở công thức gốc và cột trạng thái `Thuyết minh`; (c) khép kín luồng Top-Down 4 bước cộng trang bối cảnh `P4` miễn phí tự chủ.
  3. *Thừa nhận ranh giới:* Sản phẩm tập trung sâu đúng 1 ngành (27 ngân hàng niêm yết Việt Nam) thay vì phủ mọi ngành trên sàn.
- **Điều cấm nói:** Không tâng bốc sản phẩm bằng những từ sáo rỗng hay chê `CafeF`/`FiinPro` kém.

#### Câu 13: *"Tại sao em phải tách thành 4 trang `P1 → P2 → P3 → P6` mà không gộp thành 1 màn hình tổng hợp cho dễ xem?"*
- **Ý đồ giảng viên:** Kiểm tra nguyên lý thiết kế UI/UX cho BI.
- **Khung trả lời 3 bước:**
  1. *Tải nhận thức:* Gộp 14 biểu đồ lõi (chưa kể 5 thẻ bổ trợ `P4`) lên một trang cuộn dài sẽ làm người xem bị quá tải thông tin và không biết nhìn đâu trước.
  2. *Khác biệt độ mịn quan sát:* `P1` quét rộng 27 ngân hàng, `P2` rút gọn còn 3–7 ứng viên qua màng lọc, `P3` đối đầu 3–4 mã trên nhiều trụ cột, `P6` đào sâu 1 ngân hàng, và `P4` tách riêng bối cảnh giá/vĩ mô/tin tức để không gây nhiễu luồng cơ bản.
  3. *Tối ưu thao tác nối liền:* Để giảm cảm giác phải chuyển trang thủ công, `P1` hỗ trợ bấm trực tiếp 1 dòng trên bảng xếp hạng để đồng bộ mã sang `P6`, còn công thức chi tiết được giấu gọn trong Popover `💡 Chi tiết` (*progressive disclosure*).
- **Điều cấm nói:** Không trả lời *"vì code tách thành 4 file cho dễ chia"*.

#### Câu 14: *"Trong Case Study `2026Q3`, em khen `CTG` cân bằng nhất và có `P/B` thấp hơn Gordon. Vậy em có đang khuyên nhà đầu tư giải ngân vào `CTG` không?"*
- **Ý đồ giảng viên:** Kiểm tra đạo đức nghề nghiệp và ranh giới pháp lý/học thuật (Non-Advisory).
- **Khung trả lời 3 bước:**
  1. *Khẳng định dứt khoát:* Tuyệt đối không thưa thầy/cô. Toàn bộ hệ thống tuân thủ nguyên tắc trung lập nghiệp vụ (*Non-Advisory*), kể cả trong từng Popover `💡 Chi tiết` đều gắn cảnh báo phục vụ học thuật và tham khảo.
  2. *Làm rõ bản chất nhận định:* Việc chỉ ra `CTG` có `ROE 21.94%`, `CIR 25.08%`, `LLR 160.40%` và `P/B 1.19x` là mô tả khách quan dữ liệu lịch sử đến kỳ `2026Q3`, đồng thời em cũng nêu rõ các điểm cần lưu ý của `CTG` như `CAR 10.29%`, `NIM 2.81%` hay tỷ trọng `TPDN 9.62%`.
  3. *Quyết định thuộc người dùng:* Giá cổ phiếu tương lai còn chịu tác động của vĩ mô, lãi suất và tâm lý thị trường — Dashboard chỉ giúp người đọc đặt đúng câu hỏi và tiết kiệm thời gian kiểm chứng.
- **Điều cấm nói:** Không nói bất kỳ câu nào mang tính cam kết lợi nhuận, dự đoán giá tăng hay kêu gọi giao dịch cổ phiếu.

#### Câu 15: *"Trên `P3 So sánh`, `NPL` càng thấp càng tốt còn `LLR` càng cao càng tốt, đơn vị lại chênh từ `0.7%` tới `243%`. Em làm sao vẽ chung chúng lên một biểu đồ phân vị `0–100` (cột nhóm hay Radar)?"*
- **Ý đồ giảng viên:** Kiểm tra kỹ năng chuẩn hóa dữ liệu trực quan hóa (Normalization).
- **Khung trả lời 3 bước:**
  1. *Chỉ rõ phương pháp:* Dùng xếp hạng phân vị (`PERCENT_RANK() × 100`) trên toàn bộ tập 27 ngân hàng của kỳ `2026Q3` (mẫu số `N - 1 = 26`).
  2. *Nêu quy tắc đảo chiều:* Chỉ số càng cao càng tốt (`ROE`, `NIM`, `LLR`, `CASA`) sắp xếp tăng dần (`ASC`) nên cao nhất được `100` điểm (như `VCB` `LLR 243.17%` = `100`, `MBB` `CASA 34.24%` = `100`); chỉ số càng thấp càng tốt (`NPL`, `CIR`) sắp xếp giảm dần (`DESC`) nên thấp nhất được `100` điểm (như `VCB` `NPL 0.71%` = `100`, `STB` `NPL 7.33%` = `0`).
  3. *Lợi ích trực quan:* Mọi trụ cột đều quy về cùng quy ước *"điểm càng tiến về `100` càng tốt"* — dù hiển thị mặc định bằng cột nhóm cho 2–4 ngân hàng hay chuyển sang chế độ Radar khi so đúng 2 ngân hàng (*càng phình ra ngoài rìa càng tốt*) — tránh lỗi đảo chiều gây hiểu nhầm khi đọc.
- **Điều cấm nói:** Không nói *"em lấy đại giá trị chia cho giá trị lớn nhất"* (vì `LLR 243%` có outlier sẽ bóp méo toàn bộ các ngân hàng còn lại nếu chỉ dùng min-max thô không cẩn thận).

---

### Nhóm D · Câu Hỏi Xoáy Về AI & Hạn Chế Đồ Án (5 câu)

#### Câu 16: *"Hệ thống nhiều file code thế này, có phải em nhờ AI sinh toàn bộ rồi đem đi bảo vệ không? Đâu là phần thật sự của em?"*
- **Ý đồ giảng viên:** Kiểm tra tính liêm chính học thuật và vai trò chủ thể của sinh viên.
- **Khung trả lời 3 bước:**
  1. *Thẳng thắn không quanh co:* Dạ em có sử dụng AI làm công cụ hỗ trợ viết code kỹ thuật và giao diện Streamlit để tăng tốc thi công, vì quy mô hạ tầng dữ liệu khá lớn cho một cá nhân làm trong một kỳ học.
  2. *Chỉ rõ 4 phần do chính em làm chủ:* (a) Định nghĩa bài toán nghiệp vụ 27 ngân hàng và khung phân tích CAMELS + `P/B–ROE`; (b) Thiết kế mô hình dữ liệu tầng Gold, chọn 19 thẻ biểu đồ trên 5 trang và luồng phễu 4 bước; (c) Tự đọc hiểu, đối chiếu toàn bộ số liệu `2026Q3` và chạy Manual QA phát hiện lỗi; (d) Làm chủ kịch bản phân tích và SQL truy vấn dữ liệu.
  3. *Mời kiểm chứng ngay tại chỗ:* Thầy/cô có thể chỉ bất kỳ con số, công thức hay câu SQL tầng Gold nào để em giải thích trực tiếp cơ chế đằng sau.
- **Điều cấm nói:** Tuyệt đối **không nói dối** *"em tự gõ tay 100% không dùng AI"* (hội đồng nhìn cấu trúc code là nhận ra ngay và sẽ mất hoàn toàn thiện cảm).

#### Câu 17: *"Nếu có AI hỗ trợ, làm sao hội đồng tin được công thức tài chính và dữ liệu trên Dashboard không bị AI bịa ra?"*
- **Ý đồ giảng viên:** Kiểm tra phương pháp kiểm chứng và kỷ luật kỹ thuật (*Verification*).
- **Khung trả lời 3 bước:**
  1. *Khóa nguồn dữ liệu thật:* Toàn bộ 16 file Parquet snapshot và 27 báo cáo kỳ `2026Q3` đều trích xuất từ dữ liệu công bố thật, không có dữ liệu giả lập; mọi công thức khóa cứng trong `metrics_dictionary.yaml` và `coa_mapping.yaml`.
  2. *Kiểm chứng tự động bằng 38 test cases:* Hệ thống có 4 tầng test trong `tests/` (`14 unit`, `2 contracts`, `12 data_quality`, `10 integration`), trong đó `test_domain_sanity.py` kiểm tra bất biến dấu kế toán, phương trình `P/B`, khóa `bank_sk` và chặn rò rỉ nhãn kỹ thuật lên UI.
  3. *Kiểm chứng chéo bằng tay:* Em đối chiếu trực tiếp các mã tiêu biểu (`CTG`, `MBB`, `VCB`, `VPB`) giữa bảng BCTC, bảng tỷ số và thuyết minh PDF gốc.
- **Điều cấm nói:** Không trả lời *"vì em thấy số chạy ra hợp lý nên chắc đúng"*.

#### Câu 18: *"Hãy kể cụ thể một lỗi thực tế mà AI hoặc pipeline gây ra và chính em là người phát hiện để sửa?"*
- **Ý đồ giảng viên:** Phép thử tốt nhất để phân biệt người thật sự làm chủ dự án với người chỉ chạy lại sản phẩm có sẵn.
- **Khung trả lời 3 bước:**
  1. *Nêu lỗi cụ thể #1 (Domain Bug):* Khi kiểm thử trang tin tức, em phát hiện bài báo tiếng Anh có cụm `"Vibrant HCMC"` bị bộ lọc từ khóa ngắn gán nhầm cho mã `VIB`, còn `"Bộ Công Thương"` bị gán nhầm cho mã `CTG` trong `fetch_macro_banking_rss.py`. Em yêu cầu siết luật khớp theo tên ngân hàng đầy đủ và bổ sung unit test chống tái diễn ở `tests/unit/test_news_and_session_sync.py`.
  2. *Nêu lỗi cụ thể #2 (UX & Data Quality):* Khi rà soát bảng xếp hạng `P1`, em thấy các chữ kỹ thuật `QUARANTINE`, `WARNING`, `H1 FALLBACK` hiện thẳng lên giao diện gây hoang mang cho người đọc. Em thiết kế lại bảng ánh xạ nhãn tiếng Việt `format_pdf_note_label` trong `theme.py` nhưng vẫn giữ nguyên trường kỹ thuật bên dưới để kiểm toán.
  3. *Rút bài học:* AI viết code rất nhanh nhưng rất dễ thiếu ngữ cảnh nghiệp vụ Việt Nam và trải nghiệm người dùng thật — đó là lý do bắt buộc có vòng lặp *Human-in-the-Loop*.
- **Điều cấm nói:** Không kể chung chung *"em sửa mấy lỗi cú pháp Python hay lỗi giao diện"* mà không nêu tên file và tình huống cụ thể.

#### Câu 19: *"Bây giờ tắt Dashboard đi, nếu thầy yêu cầu em tự viết tay một câu SQL tìm các ngân hàng `2026Q3` có `ROE >= 15%`, `NPL <= 2%`, `LLR >= 80%` xếp theo `P/B` tăng dần, em viết thế nào?"*
- **Ý đồ giảng viên:** Kiểm tra năng lực SQL thực chất của vị trí DA–BI.
- **Khung trả lời 3 bước:**
  1. *Đọc rõ hai bảng cần nối:* Nối `mart_camels.fact_quarterly_banking_ratios r` với `master_data.dim_bank b` qua `r.bank_sk = b.bank_sk`.
  2. *Đọc rõ mệnh đề lọc `WHERE` (lưu ý đơn vị thập phân):* `WHERE b.bank_sk > 0 AND r.fiscal_year = 2026 AND r.fiscal_quarter = 3 AND r.roe >= 0.15 AND r.npl_ratio <= 0.02 AND r.loan_loss_reserve_to_npls >= 0.80 ORDER BY r.pb_ratio ASC`.
  3. *Chốt luôn kết quả thật `2026Q3` để tạo ấn tượng:* Câu truy vấn đó rút từ 27 mã xuống đúng 7 ngân hàng (`KLB`, `ABB`, `ACB`, `CTG`, `TCB`, `MBB`, `VCB`), trong đó `KLB` (`0.79x`) rẻ nhất nhưng `CASA` chỉ `5.98%`, còn nhóm ngân hàng lớn bắt đầu từ `ACB` (`1.14x`) và `CTG` (`1.19x`).
- **Điều cấm nói:** Không đọc nhầm `roe >= 15` (thiếu quy đổi số thập phân `0.15` trong kho dữ liệu) và không quên điều kiện nối bảng `dim_bank`.

#### Câu 20: *"Theo em, 3 hạn chế lớn nhất hiện nay của đồ án là gì và nếu có thêm 2 tháng em sẽ làm gì tiếp?"*
- **Ý đồ giảng viên:** Đánh giá tư duy phản biện, độ chín nghề nghiệp và tầm nhìn sản phẩm.
- **Khung trả lời 3 bước:**
  1. *Hạn chế 1 (Bóc tách PDF):* Biểu mẫu thuyết minh PDF giữa 27 ngân hàng không hoàn toàn đồng nhất nên kỳ `2026Q3` vẫn còn 4 mã `WARNING` và 1 mã fallback (`OCB`) cần rà soát bổ sung → *Cải tiến:* chuẩn hóa bộ kiểm định đối chiếu từng mẫu bảng riêng cho nhóm hay lệch.
  2. *Hạn chế 2 (Khoản mục ngoại bảng & đồng bộ ngưỡng):* Chưa bóc tách sâu khoản mục ngoại bảng (như trái phiếu đặc biệt VAMC, cam kết bảo lãnh, chi tiết tài sản bảo đảm) và còn tồn tại hai mốc ngưỡng riêng ở View `01` (`18%`) vs View `10` (`15%`) → *Cải tiến:* gom cấu hình ngưỡng về một nguồn chuẩn duy nhất và mở rộng dữ liệu thuyết minh ngoại bảng.
  3. *Hạn chế 3 (Tần suất dữ liệu):* Hiện cập nhật theo kỳ báo cáo quý và cuối phiên giao dịch → *Cải tiến:* tự động hóa cảnh báo ngay khi ngân hàng công bố BCTC quý mới hoặc sự kiện trọng yếu.
- **Điều cấm nói:** Không trả lời *"đồ án của em hiện đã khá đầy đủ, chưa thấy hạn chế lớn nào"*.

---

## 9.4. Checklist "Sẵn sàng ra hội đồng" trước ngày bảo vệ

- [ ] **Chạy thử Dashboard cục bộ trước giờ bảo vệ 30 phút** (`scripts/01_run_dashboard.bat`), mở sẵn đúng 4 tab hoặc kiểm tra chuyển trang mượt giữa `P1`, `P2`, `P3`, `P6` ở kỳ `2026Q3`.
- [ ] **Chuẩn bị sẵn ảnh chụp dự phòng (Plan B)** cho 4 màn hình Demo (`Slide 7–10`) và ảnh kết quả `Ran 38 tests ... OK` của bộ test tự động (`unittest discover`, `Slide 11`) nhúng trực tiếp vào file trình chiếu.
- [ ] **Thuộc lòng bộ số neo `2026Q3` của 5 mã cốt lõi** (`CTG`, `MBB`, `VCB`, `VPB`, `STB`) và 4 con số phân loại thuyết minh (`21 VERIFIED`, `4 WARNING`, `1 NH Mẹ — TCB`, `1 Fallback — OCB`).
- [ ] **Tự bấm giờ chạy thử bài nói ít nhất 2 lần** để tổng thời lượng 12 slide rơi gọn vào khoảng **11.5 – 12.5 phút**, không nói quá nhanh ở phần Case Study.
- [ ] **In kẹp tay 2 trang Phụ lục A (Cheat Sheet Công thức) và Phụ lục B (Bản đồ File Repo)** để trước khi vào phòng ôn lại trong 5 phút và sẵn sàng mở đúng file, đúng dòng nếu hội đồng yêu cầu kiểm tra mã nguồn trực tiếp.
