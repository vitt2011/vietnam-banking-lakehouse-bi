# 00 · Master Plan & Sổ Tay Phân Vai Đa-Chat: Cẩm Nang Tự Học DA–BI (Đồ Án II)

> **File điều phối trung tâm** lưu tại `docs/da_bi_handbook/00_MASTER_PLAN_AND_ROLES.md`.
> Chỉ cần mở **3 đoạn chat** theo thứ tự bên dưới, gửi kèm file này và [00_project_facts.md](00_project_facts.md), gọi đúng **Mã vai trò (`Role B` / `Role D` / `Role E`)** là agent tự biết toàn bộ nhiệm vụ, văn phong, số liệu nguồn và tiêu chuẩn nghiệm thu.

---

## 1. Triết Lý & Mục Tiêu Cuốn Sách

Xây dựng bộ sách tự học từ con số 0: **"Làm chủ Dự án DA–BI Phân tích Ngân hàng Việt Nam — Từ bài toán thực tế đến Bảo vệ Đồ án"** tại `docs/da_bi_handbook/`:

1. **Viết như một cuốn sách thật — có câu chuyện dẫn dắt, không viết như biên bản hành chính:** Mạch văn xuôi tự nhiên, giải thích đến nơi đến chốn để người mới đọc thấy cuốn hút và hiểu sâu bản chất, **tuyệt đối không tự đặt giới hạn thời gian đọc hay giới hạn số từ khiến nội dung bị bóp nghẹt thành gạch đầu dòng**.
2. **Chuẩn học thuật — không nhầm ví dụ thành định nghĩa:** Chỉ bật cặp hộp tách bạch **📘 KIẾN THỨC CHUẨN** vs **💡 VÍ DỤ MINH HỌA** tại các khái niệm/công thức chuyên môn dễ nhầm (BCTC ngân hàng, CAMELS, Gordon, Medallion, Star Schema, SQL). Không ép ví dụ ẩn dụ gượng gạo vào các phần kể chuyện thông thường.
3. **100% bám dữ liệu & code thật:** Mọi con số 27 ngân hàng kỳ `2026Q3`, chuỗi lịch sử `2024Q1–2026Q3`, tên bảng, câu SQL View và tên 16 thẻ biểu đồ đều lấy từ [00_project_facts.md](00_project_facts.md) — **tuyệt đối không bịa số liệu**.
4. **Đúng mũi nhọn DA–BI cho buổi bảo vệ 10–15 phút:**
   - Trọng tâm: **4 trang lõi** (`P1 Toàn cảnh`, `P2 Sàng lọc`, `P3 So sánh`, `P6 Hồ sơ 360°`), **7 chỉ số CAMELS + định giá Gordon P/B–ROE**, và **4 SQL Views tầng Gold** (`01`, `02`, `08`, `10`).
   - **Kiến trúc Medallion (Bronze – Silver – Gold):** Trình bày ở mức **tư duy thiết kế (Why)** trong Chương 5 & Slide 3.
   - **Ranh giới vai trò & Quy trình AI-Assisted (Human-in-the-Loop + 3 lớp kiểm chứng):** Đặt đúng chỗ ở **Chương 9** (phần chuẩn bị bảo vệ & Slide 11), không làm loãng mạch câu chuyện mở đầu ở Chương 1.

---

## 2. Kiến Trúc Tối Giản Chỉ 3 Đoạn Chat (Giữ Nhất Quán Giọng Văn + Kiểm Định Độc Lập)

Thay vì tách nhiều đoạn chat rời rạc làm đứt mạch kể chuyện, toàn bộ phần viết sách chỉ dùng **1 đoạn chat tác giả liên tục (`Chat #1 — Role B`)** kết hợp lệnh `/compact` giữa các đợt để giữ ngữ cảnh nhẹ và tiết kiệm quota. Hai đoạn chat còn lại chỉ dùng để **kiểm định độc lập (`Chat #2`)** và **phản biện độc lập (`Chat #3`)**.

```mermaid
flowchart TD
    A["Role A: Facts Extractor (Gemini - Da hoan tat)"] --> B1["Chat #1 - Role B Dot 1: Viet Chuong 1 (Gemini 4 Neon)"]
    B1 -->|"User doc duyet giong van va cau chuyen"| B2["Chat #1 - Role B Dot 2: Chuong 2, 3, 4"]
    B2 -->|"User go /compact"| B3["Chat #1 - Role B Dot 3: Chuong 5, 6"]
    B3 -->|"User go /compact"| B4["Chat #1 - Role B Dot 4: Chuong 7, 8"]
    B4 --> B5["Chat #1 - Role B Dot 5: Chuong 9 + Phu luc A, B"]
    B5 --> D["Chat #2 - Role D: Bien tap, Kiem dinh Doc lap & Gop PDF-ready (Claude Sonnet/Opus 5.5)"]
    D --> E["Chat #3 - Role E: Hoi dong Phan bien Gia lap (Claude Opus 5.5)"]
```

### Bảng Theo Dõi Tiến Độ (Progress Tracker)

> **Quy tắc:** Mỗi khi hoàn thành một file, tác giả đánh dấu `[x]` vào cột Trạng thái.

| Thứ tự | File Mục Tiêu | Vai Trò & Đợt | Bể Quota & Model Khuyến Nghị | Trạng thái |
| :---: | :--- | :--- | :--- | :---: |
| 0.1 | `00_MASTER_PLAN_AND_ROLES.md` | `Role A` | Bể Gemini *(đã hoàn tất)* | `[x]` |
| 0.2 | `00_project_facts.md` | `Role A` | Bể Gemini *(đã hoàn tất)* | `[x]` |
| 0.3 | `README.md` | `Role A` | Bể Gemini *(đã hoàn tất)* | `[x]` |
| 1 | `01_chuong_1_bai_toan_va_cau_chuyen_san_pham.md` *(Calibration)* | `Chat #1 · Role B` (Đợt 1) | Bể Gemini (`Gemini 4 Neon Medium` hoặc `High` cho chương mẫu) | `[x]` |
| 2 | `02_chuong_2_bctc_ngan_hang.md` | `Chat #1 · Role B` (Đợt 2) | Bể Gemini (`Gemini 4 Neon Medium`) | `[x]` |
| 3 | `03_chuong_3_7_chi_so_camels.md` | `Chat #1 · Role B` (Đợt 2) | Bể Gemini (`Gemini 4 Neon Medium`) | `[x]` |
| 4 | `04_chuong_4_dinh_gia_gordon_pb_roe.md` | `Chat #1 · Role B` (Đợt 2) | Bể Gemini (`Gemini 4 Neon Medium`) | `[x]` |
| 5 | `05_chuong_5_kien_truc_medallion_va_dq.md` | `Chat #1 · Role B` (Đợt 3) | Bể Gemini (`Gemini 4 Neon Medium`) | `[x]` |
| 6 | `06_chuong_6_sql_phan_tich_thuc_chien.md` | `Chat #1 · Role B` (Đợt 3) | Bể Gemini (`Gemini 4 Neon Medium`) | `[x]` |
| 7 | `07_chuong_7_tu_duy_thiet_ke_dashboard.md` | `Chat #1 · Role B` (Đợt 4) | Bể Gemini (`Gemini 4 Neon Medium`) | `[x]` |
| 8 | `08_chuong_8_thuc_chien_4_trang_va_case_study.md` | `Chat #1 · Role B` (Đợt 4) | Bể Gemini (`Gemini 4 Neon Medium`) | `[x]` |
| 9 | `09_chuong_9_kich_ban_12_phut_va_phan_bien.md` | `Chat #1 · Role B` (Đợt 5) | Bể Gemini (`Gemini 4 Neon Medium`) | `[x]` |
| 10 | `10_phu_luc_a_cheat_sheet_cong_thuc.md` | `Chat #1 · Role B` (Đợt 5) | Bể Gemini (`Gemini 4 Neon Medium`) | `[x]` |
| 11 | `11_phu_luc_b_ban_do_file_repo.md` | `Chat #1 · Role B` (Đợt 5) | Bể Gemini (`Gemini 4 Neon Medium`) | `[x]` |
| 12 | Biên tập, kiểm định độc lập + xuất `FULL_DA_BI_HANDBOOK.md` | `Chat #2 · Role D` | Bể Claude (`Claude Sonnet 5.5` hoặc `Opus 5.5 Medium`) | `[x]` |
| 13 | Phiên Bảo Vệ Thử 10 câu (Mock Defense) | `Chat #3 · Role E` | Bể Claude (`Claude Opus 5.5 Medium`) | `[ ]` |

*\*Chiến lược 2 bể quota:* `Chat #1` (`Gemini 4 Neon`) phụ trách toàn bộ bản thảo (dùng `/compact` sau Đợt 2 và Đợt 3 để giữ ngữ cảnh nhẹ và tiết kiệm quota Gemini), để dành **toàn bộ bể Claude** đang đầy cho 2 khâu đòi hỏi tư duy phê bình sắc bén nhất là **Biên tập & Kiểm định độc lập (`Chat #2 · Role D`)** và **Phản biện giả lập (`Chat #3 · Role E`)**.

---

## 3. Hợp Đồng Văn Phong & 6 Nguyên Tắc Bắt Buộc ("Viết Như Một Cuốn Sách Thật")

Mọi nội dung của `Role B` (Chương 1–9 & 2 Phụ lục) **PHẢI** tuân thủ đủ 6 nguyên tắc sau:

### Nguyên tắc 1 — Văn xuôi kể chuyện làm chủ đạo, KHÔNG giới hạn số từ hay thời gian đọc, KHÔNG văn hoa mỹ AI
- **TUYỆT ĐỐI KHÔNG** chèn dòng ước lượng bao nhiêu phút đọc hay tự ép độ dài kiểu giới hạn số từ. Ngắn hay dài tùy độ sâu tự nhiên của từng chương.
- Viết bằng văn xuôi mạch lạc, có câu mở gợi tò mò, có lý giải "vì sao điều này quan trọng", có cầu nối mượt mà giữa các mục và sang chương kế tiếp — **cấm viết cụt lủn kiểu liệt kê gạch đầu dòng slide**.
- **Chống văn hoa mỹ / tâng bốc kiểu AI:** Giữ giọng bình tĩnh, sắc và thực tế của sách phân tích tài chính — tránh các tính từ thổi phồng (*"đột phá"*, *"siêu công cụ"*, *"toàn diện tuyệt đối"*, *"vượt trội hoàn hảo"*).

### Nguyên tắc 2 — Tách bạch `📘 KIẾN THỨC CHUẨN` vs `💡 VÍ DỤ MINH HỌA` đúng chỗ, KHÔNG ép khuôn máy móc
- Chỉ bật cặp hộp tách bạch dưới đây khi giải thích **một khái niệm kỹ thuật, kế toán, tài chính hoặc SQL cụ thể dễ gây hiểu nhầm** (ví dụ: cấu trúc BCTC ngược của ngân hàng, 7 chỉ số CAMELS, mô hình Gordon `P/B–ROE`, Medallion, Star Schema, `LEFT JOIN`, `NULLIF`, `PERCENT_RANK`).
- **KHÔNG** ép khuôn hộp hoặc bịa ví dụ ẩn dụ gượng gạo (*"nhà hàng"*, *"học bạ"*, *"rau sạch"*) cho các phần dẫn chuyện tự nhiên (như so sánh thị trường ở Chương 1, đối tượng người dùng, hay phần mở/kết chương).
- Khi dùng cặp hộp tách bạch, giữ đúng nhãn chuẩn:

```markdown
> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - Định nghĩa chính xác tuyệt đối, công thức KaTeX chuẩn, nguồn khoản mục theo Thông tư 49/2014/TT-NHNN (hoặc chuẩn SQL/BI). Tuyệt đối không dùng ẩn dụ đời thường trong khung này.

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Tình huống thực tế hoặc phép ví gần gũi giúp người đọc mới nắm nhanh logic vận hành trước khi áp vào số liệu thật.
```

- Neo trực tiếp dẫn chứng Dashboard và số liệu thật `2026Q3` từ [00_project_facts.md](00_project_facts.md) ngay trong mạch bài viết (bằng văn xuôi hoặc bảng đối chiếu).

### Nguyên tắc 3 — Zero Hallucination & Biên tập Sạch Lỗi Kỹ Thuật
- Mọi con số 27 ngân hàng, chuỗi lịch sử `2024Q1–2026Q3`, công thức, tên bảng, tên SQL View, tên 16 thẻ biểu đồ, nhãn `Thuyết minh`, số test case (`38`) đều phải lấy từ [00_project_facts.md](00_project_facts.md).
- **CẤM DÁN CODE THÔ:** Không bao giờ chép nguyên biến f-string hay placeholder code vào sách (ví dụ `Bảng xếp hạng Toàn cảnh {len(sub)} Ngân hàng` phải biên tập thành `Bảng xếp hạng Toàn cảnh 27 Ngân hàng`).

### Nguyên tắc 4 — Trung lập nghiệp vụ (Non-Advisory)
- Tuyệt đối không viết lời khuyên giao dịch cổ phiếu (*"nên mua"*, *"khuyến nghị mua"*, *"chốt lời"*, *"cắt lỗ ngay"*). Mọi phân tích chỉ dừng ở mô tả khách quan dữ liệu và chỉ ra những điểm cần kiểm chứng thêm.

### Nguyên tắc 5 — Trực quan vừa đủ & Thực hành có ý nghĩa
- Dùng bảng đối chiếu hoặc sơ đồ Mermaid (`flowchart TD`/`flowchart LR`, **luôn bọc dấu ngoặc kép `"..."`** cho mọi label chứa ngoặc đơn hoặc ký tự đặc biệt) ở chỗ thực sự giúp nhìn rõ bức tranh hơn văn xuôi.
- Công thức toán nhiều hạng tử dùng KaTeX (`$...$` hoặc `$$...$$`); trong bảng Markdown viết `\lvert x \rvert` thay cho dấu `|` trần; escape ký hiệu đô-la `\$` nếu viết tiền tệ USD.
- Cuối mỗi chương có phần **Thực hành đối chiếu trên Dashboard (hoặc SQL)** ngắn gọn, thực tế và **một câu hỏi mở / đoạn dẫn tự nhiên sang chương kế tiếp**.

### Nguyên tắc 6 — Đúng mạch sách, đúng chỗ cho từng nội dung
- **Chương 1** chỉ kể câu chuyện bài toán thực tế, khoảng trống thị trường và giá trị sản phẩm — **không** nhồi bảng 4 vai trò (DE/DA-BI/DS/Web) hay `38 tests` hay bài giảng Medallion vào Chương 1.
- Tư duy **Medallion Bronze–Silver–Gold (ở mức Why)** nằm ở **Chương 5**.
- **Ranh giới vai trò Đồ án II, kịch bản thuyết trình 12 Slide (gồm Slide 11 AI Human-in-the-Loop) & 20 câu phản biện** nằm trọn ở **Chương 9**.

---

## 4. Đặc Tả Chi Tiết Nội Dung Từng Chương & Phụ Lục

### Phần I · Chương 1 (`01_chuong_1_bai_toan_va_cau_chuyen_san_pham.md`) — *Đợt 1 (Calibration)*
- **1.1. Một nghịch lý thật mở đầu câu chuyện:** Đặt người đọc đứng trước bảng số liệu thật `2026Q3` của 27 ngân hàng niêm yết Việt Nam — tại sao `VPB` có biên lãi thuần cao nhất ngành (`NIM 5.09%`) mà thị trường chỉ định giá `P/B = 1.17x`, trong khi `VCB` có `NIM` khiêm tốn hơn nhiều (`2.90%`) nhưng thị trường sẵn sàng trả tới `P/B = 1.78x`? Và ở phía giữa, vì sao `CTG` (`ROE 21.94%`, `P/B 1.19x`) hay `MBB` (`ROE 21.25%`, `CASA 34.24%`, `P/B 1.23x`) lại tạo ra một bức tranh hoàn toàn khác? Từ đó đặt ra bài toán ra quyết định thật của người phân tích cổ phiếu ngân hàng: **làm sao phân biệt một ngân hàng "rẻ thực chất & tăng trưởng bền vững" với một "bẫy giá trị (Value Trap)" hoặc "lãi cao nhưng đang đánh đổi bằng rủi ro nợ xấu"?**
- **1.2. Đặt sản phẩm lên bàn cân thị trường (So với `CafeF`, `FireAnt`, `Vietstock`, `vnstock`, `FiinPro` / `WiChart`):**
  - Ghi nhận sòng phẳng giá trị của các công cụ hiện có: `CafeF` / `FireAnt` / `Vietstock` rất tiện tra cứu nhanh giá và từng chỉ số cơ bản; `vnstock` là thư viện Python mạnh cho người biết lập trình tự kéo dữ liệu thô; `FiinPro` / `WiChart` sâu nhưng hướng tới tổ chức với chi phí thuê bao cao.
  - Phân tích rõ **3 khoảng trống thực tế** mà Dashboard này giải quyết cho người học phân tích và nhà đầu tư cá nhân:
    1. **Chống thiên lệch chỉ số đơn lẻ:** Đặt liền mạch **Định giá (`P/B–ROE`) × Chất lượng sinh lời (`NIM, CIR, ROE`) × Bộ đệm rủi ro & Thuyết minh (`NPL, LLR, nợ nhóm 2, TPDN, cho vay BĐS`)** trên cùng một luồng theo dõi.
    2. **Minh bạch "hộp trắng" (White-box) thay vì hộp đen:** Không chỉ ném ra một con số `ROE` hay `NPL` vô danh; mọi biểu đồ đều có nút `💡 Chi tiết` mở công thức (`metrics_dictionary.yaml`) và cột trạng thái `Thuyết minh` nói rõ kỳ dữ liệu (`✓ 2026Q3`, `✓ 2026Q3 (NH Mẹ)`, `6T/2026 (Soát xét)`, `Đang rà soát`).
    3. **Khép kín luồng phân tích Top-Down & miễn phí tự chủ:** Người dùng không cần viết code như khi dùng `vnstock`, cũng không bị rào cản chi phí, nhưng vẫn đi được trọn quy trình 4 bước: *Nhìn toàn ngành → Sàng lọc → So sánh đối đầu → Kiểm chứng 360°*.
- **1.3. Sản phẩm hướng tới ai & Nguyên tắc trung lập:** Chân dung người dùng thực tế (sinh viên / người học phân tích tài chính ngân hàng và nhà đầu tư cá nhân tự chủ dữ liệu) và cam kết **không khuyến nghị mua/bán**.
- **1.4. Những câu hỏi mở dẫn đường cho toàn cuốn sách:** Khép lại chương bằng 4 câu hỏi lớn tương ứng đúng phễu 4 trang lõi (`P1 → P2 → P3 → P6`) và đoạn dẫn tự nhiên sang **Chương 2**: *muốn trả lời những câu hỏi đó trên Dashboard, trước hết ta phải hiểu một ngân hàng thực chất kiếm tiền và giấu rủi ro ở đâu trong báo cáo tài chính.*
- **Thực hành mở đầu:** Mở Dashboard dạo qua 4 trang `P1 Toàn cảnh`, `P2 Sàng lọc`, `P3 So sánh`, `P6 Hồ sơ 360°` để thấy 4 câu hỏi vừa nêu đang nằm ở đâu trên màn hình. *(Không liệt kê code, không giảng 4 vai trò nghề nghiệp hay 38 tests ở đây).*

---

### Phần II · Nghiệp Vụ Ngân Hàng Từ Số 0 (`Đợt 2 — Chương 2, 3, 4`)

#### `02_chuong_2_bctc_ngan_hang.md`
- **2.1.** Cú sốc đầu tiên khi đọc BCTC ngân hàng: Vì sao "Tiền gửi khách hàng" (`BS_203`) lại là **Nợ phải trả**, còn "Cho vay khách hàng" (`BS_104`) lại là **Tài sản**? *(Áp dụng cặp hộp `📘 KIẾN THỨC CHUẨN` vs `💡 VÍ DỤ MINH HỌA`)*.
- **2.2.** Giải phẫu 3 mảnh ghép BCTC theo Thông tư 49/2014/TT-NHNN:
  - Bảng Cân đối kế toán (`BS_100`–`BS_300`).
  - Báo cáo KQKD đặc thù ngân hàng (`IS_03 NII + IS_04 NFI + Ngoại hối/CK = TOI` → trừ `OPEX` ra `PPOP` → trừ `Chi phí dự phòng IS_13` ra `PBT` → `NPAT`). Giải thích thật kỹ khái niệm **PPOP** và lý do ngân hàng có thể lãi hoạt động rất to nhưng lãi ròng nhỏ đi hẳn vì trích lập dự phòng.
  - **Thuyết minh BCTC:** Tại sao phân loại nợ 5 nhóm Thông tư 11 và cơ cấu tiền gửi không kỳ hạn (`CASA`) phải tìm trong thuyết minh chứ không hiện hết trên bảng chính?
- **2.3.** Câu chuyện chuẩn hóa đằng sau Dashboard: Vai trò của bảng ánh xạ `coa_mapping.yaml` (gom các tên trường khác nhau giữa các nguồn về 1 mã chuẩn duy nhất).
- **Thực hành & Cầu nối sang Chương 3:** Mở `P6 Hồ sơ 360°` của `CTG` và `VCB`, đối chiếu dòng chảy `TOI → PPOP → PBT` với số thật kỳ `2026Q3` trong `00_project_facts.md`.

#### `03_chuong_3_7_chi_so_camels.md`
- **3.1.** Vì sao cơ quan quản lý và dân phân tích dùng khung **CAMELS** (6 chữ cái C–A–M–E–L–S)?
- **3.2.** Mổ xẻ 7 chỉ số xương sống theo cặp hộp chuẩn vs minh họa: `CAR`, `NPL`, `LLR`, `CIR`, `NIM (TTM)`, `ROE / ROAE (TTM)` *(nêu rõ quy ước mẫu số trung bình cộng VCSH 4 quý gần nhất trong `metrics_dictionary.yaml`)*, `CASA` (và `LDR` tham chiếu).
- **3.3.** Nghệ thuật đọc ghép cặp (vì sao đọc 1 chỉ số là tự đánh lừa mình) — minh họa sống động bằng số thật `2026Q3`:
  - `NIM` vs `NPL & LLR`: `VPB` (`NIM 5.09%`, `NPL 3.12%`, `LLR 53.99%`) vs `VCB` (`NIM 2.90%`, `NPL 0.71%`, `LLR 243.17%`).
  - `CASA` vs `NIM`: `MBB` (`CASA 34.24%`, `NIM 3.92%`) vs `KLB` (`CASA 5.98%`).
  - `ROE` vs `CIR`: `CTG` (`CIR 25.08%`, `ROE 21.94%`) vs `SGB` (`CIR 75.28%`, `ROE -0.76%`).
- **Thực hành & Cầu nối sang Chương 4:** Mở `P1 Toàn cảnh`, tìm thêm một cặp ngân hàng đối lập về bộ đệm rủi ro và hiệu quả chi phí. *(Cầu nối: Biết ngân hàng nào khỏe rồi, nhưng giá cổ phiếu đang đắt hay rẻ so với chính sức khỏe đó?)*

#### `04_chuong_4_dinh_gia_gordon_pb_roe.md`
- **4.1.** Vì sao định giá ngân hàng ưu tiên `P/B` thay vì chỉ dùng `P/E`?
- **4.2.** Nguồn gốc và trực giác mô hình Gordon Growth:
  $$\text{P/B}_{\text{hợp lý}} = \frac{\text{ROE} - g}{k_e - g}$$
  Giải thích cặn kẽ từng biến ($g$, $k_e$, tham số mặc định trong `metrics_dictionary.yaml` `Ke=13%, g=6%` vs thanh trượt UI `app.py` `Ke=14%, g=6%`) và **3 trường hợp mô hình Gordon bị nhiễu** ($k_e \le g$, ROE đột biến ngắn hạn, nợ xấu chưa trích lập làm "ảo" vốn chủ sở hữu).
- **4.3.** Bốn góc phần tư trên ma trận `P/B – ROE` gắn với mã thật `2026Q3`: *Vùng Kim Cương* (`CTG` `P/B 1.19x, ROE 21.94%`), *Chất lượng cao / Premium* (`VCB` `P/B 1.78x, ROE 17.34%`), *Bẫy giá trị* (`SHB`/`KLB`/`VAB` — rẻ nhưng cần soi kỹ chất lượng tài sản), *Định giá căng* (`STB`, `NVB`). Giải thích minh bạch sự khác biệt ngưỡng `ROE` (`18%` ở View `01` vs `15%` ở View `10`).
- **Thực hành & Cầu nối sang Chương 5:** Dùng máy tính Gordon trên `P2 Sàng lọc` với `MBB`, thay đổi $k_e$ từ `13%` lên `15%`.

---

### Phần III · Kiến Trúc Dữ Liệu, Chất Lượng & SQL (`Đợt 3 — Chương 5, 6`)

#### `05_chuong_5_kien_truc_medallion_va_dq.md`
- **5.1.** **Tư duy Kiến trúc Medallion (Bronze – Silver – Gold) ở mức thiết kế (Why, KHÔNG nhồi code ETL):**
  - Giải thích mạch lạc câu chuyện: muốn con số `NPL` hay `ROE` hiển thị ổn định và kiểm chứng được, dữ liệu phải đi qua 3 tầng tách bạch — **Bronze** (giữ nguyên bản để đối chiếu), **Silver** (chuẩn hóa khoản mục và lọc rác), **Gold** (mô hình bảng & SQL View tối ưu cho phân tích).
  - Giải thích kiến trúc phục vụ 2 chế độ (PostgreSQL 16 cục bộ & Parquet Snapshot `data_snapshot/`).
  - Kèm gợi ý cách nói ranh giới tự nhiên với giảng viên: sinh viên thiết kế luồng 3 tầng và làm chủ trực tiếp tầng Gold + BI.
- **5.2.** Tư duy Star Schema cho DA–BI (`dim_*` vs `fact_*`, `bank_sk` vs `ticker`, **Granularity** ngày vs quý) + sơ đồ ERD Mermaid của 5 bảng lõi trong repo.
- **5.3.** Thực tế dữ liệu bẩn & cách hệ thống giao tiếp trung thực với người dùng:
  - 3 bài toán thật đã xử lý (đồng bộ `bank_sk`, tách Flow vs Stock của dự phòng, và xử lý thiếu/lệch thuyết minh PDF `2026Q3`: `21 VERIFIED`, `4 WARNING`, `1 VERIFIED_H1_FALLBACK` của `OCB`, `1 VERIFIED_BANK_ONLY_SCOPE` của `TCB`).
  - Bảng giải nghĩa đầy đủ cột `Thuyết minh` tiếng Việt từ `format_pdf_note_label`.
- **Thực hành & Cầu nối sang Chương 6:** Soi cột `Thuyết minh` trên `P1 Toàn cảnh` cho `OCB`, `TCB`, `MBB`, `CTG`.

#### `06_chuong_6_sql_phan_tich_thuc_chien.md`
- **6.1.** 5 công cụ SQL xương sống của dân DA–BI (`INNER/LEFT JOIN`, `CTE WITH`, `GROUP BY`, `CASE WHEN + NULLIF + COALESCE`, và Window Functions `ROW_NUMBER / PERCENT_RANK / LAG`) giải thích bằng cặp hộp chuẩn vs minh họa trên chính schema dự án.
- **6.2.** Mổ xẻ từng khối lệnh của **3 SQL View thật tầng Gold** (lấy nguyên văn từ `00_project_facts.md`):
  - `01_view_gordon_pb_roe_matrix.sql` (`NULLIF` chống chia 0 & 4 góc phần tư).
  - `02_view_camels_radar_ranking.sql` (chuẩn hóa tên cột cho Radar).
  - `08_view_earnings_quality_breakdown.sql` (vì sao dùng `JOIN` với `dim_bank` nhưng `LEFT JOIN` với `fact_quarterly_banking_ratios`).
- **6.3.** Ví dụ thực chiến nâng cao: Câu truy vấn dùng `CTE + PERCENT_RANK()` xếp hạng phân vị 0–100 cho 27 ngân hàng kỳ `2026Q3` (phân biệt chiều *càng cao càng tốt* vs *càng thấp càng tốt*).
- **Thực hành & Cầu nối sang Chương 7:** Tự viết từ trang trắng 1 câu SQL lọc các ngân hàng `2026Q3` đạt `ROE >= 15%`, `NPL <= 2%`, `LLR >= 80%` (kèm đáp án chuẩn cuối chương).

---

### Phần IV · Thiết Kế Dashboard & Case Study Thực Chiến (`Đợt 4 — Chương 7, 8`)

#### `07_chuong_7_tu_duy_thiet_ke_dashboard.md`
- **7.1.** Tư duy chọn biểu đồ theo câu hỏi nghiệp vụ (đối chiếu đúng 16 thẻ biểu đồ thật trên `P1, P2, P3, P6`).
- **7.2.** Kiến trúc phễu phân tích Top-Down 4 bước (**`P1 Toàn cảnh` → `P2 Sàng lọc` → `P3 So sánh` → `P6 Hồ sơ 360°`**): lý giải vì sao không dồn hết vào 1 màn hình.
- **7.3.** UX giảm tải nhận thức & giữ niềm tin người dùng: vai trò nút `💡 Chi tiết` 2 tab, cơ chế đồng bộ cross-filtering khi chọn dòng, và cách hiển thị trạng thái `Thuyết minh` không gây nhiễu.
- **Thực hành & Cầu nối sang Chương 8:** Mở nút `💡 Chi tiết` trên 2 biểu đồ bất kỳ ở `P1` và `P2`, thử tự giải thích lại ý nghĩa bằng lời của mình.

#### `08_chuong_8_thuc_chien_4_trang_va_case_study.md`
- **8.1.** Cách đọc nhanh và chọn điểm nhấn khi trình bày 4 trang `P1, P2, P3, P6`.
- **8.2.** **Case Study xuyên suốt bằng 100% số thật `2026Q3`:**
  - *Câu hỏi:* "Trong `2026Q3`, những ngân hàng nào vừa cân bằng tốt giữa hiệu quả sinh lời & bộ đệm rủi ro, vừa có mức định giá `P/B` hợp lý so với mặt bằng?"
  - *Bước 1 (`P1`):* Nhìn bức tranh phân hóa 3 nhóm; nhận diện vùng rủi ro (`VPB` `NPL 3.12%`, `STB` `NPL 7.33%`, `SGB` `ROE -0.76%`).
  - *Bước 2 (`P2`):* Áp bộ lọc `Rẻ & An toàn` (`value_safe`) + ma trận `P/B vs ROE` → loại bẫy `VPB` (`NIM 5.09%` nhưng `NPL 3.12%, LLR 54.0%`), rút về nhóm ứng viên **`CTG`** (`P/B 1.19x, ROE 21.94%`) và **`MBB`** (`P/B 1.23x, ROE 21.25%`) đặt cạnh chuẩn phòng thủ **`VCB`** (`P/B 1.78x, NPL 0.71%, LLR 243.2%`).
  - *Bước 3 (`P3`):* Đối chiếu `CTG – MBB – VCB` qua Radar CAMELS & Bảng đối đầu: `MBB` dẫn đầu `CASA 34.24%` & `NIM 3.92%`; `CTG` vượt trội về `ROE 21.94%`, `CIR 25.08%`, `P/B 1.19x`; `VCB` dẫn đầu an toàn (`NPL 0.71%, LLR 243.2%`).
  - *Bước 4 (`P6`):* Kiểm chứng chuỗi lịch sử 35 quý, cơ cấu dư nợ 5 nhóm TT11, dòng chảy `TOI → PBT` và nhãn `Thuyết minh` (`CTG: ✓ 2026Q3`, `MBB: Đang rà soát`).
  - *Chốt 3 phát hiện (Insights) khách quan có con số cụ thể.*
- **Thực hành & Cầu nối sang Chương 9:** Tự lặp lại phễu 4 bước với cặp `ACB` vs `TCB`.

---

### Phần V & Phụ Lục · Thuyết Trình 12 Phút & Phản Biện (`Đợt 5 — Chương 9 + Phụ Lục A, B`)

#### `09_chuong_9_kich_ban_12_phut_va_phan_bien.md`
- **9.1. Khoanh vùng bảo vệ Đồ án II (Phân biệt 4 vai trò & phạm vi làm chủ):** Giải thích rõ vì sao trong buổi bảo vệ sinh viên chọn định vị **DA–BI** (làm chủ tầng Gold, SQL Views, bộ chỉ số, thiết kế BI và 4 trang lõi), còn DE crawler/scheduler, `P0`, `P4`, `P5` chỉ là phần mở rộng / đầu vào.
- **9.2. Kịch bản chi tiết trọn bộ 12 Slide (12–13 phút, đúng khung 10–15 phút):**
  - Đủ từng Slide 1 → 12 (*Tiêu đề*, *Thời lượng gợi ý*, *Nội dung gạch đầu dòng ngắn*, *Lời thoại tự nhiên*, *Điểm hội đồng chấm*, *Kế hoạch B nếu demo trục trặc*).
  - **Slide 2:** Đặt bài toán theo 4 tầng chuẩn & khoảng trống so với `CafeF`, `FireAnt`, `vnstock`, `FiinPro`.
  - **Slide 3:** Kiến trúc dữ liệu 3 tầng Bronze – Silver – Gold ở mức **Why** + câu rào ranh giới minh bạch.
  - **Slide 7–10:** Demo Case Study `2026Q3` xuyên suốt 4 trang `P1 → P2 → P3 → P6`.
  - **Slide 11:** **Phương pháp triển khai AI-Assisted (Human-in-the-Loop) & 3 lớp kiểm chứng độ tin cậy** (lấy đủ dẫn chứng thật từ Mục 7 của `00_project_facts.md`: xóa nguồn rỗng, chặn lỗi từ khóa `"Vibrant HCMC"`/`"Bộ Công Thương"`, thay nhãn DQ tiếng Anh gây hoang mang, nâng cấp `💡 Chi tiết` KaTeX & khóa bằng 38 test tự động).
- **9.3. Ngân hàng 20 Câu hỏi Phản biện Sát sườn nhất** (chia 4 nhóm: `6` Nghiệp vụ, `5` Dữ liệu & SQL, `4` Thiết kế Dashboard & Insights, **`5` Câu hỏi xoáy về việc sử dụng AI & hạn chế đồ án**), mỗi câu có: *Ý đồ giảng viên* → *Khung trả lời 3 bước trung thực* → *Điều cấm nói*.
- **9.4. Checklist "Sẵn sàng ra hội đồng"** trước ngày bảo vệ.

#### `10_phu_luc_a_cheat_sheet_cong_thuc.md`
- Bảng tra cứu 1 trang toàn bộ chỉ số (`CAR, NPL, LLR, CIR, NIM, ROE, CASA, LDR, P/B, Gordon`): công thức chuẩn, nguồn `coa_mapping`, ngưỡng tham chiếu, và bẫy đọc nhầm.

#### `11_phu_luc_b_ban_do_file_repo.md`
- Bảng tra cứu 10 giây: Thầy hỏi mục nào → mở đúng file nào, dòng nào trong repo.

---

## 5. Bộ Prompt Bàn Giao Copy-Paste Cho Đúng 3 Đoạn Chat

### Chat #1 — `Role B` (Tác giả Xuyên suốt · Mở 1 chat mới trên **Bể Gemini**, chọn `Gemini 4 Neon Medium` — hoặc `Gemini 4 Neon High` riêng cho Đợt 1 để tạo mẫu văn phong chuẩn rồi hạ về `Medium`)

#### Prompt Đợt 1 (Viết Chương 1 — Dừng để bạn đọc duyệt)
```text
Đọc kỹ 2 file:
1. docs/da_bi_handbook/00_MASTER_PLAN_AND_ROLES.md
2. docs/da_bi_handbook/00_project_facts.md

Bạn đóng vai **Role B — Tác giả Xuyên suốt của cuốn sách (Đợt 1: Calibration)**.
Nhiệm vụ lượt này:
- Viết file `docs/da_bi_handbook/01_chuong_1_bai_toan_va_cau_chuyen_san_pham.md` theo đúng đặc tả Phần I Mục 4 và Hợp đồng văn phong 6 nguyên tắc trong Master Plan.
- Yêu cầu quan trọng về chất lượng văn phong:
  1. Viết như một cuốn sách thật bằng văn xuôi kể chuyện cuốn hút, liền mạch, giải thích sâu sắc đến nơi đến chốn — TUYỆT ĐỐI KHÔNG chèn ước lượng số phút đọc, KHÔNG viết cụt lủn như gạch đầu dòng slide, KHÔNG ép ví dụ ẩn dụ gượng gạo.
  2. Giữ giọng bình tĩnh, sắc, thực tế — TUYỆT ĐỐI TRÁNH từ ngữ tâng bốc/hoa mỹ kiểu AI ("đột phá", "siêu công cụ", "toàn diện tuyệt đối", "vượt trội").
  3. Mở đầu bằng nghịch lý thật kỳ 2026Q3 (`VPB` vs `VCB` / `CTG` / `MBB`), đặt sản phẩm lên bàn cân thẳng thắn với `CafeF`, `FireAnt`, `Vietstock`, `vnstock`, `FiinPro/WiChart` để làm nổi bật 3 khoảng trống thực tế, và kết chương bằng các câu hỏi mở dẫn sang Dashboard & Chương 2.
  4. Không nhồi bảng 4 vai trò nghề nghiệp hay bài giảng Medallion hay 38 tests vào Chương 1.
  5. Mọi số liệu, tên trang, tên biểu đồ đều lấy từ `00_project_facts.md` (cấm dán code thô kiểu `{len(sub)}`).
- Sau khi viết xong, đánh dấu `[x]` ở dòng Chương 1 trong `00_MASTER_PLAN_AND_ROLES.md` và `README.md`, rồi DỪNG LẠI để tôi đọc duyệt văn phong trước khi viết tiếp.
```

#### Prompt Đợt 2 (Gửi tiếp ngay trong Chat #1 sau khi bạn đọc duyệt Chương 1)
```text
Tôi đã đọc duyệt Chương 1 (ghi chú chỉnh sửa nếu có: Không có / ...).
Bạn giữ nguyên mạch kể chuyện cuốn hút đó và thực hiện **Đợt 2**, viết lần lượt 3 file của Phần II vào `docs/da_bi_handbook/`:
1. `02_chuong_2_bctc_ngan_hang.md`
2. `03_chuong_3_7_chi_so_camels.md`
3. `04_chuong_4_dinh_gia_gordon_pb_roe.md`

Lưu ý bắt buộc:
- Dùng cặp hộp `📘 KIẾN THỨC CHUẨN` vs `💡 VÍ DỤ MINH HỌA` đúng chỗ cho các khái niệm/công thức tài chính ngân hàng dễ nhầm, KHÔNG ép hộp vào các đoạn chuyển ý tự nhiên.
- Lấy 100% số liệu thật `2026Q3` & công thức từ `00_project_facts.md`, giữ nguyên tính trung lập (không khuyến nghị mua/bán).
- Đánh dấu `[x]` trong `00_MASTER_PLAN_AND_ROLES.md` và `README.md` khi xong.
```
*(Mẹo tiết kiệm quota: Sau khi Đợt 2 xong, gõ `/compact` ngay trong Chat #1 trước khi dán Prompt Đợt 3.)*

#### Prompt Đợt 3 (Gửi tiếp trong Chat #1 sau `/compact`)
```text
Đọc lại nhanh Mục 3 và Phần III Mục 4 trong `docs/da_bi_handbook/00_MASTER_PLAN_AND_ROLES.md` + Mục 5, Mục 6.2 trong `00_project_facts.md`.
Thực hiện **Đợt 3**, viết 2 file của Phần III:
1. `05_chuong_5_kien_truc_medallion_va_dq.md` (trình bày tư duy Bronze–Silver–Gold ở mức thiết kế Why, KHÔNG nhồi code ETL; Star Schema 5 bảng lõi; xử lý dữ liệu bẩn & bảng nhãn `Thuyết minh`).
2. `06_chuong_6_sql_phan_tich_thuc_chien.md` (5 công cụ SQL cốt lõi, mổ xẻ nguyên văn 3 SQL View `01`, `02`, `08` từ `00_project_facts.md`, ví dụ hoàn chỉnh `CTE + PERCENT_RANK()`, và bài tự viết SQL có đáp án).
Giữ đúng mạch sách tự nhiên & tách bạch chuẩn/ví dụ. Đánh dấu `[x]` vào Progress Tracker và `README.md` khi xong.
```
*(Gõ `/compact` ngay trong Chat #1 sau khi xong Đợt 3 nếu ngữ cảnh đã dài.)*

#### Prompt Đợt 4 (Gửi tiếp trong Chat #1)
```text
Thực hiện **Đợt 4**, viết 2 file của Phần IV dựa trên đúng tên 16 thẻ biểu đồ thật và số liệu thật `2026Q3` trong `00_project_facts.md`:
1. `07_chuong_7_tu_duy_thiet_ke_dashboard.md`
2. `08_chuong_8_thuc_chien_4_trang_va_case_study.md` (Case Study 4 bước `P1 → P2 → P3 → P6` đối chiếu `CTG`, `MBB`, `VCB`, `VPB`).
Giữ giọng trung lập tuyệt đối (không khuyến nghị mua/bán), không cắt xén thành slide gạch đầu dòng. Đánh dấu `[x]` vào Progress Tracker và `README.md` khi xong.
```

#### Prompt Đợt 5 (Gửi tiếp trong Chat #1)
```text
Thực hiện **Đợt 5**, hoàn thành Phần V & 2 Phụ lục:
1. `09_chuong_9_kich_ban_12_phut_va_phan_bien.md` (đưa vào đây phần phân định phạm vi DA–BI vs DE/DS/Web, đủ kịch bản 12 Slide gồm Slide 2 khoảng trống thị trường, Slide 3 Bronze–Silver–Gold mức Why, Slide 11 AI Human-in-the-Loop + 3 lớp kiểm chứng dẫn chứng từ Mục 7 của `00_project_facts.md`, và 20 câu phản biện 4 nhóm).
2. `10_phu_luc_a_cheat_sheet_cong_thuc.md`
3. `11_phu_luc_b_ban_do_file_repo.md`
Đánh dấu `[x]` vào Progress Tracker và `README.md` khi xong.
```

---

### Chat #2 — `Role D` (Biên Tập & Kiểm Định Độc Lập · Mở chat mới trên **Bể Claude**, chọn `Claude Sonnet 5.5 Medium` hoặc `Claude Opus 5.5 Medium`)
```text
Đọc `docs/da_bi_handbook/00_MASTER_PLAN_AND_ROLES.md` và `docs/da_bi_handbook/00_project_facts.md`.

Bạn đóng vai **Role D — Tổng Biên Tập & Fact-Check Auditor Độc Lập**.
Nhiệm vụ:
1. Kiểm tra toàn bộ 11 file (`01_...` đến `11_...`) và `README.md` trong `docs/da_bi_handbook/` bằng cả script Python kiểm định (Mục 6 Master Plan) lẫn đọc soi kỹ 7 tiêu chí:
   - Mọi con số 27 ngân hàng có khớp 100% `00_project_facts.md` không?
   - Lập luận có sắc sảo, liền mạch như một cuốn sách thật chưa? Có câu nào sáo rỗng/hoa mỹ kiểu AI ("đột phá", "siêu công cụ"...) hoặc gượng ép ví dụ ẩn dụ không?
   - Các khái niệm kỹ thuật trong Chương 2–6 có tách bạch rõ `📘 KIẾN THỨC CHUẨN` vs `💡 VÍ DỤ MINH HỌA` không? Chương 1–8 có còn dấu vết lỗi cũ (ước lượng phút đọc, `{len(sub)}`, nhồi 4 vai trò vào Ch1) không?
   - Có lọt câu khuyến nghị mua/bán cổ phiếu nào không (`adv_hits == 0`)?
   - Mọi đường dẫn file repo được trích dẫn có tồn tại thật (`os.path.exists`) không?
   - Cú pháp KaTeX (`\lvert`, `\$`) và Mermaid (bọc ngoặc kép label) có lỗi render nào không?
   - Số liệu/ngưỡng giữa Chương 3, 4, 6, 8, 9 có mâu thuẫn nhau không?
2. Tự tay sửa trực tiếp mọi lỗi số liệu và **gọt lại những đoạn văn khô cứng hoặc còn mùi AI** để cuốn sách tự nhiên, dễ hiểu nhất.
3. Gộp thêm 1 bản đọc liền mạch `docs/da_bi_handbook/FULL_DA_BI_HANDBOOK.md` (nối `README` + Chương 1–9 + Phụ lục A, B) để tiện xuất PDF.
4. Đánh dấu `[x]` trong `00_MASTER_PLAN_AND_ROLES.md` và xuất bảng tổng hợp Audit PASS/FAIL.
```

---

### Chat #3 — `Role E` (Hội Đồng Phản Biện Giả Lập · Mở chat mới sau khi bạn học xong, chọn `Claude Opus 5.5 Medium`)
```text
Đọc `docs/da_bi_handbook/00_project_facts.md` và `docs/da_bi_handbook/09_chuong_9_kich_ban_12_phut_va_phan_bien.md`.

Bạn đóng vai **Role E — Giảng viên Hội đồng Phản biện Đồ án II (khó tính nhưng công tâm)**.
Luật chơi bắt buộc:
- Hỏi tôi **từng câu một** (tổng 10 câu trải đều: Bài toán & khoảng trống thị trường, Nghiệp vụ ngân hàng, Tư duy Bronze–Silver–Gold, SQL tầng Gold, Case Study số thật 2026Q3, và câu hỏi xoáy về việc sử dụng AI).
- **KHÔNG BAO GIỜ đưa đáp án trước khi tôi trả lời.**
- Sau mỗi câu trả lời của tôi: chấm nhanh theo 3 tiêu chí *(Độ chuẩn kiến thức / Độ trung thực phạm vi / Độ lưu loát)*, chỉ rõ 1 lỗ hổng nếu có (có thể hỏi vặn thêm 1 câu phụ nếu tôi trả lời mơ hồ), rồi mới chuyển sang câu tiếp theo.
- Cuối buổi chấm tổng điểm sẵn sàng bảo vệ `/10` và liệt kê chính xác những chương tôi cần đọc lại.
Hãy bắt đầu bằng Câu hỏi số 1!
```

---

## 6. Script Kiểm Định Tự Động Cho `Role D`

```powershell
Set-Location 'd:\Do_an_II\vietnam-banking-lakehouse-bi'
D:\Do_an_II\Stock_Analysis\.venv\Scripts\python.exe -c "
import glob, os, re
files = sorted(glob.glob('docs/da_bi_handbook/[0-9][0-9]_*.md'))
print('Found numbered files:', len(files))
advisory_re = re.compile(r'(nên mua|khuyến nghị mua|bán ngay|cắt lỗ ngay|chốt lời ngay)', re.I)
for f in files:
    txt = open(f, encoding='utf-8').read()
    has_std = '📘 KIẾN THỨC CHUẨN' in txt
    has_ex = '💡 VÍ DỤ MINH HỌA' in txt
    has_raw_tpl = '{len(sub)}' in txt or 'phút đọc' in txt
    adv = advisory_re.findall(txt)
    words = len(txt.split())
    print(f'{os.path.basename(f):52s} | words={words:4d} | std={has_std} | ex={has_ex} | stale_err={has_raw_tpl} | adv_hits={len(adv)}')
"
```
