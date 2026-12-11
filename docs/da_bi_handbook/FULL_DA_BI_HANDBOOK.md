# 📘 Cẩm Nang Tự Học DA–BI: Phân Tích Cổ Phiếu Ngân Hàng Việt Nam (Đồ Án II)

> **Đề tài Đồ án II:** *Xây dựng hệ thống phân tích dữ liệu và báo cáo thông minh (BI) cho nhóm cổ phiếu ngành Ngân hàng Việt Nam*.
> **Mục tiêu:** Giúp người bắt đầu từ con số 0 hiểu trọn câu chuyện bài toán thực tế, nắm chắc nghiệp vụ ngân hàng, đọc/viết được SQL tầng Gold, làm chủ thiết kế Dashboard **5 trang · 19 thẻ** (`4` trang lõi phân tích cơ bản + `1` trang bổ trợ thị trường) và tự tin bảo vệ Đồ án II trong **10–15 phút** (12 Slide).
>
> **Điểm tựa dữ liệu:** Mọi con số, công thức, SQL View và Case Study trong cuốn sách đều trích từ [00_project_facts.md](00_project_facts.md) (27 ngân hàng niêm yết Việt Nam, 35 quý `2018Q1–2026Q3`).

---

## 1. Cách Đọc Sách Để Hiểu Nhanh Mà Không Nhầm Kiến Thức Chuẩn

- Các chương được viết theo mạch kể chuyện nối tiếp nhau — mỗi chương giải quyết một nút thắt tự nhiên từ bài toán thực tế đến thiết kế và bảo vệ.
- Riêng ở những **khái niệm chuyên môn hoặc công thức dễ hiểu nhầm**, sách tách bạch bằng hai hộp riêng biệt:
  1. **📘 KIẾN THỨC CHUẨN (`[!IMPORTANT]`):** Định nghĩa chính xác tuyệt đối, công thức KaTeX và nguồn khoản mục chuẩn (Thông tư 49/NHNN, SQL chuẩn) — **dùng để viết báo cáo và trả lời hội đồng**.
  2. **💡 VÍ DỤ MINH HỌA (`[!TIP]`):** Tình huống thực tế hoặc phép ví gần gũi giúp hình dung cơ chế — **chỉ để minh họa, không dùng làm định nghĩa học thuật**.

---

## 2. Mục Lục Bộ Sách & Tài Liệu Điều Phối

### Tài Liệu Tham Chiếu Nền
- [00_MASTER_PLAN_AND_ROLES.md](00_MASTER_PLAN_AND_ROLES.md) — Kế hoạch tổng thể, quy chuẩn biên soạn & bảng theo dõi tiến độ trong repo.
- [00_project_facts.md](00_project_facts.md) — Toàn bộ số liệu thật `2026Q3` của 27 ngân hàng, chuỗi lịch sử Case Study, công thức & toàn văn 4 SQL Views tầng Gold.

### Phần I: Bài Toán Thực Tế & Câu Chuyện Sản Phẩm
- [01_chuong_1_bai_toan_va_cau_chuyen_san_pham.md](01_chuong_1_bai_toan_va_cau_chuyen_san_pham.md) — **Chương 1:** Nghịch lý ngành ngân hàng `2026Q3`, khoảng trống thị trường so với `CafeF`/`FireAnt`/`vnstock`/`FiinPro`, chân dung người dùng và các câu hỏi mở dẫn đường.

### Phần II: Nền Tảng Nghiệp Vụ Ngân Hàng (Từ Số 0)
- [02_chuong_2_bctc_ngan_hang.md](02_chuong_2_bctc_ngan_hang.md) — **Chương 2:** Cách ngân hàng hoạt động & giải phẫu BCTC (TT49 & `config/business_reference/coa_mapping.yaml`).
- [03_chuong_3_7_chi_so_camels.md](03_chuong_3_7_chi_so_camels.md) — **Chương 3:** 7 chỉ số CAMELS xương sống & quy tắc đọc ghép cặp (`NIM–NPL`, `CASA–NIM`, `ROE–CIR`).
- [04_chuong_4_dinh_gia_gordon_pb_roe.md](04_chuong_4_dinh_gia_gordon_pb_roe.md) — **Chương 4:** Định giá ngân hàng theo ma trận `P/B–ROE` & mô hình Gordon Growth.

### Phần III: Nền Tảng Kỹ Thuật DA–BI (Kiến Trúc, Chất Lượng & SQL)
- [05_chuong_5_kien_truc_medallion_va_dq.md](05_chuong_5_kien_truc_medallion_va_dq.md) — **Chương 5:** Tư duy kiến trúc Bronze–Silver–Gold (Why), Star Schema & nhãn `Thuyết minh`.
- [06_chuong_6_sql_phan_tich_thuc_chien.md](06_chuong_6_sql_phan_tich_thuc_chien.md) — **Chương 6:** SQL phân tích thực chiến & mổ xẻ 3 SQL Views tầng Gold.

### Phần IV: Tư Duy Thiết Kế Dashboard & Thực Chiến Case Study
- [07_chuong_7_tu_duy_thiet_ke_dashboard.md](07_chuong_7_tu_duy_thiet_ke_dashboard.md) — **Chương 7:** Chọn biểu đồ, kiến trúc 5 trang – 19 thẻ (phễu Top-Down 4 bước + trang bổ trợ `P4`) & UX `💡 Chi tiết`.
- [08_chuong_8_thuc_chien_4_trang_va_case_study.md](08_chuong_8_thuc_chien_4_trang_va_case_study.md) — **Chương 8:** Thực chiến 4 trang lõi + bối cảnh `P4` & Case Study thật `2026Q3` (`CTG – MBB – VCB – VPB`).

### Phần V & Phụ Lục: Khoanh Phạm Vi, Kịch Bản 12 Phút & Phản Biện
- [09_chuong_9_kich_ban_12_phut_va_phan_bien.md](09_chuong_9_kich_ban_12_phut_va_phan_bien.md) — **Chương 9:** Phân định ranh giới DA–BI, kịch bản 12 Slide (gồm Slide 3 Kiến trúc & Slide 11 AI Human-in-the-Loop) + 20 câu phản biện.
- [10_phu_luc_a_cheat_sheet_cong_thuc.md](10_phu_luc_a_cheat_sheet_cong_thuc.md) — **Phụ lục A:** Bảng tra cứu công thức & ngưỡng đọc nhanh 1 trang.
- [11_phu_luc_b_ban_do_file_repo.md](11_phu_luc_b_ban_do_file_repo.md) — **Phụ lục B:** Bản đồ tra cứu 10 giây code/SQL thật trong repo.

---

# Chương 1 · Bài Toán Thực Tế & Câu Chuyện Sản Phẩm

## 1.1. Một nghịch lý thật mở đầu câu chuyện

Nếu lần đầu mở bảng số liệu báo cáo tài chính kỳ `2026Q3` của toàn bộ 27 ngân hàng thương mại niêm yết tại Việt Nam, rất có thể bạn sẽ dừng lại ở một nghịch lý tưởng như đi ngược lẽ thường.

Ở góc bảng lợi nhuận biên, `VPB` (VPBank) đứng đầu toàn ngành về biên lãi thuần với `NIM = 5.09%` — một mức sinh lời gộp trên tài sản sinh lãi mà không một ngân hàng nào khác trong số 26 cái tên còn lại chạm tới. Không chỉ có biên lãi dày, `VPB` còn vận hành khá gọn gàng với tỷ lệ chi phí trên thu nhập `CIR = 21.77%`, thuộc nhóm thấp nhất thị trường. Thế nhưng, khi nhìn sang cột định giá, thị trường chỉ trả cho `VPB` mức giá gấp `1.17` lần giá trị sổ sách (`P/B = 1.17x`).

Ở phía đối diện, `VCB` (Vietcombank) có biên lãi thuần khiêm tốn hơn rất nhiều: `NIM = 2.90%`, thấp hơn `VPB` hơn hai điểm phần trăm. Tỷ lệ chi phí hoạt động của `VCB` cũng cao hơn rõ rệt (`CIR = 31.57%`), và thậm chí hiệu quả sinh lời trên vốn chủ sở hữu (`ROE = 17.34%`) cũng chỉ nhỉnh hơn `VPB` (`16.45%`) chưa đầy một điểm phần trăm. Ấy vậy mà thị trường vẫn sẵn sàng trả cho `VCB` mức `P/B = 1.78x`, cao hơn `VPB` hơn năm mươi phần trăm về hệ số định giá trên vốn chủ sở hữu.

Nếu câu chuyện chỉ dừng ở cặp `VPB – VCB`, người quan sát có thể vội kết luận rằng thị trường đang ưu ái ngân hàng quốc doanh lớn. Nhưng ngay khi đưa thêm hai cái tên nằm ở khoảng giữa vào cùng một khung hình, giả thuyết đó lập tức phải xem xét lại. `CTG` (VietinBank) — cũng là một ngân hàng quốc doanh thuộc nhóm `STATE_BIG4` — ghi nhận `ROE = 21.94%`, cao hơn đáng kể so với `VCB`, cùng tỷ lệ chi phí vận hành rất gọn (`CIR = 25.08%`), vậy mà `P/B` chỉ ở mức `1.19x`. Ngay bên cạnh đó, `MBB` (MBBank) thuộc nhóm ngân hàng thương mại cổ phần lớn (`TIER1_PRIVATE`) giữ được `ROE = 21.25%`, dẫn đầu toàn ngành về tỷ lệ tiền gửi không kỳ hạn (`CASA = 34.24%`) và duy trì `NIM = 3.92%`, nhưng thị trường cũng chỉ định giá quanh `P/B = 1.23x`.

| Ngân hàng | Nhóm quy mô | P/B | ROE | NIM | CIR | NPL | LLR | CASA | Nhãn `Thuyết minh` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `VPB` | `TIER1_PRIVATE` | 1.17x | 16.45% | 5.09% | 21.77% | 3.12% | 53.99% | 13.61% | `Đang rà soát` |
| `VCB` | `STATE_BIG4` | 1.78x | 17.34% | 2.90% | 31.57% | 0.71% | 243.17% | 33.07% | `✓ 2026Q3` |
| `CTG` | `STATE_BIG4` | 1.19x | 21.94% | 2.81% | 25.08% | 1.20% | 160.40% | 23.38% | `✓ 2026Q3` |
| `MBB` | `TIER1_PRIVATE` | 1.23x | 21.25% | 3.92% | 26.17% | 1.67% | 84.67% | 34.24% | `Đang rà soát` |

*Bảng 1.1: So sánh nhanh bốn ngân hàng tiêu biểu trong kỳ `2026Q3` (nguồn: dữ liệu báo cáo hợp nhất kỳ `2026Q3` trên hệ thống).*

Chỉ khi liếc sang hai cột tiếp theo — tỷ lệ nợ xấu (`NPL`) và tỷ lệ bao phủ nợ xấu (`LLR`) — bức màn sau mức giá kia mới bắt đầu hé lộ.

Mức `NIM 5.09%` của `VPB` không phải là kết quả ngẫu nhiên; nó phản ánh khẩu vị tín dụng gắn với những phân khúc có lãi suất cho vay cao hơn nhưng rủi ro cũng cao hơn. Tại kỳ `2026Q3`, tỷ lệ nợ xấu của `VPB` ở mức `3.12%` (vượt mốc tham chiếu `3%`), trong khi quỹ dự phòng rủi ro mới chỉ che phủ được hơn một nửa số nợ xấu đó (`LLR = 53.99%`). Mở sâu thêm lớp thuyết minh báo cáo tài chính, bức tranh càng đòi hỏi sự cẩn trọng: nợ nhóm 2 — lớp nợ "cần chú ý" thường đứng ngay trước cửa ngõ chuyển thành nợ xấu — đang ở mức `3.68%` tổng dư nợ (`43,181.6` tỷ đồng), tỷ trọng cho vay bất động sản chiếm `24.01%`, còn báo cáo kiểm toán mang ý kiến có đoạn nhấn mạnh. Theo chuỗi thời gian từ `2024Q1` đến `2026Q3`, `VPB` đã đi một chặng dài: `NPL` giảm từ vùng quanh `5%` (`5.08%` ở `2024Q2`) xuống `3.12%`, còn `ROE` tăng từ `8.86%` lên `16.45%`. Dù vậy, phần rủi ro còn lại trên bảng cân đối là một lời giải thích hợp lý cho việc thị trường chưa trả mức `P/B` cao hơn.

Ngược lại, mức `P/B = 1.78x` của `VCB` đi cùng một bảng cân đối có chất lượng tài sản và độ dày phòng thủ nổi bật trong ngành. Nợ xấu của `VCB` chỉ ở mức `0.71%` — thấp nhất trong toàn bộ 27 ngân hàng — và tỷ lệ bao phủ nợ xấu lên tới `243.17%`, đồng nghĩa với mỗi đồng nợ xấu trên sổ sách đang có gần hai đồng rưỡi dự phòng đứng sau che chắn. Nợ nhóm 2 chỉ vỏn vẹn `0.28%`, tỷ trọng trái phiếu doanh nghiệp trên dư nợ gần như không đáng kể (`0.37%`), và nguồn vốn giá rẻ `CASA` duy trì bền bỉ ở mức `33.07%`. Với cấu trúc đó, `VCB` không cần phải cho vay ở những phân khúc lãi suất thật cao để ép `NIM` lên `5%`; ngân hàng này chấp nhận biên lãi mỏng hơn và đổi lại giữ được nợ xấu thấp cùng bộ đệm dự phòng dày.

Và chính ở khoảng giữa của hai thái cực ấy, câu chuyện trở nên thú vị nhất đối với một người làm phân tích dữ liệu tài chính. `CTG` đang có bộ đệm dự phòng đứng thứ hai toàn ngành (`LLR = 160.40%`), nợ xấu kiểm soát chặt ở `1.20%`, nợ nhóm 2 ở mức `1.08%`, đồng thời `ROE` nhích lên từ `16.17%` (`2024Q1`) tới `21.94%` (`2026Q3`) trong khi `P/B` đã lùi từ vùng đỉnh `1.91x` (`2025Q3`) về `1.19x`. Trong khi đó, `MBB` lại sở hữu lợi thế nguồn vốn rẻ nhất hệ thống (`CASA = 34.24%`) giúp giữ `NIM 3.92%` và `ROE 21.25%` ở mức giá `P/B = 1.23x`, nhưng đi kèm những điểm cần soi kỹ hơn trong thuyết minh như tỷ trọng trái phiếu doanh nghiệp (`14.77%`), cho vay bất động sản (`13.96%`), `LLR` ở mức `84.67%` và trạng thái thuyết minh kỳ mới vẫn đang gắn nhãn `Đang rà soát`.

Mở rộng góc nhìn ra toàn bộ 27 ngân hàng kỳ `2026Q3`, sự phân hóa còn sắc nét hơn nữa: có những cổ phiếu mang hệ số `P/B` thấp nhất ngành như `SHB` (`0.66x`, `ROE = 18.56%`) nhưng đi cùng `CASA` mỏng (`7.08%`) và `NPL` trên `2.2%`; lại có những trường hợp định giá trên `2x` dù lợi nhuận rất mỏng và nợ xấu cao như `STB` (`P/B = 2.03x`, `ROE = 2.46%`, `NPL = 7.33%`, `LLR = 34.83%`); hay ở nhóm ngân hàng nhỏ, `SGB` ghi nhận `ROE = -0.76%` với chi phí hoạt động ngốn tới `75.28%` tổng thu nhập.

Tất cả những con số thật ấy dẫn thẳng tới bài toán cốt lõi của người phân tích cổ phiếu ngân hàng: **làm thế nào để phân biệt một ngân hàng đang định giá hợp lý với chất lượng tăng trưởng bền vững, một "bẫy giá trị" (Value Trap) trông có vẻ rẻ nhưng bảng cân đối suy yếu, và một mô hình biên lãi cao nhưng thực chất đang đánh đổi bằng rủi ro nợ xấu?**

Câu hỏi đó nghe có vẻ đơn giản, nhưng trên thực tế lại không thể trả lời bằng một chỉ số đơn lẻ hay một màn hình bảng giá thông thường. Và đó cũng chính là lý do dự án này ra đời.

---

## 1.2. Đặt sản phẩm lên bàn cân thị trường

Trước khi xây dựng bất kỳ công cụ phân tích dữ liệu nào, câu hỏi công bằng đầu tiên cần tự đặt ra là: *thị trường chứng khoán Việt Nam đâu có thiếu công cụ tra cứu tài chính, vậy sản phẩm này thực sự giải quyết thêm được việc gì?*

Để trả lời thẳng thắn, ta cần ghi nhận đúng giá trị của các nền tảng hiện có thay vì phủ nhận chúng.

Nhóm đầu tiên là các cổng thông tin đại chúng quen thuộc như **CafeF**, **FireAnt** và **Vietstock**. Đây là những công cụ rất tiện lợi cho nhu cầu tra cứu nhanh hằng ngày: xem giá khớp lệnh, đọc tin tức doanh nghiệp, kiểm tra lịch chia cổ tức, hoặc mở nhanh bảng báo cáo tài chính và vài chỉ số cơ bản (`P/E`, `P/B`, `ROE`) của từng mã riêng lẻ. Điểm mạnh lớn nhất của nhóm này là tốc độ tiếp cận và mức độ phổ cập; gần như bất kỳ ai tham gia thị trường đều dùng qua ít nhất một trong ba nền tảng này.

Nhóm thứ hai là các thư viện mã nguồn mở dành cho dân kỹ thuật, tiêu biểu là **vnstock** trên hệ sinh thái Python. Với người thành thạo lập trình và xử lý dữ liệu, `vnstock` là một nguồn kéo dữ liệu thô rất hữu ích để tự xây dựng notebook phân tích, chạy mô hình định lượng hoặc tự động hóa việc thu thập dữ liệu thị trường.

Nhóm thứ ba là các nền tảng dữ liệu chuyên sâu hướng tới định chế tài chính như **FiinPro** hay **WiChart**. Nhóm này cung cấp kho dữ liệu ngành sâu, nhiều chỉ tiêu đặc thù ngân hàng và lịch sử dài để phục vụ các chuyên viên phân tích tại công ty chứng khoán, quỹ đầu tư hoặc ngân hàng. Tuy nhiên, chi phí thuê bao của các nền tảng cấp tổ chức thường là rào cản lớn đối với sinh viên đang học phân tích tài chính hoặc nhà đầu tư cá nhân.

| Nhóm công cụ | Thế mạnh thực tế | Giới hạn đối với người tự học & nhà đầu tư cá nhân |
| :--- | :--- | :--- |
| `CafeF`, `FireAnt`, `Vietstock`, `SSI iBoard` | Tra cứu giá, tin tức, BCTC nhanh; `FireAnt` và `SSI iBoard` có sẵn bộ lọc cổ phiếu và một số công cụ so sánh chỉ số cơ bản miễn phí hoặc theo gói. | Phần dữ liệu chuyên ngành ngân hàng (như quy trình 4 bước gắn với đối soát 5 nhóm nợ thuyết minh PDF và công thức ánh xạ chuẩn hóa "hộp trắng") thường tách rời hoặc nằm ở gói trả phí. |
| `vnstock` | Linh hoạt, miễn phí để kéo dữ liệu thô bằng Python phục vụ tự phân tích. | Đòi hỏi kỹ năng lập trình và tự làm sạch, chuẩn hóa dữ liệu; không có sẵn luồng giao diện phân tích trực quan Top-Down. |
| `FiinPro`, `WiChart` | Dữ liệu sâu, chuyên nghiệp, phủ rộng nhiều chỉ tiêu tài chính và vĩ mô. | Chi phí bản quyền cao hướng tới tổ chức; quy trình tùy biến theo câu hỏi học thuật cá nhân bị giới hạn trong khuôn gói thuê bao. |
| **Dashboard dự án này** | Kết nối liền mạch định giá, chất lượng sinh lời, rủi ro & thuyết minh của 27 ngân hàng trên một phễu 4 bước, minh bạch công thức và miễn phí tự chủ. | Tập trung chuyên sâu đúng 1 ngành (27 ngân hàng niêm yết Việt Nam) thay vì phủ toàn bộ hàng nghìn cổ phiếu mọi lĩnh vực. |

*Bảng 1.2: Đặt Dashboard phân tích ngân hàng Việt Nam lên bàn cân với các nhóm công cụ phổ biến trên thị trường.*

Khi đặt các lựa chọn này cạnh nhau, ba khoảng trống rất thực tế bắt đầu lộ diện đối với người học phân tích tài chính ngân hàng và nhà đầu tư cá nhân nghiêm túc. Dashboard trong cuốn sách này được thiết kế để đi thẳng vào đúng ba khoảng trống đó.

### Khoảng trống 1: Chống thiên lệch chỉ số đơn lẻ

Sai lầm phổ biến nhất khi phân tích ngân hàng trên các trang tra cứu đại chúng là đọc từng con số tách rời nhau. Hôm nay người xem thấy một ngân hàng có `P/B` dưới `1.0x` liền nghĩ là rẻ; hôm khác lại thấy một mã có `NIM` trên `5%` liền đánh giá là sinh lời tốt. Với ngành ngân hàng, cách nhìn rời rạc đó rất dễ dẫn tới kết luận lệch lạc, bởi mọi con số trên báo cáo đều liên đới chặt chẽ với nhau.

Thay vì để người dùng phải mở bốn, năm tab trình duyệt khác nhau rồi tự ghi ra giấy nháp, Dashboard đặt liền mạch ba trục đánh giá trên cùng một luồng theo dõi: **Định giá** (`P/B` đặt cạnh `ROE` qua mô hình Gordon), **Chất lượng sinh lời và vận hành** (`NIM`, `CIR`, `ROE`, `CASA`), và **Bộ đệm rủi ro cùng lớp Thuyết minh BCTC** (`NPL`, `LLR`, nợ nhóm 2, tỷ trọng trái phiếu doanh nghiệp và dư nợ cho vay bất động sản). Nhờ vậy, câu chuyện `VPB` có `NIM 5.09%` nhưng `NPL 3.12%` và `LLR 53.99%`, hay `MBB` có `ROE 21.25%` nhưng cần nhìn thêm `14.77%` trái phiếu doanh nghiệp, đều hiện ra ngay trong cùng một mạch quan sát thay vì bị bỏ sót ở các trang rời rạc.

### Khoảng trống 2: Minh bạch "hộp trắng" (White-box) thay vì hộp đen

Trên nhiều trang web tài chính, người dùng nhìn thấy một con số `ROE = 21.94%` hay `NPL = 1.20%` xuất hiện sẵn, nhưng rất khó biết mẫu số của `ROE` lấy vốn chủ sở hữu cuối kỳ hay bình quân bốn quý gần nhất, liệu `NPL` có khớp với bản thuyết minh PDF quý mới hay đang dùng số ước tính, và vì sao cùng một ngân hàng nhưng hai trang web lại hiển thị lệch nhau vài phần trăm. Khi con số nằm trong một "hộp đen", người học phân tích không thể tự tin dùng nó để lập luận, càng không thể giải trình khi bị chất vấn.

Hệ thống này chọn cách tiếp cận **"hộp trắng" (White-box)** ở hai điểm cụ thể ngay trên giao diện. Thứ nhất, mỗi thẻ biểu đồ đều đi kèm nút `💡 Chi tiết` cho phép mở ra hai lớp thông tin: hướng dẫn cách đọc nhanh biểu đồ và định nghĩa công thức chuẩn hóa lấy từ từ điển chỉ số `config/contracts/metrics_dictionary.yaml` của hệ thống (ví dụ ghi rõ `ROE` tính theo lợi nhuận sau thuế trượt bốn quý chia trung bình cộng vốn chủ sở hữu bốn quý gần nhất). Thứ hai, thay vì im lặng hiển thị số liệu khi dữ liệu thuyết minh có khác biệt về phạm vi hoặc kỳ công bố, bảng dữ liệu luôn gắn cột trạng thái `Thuyết minh` bằng các nhãn tiếng Việt rõ nghĩa (trong kỳ `2026Q3` hiện diện bốn nhãn trên tổng số sáu nhãn của bộ quy ước): `✓ 2026Q3` (đã đối chiếu khớp kỳ mới nhất — hiện gồm 21 ngân hàng), `✓ 2026Q3 (NH Mẹ)` (kiểm chứng theo phạm vi ngân hàng mẹ riêng lẻ như `TCB`), `6T/2026 (Soát xét)` (dùng kỳ bán niên soát xét gần nhất khi thuyết minh quý mới chưa đồng bộ xong như `OCB`), và `Đang rà soát` (nhắc người đọc kiểm tra đối chiếu thêm do có sai lệch nhỏ giữa thuyết minh PDF và tổng hợp tự động như `MBB`, `VPB`, `ACB`, `VAB`). Sự thẳng thắn này giúp người đọc biết chính xác mình đang đứng trên nền dữ liệu chắc chắn tới đâu.

### Khoảng trống 3: Khép kín luồng phân tích Top-Down và miễn phí tự chủ

Người dùng cá nhân thường mắc kẹt giữa hai thái cực: nếu dùng công cụ miễn phí đại chúng thì thiếu chiều sâu và thiếu cấu trúc so sánh ngành; nếu muốn phân tích sâu theo ý mình thì hoặc phải biết lập trình Python để tự kéo và làm sạch dữ liệu như khi dùng `vnstock`, hoặc phải chi trả phí thuê bao tổ chức cho các hệ thống như `FiinPro` và `WiChart`.

Dashboard này khép kín một quy trình phân tích từ trên xuống (**Top-Down**) gồm bốn bước rõ ràng — *Nhìn toàn ngành → Sàng lọc → So sánh đối đầu → Phân tích chuyên sâu ngân hàng* (đi kèm một trang bổ trợ theo dõi bối cảnh thị trường, vĩ mô và tin tức) — mà người sử dụng không cần viết một dòng mã nào, cũng không gặp rào cản chi phí bản quyền. Toàn bộ 27 ngân hàng niêm yết với chuỗi lịch sử 35 quý (`2018Q1–2026Q3`) được tổ chức sẵn thành một không gian làm việc thống nhất, đủ sâu để phục vụ tự học bài bản và đủ gọn để theo dõi định kỳ mỗi mùa báo cáo tài chính.

---

## 1.3. Sản phẩm hướng tới ai & Nguyên tắc trung lập

Một công cụ phân tích tốt không cố làm hài lòng mọi đối tượng cùng lúc. Dashboard và cuốn cẩm nang này được xây dựng cho hai nhóm người đọc rất cụ thể.

Nhóm thứ nhất là **sinh viên và người mới tự học phân tích tài chính – dữ liệu ngân hàng**. Phần lớn giáo trình trên lớp dừng ở định nghĩa lý thuyết hoặc các bảng ví dụ giả định gọn gàng, đến khi bước ra báo cáo thật của 27 ngân hàng Việt Nam lại thấy bỡ ngỡ vì tên khoản mục khác nhau, số liệu thuyết minh nằm rải rác trong file PDF hàng trăm trang, còn các chỉ số thì mâu thuẫn nhau như nghịch lý `VPB – VCB` vừa thấy ở đầu chương. Hệ thống giúp người học chạm thẳng vào dữ liệu thật, thấy ngay cách một khung phân tích chuẩn (như CAMELS hay ma trận định giá `P/B – ROE`) vận hành trên thực tế.

Nhóm thứ hai là **nhà đầu tư cá nhân muốn tự chủ quy trình đọc dữ liệu**, không muốn phụ thuộc vào những tin đồn thị trường hay các bài nhận định cảm tính thiếu dẫn chứng. Thay vì nghe một lời truyền miệng rằng "mã này đang rẻ", họ có thể tự mở màn hình, kiểm tra xem mức rẻ đó đi kèm `ROE` cải thiện hay nợ xấu đang phình to, đối chiếu lịch sử nhiều quý và tự rút ra góc nhìn độc lập cho riêng mình.

Gắn liền với đối tượng sử dụng đó là một nguyên tắc xuyên suốt toàn bộ Dashboard lẫn từng trang của cuốn sách này: **nguyên tắc trung lập nghiệp vụ (Non-Advisory)**.

Hệ thống này được thiết kế như một công cụ hỗ trợ quan sát, đối chiếu và đặt câu hỏi dựa trên dữ liệu lịch sử đã công bố — **không phải là dịch vụ tư vấn đầu tư và tuyệt đối không đưa ra khuyến nghị giao dịch cổ phiếu**. Xuyên suốt các chương sau, khi phân tích `CTG`, `MBB`, `VCB` hay `VPB`, mọi nhận định đều dừng lại ở việc mô tả khách quan trạng thái tài chính, làm rõ điểm mạnh, chỉ ra những vùng rủi ro hoặc dữ liệu cần kiểm chứng thêm. Một ngân hàng có `P/B` thấp và `ROE` cao không đồng nghĩa với kết luận chắc chắn giá cổ phiếu sẽ tăng trong ngắn hạn; ngược lại, một ngân hàng có nợ xấu cao hơn trung bình ngành vẫn có thể đang trong giai đoạn tái cơ cấu tích cực. Việc ra quyết định tài chính cuối cùng luôn thuộc về trách nhiệm và khẩu vị rủi ro riêng của từng cá nhân.

---

## 1.4. Những câu hỏi mở dẫn đường cho toàn cuốn sách

Nếu đọc lại bốn ví dụ ở đầu chương, bạn sẽ nhận ra quá trình phân tích một cổ phiếu ngân hàng thực chất là hành trình đi tìm câu trả lời cho bốn câu hỏi lớn theo thứ tự từ rộng đến hẹp. Trên Dashboard, bốn câu hỏi đó tương ứng trực tiếp với phễu bốn trang phân tích cốt lõi: **`P1 Toàn cảnh` → `P2 Sàng lọc` → `P3 So sánh` → `P6 Phân tích chuyên sâu ngân hàng`** (bổ trợ thêm bởi trang **`P4 Bối cảnh Thị trường & Thông tin`** khi cần đối chiếu diễn biến giá, vĩ mô và tin tức).

```mermaid
flowchart LR
    P1["P1 Toàn cảnh: 27 ngân hàng đang phân hóa ra sao?"] --> P2["P2 Sàng lọc: Ai rẻ thực chất, ai là bẫy giá trị?"]
    P2 --> P3["P3 So sánh: Đặt cạnh nhau, ai thắng ở trụ cột nào?"]
    P3 --> P6["P6 Phân tích chuyên sâu: Lợi nhuận và bộ đệm rủi ro có bền vững?"]
```

1. **Câu hỏi 1 (`P1 Toàn cảnh`):** *Trong kỳ `2026Q3`, toàn cảnh 27 ngân hàng đang phân hóa như thế nào giữa nhóm quốc doanh lớn (`3` mã niêm yết `BID`, `VCB`, `CTG`), nhóm thương mại cổ phần lớn và phần còn lại? Đâu là những cái tên nổi bật về quy mô, sinh lời hay đang phát tín hiệu cảnh báo về rủi ro?*
2. **Câu hỏi 2 (`P2 Sàng lọc`):** *Khi đặt mức định giá `P/B` lên cùng mặt phẳng với hiệu quả sinh lời `ROE` (kèm đường hồi quy OLS) và áp đồng thời các điều kiện an toàn về nợ xấu, dự phòng, nguồn vốn, đâu là những ngân hàng cân bằng được giữa mức giá hợp lý và sức khỏe tài chính — và đâu là những cái bẫy trông rẻ nhưng yếu?*
3. **Câu hỏi 3 (`P3 So sánh`):** *Khi đã lọc ra một nhóm nhỏ ứng viên — chẳng hạn đặt `CTG`, `MBB` và `VCB` lên cùng một bàn cân — mỗi ngân hàng đang dẫn đầu và đang đánh đổi ở trụ cột nào? Ai mạnh về nguồn vốn rẻ, ai gọn về chi phí, ai dày về dự phòng, và phong độ đó có giữ đều qua nhiều quý hay không?*
4. **Câu hỏi 4 (`P6 Phân tích chuyên sâu ngân hàng`):** *Đi sâu vào từng ngân hàng cụ thể qua chuỗi 35 quý và lớp thuyết minh báo cáo tài chính kỳ `2026Q3`: dòng lợi nhuận thực chất đến từ hoạt động lõi hay từ cắt giảm dự phòng, cơ cấu năm nhóm nợ hiện tại ra sao, và trạng thái `Thuyết minh` có điểm nào cần kiểm chứng lại trên báo cáo gốc không?*

Bốn câu hỏi này cũng chính là xương sống dẫn dắt toàn bộ cuốn sách. Nhưng trước khi mở màn hình Dashboard và bắt tay vào giải đáp chúng một cách bài bản, có một nền móng bắt buộc phải hiểu cho thật chắc.

Ở ngành sản xuất hay bán lẻ thông thường, nhiều người có thể nhìn doanh thu và lợi nhuận ròng là nắm được phần lớn câu chuyện. Với ngân hàng thì khác hoàn toàn: thứ mà doanh nghiệp bình thường gọi là "tiền mặt gửi vào" lại nằm ở bên **Nợ phải trả**, còn khoản "đem cho người khác vay" lại là **Tài sản** lớn nhất. Nếu chưa nắm rõ cấu trúc đặc thù đó, người đọc rất dễ bị đánh lừa bởi những con số đẹp trên bề mặt báo cáo kết quả kinh doanh.

Vì vậy, ở **Chương 2**, chúng ta sẽ tạm rời màn hình xếp hạng để bước vào bên trong báo cáo tài chính ngân hàng — giải mã xem một ngân hàng thực chất kiếm tiền từ đâu, chi phí vận hành và trích lập dự phòng ăn mòn lợi nhuận như thế nào, và vì sao những manh mối quan trọng nhất về rủi ro lại thường ẩn mình trong phần thuyết minh.

---

## Thực hành mở đầu: Một vòng làm quen với 4 trang lõi trên Dashboard

Trước khi sang Chương 2, bạn hãy mở Dashboard và dành ít phút đi qua bốn trang cốt lõi theo đúng thứ tự phễu phân tích. Ở bước này, bạn **chưa cần hiểu hết mọi công thức hay thuật ngữ**; mục tiêu duy nhất là quan sát xem bốn câu hỏi mở vừa nêu đang nằm ở đâu trên màn hình thật.

1. **Mở trang `P1 Toàn cảnh`:** Quan sát biểu đồ `Ngân hàng nào vừa sinh lời dày vừa an toàn (hoặc vận hành gọn nhất)?` và kéo xuống `Bảng xếp hạng Toàn cảnh 27 Ngân hàng (Chọn 1 dòng để phân tích chuyên sâu)`. Thử tìm đúng bốn cái tên `VPB`, `VCB`, `CTG`, `MBB` trong bảng, đối chiếu nhanh cột `P/B`, `ROE`, `NIM`, `NPL`, `LLR` và liếc sang cột `Thuyết minh` để thấy sự khác biệt giữa nhãn `✓ 2026Q3` của `VCB`, `CTG` với nhãn `Đang rà soát` của `VPB`, `MBB`.
2. **Chuyển sang trang `P2 Sàng lọc`:** Nhìn biểu đồ `Ngân hàng nào đang định giá rẻ so với khả năng sinh lời? (P/B vs ROE)` để thấy vị trí tương đối của bốn mã vừa rồi trên cùng một mặt phẳng, sau đó xem thẻ `Ngân hàng nào vượt nhiều tiêu chí nhất mà không dính rủi ro ẩn?`. Thử bấm vào nút `💡 Chi tiết` ở góc một thẻ biểu đồ bất kỳ để xem cách hệ thống giải thích công thức và nguồn chỉ số ngay trên giao diện.
3. **Chuyển sang trang `P3 So sánh`:** Chọn so sánh trực tiếp ba mã `CTG`, `MBB`, `VCB` (hoặc thêm `VPB`). Lướt nhanh qua `Mỗi ngân hàng đang mạnh và yếu ở trụ cột CAMELS nào? (Phân vị 0–100)`, `Bảng đối đầu trực diện: Mã nào thắng ở nhiều chỉ tiêu nhất? (Tô xanh ô Thắng)` và `Đối chiếu các khoản mục rủi ro từ Thuyết minh BCTC (%)` để thấy vì sao không có một ngân hàng nào đứng nhất ở mọi chỉ tiêu.
4. **Kết thúc ở trang `P6 Phân tích chuyên sâu ngân hàng`:** Chọn riêng một mã (ví dụ `CTG` hoặc `VPB`), lướt qua ba thẻ `Sức khỏe CAMELS & Quỹ đạo Nợ xấu – Dự phòng 35 Quý`, `Cơ cấu dư nợ 5 nhóm TT11 & Giải trình biến động LNST (Thuyết minh BCTC)` và `Dòng chảy Thu nhập TOI → PBT & Cân đối Tín dụng / Huy động`. Hãy ghi lại trong đầu một hoặc hai thuật ngữ khiến bạn tò mò nhất — chẳng hạn `PPOP`, `Nợ nhóm 2`, hay `CASA` — vì Chương 2 và Chương 3 sẽ lần lượt tháo gỡ trọn vẹn từng khái niệm đó.

---

# Chương 2 · Giải Phẫu Báo Cáo Tài Chính Ngân Hàng

## 2.1. Cú sốc đầu tiên khi mở báo cáo ngân hàng

Hầu hết những ai từng học kế toán doanh nghiệp thông thường đều gặp một khoảnh khắc khựng lại khi lần đầu mở Bảng cân đối kế toán của một ngân hàng thương mại.

Ở một công ty sản xuất hay bán lẻ, logic kế toán rất thuận trực giác: tiền mặt khách trả vào nằm bên **Tài sản**, hàng tồn kho và máy móc là **Tài sản**, còn tiền đi vay ngân hàng là **Nợ phải trả**. Nhưng khi bước sang báo cáo của `CTG` hay `VCB`, bảng cân đối dường như bị "lật ngược" hoàn toàn. Khoản **Tiền gửi của khách hàng** (`BS_203`) — số tiền hàng triệu cá nhân và doanh nghiệp đem vào quầy gửi — lại đứng chễm chệ ở phần **Nợ phải trả**. Ngược lại, khoản **Cho vay khách hàng** (`BS_104`) — số tiền ngân hàng đã giải ngân ra khỏi két cho người khác mượn — lại là mục **Tài sản** lớn nhất.

Nếu không hiểu tận gốc cú "lật ngược" này, mọi chỉ số tài chính ở các chương sau sẽ chỉ là những công thức học vẹt. Bản chất của vấn đề nằm ở chỗ: **ngân hàng không bán hàng hóa vật lý; hàng hóa của ngân hàng chính là tiền và quyền đòi nợ.**

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - Theo chuẩn mực kế toán Việt Nam và chế độ báo cáo tài chính đối với tổ chức tín dụng (Thông tư 49/2014/TT-NHNN và các văn bản sửa đổi, bổ sung), **Tài sản Có** là nguồn lực do ngân hàng kiểm soát và có khả năng mang lại lợi ích kinh tế trong tương lai; **Nợ phải trả** là nghĩa vụ hiện tại mà ngân hàng phải thanh toán từ các nguồn lực của mình.
> - **Cho vay khách hàng (`BS_104`)** được ghi nhận là **Tài sản** vì ngân hàng nắm giữ quyền hợp pháp đòi lại tiền gốc và thu lãi định kỳ từ bên vay.
> - **Tiền gửi của khách hàng (`BS_203`)** được ghi nhận là **Nợ phải trả** vì đó không phải tiền thuộc quyền sở hữu của ngân hàng; ngân hàng có nghĩa vụ hoàn trả gốc và trả lãi theo đúng kỳ hạn hoặc ngay khi khách hàng yêu cầu rút (đối với tiền gửi không kỳ hạn).
> - Phương trình cân đối kế toán vẫn giữ nguyên bản chất:
>   $$\text{Tổng Tài sản Có (BS\_100)} = \text{Tổng Nợ phải trả (BS\_200)} + \text{Tổng Vốn chủ sở hữu (BS\_300)}$$

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Hãy hình dung bạn mở một quỹ tín dụng nhỏ với `100` triệu đồng vốn tự có (Vốn chủ sở hữu). Bạn huy động thêm `900` triệu đồng tiền gửi tiết kiệm từ người dân và cam kết trả lãi `5%/năm` — khoản `900` triệu này bạn **đang nợ** người gửi, nên trên sổ sách nó là **Nợ phải trả**.
> - Sau đó, bạn đem tổng cộng `1,000` triệu đồng cho các hộ kinh doanh vay với lãi suất `9%/năm`. Khế ước nhận nợ có chữ ký của khách hàng chính là thứ đem lại dòng tiền `9%` về cho bạn hằng năm, nên nó là **Tài sản** sinh lời của bạn. Mỗi năm quỹ thu `90` triệu đồng tiền lãi cho vay và trả người gửi `45` triệu đồng tiền lãi huy động; phần chênh `45` triệu đồng đó chính là thu nhập lãi thuần cốt lõi.

Nhìn vào số liệu thật kỳ `2026Q3` của `CTG` trên hệ thống, cấu trúc này hiện ra rất rõ: tổng tài sản (`BS_100`) đạt `2,951.84` nghìn tỷ đồng, trong đó riêng dư nợ cho vay khách hàng (`BS_104`) đã chiếm `2,141.46` nghìn tỷ (gần `73%` tổng tài sản). Ở phía nguồn vốn, tiền gửi khách hàng (`BS_203`) đạt `1,944.30` nghìn tỷ, trong khi toàn bộ vốn chủ sở hữu (`BS_300`) chỉ là `207.47` nghìn tỷ — tương đương khoảng `7%` tổng tài sản.

Con số `7%` đó cũng hé lộ một đặc trưng sống còn thứ hai của ngành ngân hàng: **đòn bẩy tài chính rất cao**. Một doanh nghiệp sản xuất có nợ gấp 3–4 lần vốn chủ sở hữu thường đã bị xem là rủi ro cao, nhưng với một ngân hàng thương mại, tổng tài sản gấp hàng chục lần vốn chủ sở hữu lại là trạng thái vận hành bình thường (tại `2026Q3`, `CTG` vào khoảng `14.2` lần, `VCB` khoảng `10.6` lần, và ngay cả `TCB` — thấp nhất trong năm mã ở Bảng 2.1 — cũng ở mức `6.68` lần). Chính vì đòn bẩy lớn như vậy nên chỉ cần một tỷ lệ nhỏ danh mục cho vay mất khả năng thu hồi, toàn bộ phần vốn chủ sở hữu mỏng manh phía dưới có thể bị bào mòn rất nhanh. Đó là lý do mọi công cụ phân tích ngân hàng đều phải đặt chất lượng tài sản lên hàng đầu.

---

## 2.2. Giải phẫu ba mảnh ghép BCTC theo Thông tư 49/2014/TT-NHNN

Khi đọc báo cáo tài chính của một ngân hàng thương mại Việt Nam, bạn không bao giờ chỉ đọc một bảng duy nhất. Toàn bộ sức khỏe của ngân hàng được kể qua ba mảnh ghép bổ trợ cho nhau: **Bảng Cân đối kế toán** (ảnh chụp tĩnh tại một thời điểm), **Báo cáo Kết quả kinh doanh** (dòng chảy tạo ra lợi nhuận trong một kỳ), và **Thuyết minh BCTC** (lớp giải trình chi tiết giấu nhiều manh mối rủi ro nhất).

### Mảnh ghép 1: Bảng Cân đối kế toán (`BS_100` – `BS_300`)

Bảng Cân đối kế toán trả lời hai câu hỏi cơ bản: *ngân hàng lấy tiền từ đâu (Nguồn vốn)?* và *ngân hàng đang đổ tiền vào đâu (Tài sản)?*

Ở phía **Tài sản Có (`BS_100`)**, ngoài khoản lớn nhất là **Cho vay khách hàng (`BS_104`)**, ngân hàng còn phân bổ vốn vào ba khối chính khác: **Tiền mặt, vàng bạc và tiền gửi tại NHNN (`BS_101`)** để duy trì dự trữ bắt buộc và thanh khoản tức thời; **Tiền gửi tại và cho vay các tổ chức tín dụng khác (`BS_102`)** trên thị trường liên ngân hàng; và **Chứng khoán kinh doanh và đầu tư (`BS_103`)** (gồm trái phiếu Chính phủ, trái phiếu tổ chức tín dụng và trái phiếu doanh nghiệp).

Đặc biệt, ngay bên dưới khoản cho vay khách hàng luôn có một dòng ghi số âm mang mã `BS_105`: **Dự phòng rủi ro cho vay khách hàng**. Đây là quỹ dự phòng **tích lũy** mà ngân hàng đã trích lập qua nhiều kỳ để chuẩn bị bù đắp nếu khách hàng không trả được nợ. Cần phân biệt rất rõ `BS_105` (là *số dư tích lũy* tại thời điểm lập báo cáo — tính chất **Stock**) với chi phí dự phòng `IS_13` trên báo cáo kết quả kinh doanh (là *khoản trích thêm trong riêng quý đó* — tính chất **Flow**). Nhầm lẫn giữa hai dòng này là một trong những lỗi phổ biến nhất khi mới làm dữ liệu ngân hàng.

Ở phía **Nguồn vốn**, khối **Nợ phải trả (`BS_200`)** gồm **Tiền gửi của khách hàng (`BS_203`)** là nền tảng ổn định nhất, đi kèm các kênh huy động bổ sung như **Phát hành giấy tờ có giá (`BS_204`)** (trái phiếu ngân hàng, chứng chỉ tiền gửi), **Tiền gửi và vay các TCTD khác (`BS_202`)** và **Các khoản nợ Chính phủ và NHNN (`BS_201`)**. Phần còn lại là **Tổng Vốn chủ sở hữu (`BS_300`)**, gồm **Vốn điều lệ (`BS_301`)**, các quỹ dự trữ và **Lợi nhuận chưa phân phối (`BS_302`)**.

| Mã | Tổng TS (`BS_100`) | Cho vay KH (`BS_104`) | Tiền gửi KH (`BS_203`) | VCSH (`BS_300`) | Đòn bẩy (TS / VCSH) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `CTG` | 2,951.84 | 2,141.46 | 1,944.30 | 207.47 | 14.23x |
| `VCB` | 2,682.41 | 1,816.09 | 1,781.70 | 253.76 | 10.57x |
| `MBB` | 1,837.86 | 1,288.13 | 993.99 | 164.14 | 11.20x |
| `VPB` | 1,610.79 | 1,212.14 | 793.05 | 200.08 | 8.05x |
| `TCB` | 1,318.17 | 868.47 | 661.39 | 197.32 | 6.68x |

*Bảng 2.1: Quy mô các khoản mục chính trên Bảng Cân đối kế toán kỳ `2026Q3` (đơn vị: nghìn tỷ VNĐ).*

Chỉ cần nhìn lướt Bảng 2.1, một chi tiết thú vị đã hiện ra ngay: `VCB` và `CTG` có dư nợ cho vay gần tương đương lượng tiền gửi khách hàng, trong khi `VPB` cho vay tới `1,212.14` nghìn tỷ nhưng tiền gửi khách hàng mới đạt `793.05` nghìn tỷ. Phần chênh lệch hơn `419` nghìn tỷ đó phải được tài trợ bằng các nguồn ngoài tiền gửi khách hàng, như giấy tờ có giá, vay liên ngân hàng và vốn chủ sở hữu (`200.08` nghìn tỷ); `MBB` và `TCB` cũng cho vay nhiều hơn tiền gửi, chỉ khác ở mức chênh. Những manh mối như thế sẽ quay lại rất rõ khi ta phân tích chỉ số `LDR` và `CAR` ở Chương 3.

### Mảnh ghép 2: Báo cáo Kết quả kinh doanh và dòng chảy `TOI → PPOP → PBT`

Nếu Bảng Cân đối kế toán không có khái niệm "hàng tồn kho", thì Báo cáo Kết quả kinh doanh ngân hàng cũng không có khái niệm "doanh thu bán hàng" hay "giá vốn hàng bán". Thay vào đó, lợi nhuận ngân hàng chảy qua một phễu năm tầng rất đặc trưng:

```mermaid
flowchart LR
    A["NII (IS_03) + NFI (IS_04) + Ngoại hối/CK/Khác"] --> B["Tổng thu nhập hoạt động TOI (IS_10)"]
    B -->|"Trừ Chi phí hoạt động OPEX (IS_11)"| C["Lợi nhuận trước dự phòng PPOP (IS_12)"]
    C -->|"Trừ Chi phí dự phòng rủi ro tín dụng (IS_13)"| D["Lợi nhuận trước thuế PBT (IS_14)"]
    D -->|"Trừ Thuế TNDN & lợi ích CĐ không kiểm soát"| E["Lợi nhuận sau thuế NPAT (IS_15)"]
```

Ở tầng đầu tiên, ngân hàng thu lãi từ cho vay và đầu tư (`IS_01`) rồi trừ đi chi phí trả lãi huy động (`IS_02`) để ra **Thu nhập lãi thuần (`IS_03` — NII)**. Cộng thêm các nguồn thu ngoài lãi gồm **Lãi thuần từ hoạt động dịch vụ (`IS_04` — NFI)** (như phí thanh toán, thẻ, bảo hiểm, bảo lãnh), **Lãi thuần kinh doanh ngoại hối và vàng (`IS_05`)**, **Lãi thuần mua bán chứng khoán (`IS_06`)** và **Lãi thuần hoạt động khác (`IS_07`)**, ta có **Tổng thu nhập hoạt động (`IS_10` — TOI)**.

Từ `TOI`, trừ đi **Tổng chi phí hoạt động (`IS_11` — OPEX)** — chủ yếu là lương nhân viên, thuê mặt bằng, khấu hao hạ tầng công nghệ và chi phí quản lý — ngân hàng thu được một chỉ tiêu then chốt để đo sức sinh lời trước rủi ro tín dụng: **Lợi nhuận thuần từ hoạt động kinh doanh trước chi phí dự phòng rủi ro tín dụng (`IS_12` — PPOP)**.

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **PPOP (Pre-Provision Operating Profit — `IS_12`)** là lợi nhuận hoạt động thuần mà ngân hàng tạo ra từ toàn bộ bộ máy kinh doanh **trước khi** trừ chi phí trích lập dự phòng rủi ro tín dụng (`IS_13`):
>   $$\text{PPOP} = \text{TOI} - \lvert \text{OPEX} \rvert$$
>   $$\text{PBT} = \text{PPOP} - \text{Chi phí dự phòng rủi ro tín dụng (IS\_13)}$$
> - Giới phân tích ngân hàng luôn tách riêng **PPOP** khỏi **PBT** vì `PPOP` phản ánh *sức kiếm tiền lõi và hiệu quả vận hành* của bộ máy, trong khi `IS_13` phản ánh *cái giá phải trả cho rủi ro tín dụng* của các khoản vay quá khứ và hiện tại.

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Hãy tưởng tượng hai cửa hàng bán hàng trả góp đều thu về `20` tỷ tiền lời sau khi đã trả sạch lương nhân viên và tiền thuê mặt bằng (`PPOP = 20` tỷ). Nhưng cửa hàng A bán cho khách chọn lọc nên chỉ mất `1` tỷ cho các khoản khách bùng nợ, giữ lại `19` tỷ lãi trước thuế. Cửa hàng B bán ồ ạt nên cuối quý phải trích `12` tỷ bù đắp các khoản nợ khó đòi, chỉ còn `8` tỷ lãi trước thuế.
> - Nếu chỉ nhìn `PBT`, bạn không biết cửa hàng B bán hàng kém hay bán hàng giỏi nhưng quản trị rủi ro kém. Chỉ khi nhìn cặp `PPOP` và `Chi phí dự phòng`, nguyên nhân mới lộ rõ.

Cơ chế này không hề nằm trên lý thuyết — hãy đối chiếu ngay dòng chảy `TOI → PPOP → PBT` kỳ `2026Q3` của năm ngân hàng tiêu biểu trong hệ thống:

| Mã | NII (`IS_03`) | NFI (`IS_04`) | TOI (`IS_10`) | OPEX (`IS_11`) | PPOP (`IS_12`) | Dự phòng (`IS_13`) | Tỷ lệ Dự phòng / PPOP | PBT (`IS_14`) | NPAT (`IS_15`) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `CTG` | 21.82 | 2.49 | 28.65 | -7.19 | 21.46 | 7.78 | 36.25% | 13.69 | 10.87 |
| `VCB` | 20.39 | 0.90 | 25.43 | -8.03 | 17.40 | 6.18 | 35.52% | 11.22 | 9.04 |
| `VPB` | 18.16 | 3.09 | 22.08 | -4.81 | 17.27 | 6.24 | 36.13% | 11.03 | 8.86 |
| `MBB` | 17.84 | 1.68 | 21.09 | -5.52 | 15.57 | 5.24 | 33.65% | 10.33 | 8.25 |
| `TCB` | 11.70 | 3.61 | 16.59 | -5.30 | 11.29 | 0.92 | 8.15% | 10.38 | 8.34 |

*Bảng 2.2: Dòng chảy thu nhập `TOI → PPOP → PBT → NPAT` kỳ `2026Q3` (đơn vị: nghìn tỷ VNĐ; `OPEX` giữ dấu âm theo quy ước dữ liệu nguồn, sai số `0.01` nghìn tỷ ở cột `PBT` do làm tròn 2 chữ số thập phân).*

Hãy nhìn thật kỹ cặp **`VPB` và `TCB`** trong Bảng 2.2 — đây là bài học sống động nhất về sức nặng của `PPOP` và `Chi phí dự phòng`. Ở tầng hoạt động lõi, `VPB` tạo ra `TOI = 22.08` nghìn tỷ và giữ chi phí vận hành rất gọn (`4.81` nghìn tỷ), đẩy `PPOP` lên `17.27` nghìn tỷ — cao hơn `TCB` (`11.29` nghìn tỷ) gần `6` nghìn tỷ và gần ngang bằng cả `VCB` (`17.40` nghìn tỷ). Thế nhưng, khi đi qua "cánh cửa dự phòng", `VPB` phải trích tới `6.24` nghìn tỷ (chiếm `36.13%` toàn bộ `PPOP`), trong khi `TCB` chỉ trích `0.92` nghìn tỷ (chỉ `8.15%` của `PPOP`). Kết quả là ở vạch đích lợi nhuận trước thuế, khoảng cách gần `6` nghìn tỷ ở tầng `PPOP` co lại chỉ còn chưa đầy `0.7` nghìn tỷ (`VPB` đạt `11.03` nghìn tỷ so với `TCB` `10.38` nghìn tỷ).

Tương tự, nhìn sang **`CTG`**: dù `CTG` tạo ra `PPOP` cao nhất trong năm ngân hàng (`21.46` nghìn tỷ), ban lãnh đạo vẫn dành `7.78` nghìn tỷ (`36.25%` của `PPOP`) để trích lập dự phòng. Đây là điểm phân biệt rất tinh tế mà chỉ khi kết hợp với bảng cân đối mới thấy hết: `VPB` trích dự phòng lớn trong khi bộ đệm `LLR` vẫn mới ở `53.99%` (tức áp lực trích lập để chống đỡ nợ xấu thực tế vẫn nặng), còn `CTG` cũng trích mạnh nhưng bộ đệm `LLR` đã dày tới `160.40%` — nói cách khác, `CTG` có dư địa phòng thủ lớn ngay cả khi báo lãi trước thuế dẫn đầu nhóm (`13.69` nghìn tỷ).

Cũng từ Bảng 2.2, ta thấy thêm cấu trúc đa dạng hóa nguồn thu: riêng `TCB` thu về `3.61` nghìn tỷ từ hoạt động dịch vụ (`NFI`), chiếm gần `22%` tổng thu nhập hoạt động — một tỷ trọng cao hơn hẳn so với `VCB` (`0.90` nghìn tỷ) hay `CTG` (`2.49` nghìn tỷ).

### Mảnh ghép 3: Vì sao thuyết minh BCTC mới là nơi ẩn chứa sự thật?

Nếu chỉ đọc hai bảng chính (Bảng Cân đối kế toán và Báo cáo Kết quả kinh doanh), bạn sẽ không tìm thấy hai con số quan trọng bậc nhất để định giá ngân hàng: **tỷ lệ nợ xấu (`NPL`)** và **tỷ lệ tiền gửi không kỳ hạn (`CASA`)**.

Trên Bảng Cân đối kế toán, khoản `Cho vay khách hàng (BS_104)` chỉ hiện lên đúng một con số tổng gộp — chẳng hạn `2,141.46` nghìn tỷ của `CTG` hay `1,212.14` nghìn tỷ của `VPB`. Bảng chính không hề nói cho bạn biết trong khối dư nợ khổng lồ đó có bao nhiêu tỷ đang trả nợ đúng hạn và bao nhiêu tỷ đã quá hạn hơn một năm. Tương tự, dòng `Tiền gửi của khách hàng (BS_203)` cũng chỉ ghi một số tổng, không phân tách đâu là tiền gửi không kỳ hạn (chi phí lãi thấp) và đâu là tiền gửi có kỳ hạn (chi phí lãi cao hơn).

Tất cả những lớp thông tin quyết định đó đều nằm trong **Thuyết minh BCTC** (dưới dạng file PDF dài hàng chục đến hàng trăm trang):

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - Theo Thông tư 11/2021/TT-NHNN về phân loại tài sản có và trích lập dự phòng rủi ro, dư nợ cho vay khách hàng của ngân hàng được chia thành **5 nhóm nợ** trong Thuyết minh phân loại nợ:
>   1. **Nhóm 1 (`NOTE_LG_1`):** Nợ đủ tiêu chuẩn (trong hạn hoặc quá hạn dưới 10 ngày).
>   2. **Nhóm 2 (`NOTE_LG_2`):** Nợ cần chú ý (quá hạn từ 10 đến 90 ngày, hoặc nợ cơ cấu lại thời hạn trả nợ lần đầu còn trong hạn).
>   3. **Nhóm 3 (`NOTE_LG_3`):** Nợ dưới tiêu chuẩn (quá hạn từ 91 đến 180 ngày).
>   4. **Nhóm 4 (`NOTE_LG_4`):** Nợ nghi ngờ (quá hạn từ 181 đến 360 ngày).
>   5. **Nhóm 5 (`NOTE_LG_5`):** Nợ có khả năng mất vốn (quá hạn trên 360 ngày).
> - **Nợ xấu (Non-Performing Loans — NPL)** theo chuẩn quy định chỉ tính tổng **Nhóm 3 + Nhóm 4 + Nhóm 5**. Tuy nhiên, dân phân tích luôn soi thêm **Nhóm 2** vì đây là "hàng chờ" có nguy cơ trượt xuống nợ xấu ở các quý tiếp theo.
> - Bên cạnh 5 nhóm nợ, Thuyết minh BCTC còn công bố cơ cấu tiền gửi theo loại hình (từ đó tính `CASA`), dư nợ theo ngành kinh tế (đặc biệt là tỷ trọng cho vay bất động sản), danh mục trái phiếu doanh nghiệp (TPDN) và ý kiến kiểm toán.

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Giả sử một ngân hàng có tổng dư nợ `1,000` tỷ đồng, trong đó một khoản vay `50` tỷ đang quá hạn trả lãi `45` ngày (thuộc **Nhóm 2**). Trên báo cáo công bố, khoản `50` tỷ này **chưa bị cộng vào `NPL`** — tỷ lệ nợ xấu bề mặt lúc đó vẫn có thể chỉ ở mức `1%–2%`.
> - Nhưng nếu doanh nghiệp vay tiếp tục mất khả năng trả nợ thêm `46` ngày nữa (chạm mốc ngày thứ `91`), toàn bộ khoản `50` tỷ lập tức nhảy sang **Nhóm 3**, khiến `NPL` vọt thêm `5` điểm phần trăm chỉ sau một quý. Đó là lý do người phân tích luôn soi tỷ lệ **Nhóm 2** song song với **`NPL`**.

Hãy xem sự khác biệt rõ rệt trong Thuyết minh 5 nhóm nợ kỳ `2026Q3` của bốn ngân hàng thật:

| Mã | Nhóm 1 (Tỷ) | Nhóm 2 (Tỷ) | Nhóm 3 (Tỷ) | Nhóm 4 (Tỷ) | Nhóm 5 (Tỷ) | % Nhóm 2 | % NPL (PDF) | % Cho vay BĐS |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `VCB` | 1,798,281.2 | 4,994.5 | 2,571.4 | 1,657.2 | 8,588.9 | 0.28% | 0.71% | N/A |
| `CTG` | 2,092,613.8 | 23,062.7 | 7,522.9 | 2,957.0 | 15,301.3 | 1.08% | 1.20% | N/A |
| `VPB` | 1,091,298.5 | 43,181.6 | 13,871.9 | 15,176.9 | 8,746.1 | 3.68% | 3.22% | 24.01% |
| `STB` | 631,269.5 | 17,710.5 | 19,359.3 | 9,440.5 | 22,566.7 | 2.53% | 7.33% | 4.82% |

*Bảng 2.3: Chi tiết phân loại 5 nhóm nợ từ Thuyết minh PDF kỳ `2026Q3` (`N/A` khi dữ liệu bóc tách tự động từ thuyết minh không có giá trị cho vay BĐS).*

Nhìn Bảng 2.3, ta thấy lớp thuyết minh cho biết điều mà bảng tỷ số không cho biết: nợ nhóm 2 của `VPB` lên tới `43,181.6` tỷ đồng (`3.68%` tổng dư nợ), cao gấp hơn mười ba lần tỷ lệ nợ nhóm 2 của `VCB` (`0.28%`), trong khi ở `STB`, riêng nợ nhóm 5 (nợ có khả năng mất vốn) đã là `22,566.7` tỷ đồng, đẩy tổng tỷ lệ nợ xấu lên `7.33%`. Cũng cần lưu ý một chi tiết thực tế nhỏ trong bảng: `% NPL (PDF)` của `VPB` là `3.22%` trong khi tỷ lệ `NPL` trên bảng tỷ số hợp nhất là `3.12%` — sự lệch `0.10` điểm phần trăm giữa báo cáo thuyết minh PDF bóc tách và dữ liệu tổng hợp chính là loại chênh lệch nhỏ mà nhãn `Đang rà soát` của `VPB` nhắc người đọc kiểm tra thêm, thay vì giấu đi.

---

## 2.3. Câu chuyện chuẩn hóa đằng sau Dashboard: Vai trò của `coa_mapping.yaml`

Hiểu cấu trúc báo cáo của một ngân hàng là một chuyện; đặt **27 ngân hàng** trải dài **35 quý** (`2018Q1–2026Q3`) lên cùng một bảng để tính toán và so sánh lại là một bài toán dữ liệu hoàn toàn khác.

Trên thực tế, dù tất cả các ngân hàng thương mại Việt Nam đều lập báo cáo theo khung Thông tư 49/2014/TT-NHNN, cách đặt tên dòng khoản mục giữa các nguồn dữ liệu (cổng chứng khoán, thư viện kéo dữ liệu, bản PDF từng ngân hàng) hiếm khi giống nhau từng chữ. Cùng một khoản mục *Thu nhập lãi thuần*, nguồn này gọi là `"Thu nhập lãi và các khoản thu nhập tương tự thuần"`, nguồn khác ghi `"Thu nhập lãi thuần"`, nguồn tiếng Anh lại để `"Net interest income"`. Cùng một khoản *Chi phí hoạt động*, có nơi ghi dấu dương, có nơi ghi dấu âm. Nếu cứ để nguyên những nhãn rời rạc đó mà đem cộng trừ, chỉ cần một ngân hàng đổi tên dòng là toàn bộ công thức tính `CIR` hay `NIM` trên Dashboard sẽ gãy hoặc trả về số sai.

Để xử lý dứt điểm bài toán này, dự án duy trì một từ điển chuẩn hóa trung tâm tại file `config/business_reference/coa_mapping.yaml` (Chart of Accounts Mapping — bảng ánh xạ hệ thống tài khoản chuẩn). Nguyên lý của bảng ánh xạ này rất gọn: mọi tên gọi biến thể từ bất kỳ nguồn nào đều được quy chiếu về **một mã chuẩn duy nhất** và **một tên trường nội bộ (`key`) duy nhất**.

| Nhóm báo cáo | Mã chuẩn COA | Tên khoản mục chuẩn (TT49 / TT11) | Key nội bộ chuẩn hóa |
| :--- | :--- | :--- | :--- |
| Cân đối kế toán | `BS_100` | Tổng Tài Sản Có | `total_assets` |
| Cân đối kế toán | `BS_104` | Cho vay khách hàng (Dư nợ gộp) | `gross_customer_loans` |
| Cân đối kế toán | `BS_105` | Dự phòng rủi ro cho vay khách hàng | `loan_loss_reserves` |
| Cân đối kế toán | `BS_203` | Tiền gửi của khách hàng | `customer_deposits` |
| Cân đối kế toán | `BS_300` | Tổng Vốn Chủ Sở Hữu | `total_equity` |
| Kết quả kinh doanh | `IS_03` | Thu nhập lãi thuần (NII) | `net_interest_income` |
| Kết quả kinh doanh | `IS_04` | Lãi thuần từ hoạt động dịch vụ | `net_fee_commission_inc` |
| Kết quả kinh doanh | `IS_10` | Tổng thu nhập hoạt động (TOI) | `total_operating_income` |
| Kết quả kinh doanh | `IS_11` | Tổng chi phí hoạt động (OPEX) | `operating_expenses` |
| Kết quả kinh doanh | `IS_12` | Lợi nhuận thuần trước dự phòng (PPOP) | `pre_provision_profit` |
| Kết quả kinh doanh | `IS_13` | Chi phí dự phòng rủi ro tín dụng | `provision_expenses` |
| Kết quả kinh doanh | `IS_14` | Tổng lợi nhuận trước thuế (PBT) | `profit_before_tax` |
| Kết quả kinh doanh | `IS_15` | Lợi nhuận sau thuế của ngân hàng mẹ (NPAT) | `net_profit_after_tax` |
| Thuyết minh nợ | `NOTE_LG_1` – `NOTE_LG_5` | Nợ Nhóm 1 đến Nhóm 5 (TT11) | `loan_group_1_standard` … `loan_group_5_loss` |

*Bảng 2.4: Trích lược các mã khoản mục cốt lõi trong `config/business_reference/coa_mapping.yaml`.*

Nhờ có lớp ánh xạ chuẩn này, phía sau Dashboard chỉ cần làm việc trên một ngôn ngữ thống nhất duy nhất: muốn tính `TOI` của bất kỳ ngân hàng nào trong 27 ngân hàng ở bất kỳ quý nào trong 35 quý, hệ thống luôn biết chắc phải gọi đúng `IS_10`; muốn tách lợi nhuận trước dự phòng, luôn lấy đúng `IS_12`. Đây chính là cầu nối thầm lặng biến các báo cáo kế toán rời rạc thành dữ liệu phân tích tin cậy.

---

## Thực hành đối chiếu & Cầu nối sang Chương 3

Hãy mở trang **`P6 Phân tích chuyên sâu ngân hàng`** trên Dashboard để kiểm chứng trực tiếp những gì bạn vừa đọc bằng số thật:

1. Chọn mã **`CTG`**, kéo xuống thẻ biểu đồ **`Dòng chảy Thu nhập TOI → PBT & Cân đối Tín dụng / Huy động`**. Đối chiếu các cột kỳ `2026Q3` với Bảng 2.2: `TOI = 28.65` nghìn tỷ → trừ `OPEX 7.19` nghìn tỷ còn `PPOP = 21.46` nghìn tỷ → trừ `Dự phòng 7.78` nghìn tỷ ra `PBT = 13.69` nghìn tỷ. Tiếp đó, xem thẻ **`Cơ cấu dư nợ 5 nhóm TT11 & Giải trình biến động LNST (Thuyết minh BCTC)`** để nhìn trực tiếp phần nợ nhóm 1 chiếm áp đảo (`2,092,613.8` tỷ) so với nợ nhóm 2 (`23,062.7` tỷ) và các nhóm nợ xấu 3–5.
2. Đổi mã sang **`VCB`** rồi lặp lại phép đối chiếu (`TOI = 25.43` → `OPEX = 8.03` → `PPOP = 17.40` → `Dự phòng = 6.18` → `PBT = 11.22` nghìn tỷ). Thử đổi thêm sang **`VPB`** và **`TCB`** để tự mắt thấy cách cột chi phí dự phòng làm đảo ngược bức tranh từ `PPOP` sang `PBT`.

Đến đây, bạn đã đọc hiểu được từng dòng tiền chảy qua báo cáo tài chính ngân hàng. Nhưng ngay cả khi nắm hết các con số tuyệt đối tính bằng nghìn tỷ đồng, một câu hỏi thực tế lập tức nảy sinh: `CTG` lãi trước thuế `13.69` nghìn tỷ trên quy mô tổng tài sản gần `3` triệu tỷ, còn `MBB` lãi `10.33` nghìn tỷ trên tổng tài sản `1.84` triệu tỷ — **vậy ngân hàng nào thực sự vận hành hiệu quả hơn và an toàn hơn trên mỗi đồng vốn bỏ ra?**

Để so sánh công bằng các ngân hàng có quy mô chênh lệch nhau hàng chục lần, chúng ta phải chuyển từ số tuyệt đối sang hệ thống tỷ số chuẩn hóa. Đó chính là nội dung của **Chương 3: Khung CAMELS và 7 chỉ số xương sống**.

---

# Chương 3 · Khung CAMELS & 7 Chỉ Số Xương Sống

## 3.1. Vì sao cơ quan quản lý và giới phân tích dùng khung CAMELS?

Ở cuối Chương 2, chúng ta thấy một giới hạn tự nhiên của số liệu tuyệt đối: không thể chỉ nhìn lợi nhuận trước thuế quý `2026Q3` của `CTG` (`13.69` nghìn tỷ đồng) lớn hơn `MBB` (`10.33` nghìn tỷ đồng) mà kết luận ngay ai hoạt động tốt hơn, bởi tổng tài sản của `CTG` (`2,951.84` nghìn tỷ đồng) lớn hơn `MBB` (`1,837.86` nghìn tỷ đồng) tới khoảng `60%`. Muốn đặt một ngân hàng có tài sản gần `3` triệu tỷ đồng ngồi chung bàn với một ngân hàng nhỏ hơn nhiều, ta buộc phải dùng một bộ thước đo chuẩn hóa nhiều chiều.

Thước đo phổ biến nhất trên toàn cầu — xuất phát từ hệ thống giám sát ngân hàng Hoa Kỳ cuối thập niên 1970 và được các ngân hàng trung ương lẫn tổ chức phân tích áp dụng rộng rãi đến hôm nay — là khung **CAMELS**. Sáu chữ cái viết tắt đại diện cho sáu trụ cột tạo nên sức khỏe trọn vẹn của một ngân hàng:

| Chữ cái | Tên tiếng Anh | Câu hỏi nghiệp vụ cốt lõi | Chỉ số đại diện chính trên Dashboard |
| :---: | :--- | :--- | :--- |
| **C** | *Capital Adequacy* (Mức độ an toàn vốn) | Khi rủi ro ập đến, tấm đệm vốn tự có dày tới đâu? | `CAR` |
| **A** | *Asset Quality* (Chất lượng tài sản) | Bao nhiêu phần trăm dư nợ đang xấu và quỹ dự phòng che phủ được mấy phần? | `NPL`, `LLR` |
| **M** | *Management Efficiency* (Hiệu quả quản trị) | Bộ máy tốn bao nhiêu đồng chi phí để mang về 100 đồng thu nhập? | `CIR` |
| **E** | *Earnings* (Khả năng sinh lời) | Ngân hàng kiếm lời dày cỡ nào trên tài sản sinh lãi và trên vốn chủ sở hữu? | `NIM (TTM)`, `ROE / ROAE (TTM)` |
| **L** | *Liquidity* (Thanh khoản & cấu trúc nguồn vốn) | Nguồn vốn huy động có rẻ, bền vững và cân đối với tốc độ cho vay không? | `CASA` (và `LDR` tham chiếu) |
| **S** | *Sensitivity to Market Risk* (Độ nhạy rủi ro thị trường) | Biên lãi có đủ dày để chịu đựng biến động lãi suất thị trường hay không? | Biên đệm `NIM Sensitivity` (đối chiếu dải `2.0%–5.5%`) |

*Bảng 3.1: Sáu trụ cột của khung CAMELS và ánh xạ trực tiếp sang bộ chỉ số của hệ thống. (Lưu ý: bộ điểm `CAMELS` trên Dashboard là thang chấm phân vị tự xây dựng tham chiếu khung CAMELS trên 27 ngân hàng niêm yết, không phải xếp hạng chính thức của Ngân hàng Nhà nước.)*

Điểm giá trị của CAMELS không nằm ở từng chữ cái đứng riêng, mà ở chỗ nó buộc người phân tích **không được nhìn phiến diện**. Một ngân hàng có thể đẩy trụ **E** (lợi nhuận) lên rất cao trong ngắn hạn bằng cách hy sinh trụ **A** (nới lỏng chuẩn cho vay làm nợ xấu phình lên) hoặc kéo căng trụ **L** (đẩy cho vay vượt xa tiền gửi huy động). Khung CAMELS giúp nhìn ra ngay sự đánh đổi đó.

---

## 3.2. Mổ xẻ 7 chỉ số xương sống

Trên hệ thống Dashboard, sáu trụ cột CAMELS được cụ thể hóa thành **7 chỉ số xương sống** (cùng `LDR` tham chiếu thanh khoản), toàn bộ công thức và ngưỡng mục tiêu đều chuẩn hóa trong `config/contracts/metrics_dictionary.yaml`. Dưới đây là bản chất học thuật, cơ chế vận hành và bức tranh thật kỳ `2026Q3` của từng chỉ số.

### 1. `CAR` — Tỷ lệ an toàn vốn tối thiểu (Trụ C)

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **Định nghĩa:** `CAR` (*Capital Adequacy Ratio*) là tỷ lệ giữa **Vốn tự có** (gồm Vốn cấp 1 như vốn điều lệ, lợi nhuận giữ lại và Vốn cấp 2 như trái phiếu thứ cấp đủ điều kiện) trên **Tổng tài sản có rủi ro quy đổi (RWA — Risk-Weighted Assets)** theo Thông tư 41/2016/TT-NHNN (chuẩn Basel II):
>   $$\text{CAR} = \frac{\text{Vốn tự có (Tier 1 + Tier 2)}}{\text{Tổng Tài sản có rủi ro (RWA)}}$$
> - **Ngưỡng mục tiêu:** Tối thiểu `>= 8%` theo quy định Basel II tại Việt Nam. Lưu ý rằng `RWA` không bằng Tổng tài sản `BS_100`: trái phiếu Chính phủ có hệ số rủi ro `0%`, trong khi cho vay kinh doanh bất động sản có hệ số rủi ro cao hơn nhiều lần.

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Hãy hình dung `CAR` giống như lớp áo giáp so với mức độ nguy hiểm của chiến trường mà ngân hàng bước vào. Nếu hai ngân hàng cùng có `100` tỷ vốn tự có, nhưng ngân hàng A chủ yếu mua trái phiếu Chính phủ (ít rủi ro) còn ngân hàng B cho vay bất động sản (rủi ro cao hơn), thì tổng tài sản có rủi ro `RWA` của B sẽ lớn hơn nhiều, khiến `CAR` của B thấp hơn A và dư địa tăng trưởng tín dụng cũng bị bó hẹp sớm hơn.

Trên dữ liệu thật `2026Q3`, trong số 26 ngân hàng có công bố `CAR` (riêng `VBB` ghi nhận `N/A`), toàn bộ đều đứng trên ngưỡng tối thiểu `8%`. Nhóm có bộ đệm vốn dày nhất gồm `SGB` (`16.25%`), `TCB` (`15.83%`), `BVB` (`14.20%`), `HDB` (`13.94%`) và `VPB` (`13.81%`). Ở phía gần sát sàn hơn là `NVB` và `VAB` (cùng `9.11%`), `BID` (`9.48%`), `LPB` (`9.50%`) và `STB` (`9.69%`). Các ngân hàng quốc doanh lớn thường có `CAR` sát vùng `9.5%–12%` vì quy mô tài sản rủi ro lớn và tốc độ tăng vốn điều lệ qua chia cổ tức cổ phiếu hoặc phát hành thêm cần quy trình chặt chẽ hơn.

---

### 2. `NPL` — Tỷ lệ nợ xấu (Trụ A)

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **Định nghĩa:** `NPL` (*Non-Performing Loans Ratio*) đo tỷ trọng tổng dư nợ xấu (gồm nợ Nhóm 3 — Dưới tiêu chuẩn, Nhóm 4 — Nghi ngờ và Nhóm 5 — Có khả năng mất vốn theo Thông tư 11) trên tổng dư nợ cho vay khách hàng:
>   $$\text{NPL} = \frac{\text{Nợ Nhóm 3} + \text{Nợ Nhóm 4} + \text{Nợ Nhóm 5}}{\text{Tổng dư nợ cho vay khách hàng (BS\_104)}}$$
> - **Ngưỡng mục tiêu:** Thông lệ điều hành và ngưỡng tham chiếu trên hệ thống là `<= 3.0%` (càng thấp càng an toàn).

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Nếu bạn cho vay `100` tỷ đồng và có `2` tỷ đồng khách đã quá hạn trả trên 90 ngày, tỷ lệ `NPL` là `2%`. Tuy nhiên, nếu có thêm `4` tỷ đồng nữa đang quá hạn từ 10 đến 90 ngày (Nợ Nhóm 2), con số `2%` hiện tại mới chỉ là phần nổi — vì vậy khi đọc `NPL` luôn phải liếc sang Nợ Nhóm 2 ở Thuyết minh.

Tại kỳ `2026Q3`, sự phân hóa về `NPL` giữa 27 ngân hàng kéo giãn hơn mười lần: `VCB` dẫn đầu an toàn ở mức `0.71%`, tiếp theo là nhóm kiểm soát rất chặt quanh `1.2%` như `ACB` (`1.19%`), `BAB` (`1.19%`), `CTG` (`1.20%`), `TCB` (`1.27%`). Ở chiều ngược lại, có tới tám ngân hàng vượt ngưỡng `3.0%`, gồm `SGB` (`3.06%`), `VPB` (`3.12%`), `VIB` (`3.20%`), `HDB` (`3.42%`), `PGB` (`3.93%`), `OCB` (`3.99%`), `NVB` (`4.87%`) và cao nhất là `STB` (`7.33%`).

---

### 3. `LLR` — Tỷ lệ bao phủ nợ xấu (Trụ A)

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **Định nghĩa:** `LLR` (*Loan Loss Reserve Coverage Ratio*) đo mức độ che phủ của quỹ dự phòng rủi ro cho vay khách hàng tích lũy trên Bảng cân đối kế toán (`BS_105`) so với tổng số dư nợ xấu hiện có:
>   $$\text{LLR} = \frac{\text{Số dư quỹ dự phòng rủi ro cho vay (BS\_105)}}{\text{Tổng nợ xấu (Nhóm 3 + 4 + 5)}}$$
> - **Ngưỡng mục tiêu:** Ngưỡng an toàn tham chiếu của hệ thống là `>= 100%`. Khi `LLR > 100%`, quỹ dự phòng ngân hàng đã trích sẵn thậm chí lớn hơn toàn bộ số dư nợ xấu nội bảng (vì ngân hàng còn phải trích dự phòng chung `0.75%` cho nợ nhóm 1–4 và dự phòng cụ thể cho nợ nhóm 2).

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Nếu `NPL` cho biết quy mô "đám cháy" nợ xấu lớn tới đâu, thì `LLR` cho biết "bể nước chữa cháy" ngân hàng đã tích trữ sẵn lớn gấp mấy lần đám cháy đó. `LLR = 243%` như `VCB` nghĩa là cứ `1` đồng nợ xấu có tới `2.43` đồng dự phòng bọc sẵn; còn `LLR = 35%` nghĩa là nếu toàn bộ nợ xấu không thu hồi được, ngân hàng sẽ phải lấy thêm lợi nhuận tương lai ra trích bù phần còn thiếu (dĩ nhiên thực tế còn phụ thuộc giá trị tài sản bảo đảm).

Dữ liệu `2026Q3` cho thấy một sự thật rất đáng chú ý: trong toàn bộ 27 ngân hàng niêm yết, chỉ có đúng **bốn ngân hàng** đạt `LLR >= 100%` là `VCB` (`243.17%`), `CTG` (`160.40%`), `BAB` (`127.33%`) và `TCB` (`107.10%`). Nhóm cận kề ngưỡng gồm `ACB` (`90.94%`), `ABB` (`86.77%`), `MBB` (`84.67%`), `SHB` (`81.66%`), `KLB` (`80.90%`). Trong khi đó, chín ngân hàng có bộ đệm mỏng dưới `50%` gồm `NVB` (`25.49%`), `PGB` (`30.55%`), `SGB` (`34.74%`), `STB` (`34.83%`), `EIB` (`41.39%`), `VIB` (`41.77%`), `HDB` (`45.99%`), `BVB` (`46.26%`) và `MSB` (`47.17%`) — trong đó phần lớn đồng thời nằm trong nhóm có nợ xấu vượt `3%`.

---

### 4. `CIR` — Tỷ lệ chi phí trên thu nhập (Trụ M)

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **Định nghĩa:** `CIR` (*Cost to Income Ratio*) đo lường hiệu quả kiểm soát chi phí vận hành của ban điều hành: ngân hàng phải chi bao nhiêu phần trăm tổng thu nhập hoạt động (`TOI`) để trả cho bộ máy vận hành (`OPEX`, chưa bao gồm chi phí dự phòng rủi ro):
>   $$\text{CIR} = \frac{\lvert \text{Tổng chi phí hoạt động (IS\_11)} \rvert}{\text{Tổng thu nhập hoạt động TOI (IS\_10)}}$$
> - **Ngưỡng mục tiêu:** Tham chiếu trên hệ thống là `<= 35%` (càng thấp càng gọn, tuy nhiên cần lưu ý không đánh đồng `CIR` quá thấp do cắt giảm đầu tư công nghệ cần thiết).

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Nếu một ngân hàng thu về `100` đồng tổng thu nhập và chỉ tốn `25` đồng trả lương, thuê trụ sở và vận hành hệ thống (`CIR = 25%`), nó còn giữ lại tới `75` đồng làm lợi nhuận trước dự phòng (`PPOP`). Một ngân hàng khác có `CIR = 75%` chỉ còn lại `25` đồng để gánh cả chi phí dự phòng lẫn lợi nhuận cho cổ đông.

Trong kỳ `2026Q3`, nhóm kiểm soát chi phí gọn nhất ngành gồm `LPB` (`20.71%`), `VPB` (`21.77%`), `HDB` (`24.79%`), `CTG` (`25.08%`), `SHB` (`25.45%`) và `MBB` (`26.17%`). Ngược lại, một số ngân hàng ghi nhận `CIR` rất cao, khiến phần lớn thu nhập bị bộ máy vận hành hấp thụ: `BAB` (`80.51%`), `SGB` (`75.28%`), `EIB` (`71.33%`), `BVB` (`58.05%`).

---

### 5. `NIM (TTM)` — Biên lãi thuần trượt 4 quý (Trụ E & liên hệ Trụ S)

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **Định nghĩa:** `NIM` (*Net Interest Margin — TTM*) đo mức chênh lệch lãi ròng mà ngân hàng kiếm được trên mỗi đồng tài sản sinh lãi bình quân trong 4 quý gần nhất trượt (*Trailing Twelve Months — TTM*):
>   $$\text{NIM}_{\text{TTM}} = \frac{\text{Thu nhập lãi thuần 4 quý gần nhất (NII}_{\text{TTM}}\text{)}}{\text{Tài sản sinh lãi bình quân}}$$
> - **Ngưỡng mục tiêu:** Ngưỡng tham chiếu của hệ thống là `>= 3.5%`.
> - **Liên hệ Trụ S (*Sensitivity to Market Risk*):** Trong từ điển chỉ số `config/contracts/metrics_dictionary.yaml`, độ nhạy cảm rủi ro thị trường và lãi suất được theo dõi thông qua chỉ tiêu `CAMELS_S_NIM_SENSITIVITY` — chuẩn hóa biên đệm `NIM_TTM` trên dải `2.0% – 5.5%` so với mức tham chiếu `3.5%` và mặt bằng lãi suất điều hành. Biên `NIM` càng dày, ngân hàng càng có đệm chống chịu tốt hơn khi chi phí huy động bất ngờ tăng lên.

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Nói nôm na, nếu ngân hàng huy động tiền với chi phí bình quân `4.5%/năm` và đem cho vay/đầu tư thu về bình quân `8.0%/năm`, thì biên lãi thuần `NIM` xấp xỉ `3.5%`. Điểm then chốt cần nhớ là `NIM` cao có thể đến từ **hai nguồn gốc rất khác nhau**: hoặc do **đầu vào rẻ** (huy động nhiều tiền gửi không kỳ hạn `CASA` như `MBB`, `TCB`), hoặc do **đầu ra lãi suất cao** (cho vay phân khúc có lãi suất cao và rủi ro cao hơn, như cách người ta thường giải thích cho `VPB`, `HDB`).

Tại `2026Q3`, chỉ có năm ngân hàng đạt `NIM >= 3.5%`: `VPB` (`5.09%`), `HDB` (`3.92%`), `MBB` (`3.92%`), `KLB` (`3.78%`) và `TCB` (`3.65%`). Phần lớn nhóm quốc doanh có `NIM` quanh `2.1%–2.9%` (`VCB 2.90%`, `CTG 2.81%`, `BID 2.10%`); bộ dữ liệu không cho biết nguyên nhân, nhưng một cách giải thích thường gặp là nhóm này cho vay doanh nghiệp lớn với lãi suất thấp hơn và giữ khẩu vị rủi ro thận trọng hơn.

---

### 6. `ROE / ROAE (TTM)` — Tỷ suất sinh lời trên vốn chủ sở hữu bình quân (Trụ E)

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **Định nghĩa:** `ROE` (chính xác hơn là `ROAE TTM` — *Return on Average Equity, Trailing Twelve Months*) đo lường khả năng tạo ra lợi nhuận sau thuế của ngân hàng mẹ trên mỗi đồng vốn chủ sở hữu bình quân.
> - **Quy ước công thức chính thức trong `config/contracts/metrics_dictionary.yaml` của hệ thống:**
>   $$\text{ROAE}_{\text{TTM}} = \frac{\text{NPAT}_{Q_0} + \text{NPAT}_{Q_{-1}} + \text{NPAT}_{Q_{-2}} + \text{NPAT}_{Q_{-3}}}{\frac{1}{4}\left(\text{Equity}_{Q_0} + \text{Equity}_{Q_{-1}} + \text{Equity}_{Q_{-2}} + \text{Equity}_{Q_{-3}}\right)}$$
> - **Lưu ý phương pháp luận:** Mẫu số dùng trung bình cộng 4 số dư vốn chủ sở hữu cuối quý gần nhất là quy ước kế toán quản trị thống nhất trên toàn bộ Dashboard này; trên thị trường, một số tổ chức khác có thể dùng trung bình 2 điểm (đầu kỳ và cuối kỳ, tức $Q_0$ và $Q_{-4}$) hoặc trung bình 5 điểm, dẫn tới sai khác nhất định giữa các nguồn.
> - **Ngưỡng mục tiêu:** Tham chiếu của hệ thống là `>= 15%`.

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Nếu vốn chủ sở hữu bình quân của cổ đông trong 1 năm qua là `100` tỷ và ngân hàng làm ra `21` tỷ lợi nhuận sau thuế, `ROE = 21%`. Vì lợi nhuận là dòng tiền tích tụ suốt cả 4 quý còn vốn chủ sở hữu lại tăng dần qua từng quý nhờ lợi nhuận giữ lại, ta phải lấy vốn chủ sở hữu **bình quân** làm mẫu số thay vì lấy duy nhất một thời điểm để tránh làm lệch kết quả.

Trong kỳ `2026Q3`, nhóm dẫn đầu `ROE` trên `20%` gồm `LPB` (`25.96%`), `HDB` (`22.31%`), `KLB` (`22.04%`), `CTG` (`21.94%`), `ABB` (`21.76%`) và `MBB` (`21.25%`). Nhóm dưới đáy gồm `SGB` (`-0.76%`), `EIB` (`0.72%`), `STB` (`2.46%`) và `NVB` (`5.51%`). Riêng `ROE` cũng có một mối liên hệ trực tiếp với định giá: theo logic tài chính mà ta sẽ chứng minh ở Chương 4, mức `ROE` bền vững cao hơn chi phí vốn cổ phần chính là động lực cho phép một ngân hàng được thị trường định giá trên `1.0x` giá trị sổ sách.

---

### 7. `CASA` — Tỷ lệ tiền gửi không kỳ hạn (Trụ L) và `LDR` tham chiếu

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - **Định nghĩa `CASA` (*Current Account Savings Account Ratio*):** Tỷ lệ tổng tiền gửi không kỳ hạn và tiền gửi ký quỹ trên tổng tiền gửi của khách hàng (`BS_203`):
>   $$\text{CASA} = \frac{\text{Tiền gửi không kỳ hạn} + \text{Tiền gửi ký quỹ}}{\text{Tổng tiền gửi của khách hàng (BS\_203)}}$$
> - **Ngưỡng mục tiêu:** Tham chiếu của hệ thống là `>= 20%`. `CASA` cao vừa giúp giảm trực tiếp chi phí vốn đầu vào (hỗ trợ `NIM`), vừa phản ánh mức độ gắn bó của khách hàng với hệ sinh thái thanh toán của ngân hàng.
> - **Chỉ số thanh khoản tham chiếu `LDR` (*Loan-to-Deposit Ratio*):** Tỷ lệ dư nợ cho vay khách hàng trên tiền gửi khách hàng (`BS_104 / BS_203`). Lưu ý phân biệt **LDR thuần theo BCTC** (có thể vượt `100%` khi ngân hàng huy động thêm từ phát hành giấy tờ có giá `BS_204` hay vốn vay quốc tế — ví dụ `VPB 152.85%`, `TCB 131.31%`, `MBB 129.59%`) với **LDR quy định theo Thông tư 22/2019/TT-NHNN** (trần `85%`, vì mẫu số theo luật được cộng thêm giấy tờ có giá và một số nguồn vốn hợp lệ khác).

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Tiền gửi tiết kiệm kỳ hạn 12 tháng buộc ngân hàng trả lãi suất đáng kể cho người gửi, còn tiền nằm trong tài khoản thanh toán để nhận lương, quẹt thẻ hay chuyển khoản hằng ngày (`CASA`) gần như chỉ hưởng lãi suất tượng trưng. Ngân hàng nào giữ được `34%` lượng tiền gửi ở dạng này như `MBB` hay `33%` như `VCB` sẽ có sẵn một nguồn vốn giá rẻ dồi dào mà đối thủ có `CASA` dưới `6%` rất khó sao chép trong một sớm một chiều.

Kỳ `2026Q3` chứng kiến ba cái tên bỏ xa phần còn lại về `CASA`: `MBB` dẫn đầu toàn ngành ở `34.24%`, theo sát là `VCB` (`33.07%`) và `TCB` (`32.53%`). Nhóm khá trên `20%` còn có `CTG` (`23.38%`), `PGB` (`22.87%`), `MSB` (`21.73%`), `BID` (`20.61%`) và `TPB` (`20.09%`). Ở cuối bảng là nhóm ngân hàng quy mô nhỏ và vừa, nơi hệ sinh thái thanh toán chưa rộng, như `BAB` (`3.88%`), `NAB` (`5.14%`), `VBB` (`5.35%`) và `KLB` (`5.98%`).

---

## 3.3. Nghệ thuật đọc ghép cặp: Vì sao đọc 1 chỉ số là tự đánh lừa mình?

Nếu bạn chỉ nhớ một nguyên tắc duy nhất sau Chương 3, hãy nhớ câu này: **trong phân tích ngân hàng, không có chỉ số nào được phép đọc một mình.** Bất kỳ con số đẹp nào đứng đơn lẻ cũng có thể là nửa sự thật. Cách đọc của dân phân tích chuyên nghiệp là **ghép cặp theo quan hệ nhân quả** — lấy một chỉ số đầu ra đặt cạnh cái giá phải trả đằng sau nó.

### Cặp 1: `NIM` đặt cạnh `NPL` & `LLR` — Biên lãi dày đến từ đâu?

| Mã | `NIM` | `NPL` | `LLR` | Nhận diện cấu trúc rủi ro – sinh lời (`2026Q3`) |
| :--- | ---: | ---: | ---: | :--- |
| `VPB` | **5.09%** | 3.12% | 53.99% | Biên lãi cao nhất ngành, nhưng đi kèm nợ xấu vượt 3% và quỹ dự phòng mới phủ hơn một nửa nợ xấu. |
| `VCB` | 2.90% | **0.71%** | **243.17%** | Biên lãi thấp hơn `VPB` `2.19` điểm phần trăm, nhưng nợ xấu thấp nhất ngành và dự phòng gấp gần 2.5 lần nợ xấu. |

Đặt hai dòng này cạnh nhau, ta thấy khái niệm **NIM đã điều chỉnh theo rủi ro** (hiểu nôm na là phần biên lãi còn lại sau khi trừ chi phí tín dụng). `VPB` có biên lãi thuần rất dày (`5.09%`), nhưng một phần đáng kể biên lãi đó phải chảy sang bù đắp chi phí dự phòng cho phần nợ xấu `3.12%` và lớp nợ nhóm 2 `3.68%`. Trong khi đó, `VCB` chấp nhận biên lãi `2.90%` nhưng chất lượng nợ sạch (`NPL 0.71%`) giúp phần lợi nhuận tạo ra ít bị sốc dự phòng bất ngờ. Một cặp tương tự cũng có thể thấy khi đặt `HDB` (`NIM 3.92%`, `NPL 3.42%`, `LLR 45.99%`) cạnh `TCB` (`NIM 3.65%`, `NPL 1.27%`, `LLR 107.10%`).

### Cặp 2: `CASA` đặt cạnh `NIM` — Biên lãi bền vững hay mỏng manh?

| Mã | `CASA` | `NIM` | `CIR` | `NPL` | Nhận diện chất lượng nguồn vốn (`2026Q3`) |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `MBB` | **34.24%** | **3.92%** | 26.17% | 1.67% | Biên lãi cao được nâng đỡ vững chắc bởi nguồn vốn không kỳ hạn đứng đầu toàn ngành. |
| `KLB` | **5.98%** | 3.78% | 51.55% | 1.98% | Biên lãi đạt `3.78%` dù `CASA` rất mỏng — phụ thuộc vào lãi suất cho vay đầu ra và dễ chịu áp lực khi lãi suất huy động tăng. |

Hai ngân hàng có `NIM` khá gần nhau (`3.92%` vs `3.78%`), nhưng chất lượng đằng sau lại khác xa. `MBB` giữ được `NIM` gần `4%` nhờ sở hữu lợi thế cấu trúc `CASA 34.24%` (giúp chi phí vốn đầu vào thấp), đồng thời bộ máy vận hành gọn (`CIR 26.17%`). Ngược lại, `KLB` có `CASA` chỉ `5.98%`, nghĩa là gần như toàn bộ nguồn huy động đều phải trả lãi suất có kỳ hạn; để đạt `NIM 3.78%`, nhiều khả năng ngân hàng phải dựa vào lãi suất cho vay đầu ra cao hơn, và chi phí vận hành cũng nặng gần gấp đôi (`CIR 51.55%`). Ở nhóm khác có `CASA` thấp tương tự như `NAB` (`5.14%`) hay `BAB` (`3.88%`), `NIM` chỉ ở mức `2.05%` và `2.20%`.

### Cặp 3: `ROE` đặt cạnh `CIR` — Bộ máy vận hành có đang ăn hết lợi nhuận?

| Mã | `CIR` | `ROE` | `NPL` | `LLR` | Nhận diện hiệu quả vận hành (`2026Q3`) |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `CTG` | **25.08%** | **21.94%** | 1.20% | 160.40% | Bộ máy gọn, giữ lại phần lớn thu nhập để vừa trích dự phòng dày vừa đạt `ROE` gần `22%`. |
| `SGB` | **75.28%** | **-0.76%** | 3.06% | 34.74% | Chi phí hoạt động ngốn hơn ba phần tư tổng thu nhập, phần còn lại không đủ gánh chi phí dự phòng và các khoản khác, nên `ROE` âm. |

Cặp đối lập `CTG – SGB` cho thấy tầm quan trọng của đòn bẩy hoạt động. Với `CTG`, tổng thu nhập hoạt động quý `2026Q3` là `28.65` nghìn tỷ đồng còn `CIR` chỉ `25.08%`, nên còn biên độ rộng để `ROE` đạt `21.94%`. Quy mô lớn có thể giúp dàn trải chi phí cố định, song không phải điều kiện đủ: `LPB` nhỏ hơn mà `CIR` vẫn thấp nhất ngành (`20.71%`). Ở phía cuối bảng, khi `CIR` vọt lên trên `70%` như `SGB` (`75.28%`, `ROE -0.76%`), `EIB` (`71.33%`, `ROE 0.72%`) hay `BAB` (`80.51%`, `ROE 8.83%`), phần lợi nhuận còn lại cho cổ đông trở nên mỏng và dễ lung lay trước mọi biến động nhỏ của chi phí tín dụng.

---

## Thực hành đối chiếu & Cầu nối sang Chương 4

Hãy mở lại trang **`P1 Toàn cảnh`** trên Dashboard để tự luyện kỹ năng đọc ghép cặp:

1. Xem biểu đồ **`Ngân hàng nào vừa sinh lời dày vừa an toàn (hoặc vận hành gọn nhất)?`** và **`Bảng xếp hạng Toàn cảnh 27 Ngân hàng (Chọn 1 dòng để phân tích chuyên sâu)`**.
2. Ngoài ba cặp đã mổ xẻ ở trên, hãy tự chọn thêm **một cặp ngân hàng đối lập** về bộ đệm rủi ro và hiệu quả chi phí trong kỳ `2026Q3` — gợi ý thử đặt **`HDB`** (`ROE 22.31%`, `NIM 3.92%`, `CIR 24.79%`, `NPL 3.42%`, `LLR 45.99%`) cạnh **`ACB`** (`ROE 16.23%`, `NIM 2.92%`, `CIR 31.17%`, `NPL 1.19%`, `LLR 90.94%`), hoặc **`LPB`** cạnh **`VCB`**. Tự trả lời câu hỏi: *nếu chỉ nhìn cột `ROE`, bạn sẽ chọn ai; và khi mở thêm hai cột `NPL` và `LLR`, đánh giá của bạn thay đổi ra sao?*

Bây giờ bạn đã có trong tay bộ kính hiển vi CAMELS để nhận diện ngân hàng nào khỏe và ngân hàng nào yếu. Nhưng trong đầu tư và phân tích tài chính, **một ngân hàng khỏe không tự động đồng nghĩa với một mức giá hợp lý**. `VCB` có `NPL` thấp nhất và `LLR` cao nhất hệ thống kỳ `2026Q3`, nhưng với mức `P/B = 1.78x` so với `CTG` (`1.19x`) hay `MBB` (`1.23x`), thị trường đang định giá như vậy là đắt, hợp lý hay rẻ?

Để trả lời câu hỏi định giá một cách có cơ sở toán học thay vì cảm tính, chúng ta sẽ bước sang **Chương 4: Định giá ngân hàng theo ma trận `P/B – ROE` và mô hình Gordon Growth**.

---

# Chương 4 · Định Giá Ngân Hàng Theo Ma Trận `P/B – ROE` & Mô Hình Gordon Growth

## 4.1. Vì sao định giá ngân hàng ưu tiên `P/B` thay vì chỉ dùng `P/E`?

Khi định giá cổ phiếu của một doanh nghiệp sản xuất hay tiêu dùng, chỉ số đầu tiên nhiều người nghĩ tới là `P/E` (giá cổ phiếu trên lợi nhuận mỗi cổ phần). Nhưng khi bước sang ngành ngân hàng, giới phân tích tài chính thường lấy **`P/B`** (giá cổ phiếu trên giá trị sổ sách mỗi cổ phần — *Price-to-Book*) làm mỏ neo chính, còn `P/E` chỉ đóng vai trò tham chiếu bổ sung. Có ba lý do thực tế giải thích cho lựa chọn này.

**Thứ nhất, tài sản của ngân hàng phần lớn là tài sản tài chính gần với giá trị hợp lý hơn doanh nghiệp công nghiệp.** Ở một nhà máy thép hay công ty bất động sản, giá trị sổ sách (`Book Value`) có thể lệch rất xa giá trị thực vì đất đai mua từ 20 năm trước ghi theo giá gốc, hoặc máy móc khấu hao không phản ánh đúng giá bán lại. Ngược lại, trên bảng cân đối của ngân hàng, phần lớn tài sản là tiền, trái phiếu và các khoản cho vay bằng tiền — những khoản mục được đo trực tiếp bằng giá trị tiền tệ (tất nhiên với điều kiện nợ xấu đã được phân loại và trích lập dự phòng trung thực). Nhờ đó, **Giá trị sổ sách (`BS_300`)** của ngân hàng là một điểm neo có ý nghĩa kinh tế thực sự.

**Thứ hai, lợi nhuận ngắn hạn (`E`) của ngân hàng rất dễ biến động mạnh theo chu kỳ trích lập dự phòng, làm méo mó `P/E`.** Hãy nhìn thẳng vào bảng số liệu `2026Q3` của 27 ngân hàng: `STB` có `P/E` vọt lên tới `85.16x`, `EIB` lên tới `157.85x`, còn `SGB` thậm chí không tính được `P/E` (`N/A`) do lợi nhuận âm (`ROE = -0.76%`). Những con số `P/E` hàng trăm lần ấy không có nghĩa là thị trường kỳ vọng `EIB` tăng trưởng thần tốc như một công ty công nghệ; đơn giản là vì mẫu số `E` (lợi nhuận sau thuế) đang bị thu hẹp về sát `0` do chi phí hoạt động hoặc gánh nặng dự phòng. Trong khi đó, `P/B` của `EIB` (`1.13x`), `SGB` (`1.09x`) hay `STB` (`2.03x`) vẫn ổn định, tính được liên tục và cho phép đặt lên cùng một trục so sánh với toàn bộ 27 ngân hàng.

**Thứ ba, trong ngành ngân hàng, quy mô vốn chủ sở hữu (`Book Value`) quyết định trực tiếp trần tăng trưởng tài sản.** Vì ngân hàng phải tuân thủ tỷ lệ an toàn vốn `CAR >= 8%`, một ngân hàng không thể mở rộng dư nợ vô hạn nếu vốn chủ sở hữu không tăng tương ứng. Vốn chủ sở hữu vừa là nền để mở rộng tài sản vừa là mẫu số của khả năng sinh lời, nên định giá theo bội số của vốn chủ sở hữu (`P/B`) kết hợp với hiệu suất sinh lời trên chính vốn đó (`ROE`) trở thành ngôn ngữ tự nhiên nhất của ngành.

---

## 4.2. Nguồn gốc và trực giác của mô hình Gordon Growth (`P/B – ROE`)

Nếu `P/B` là mức giá thị trường đang trả cho mỗi đồng vốn chủ sở hữu, câu hỏi tiếp theo là: **một ngân hàng có `ROE = 21%` xứng đáng được trả `P/B` bằng bao nhiêu, còn ngân hàng có `ROE = 10%` xứng đáng mức nào?**

Để trả lời câu hỏi này mà không đoán mò, tài chính doanh nghiệp sử dụng mô hình tăng trưởng cổ tức **Gordon Growth** chuyển hóa sang hệ số `P/B`.

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Dùng để hiểu đúng bản chất & trả lời học thuật)**
> - Xuất phát từ mô hình chiết khấu dòng cổ tức tăng trưởng đều (Gordon Growth Model):
>   $$P_0 = \frac{D_1}{k_e - g}$$
>   Trong đó $P_0$ là giá trị hợp lý của cổ phiếu, $D_1$ là cổ tức kỳ vọng năm tới, $k_e$ là chi phí sử dụng vốn chủ sở hữu (*Cost of Equity* — tỷ suất sinh lời tối thiểu nhà đầu tư yêu cầu), và $g$ là tốc độ tăng trưởng dài hạn bền vững ($k_e > g$).
> - Vì cổ tức bằng lợi nhuận nhân tỷ lệ chi trả $D_1 = \text{EPS}_1 \times (1 - b)$ (với $b$ là tỷ lệ giữ lại lợi nhuận), đồng thời $\text{EPS}_1 = \text{BV}_0 \times \text{ROE}$ và tốc độ tăng trưởng bền vững $g = \text{ROE} \times b \implies b = \frac{g}{\text{ROE}}$, thay vào công thức trên và chia hai vế cho giá trị sổ sách $\text{BV}_0$:
>   $$\frac{P_0}{\text{BV}_0} = \frac{\text{ROE} \times \left(1 - \frac{g}{\text{ROE}}\right)}{k_e - g} = \frac{\text{ROE} - g}{k_e - g}$$
> - Ta thu được công thức **Định giá `P/B` hợp lý theo Gordon Growth**:
>   $$\text{P/B}_{\text{hợp lý}} = \frac{\text{ROE} - g}{k_e - g}$$

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Hãy bỏ qua ký hiệu rắc rối và nhìn vào một trường hợp cực dễ kiểm nghiệm: giả sử bạn yêu cầu tỷ suất sinh lời tối thiểu $k_e = 14\%/\text{năm}$ mới chịu bỏ tiền mua cổ phần một ngân hàng.
> - Nếu ngân hàng đó cũng chỉ kiếm được đúng $\text{ROE} = 14\%/\text{năm}$ trên vốn sổ sách, thì tử số và mẫu số bằng nhau: $\text{P/B}_{\text{hợp lý}} = \frac{14\% - g}{14\% - g} = 1.0\text{x}$. Bạn chỉ sẵn sàng trả đúng bằng `1` lần giá trị sổ sách — trả đắt hơn thì lợi suất thực nhận của bạn sẽ tụt xuống dưới `14%`.
> - Ngược lại, nếu ngân hàng kiếm được $\text{ROE} = 21\%/\text{năm}$ (cao hơn hẳn mức `14%` bạn yêu cầu), mỗi đồng vốn sổ sách của ngân hàng sinh lời nhanh hơn hẳn yêu cầu tối thiểu của thị trường, nên bạn sẵn sàng trả cao hơn `1.0x` giá trị sổ sách. Còn nếu $\text{ROE} < k_e$ (ví dụ chỉ `9%` so với yêu cầu `14%`), thì giá hợp lý sẽ nằm **dưới `1.0x`** (`P/B < 1`).

### Giải mã hai tham số $k_e$, $g$ và quy ước trên hệ thống

Công thức Gordon rất gọn, nhưng đầu ra của nó nhạy cảm đáng kể với hai giả định đầu vào:

- **$k_e$ (Chi phí vốn cổ phần / tỷ suất sinh lời kỳ vọng):** Phản ánh mức rủi ro mà nhà đầu tư gán cho ngân hàng và thị trường. Lãi suất phi rủi ro cao hơn, hoặc ngân hàng có bộ đệm rủi ro mỏng hơn, thì nhà đầu tư sẽ đòi hỏi $k_e$ cao hơn — làm mẫu số $(k_e - g)$ lớn lên và kéo $\text{P/B}_{\text{hợp lý}}$ **giảm xuống**.
- **$g$ (Tốc độ tăng trưởng dài hạn bền vững):** Thường gắn với tốc độ tăng trưởng danh nghĩa dài hạn của nền kinh tế (phổ biến quanh `5%–7%` cho một nền kinh tế đang phát triển như Việt Nam). Lưu ý hiệu ứng hai chiều của $g$: khi $\text{ROE} > k_e$, tăng $g$ sẽ đẩy $\text{P/B}_{\text{hợp lý}}$ tăng lên (vì ngân hàng tái đầu tư lợi nhuận với hiệu suất vượt chi phí vốn); nhưng khi $\text{ROE} < k_e$, tăng $g$ lại làm $\text{P/B}_{\text{hợp lý}}$ giảm xuống (tái đầu tư vào một mô hình sinh lời dưới chuẩn chỉ càng phá hủy giá trị).

Trên repo dự án, bạn cần ghi nhớ **sự khác nhau có chủ đích giữa hai bộ tham số mặc định** (đã nêu rõ trong tài liệu nguồn dự án để tránh nhầm lẫn khi đọc hoặc trình bày):

| Nơi cấu hình | Tham số $k_e$ mặc định | Tham số $g$ mặc định | Ví dụ $\text{P/B}_{\text{hợp lý}}$ cho `MBB` (`ROE 21.25%`) | Ví dụ $\text{P/B}_{\text{hợp lý}}$ cho `CTG` (`ROE 21.94%`) |
| :--- | :---: | :---: | :---: | :---: |
| `config/contracts/metrics_dictionary.yaml` *(chuẩn tham chiếu công thức)* | `13.0%` | `6.0%` | `2.18x` | `2.28x` |
| `apps/dashboard/app.py` *(thanh trượt tương tác trên `P2 Sàng lọc`, mã mặc định `MBB`)* | `14.0%` | `6.0%` | `1.91x` | `1.99x` |
| Thử kéo thận trọng trên `P2 Sàng lọc` | `15.0%` | `6.0%` | `1.69x` | `1.77x` |

*Bảng 4.1: Độ nhạy của $\text{P/B}_{\text{hợp lý}}$ theo hai bộ tham số mặc định trong hệ thống và kịch bản thận trọng (`k_e = 15%`).*

Một cách đọc ngược có thể giúp hiểu thêm về `VCB` (`ROE 17.34%`, `P/B 1.78x`): nếu áp cùng một mức $k_e = 13\%$ và $g = 6\%$ cho mọi ngân hàng, công thức Gordon cho `VCB` mức $\text{P/B}_{\text{hợp lý}} = \frac{17.34\% - 6\%}{13\% - 6\%} = 1.62\text{x}$, thấp hơn giá thị trường `1.78x`. Thị trường nhiều khả năng không gán cùng một mức rủi ro $k_e$ cho `VCB` (`NPL 0.71%`, `LLR 243.17%`) và cho các ngân hàng có nợ xấu trên `3%`. Nếu giải ngược để $\text{P/B}_{\text{hợp lý}}$ bằng đúng `1.78x`, ta cần $k_e \approx 12.4\%$: $\frac{17.34\% - 6\%}{12.4\% - 6\%} = 1.77\text{x}$. Đây là mức $k_e$ *ngầm định* suy ra từ giá, không phải số liệu quan sát được; nó chỉ cho thấy chênh lệch nhỏ về chi phí vốn (khoảng `0.6` điểm phần trăm) đã đủ giải thích khoảng cách giữa `1.62x` và `1.78x`.

### Ba trường hợp mô hình Gordon bị nhiễu (khi nào KHÔNG được tin mù quáng vào công thức)

Không có mô hình định giá nào đúng trong mọi hoàn cảnh. Khi dùng Gordon `P/B – ROE`, người phân tích bắt buộc phải kiểm tra ba điểm gãy sau:

1. **Khi $k_e \le g$ (mẫu số bằng `0` hoặc âm):** Công thức lập tức mất ý nghĩa toán học (chia cho `0` hoặc ra `P/B` âm phi thực tế). Về mặt kinh tế, không một ngân hàng nào có thể tăng trưởng vĩnh viễn nhanh hơn chi phí vốn của chính nó mà không lấn át toàn bộ nền kinh tế. Vì vậy $g$ luôn phải đặt thấp hơn $k_e$ một khoảng hợp lý (thường `g` quanh `5%–7%`).
2. **Khi `ROE` bị thổi phồng đột biến trong ngắn hạn:** Công thức Gordon đòi hỏi **ROE bền vững dài hạn**, trong khi dữ liệu đầu vào trên bảng là `ROE` trượt 4 quý gần nhất. Nếu một ngân hàng có `ROE` vọt lên `22%` chỉ nhờ một quý thu nhập bất thường từ bán tài sản, hoàn nhập dự phòng hay kinh doanh trái phiếu thuận lợi nhất thời, đem con số `22%` đó thay vào công thức Gordon sẽ tạo ra một mức `P/B` mục tiêu ảo. Đây là lý do ở trang `P3` và `P6` luôn phải kiểm tra chuỗi lịch sử nhiều quý để xem `ROE` có bền hay không.
3. **Khi nợ xấu chưa được ghi nhận và trích lập đầy đủ làm "ảo" giá trị sổ sách (`Book Value`):** Đây là cái bẫy nguy hiểm nhất trong định giá ngân hàng. Nếu một ngân hàng có khoản nợ xấu lớn đang tiềm ẩn hoặc có `LLR` rất mỏng (chẳng hạn chỉ `30%–50%`), thì giá trị sổ sách hiện tại trên báo cáo thực chất **chưa trừ hết khoản lỗ tín dụng tương lai**. Khi ngân hàng buộc phải trích lập bù, lợi nhuận sẽ sụt mạnh và vốn chủ sở hữu thực tế thấp hơn sổ sách hiện hữu — khiến mức `P/B` tưởng như rất rẻ thực chất lại không hề rẻ.

---

*(Ghi chú kỹ thuật về vai trò trên Dashboard `P2 Sàng lọc`: luồng chính của `P2` dùng ma trận `P/B – ROE` kèm đường hồi quy tuyến tính OLS trên nhóm `ROE >= 6%` và bộ lọc quy tắc; còn máy tính **Gordon Growth** được bố trí làm công cụ kiểm tra độ nhạy phụ trong hộp thoại riêng để người dùng đối chiếu thêm giả định $k_e$, $g$, và tham số mặc định `Ke` giữa YAML `13%` với UI `14%` sẽ được thống nhất về một mốc duy nhất khi đóng gói hoàn chỉnh.)*

## 4.3. Bốn góc phần tư trên ma trận `P/B – ROE` với dữ liệu thật `2026Q3`

Để trực quan hóa mối quan hệ giữa giá và chất lượng sinh lời của cả 27 ngân hàng trên cùng một mặt phẳng, Dashboard dựng lên **Ma trận `P/B – ROE`** (nằm ở thẻ biểu đồ đầu tiên trên `P2 Sàng lọc`: `Ngân hàng nào đang định giá rẻ so với khả năng sinh lời? (P/B vs ROE)`), với trục hoành là `ROE (%)` và trục tung là `P/B (lần)`.

Hai đường cắt ngang (ngưỡng `P/B`) và cắt dọc (ngưỡng `ROE`) chia mặt phẳng thành **bốn góc phần tư**. Trước khi xếp từng ngân hàng vào bốn góc này, có một điểm kỹ thuật trong mã nguồn SQL của dự án mà bạn cần nắm chắc để không bao giờ nói mâu thuẫn:

> [!IMPORTANT]
> **📘 KIẾN THỨC CHUẨN (Phân biệt rạch ròi ngưỡng phân vùng giữa 2 SQL Views trong dự án)**
> - Trong **`sql/views/01_view_gordon_pb_roe_matrix.sql`**: hệ thống dùng ngưỡng lọc chặt hơn **`ROE >= 18%`** (`0.18`) và **`P/B <= 1.2x`** cho `'VÙNG KIM CƯƠNG (RẺ & TỐT)'`; nhóm `'BẪY GIÁ RẺ (RẺ & YẾU)'` là `ROE < 18%` và `P/B <= 1.2x`.
> - Trong **`sql/views/10_view_valuation_regime_matrix.sql`**: hệ thống dùng ngưỡng tiêu chuẩn rộng hơn khớp với ngưỡng mục tiêu CAMELS **`ROE >= 15%`** (`0.15`) và **`P/B <= 1.2x`** cho `'VUNG_KIM_CUONG_UNDERVALUED'`; đồng thời siết vùng `'VUNG_BAY_GIA_TRI_VALUE_TRAP'` về `ROE < 15%` và `P/B <= 1.0x`.
> - Khi trích dẫn một mã nằm ở góc phần tư nào, người phân tích phải nói rõ đang xét theo chuẩn ngưỡng nào (`18%` hay `15%`), thay vì gộp chung gây nhầm lẫn.

> [!TIP]
> **💡 VÍ DỤ MINH HỌA *(Chỉ để hình dung cơ chế — KHÔNG dùng làm định nghĩa)***
> - Trong kỳ `2026Q3`, `TPB` (`ROE 17.27%, P/B 0.86x`) và `VCB` (`ROE 17.34%, P/B 1.78x`) cùng nằm ở dải chuyển tiếp `15% <= ROE < 18%`.
> - Nếu chạy **`View 10`** (`ROE >= 15%`), `TPB` nằm ở vùng `VUNG_KIM_CUONG_UNDERVALUED` và `VCB` ở vùng `VUNG_TANG_TRUONG_PREMIUM`; nhưng nếu chạy **`View 01`** (`ROE >= 18%`), chính hai mã này lại rơi sang nhãn `BẪY GIÁ RẺ (RẺ & YẾU)` và `RỦI RO CAO (YẾU & ĐẮT)` chỉ vì chênh `3` điểm phần trăm ở đường cắt dọc `ROE`.

Dưới đây là cách bức tranh 27 ngân hàng kỳ `2026Q3` phân bố thực tế trên bốn vùng theo bộ quy ước **`View 10` (`ROE >= 15%`, Bẫy giá trị `P/B <= 1.0x`)**, đồng thời chỉ rõ những mã nằm ở dải chuyển tiếp `15%–18%` nếu siết sang chuẩn **`View 01` (`ROE >= 18%`)**:

| Góc phần tư | Đặc trưng định giá – sinh lời | Mã tiêu biểu kỳ `2026Q3` | Điểm cần kiểm chứng tiếp theo (CAMELS & Thuyết minh) |
| :--- | :--- | :--- | :--- |
| **1. Vùng Kim Cương** *(Rẻ tương đối & Sinh lời cao)* | `ROE >= 15%`, `P/B <= 1.2x` *(View 10; ngưỡng chặt `>= 18%` ở View 01 giữ lại 5 mã đầu)* | **Trên 18%:** `CTG` (`P/B 1.19x, ROE 21.94%`), `ABB` (`1.11x, 21.76%`), `NAB` (`1.00x, 19.30%`), `KLB` (`0.79x, 22.04%`), `SHB` (`0.66x, 18.56%`). **Dải 15%–18%:** `TPB` (`0.86x, 17.27%`), `VPB` (`1.17x, 16.45%`), `ACB` (`1.14x, 16.23%`), `VIB` (`1.05x, 15.95%`) | **Không được chọn mù theo góc phần tư!** `CTG` có `LLR 160.40%` và `NPL 1.20%`, trong khi `VPB` có `NPL 3.12%, LLR 53.99%`, còn `SHB`/`KLB` có `CASA` rất mỏng (`7.08%` và `5.98%`). |
| **2. Chất lượng cao / Premium** *(Tốt & Định giá cao hơn mặt bằng)* | `ROE >= 15%`, `P/B > 1.2x` *(View 10; ngưỡng chặt `>= 18%` ở View 01 giữ lại 4 mã đầu)* | **Trên 18%:** `LPB` (`2.33x, 25.96%`), `HDB` (`1.63x, 22.31%`), `MBB` (`1.23x, 21.25%`), `BID` (`1.27x, 18.09%`). **Dải 15%–18%:** `VCB` (`1.78x, 17.34%`), `TCB` (`1.22x, 15.22%`) | Lưu ý ranh giới: `MBB` (`1.23x`) và `TCB` (`1.22x`) chỉ nhích qua mốc `1.20x` đúng `0.02–0.03` lần. Với `VCB`, mức `P/B 1.78x` đi cùng bộ đệm nợ xấu và dự phòng tốt nhất ngành (`NPL 0.71%`, `LLR 243.17%`); còn `LPB` (`2.33x`) hay `HDB` (`1.63x`) cần soi kỹ `LLR` (`62.82%` và `45.99%`) và `NPL`. |
| **3. Bẫy giá trị (Value Trap)** *(Rẻ nhưng sinh lời yếu)* | `ROE < 15%`, `P/B <= 1.0x` *(View 10)* | `VAB` (`0.73x, 13.47%`), `OCB` (`0.88x, 12.81%`), `BVB` (`0.88x, 9.33%`), `BAB` (`0.86x, 8.83%`), `PGB` (`0.84x, 8.82%`) | Giá dưới giá trị sổ sách không tự động là món hời: `OCB` có `NPL 3.99%`, `PGB` có `NPL 3.93%` và `LLR 30.55%`, `BAB` có `CIR 80.51%`. |
| **4. Định giá căng** *(Sinh lời yếu nhưng P/B vẫn cao)* | `ROE < 15%`, `P/B > 1.0x` *(View 10)* | `STB` (`2.03x, 2.46%`), `NVB` (`1.88x, 5.51%`), `EIB` (`1.13x, 0.72%`), `SGB` (`1.09x, -0.76%`), `SSB` (`1.20x, 7.79%`), `MSB` (`1.29x, 14.04%`), `VBB` (`1.08x, 12.17%`) | Nhiều mã đang gánh nợ xấu cao (`STB 7.33%`, `NVB 4.87%`) hoặc chi phí vận hành lớn (`SGB 75.28%`, `EIB 71.33%`), nhưng không phải mã nào cũng vậy (`MSB` có `NPL 2.70%`, `CIR 38.63%`). Dữ liệu trong sách không cho biết vì sao thị trường vẫn trả `P/B` trên `1.0x` cho các mã này; kỳ vọng tái cơ cấu hay thanh khoản cổ phiếu chỉ là giả thuyết cần kiểm chứng riêng. |

*Bảng 4.2: Phân bố bốn góc phần tư của 27 ngân hàng kỳ `2026Q3` theo `10_view_valuation_regime_matrix.sql` (`ROE = 15%`, `P/B = 1.0x/1.2x`), kèm tách nhóm dải chuyển tiếp `15%–18%` khi đối chiếu sang `01_view_gordon_pb_roe_matrix.sql`.*

Bài học lớn nhất rút ra từ Bảng 4.2 lặp lại đúng tinh thần của cả cuốn sách: **ma trận `P/B – ROE` là bộ lọc khởi đầu rất sắc, nhưng không bao giờ là trạm dừng cuối cùng.** Nhìn vào Vùng Kim Cương theo ngưỡng `15%`, cả `CTG` lẫn `VPB` đều đứng dưới mốc `P/B = 1.2x` (`1.19x` vs `1.17x`). Nếu dừng lại ở một biểu đồ `P/B – ROE`, người đọc dễ đánh đồng chúng vào cùng một rổ. Chỉ khi kết hợp bộ lọc an toàn (`NPL`, `LLR`, `CASA`, `LDR` — chính là các bộ lọc preset như `Rẻ & An toàn` trên `P2 Sàng lọc`) và đối chiếu lịch sử nhiều quý ở `P3` và `P6`, khoảng cách về chất lượng bảng cân đối giữa các mã mới hiện ra đầy đủ.

---

## Thực hành đối chiếu & Cầu nối sang Chương 5

Hãy mở trang **`P2 Sàng lọc`** trên Dashboard và thực hành trực tiếp với máy tính định giá Gordon:

1. Ở biểu đồ đầu tiên **`Ngân hàng nào đang định giá rẻ so với khả năng sinh lời? (P/B vs ROE)`**, xác định vị trí của bốn mã quen thuộc `CTG`, `MBB`, `VCB`, `VPB` cùng hai trường hợp đáng chú ý `STB` (`P/B 2.03x`, `ROE 2.46%`) và `SHB` (`P/B 0.66x`, `ROE 18.56%`).
2. Cuộn xuống khu vực máy tính Gordon (mã khởi tạo mặc định trên giao diện là **`MBB`**, với thanh trượt mặc định `Ke = 14.0%`, `g = 6.0%`). Hãy thử dịch chuyển thanh trượt $k_e$ qua ba mốc:
   - Đặt **`Ke = 13.0%`, `g = 6.0%`** (khớp chuẩn `config/contracts/metrics_dictionary.yaml`): kiểm tra $\text{P/B}_{\text{hợp lý}}$ của `MBB` đạt khoảng **`2.18x`**.
   - Đặt **`Ke = 14.0%`, `g = 6.0%`** (mặc định giao diện): $\text{P/B}_{\text{hợp lý}}$ hạ xuống **`1.91x`**.
   - Tăng thận trọng lên **`Ke = 15.0%`, `g = 6.0%`**: $\text{P/B}_{\text{hợp lý}}$ lùi tiếp về **`1.69x`** (so với mức `P/B` thực tế kỳ `2026Q3` là `1.23x`).
3. Hãy thử đổi mã từ `MBB` sang **`VCB`** rồi hạ nhẹ $k_e$ về `12.5%` (với $g = 6\%$, kết quả khoảng `1.74x`) để cảm nhận trực tiếp độ nhạy của mô hình trước giả định rủi ro.

Khép lại Phần II, bạn đã nắm trọn ba mảnh ghép nghiệp vụ ngân hàng: **cấu trúc BCTC (Chương 2)**, **7 chỉ số CAMELS và nghệ thuật đọc ghép cặp (Chương 3)**, và **định giá Gordon `P/B – ROE` (Chương 4)**.

Nhưng nếu tạm lùi lại một bước dưới góc nhìn của một chuyên viên phân tích dữ liệu (DA–BI), một câu hỏi lớn hơn đang chờ ở phía trước: *làm thế nào để hàng chục nghìn dòng dữ liệu thô — từ báo cáo tài chính 35 quý, dữ liệu giao dịch hằng ngày, cho tới những file thuyết minh PDF dễ lệch số của 27 ngân hàng — đi qua hệ thống mà không biến thành rác, và làm sao Dashboard dám thẳng thắn gắn nhãn `✓ 2026Q3`, `✓ 2026Q3 (NH Mẹ)`, `6T/2026 (Soát xét)` hay `Đang rà soát` cho từng ngân hàng?*

Đó chính là hành trình của Phần III, mở đầu bằng **Chương 5: Tư duy Kiến trúc Dữ liệu Medallion, Star Schema & Quản trị Chất lượng Dữ liệu**.

---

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

---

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

---

# Chương 7 · Tư Duy Thiết Kế Dashboard BI & Kiến Trúc 5 Trang (19 Thẻ)

## 7.1. Tư duy chọn biểu đồ theo câu hỏi nghiệp vụ

Một sai lầm rất phổ biến khi người mới xây dựng Dashboard là bắt đầu từ **công cụ vẽ biểu đồ**: thấy thư viện có biểu đồ tròn đẹp thì đem vẽ, thấy có biểu đồ 3D lạ mắt thì nhồi vào màn hình, rồi đặt những tiêu đề kỹ thuật khô khan như *"Biểu đồ cột tổng tài sản"* hay *"Scatter P/B – ROE"*. Kết quả là một màn hình đầy màu sắc nhưng người xem mất cả phút vẫn không hiểu phải rút ra kết luận gì.

Triết lý thiết kế BI của dự án này đi theo chiều ngược lại: **mọi thẻ biểu đồ chỉ được phép tồn tại nếu nó trả lời trực diện một câu hỏi nghiệp vụ cụ thể**, và chính câu hỏi đó trở thành tiêu đề của thẻ. Nhờ cách đặt tiêu đề định hướng hành động (*Action-Oriented Question Titles*), người đọc chỉ cần lướt mắt ba giây là biết ngay mình đang tìm câu trả lời cho vấn đề gì.

Toàn bộ Dashboard sau khi tinh gọn được tổ chức thành **5 trang · 19 thẻ biểu đồ**: gồm **4 trang phân tích cơ bản cốt lõi (14 thẻ)** đi theo phễu Top-Down (`P1 Tổng quan`, `P2 Sàng lọc`, `P3 So sánh`, `P6 Phân tích chuyên sâu ngân hàng`) và **1 trang bổ trợ (5 thẻ)** là `P4 Bối cảnh Thị trường & Thông tin` (gộp `P0 Tin tức` và biểu đồ hiệu suất chuẩn hóa từ `P3`). Trang `P5 Kiểm chứng Định lượng` không đưa vào luồng điều hướng chính mà giữ code trong repo như hướng nghiên cứu phát triển. Bảng đối chiếu dưới đây giải mã vì sao từng câu hỏi nghiệp vụ lại chọn đúng dạng trực quan tương ứng:

### Trang `P1 · Tổng quan` (`apps/dashboard/pages/p1_overview.py` — 4 thẻ giữ lại)

| STT | Tiêu đề thẻ biểu đồ / câu hỏi nghiệp vụ | Câu hỏi nghiệp vụ cần trả lời | Dạng trực quan & lý do chọn |
| :---: | :--- | :--- | :--- |
| 1 | `Ngân hàng nào nắm thị phần tài sản lớn nhất ngành? (Nghìn tỷ & ROE)` | Quy mô tài sản *(tính trong 27 ngân hàng niêm yết)* tập trung ở những ngân hàng nào và quy mô lớn có đi kèm `ROE` cao không? | Biểu đồ cấu trúc thị phần (*Treemap*) kết hợp mã màu `ROE`: nhìn đồng thời *kích thước* (`BS_100`) và *hiệu suất sinh lời* của cả 27 ngân hàng trên một khung. |
| 2 | `Nhóm Quốc doanh, TMCP Lớn hay TMCP Khác đang dẫn đầu? (%)` | Bức tranh bình quân giữa các phân khúc quy mô đang nghiêng về nhóm nào? | Biểu đồ cột so sánh nhóm: nén 27 mã về các phân khúc quy mô để thấy ngay sự chênh lệch cấu trúc ngành trước khi soi mã lẻ. |
| 3 | `Ngân hàng nào vừa sinh lời dày vừa an toàn (hoặc vận hành gọn nhất)?` | Khi đặt hai trục đánh đổi cạnh nhau (sinh lời vs rủi ro, hoặc hiệu quả chi phí), ai nằm ở vùng tối ưu và ai lệch chuẩn? | Biểu đồ phân tán đa chiều (*Scatter*): phơi bày ngay các ngoại lệ như `VPB` (`NIM 5.09%`, `NPL 3.12%`) hay `VCB` (`NPL 0.71%`, `LLR 243.17%`). |
| 4 | `Bảng xếp hạng Toàn cảnh 27 Ngân hàng (Chọn 1 dòng để phân tích chuyên sâu)` | Tra cứu chính xác toàn bộ con số của 27 ngân hàng và mở nhanh hồ sơ chi tiết của một mã bất kỳ. | Bảng dữ liệu tương tác có sắp xếp cột, gắn nhãn `Thuyết minh` và hỗ trợ bấm chọn dòng đồng bộ sang `P6`. |

*(Ghi chú tinh gọn phạm vi: thẻ biến động giá 1 phiên trên `P1` được bỏ để tránh trùng lặp với bảng nhiệt hiệu suất đa khung trên `P4`.)*

### Trang `P2 · Sàng lọc` (`apps/dashboard/pages/p2_screener.py` — 3 thẻ)

| STT | Tiêu đề thẻ biểu đồ thật trên Dashboard | Câu hỏi nghiệp vụ cần trả lời | Dạng trực quan & lý do chọn |
| :---: | :--- | :--- | :--- |
| 5 | `Ngân hàng nào đang định giá rẻ so với khả năng sinh lời? (P/B vs ROE)` | Trên mặt phẳng định giá, ai nằm ở Vùng Kim Cương, ai ở vùng Premium, ai rơi vào bẫy giá trị hay định giá căng? | Ma trận phân tán `P/B` – `ROE` kèm đường ranh giới vùng và đường hồi quy tuyến tính OLS (`ROE >= 6%`). |
| 6 | `Ngân hàng nào vượt nhiều tiêu chí nhất mà không dính rủi ro ẩn?` | Khi áp bộ lọc đa điều kiện (`Rẻ & An toàn`, `Tăng trưởng Chất lượng`), mã nào qua nhiều cổng kiểm tra nhất? | Bảng chấm điểm quy tắc (*Rule-Pass Scorecard*) hiển thị rõ số tiêu chí đạt/trượt cho từng ngân hàng (lược bỏ preset thứ ba có ngưỡng nới lỏng để tập trung vào hai bộ quy tắc cốt lõi). |
| 7 | `Cổ phiếu đang nằm ở đâu trong chu kỳ định giá lịch sử & mức chiết khấu từng mã?` | Mức `P/B` hiện tại đang cao hay thấp so với chính lịch sử của ngân hàng đó? *(Hộp thoại phụ Gordon giúp kiểm tra thêm độ nhạy theo $k_e$, $g$).* | Biểu đồ dải định giá lịch sử kết hợp công cụ kiểm tra độ nhạy Gordon trong hộp thoại riêng (`st.dialog`, sẽ thống nhất tham số `Ke` về một mốc khi đóng gói). |

### Trang `P3 · So sánh` (`apps/dashboard/pages/p3_compare.py` — 4 thẻ giữ lại)

| STT | Tiêu đề thẻ biểu đồ thật trên Dashboard | Câu hỏi nghiệp vụ cần trả lời | Dạng trực quan & lý do chọn |
| :---: | :--- | :--- | :--- |
| 8 | `Mỗi ngân hàng đang mạnh và yếu ở trụ cột CAMELS nào? (Phân vị 0–100)` | Đặt 2–4 ngân hàng lên cùng một bàn cân đa trụ cột, hình dáng sức khỏe của từng mã phình ở đâu và lõm ở đâu? | Biểu đồ cột nhóm (*Grouped Bar* cho 2–4 mã, hoặc mạng nhện *Radar Chart* khi chọn đúng 2 mã) trên thang phân vị `0–100`: thang chấm tự xây dựng tham chiếu khung CAMELS trong 27 NH. |
| 9 | `Phong độ tài chính 35 quý qua có bền vững hay chỉ đột biến 1 quý? (2018Q1–2026Q3)` | `ROE`, `NIM`, `NPL` hay `LLR` hiện tại là xu hướng cải thiện bền vững hay cú nhảy nhất thời một quý? | Biểu đồ đường chuỗi thời gian 35 quý so với trung vị ngành (lưu ý minh bạch lỗ hổng thiếu `23/27` NH tại `2021Q2` trong bảng tỷ số). |
| 10 | `Bảng đối đầu trực diện: Mã nào thắng ở nhiều chỉ tiêu nhất? (Tô xanh ô Thắng)` | Ở từng chỉ tiêu cụ thể (`P/B`, `ROE`, `NIM`, `CIR`, `NPL`, `LLR`, `CASA`, `CAR`), mã nào đang dẫn đầu nhóm chọn? | Ma trận đối đầu trực tiếp có tô màu ô thắng (*conditional highlighting*): giảm thời gian dò số bằng mắt thường. |
| 11 | `Đối chiếu các khoản mục rủi ro từ Thuyết minh BCTC (%)` | Đằng sau các chỉ số đẹp, ai đang giữ nhiều nợ nhóm 2, trái phiếu doanh nghiệp hay dư nợ bất động sản hơn? | Biểu đồ thanh ngang nhóm (*Grouped Horizontal Bar*) đối chiếu tỷ trọng rủi ro bóc tách từ thuyết minh PDF kỳ `2026Q3`. |

*(Ghi chú tinh gọn phạm vi: thẻ hiệu suất giá chuẩn hóa `Rebased = 100` được chuyển từ `P3` sang trang bổ trợ `P4` để `P3` tập trung thuần vào so sánh tài chính & CAMELS.)*

### Trang `P6 · Phân tích chuyên sâu ngân hàng` (`apps/dashboard/pages/p6_bank_360.py` — 3 thẻ lõi)

| STT | Tiêu đề thẻ biểu đồ thật trên Dashboard | Câu hỏi nghiệp vụ cần trả lời | Dạng trực quan & lý do chọn |
| :---: | :--- | :--- | :--- |
| 12 | `Sức khỏe CAMELS & Quỹ đạo Nợ xấu – Dự phòng 35 Quý` | Diễn biến nội tại suốt 35 quý của riêng một ngân hàng đang đi lên hay xấu đi ở chất lượng tài sản và sinh lời? | Biểu đồ kết hợp chuỗi thời gian nhiều trục: đặt song song quỹ đạo `NPL` và `LLR` để xem bộ đệm dự phòng co giãn ra sao khi nợ xấu đổi chiều. |
| 13 | `Cơ cấu dư nợ 5 nhóm TT11 & Giải trình biến động LNST (Thuyết minh BCTC)` | Trong tổng dư nợ của ngân hàng này tại kỳ `2026Q3`, tỷ trọng từng nhóm nợ 1–5 và ý kiến kiểm toán đang ở trạng thái nào? | Biểu đồ cấu trúc 5 nhóm nợ Thông tư 11 (ảnh chụp 1 kỳ `2026Q3`) đi kèm bảng giải trình thuyết minh và thông tin kiểm toán. |
| 14 | `Dòng chảy Thu nhập TOI → PBT & Cân đối Tín dụng / Huy động` | Mỗi đồng `TOI` bị `OPEX` và `Chi phí dự phòng` khấu trừ bao nhiêu trước khi về `PBT`; dư nợ cho vay và tiền gửi đang giãn cách ra sao? | Biểu đồ thác nước / dòng chảy (`TOI → PPOP → PBT`) kết hợp đối chiếu tăng trưởng Tín dụng (`BS_104`) và Huy động (`BS_203`). |

*(Ghi chú tinh gọn phạm vi: bỏ tab Cổ tức trùng `P4`; các tab quản trị Cổ đông, HĐQT, Công ty con không đưa vào trọng tâm giao diện/báo cáo.)*

### Trang bổ trợ `P4 · Bối cảnh Thị trường & Thông tin` (gộp `P0` — 5 thẻ)

| STT | Thành phần / Câu hỏi bối cảnh | Vai trò trong luồng phân tích | Ghi chú tinh gọn phạm vi |
| :---: | :--- | :--- | :--- |
| 15 | Biểu đồ giá nến `OHLCV` & khối lượng giao dịch | Quan sát xu hướng giá và thanh khoản thị trường của cổ phiếu ngân hàng | Ẩn các đường chỉ báo kỹ thuật `MA20/MA50` và `RS` (không mở rộng sang phân tích kỹ thuật). |
| 16 | Bảng nhiệt hiệu suất đa khung (`1W, 1M, 3M, YTD`) | Theo dõi diễn biến giá ngắn/trung hạn của 27 ngân hàng trên cùng bảng | Thay thế hoàn toàn thẻ biến động 1 phiên từng nằm ở `P1`. |
| 17 | Diễn biến giá cổ phiếu vs Lãi suất SBV & tỷ giá `USD/VND` | Quan sát đồng thời bối cảnh vĩ mô và biến động giá | Chỉ dùng để quan sát bối cảnh đồng thời, không tự động suy ra quan hệ nhân quả. |
| 18 | Hiệu suất giá chuẩn hóa `Rebased = 100` *(chuyển từ `P3`)* | So sánh tốc độ tăng/giảm giá tương đối giữa các mã với `VN-Index` | Quy về phần thị trường cho đồng nhất chủ đề. |
| 19 | Tin tức ngân hàng + Kho công bố thông tin + Lịch cổ tức/sự kiện *(gộp `P0`)* | Tra cứu thông tin doanh nghiệp và sự kiện giải thích biến động | Hợp nhất trải nghiệm từ trang `P0` cũ vào cùng một nơi. |

*Bảng 7.1: Đối chiếu trọn bộ 19 thẻ trên 5 trang Dashboard sau tinh gọn (14 thẻ lõi ở 4 trang cơ bản + 5 thẻ bổ trợ ở `P4`).*

---

## 7.2. Kiến trúc phễu phân tích Top-Down 4 bước: Vì sao không dồn tất cả vào 1 màn hình?

Một câu hỏi thiết kế rất hay gặp là: *tại sao không đặt hết các biểu đồ quan trọng nhất lên một trang tổng hợp duy nhất để đỡ phải bấm chuyển trang?*

Lý do nằm ở hai nguyên tắc cơ bản của thị giác dữ liệu và quy trình ra quyết định: **giới hạn tải nhận thức** và **sự khác nhau về độ mịn quan sát**.

Một người đọc không thể xử lý cùng lúc 14 biểu đồ lõi trên một màn hình cuộn dài bất tận mà không bị loạn mắt. Quan trọng hơn, ở mỗi chặng trong quy trình phân tích, **số lượng ngân hàng cần quan sát** và **độ sâu thông tin cần đọc** thay đổi ngược chiều nhau. Nếu ở bước đầu bạn cần nhìn thoáng cả **27 ngân hàng** để biết thị trường đang phân hóa ra sao, thì ở bước cuối bạn chỉ cần nhìn đúng **1 ngân hàng** nhưng phải mở tới tận bảng phân loại 5 nhóm nợ và dòng chảy `TOI → PPOP → PBT`. Trộn lẫn hai góc nhìn đó trên cùng một trang sẽ khiến trang tổng quan bị rác thông tin, còn trang đào sâu lại thiếu không gian trình bày.

Vì vậy, Dashboard chia luồng phân tích thành một **phễu 4 bước từ trên xuống (Top-Down Funnel)**:

```mermaid
flowchart TD
    P1["Bước 1 · P1 Tổng quan (27 ngân hàng): Nhìn phân hóa ngành & phát hiện ngoại lệ"] --> P2["Bước 2 · P2 Sàng lọc (3-7 ứng viên): Ghép định giá P/B-ROE & OLS với bộ lọc an toàn"]
    P2 --> P3["Bước 3 · P3 So sánh (3-4 mã đối đầu): Đọ đa trụ cột CAMELS, lịch sử & thuyết minh"]
    P3 --> P6["Bước 4 · P6 Phân tích chuyên sâu (1 ngân hàng): Kiểm chứng dòng chảy TOI->PBT, 5 nhóm nợ & kiểm toán"]
```

- **Tầng 1 (`P1 Tổng quan` — Quét rộng 27 mã):** Trả lời bức tranh toàn ngành trong 30 giây đầu tiên. Không đi sâu vào chi tiết từng khoản mục kế toán, chỉ giúp nhận diện nhóm dẫn đầu, nhóm tụt hậu và các tín hiệu cảnh báo lớn.
- **Tầng 2 (`P2 Sàng lọc` — Loại trừ bẫy, rút về nhóm ngắn 3–7 mã):** Kết hợp ma trận `P/B – ROE` (kèm đường OLS `ROE >= 6%`) với hai bộ lọc chiến lược cốt lõi (`Rẻ & An toàn`, `Tăng trưởng Chất lượng`), đi kèm hộp thoại phụ kiểm tra độ nhạy Gordon. Đây là màng lọc loại bỏ các "bẫy giá trị" hay các mã lãi cao nhưng rủi ro nợ xấu vượt chuẩn.
- **Tầng 3 (`P3 So sánh` — Đối đầu 3–4 ứng viên):** Không ngân hàng nào thắng tuyệt đối trên mọi thước đo. `P3` phơi bày rõ sự đánh đổi giữa các ứng viên cuối cùng trên cùng biểu đồ phân vị CAMELS, cùng chuỗi 35 quý và cùng thước đo rủi ro thuyết minh.
- **Tầng 4 (`P6 Phân tích chuyên sâu ngân hàng` — Kiểm chứng tận gốc 1 mã):** Trước khi chốt nhận định về một ngân hàng cụ thể, `P6` đóng vai trò "bàn kiểm toán" soi dòng chảy lợi nhuận, cơ cấu 5 nhóm nợ kỳ `2026Q3` và độ tin cậy của thuyết minh gốc.

*(Lưu ý về cấu trúc 5 trang sau tinh gọn: bên cạnh 4 trang phân tích cơ bản cốt lõi trên, phần thị trường, vĩ mô, tin tức và sự kiện được gom về một trang bổ trợ duy nhất là `P4 Bối cảnh Thị trường & Thông tin` gồm 5 thẻ; còn `P5 Kiểm chứng Định lượng` được đưa ra ngoài điều hướng chính và ghi nhận ở hướng nghiên cứu phát triển.)*

---

## 7.3. Thiết kế UX giảm tải nhận thức & Giữ niềm tin người dùng

Một Dashboard đẹp mắt nhưng khiến người dùng phải đoán xem con số lấy từ đâu hoặc sợ bấm nhầm vì giao diện quá rậm chữ sẽ nhanh chóng bị bỏ xó. Ba quyết định UX nhỏ nhưng có chủ đích trên hệ thống giải quyết trực tiếp bài toán đó:

### 1. Nút `💡 Chi tiết` dạng Popover 2 Tab (*Progressive Disclosure*)

Nếu viết hết công thức `ROAE TTM`, định nghĩa `LLR` và hướng dẫn đọc trục tọa độ ngay dưới mỗi biểu đồ, toàn bộ màn hình sẽ ngập chữ và che mất không gian biểu đồ. Ngược lại, nếu giấu sạch giải thích, người mới học sẽ không biết đọc ma trận `P/B – ROE` thế nào, còn người có chuyên môn sẽ không biết hệ thống tính `ROE` theo mẫu số nào.

Giải pháp ở `apps/dashboard/components/chart_card.py` là áp dụng kỹ thuật **hé lộ dần thông tin (*Progressive Disclosure*)** qua nút **`💡 Chi tiết`** đặt gọn ở góc mỗi thẻ biểu đồ. Khi người xem cần, một cửa sổ bật mở (*Popover*) hiện ra gồm **2 tab rõ ràng**:
- **Tab `"📖 Cách đọc & Giải phẫu"` (đọc nhanh 10 giây):** Chỉ ra trục nào đại diện cho điều gì, góc nào là vùng tốt, vùng nào cần cảnh giác.
- **Tab `"📐 Công thức & Quy ước"`:** Hiển thị công thức KaTeX trích từ `config/contracts/metrics_dictionary.yaml` kèm ghi chú trung lập nghiệp vụ (*thông tin phục vụ học thuật và tham khảo, không phải khuyến nghị giao dịch cổ phiếu*).

Nhờ đó, mặt tiền Dashboard giữ được sự thoáng đãng cho người đã quen việc, trong khi mọi giải thích học thuật vẫn nằm cách đúng một cú bấm chuột cho người mới và cho buổi giải trình.

### 2. Đồng bộ ngữ cảnh (*Cross-Filtering*) khi chọn dòng

Thao tác gây mệt mỏi nhất ở các ứng dụng phân tích rời rạc là nhìn thấy một ngân hàng thú vị ở bảng xếp hạng rồi phải tự nhớ mã, bấm chuyển sang trang khác, mở hộp tìm kiếm, gõ lại 3 chữ cái mã cổ phiếu rồi mới xem được báo cáo chi tiết. Trên `P1 Toàn cảnh`, bảng xếp hạng 27 ngân hàng cho phép người dùng bấm trực tiếp vào một dòng bất kỳ để đồng bộ ngay ngân hàng mục tiêu sang trạng thái soi sâu của `P6 Phân tích chuyên sâu ngân hàng`. Mạch suy nghĩ phân tích vì thế không bị đứt quãng giữa chừng.

### 3. Minh bạch dữ liệu bằng nhãn `Thuyết minh` tiếng Việt rõ nghĩa

Như đã phân tích ở Chương 5, niềm tin vào một Dashboard tài chính không đến từ việc cố che giấu các điểm thiếu hụt dữ liệu, mà đến từ cách hệ thống báo cáo trung thực giới hạn dữ liệu ngay tại nơi người dùng ra quyết định. Cột `Thuyết minh` sử dụng bốn nhãn tiếng Việt gọn nhẹ đang kích hoạt trên dữ liệu `2026Q3` (`✓ 2026Q3`, `✓ 2026Q3 (NH Mẹ)`, `6T/2026 (Soát xét)`, `Đang rà soát`, thuộc bộ 6 nhãn chuẩn hóa trong `apps/dashboard/components/theme.py` bên cạnh `Chưa có TM` và `Kỳ lịch sử`) — đủ nổi bật để người đọc dừng lại kiểm chứng khi cần, nhưng đủ điềm tĩnh để không tạo cảm giác báo động giả.

---

## Thực hành đối chiếu & Cầu nối sang Chương 8

Hãy mở Dashboard và kiểm chứng trực tiếp cơ chế UX của hai trong số 14 thẻ lõi:

1. Trên **`P1 Toàn cảnh`**, bấm vào nút **`💡 Chi tiết`** ở thẻ `Ngân hàng nào vừa sinh lời dày vừa an toàn (hoặc vận hành gọn nhất)?`. Đọc lướt hai tab (hướng dẫn đọc nhanh và công thức), sau đó đóng Popover lại và thử **diễn đạt lại ý nghĩa biểu đồ đó bằng lời của chính bạn trong dưới 30 giây**.
2. Chuyển sang **`P2 Sàng lọc`**, lặp lại thao tác với nút **`💡 Chi tiết`** ở thẻ `Ngân hàng nào đang định giá rẻ so với khả năng sinh lời? (P/B vs ROE)`. Chú ý cách Popover ghi rõ công thức OLS và lưu ý trung lập.

Đến đây, bạn đã hiểu trọn vẹn cấu trúc 5 trang (19 thẻ) và lý do đằng sau từng lựa chọn thiết kế. Nhưng bản vẽ đẹp nhất vẫn cần được kiểm nghiệm trên thực địa. Ở **Chương 8**, chúng ta sẽ ngồi xuống trước màn hình Dashboard và chạy trọn vẹn một **Case Study thực chiến kỳ `2026Q3`** đi xuyên suốt `P1 → P2 → P3 → P6` (kèm đối chiếu bối cảnh trên `P4`) bằng 100% con số thật để giải đáp bài toán đặt ra từ tận đầu Chương 1.

---

# Chương 8 · Thực Chiến 5 Trang & Case Study Xuyên Suốt Kỳ `2026Q3`

## 8.1. Cách đọc nhanh và chọn điểm nhấn trên 4 trang lõi (`P1, P2, P3, P6`) + bối cảnh `P4`

Khi mở một hệ thống có tới 19 thẻ biểu đồ trước mặt — dù để tự phân tích mỗi mùa báo cáo tài chính hay để trình bày trước người nghe — sai lầm dễ mắc nhất là **đọc lan man mọi con số hiện trên màn hình**. Đọc như vậy vừa mệt người nghe, vừa làm chìm mất phát hiện quan trọng nhất.

Kỹ năng của một chuyên viên DA–BI nằm ở chỗ biết **chọn đúng một điểm nhấn cho mỗi trang** và dùng câu hỏi nảy sinh ở cuối trang này làm cầu nối mở sang trang tiếp theo:

- **Trên `P1 Toàn cảnh`:** Đừng đọc tên cả 27 ngân hàng. Chỉ chốt bức tranh phân hóa giữa nhóm dẫn đầu và các vùng cảnh báo rủi ro (`NPL > 3%`, `LLR < 50%`, hoặc `ROE` âm), rồi đặt câu hỏi: *trong bức tranh phân hóa đó, những ngân hàng nào vừa định giá hợp lý vừa không dính bẫy rủi ro?* → Mở sang `P2`.
- **Trên `P2 Sàng lọc`:** Đừng giải thích từng thanh trượt nhỏ. Chỉ chỉ rõ vị trí trên ma trận `P/B – ROE`, chạy một bộ lọc chiến lược cụ thể (`Rẻ & An toàn`) để thấy nó loại được mã bẫy nào và giữ lại một vài ứng viên đáng xem xét tiếp nào, rồi đặt câu hỏi: *đặt các ứng viên đó cạnh nhau và cạnh chuẩn mực phòng thủ đầu ngành, ai thắng ở trụ cột nào?* → Mở sang `P3`.
- **Trên `P3 So sánh`:** Đừng đọc hết từng ô trong bảng đối đầu. Chỉ đọc biểu đồ phân vị CAMELS (cột nhóm cho 3–4 mã, hoặc Radar khi chọn 2 mã) để chỉ ra **thế mạnh riêng và điểm đánh đổi** của từng mã, kiểm tra phong độ lịch sử 11 quý gần nhất xem có bền không, rồi đặt câu hỏi: *đằng sau các tỷ số đó, dòng lợi nhuận lõi và 5 nhóm nợ trong thuyết minh của từng mã có sạch không?* → Mở sang `P6`.
- **Trên `P6 Phân tích chuyên sâu ngân hàng`:** Tập trung vào đúng ba điểm kiểm toán cuối cùng: tỷ lệ trích dự phòng trên `PPOP`, quy mô nợ nhóm 2 / trái phiếu doanh nghiệp / cho vay BĐS kỳ `2026Q3`, và nhãn trạng thái `Thuyết minh`.
- **Trên `P4 Bối cảnh Thị trường & Thông tin` (trang bổ trợ):** Chỉ dùng để đối chiếu thêm diễn biến giá cổ phiếu, bảng nhiệt hiệu suất, tin tức/sự kiện và bối cảnh lãi suất – tỷ giá đồng thời (*không dùng để suy ra quan hệ nhân quả hay mở rộng sang phân tích kỹ thuật*).

Bây giờ, hãy áp dụng chính nhịp điệu bốn bước đó vào một **Case Study hoàn chỉnh bằng 100% số liệu thật kỳ `2026Q3`**.

---

## 8.2. Case Study xuyên suốt kỳ `2026Q3`: Ai cân bằng được giữa Sinh lời, An toàn và Định giá?

> **Câu hỏi phân tích trung tâm:** *"Trong kỳ `2026Q3`, giữa 27 ngân hàng niêm yết Việt Nam, những ngân hàng nào vừa cân bằng tốt giữa hiệu quả sinh lời và bộ đệm rủi ro, vừa có mức định giá `P/B` hợp lý so với mặt bằng ngành?"*

---

### Bước 1 (`P1 Toàn cảnh`): Nhìn bức tranh phân hóa ngành & nhận diện sớm các vùng rủi ro

Mở trang **`P1 Toàn cảnh`** kỳ `2026Q3`, bức tranh của 27 ngân hàng lập tức cho thấy sự phân hóa rất mạnh theo cả quy mô (`3` ngân hàng `STATE_BIG4`, `6` ngân hàng `TIER1_PRIVATE`, `9` ngân hàng `TIER2_MIDCAP` và `9` ngân hàng `TIER3_SMALL`) lẫn sức khỏe bảng cân đối.

Nhìn vào thẻ **`Ngân hàng nào vừa sinh lời dày vừa an toàn (hoặc vận hành gọn nhất)?`** và **`Bảng xếp hạng Toàn cảnh 27 Ngân hàng (Chọn 1 dòng để phân tích chuyên sâu)`**, ta nhận diện được một số ngoại lệ rủi ro tiêu biểu cần đánh dấu trước khi sàng lọc (bảng dưới chỉ nêu các trường hợp nổi bật, không phải danh sách đầy đủ):

| Mã | Nhóm | `P/B` | `ROE` | `NIM` | `CIR` | `NPL` | `LLR` | Tín hiệu cảnh báo ngay trên `P1` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `VPB` | `TIER1_PRIVATE` | 1.17x | 16.45% | 5.09% | 21.77% | **3.12%** | **53.99%** | `NIM` cao nhất ngành nhưng `NPL > 3%`, `LLR` mới phủ hơn một nửa, `LDR` lên tới `152.85%`. |
| `STB` | `TIER1_PRIVATE` | **2.03x** | **2.46%** | 2.48% | 27.36% | **7.33%** | **34.83%** | Nợ xấu cao nhất toàn ngành, dự phòng mỏng và lợi nhuận bị bào mòn, nhưng `P/B` vẫn trên `2x`. |
| `SGB` | `TIER3_SMALL` | 1.09x | **-0.76%** | 1.90% | **75.28%** | **3.06%** | **34.74%** | Ngân hàng duy nhất có `ROE` âm trong kỳ, chi phí vận hành ngốn hơn `75%` tổng thu nhập. |
| `HDB` | `TIER1_PRIVATE` | 1.63x | 22.31% | 3.92% | 24.79% | **3.42%** | **45.99%** | Sinh lời rất cao (`ROE > 22%`) nhưng nợ xấu vượt `3.4%` và bộ đệm dự phòng dưới `50%`. |
| `NVB` | `TIER3_SMALL` | **1.88x** | **5.51%** | 2.08% | 33.77% | **4.87%** | **25.49%** | Tỷ lệ bao phủ nợ xấu thấp nhất ngành (`25.49%`) trong khi `NPL` gần `5%`. |

*Bảng 8.1: Các vùng tín hiệu rủi ro nổi bật phát hiện ngay ở Bước 1 trên `P1 Toàn cảnh` (`2026Q3`).*

Ở chiều ngược lại, bảng xếp hạng `P1` cho thấy một nhóm ngân hàng có các chỉ số nhìn chung cân bằng hơn như `CTG`, `MBB`, `VCB`, `TCB`, `ACB`, cùng những mã có `ROE` cao nhưng cần kiểm tra kỹ hơn về định giá hay bộ đệm như `LPB` (`ROE 25.96%`, `P/B 2.33x`, `LLR 62.82%`) hay `KLB` (`ROE 22.04%`, `P/B 0.79x`, `CASA 5.98%`, `CIR 51.55%`).

Câu hỏi chuyển sang Bước 2: **nếu đặt đồng thời thước đo định giá `P/B – ROE` và màng lọc an toàn nhiều tiêu chí lên toàn bộ 27 mã, nhóm ứng viên sẽ rút gọn về những cái tên nào?**

---

### Bước 2 (`P2 Sàng lọc`): Áp bộ lọc `Rẻ & An toàn` & loại bẫy biên lãi cao

Chuyển sang trang **`P2 Sàng lọc`**, ta quan sát đồng thời thẻ **`Ngân hàng nào đang định giá rẻ so với khả năng sinh lời? (P/B vs ROE)`** và thẻ **`Ngân hàng nào vượt nhiều tiêu chí nhất mà không dính rủi ro ẩn?`** với bộ lọc chiến lược **`Rẻ & An toàn` (`value_safe`)** gồm 8 tiêu chuẩn rõ ràng (`ROE >= 15%`, `P/B <= 1.6x`, `OLS residual <= -5%`, `NIM >= 3.0%`, `CASA >= 20%`, `NPL <= 2.2%`, `LLR >= 80%`, `LDR <= 95%`).

Hai kết quả rất rõ nét hiện ra ngay trên màng lọc `P2`:

1. **Loại trừ thẳng "bẫy biên lãi cao" mang tên `VPB`:** Trên riêng biểu đồ `P/B vs ROE`, `VPB` (`P/B 1.17x`, `ROE 16.45%`) trông vẫn nằm gọn trong vùng định giá thấp hơn `1.2x` và có `NIM 5.09%` cao nhất thị trường. Nhưng khi đối chiếu qua các ngưỡng đơn lẻ của bộ lọc `Rẻ & An toàn`, `VPB` lập tức lộ bốn điểm yếu về an toàn và nguồn vốn: `NPL = 3.12%` (vượt trần `2.2%`, kèm nợ nhóm 2 `3.68%`), `LLR = 53.99%` (dưới sàn `80%`), `CASA = 13.61%` (dưới sàn `20%`) và `LDR = 152.85%`. Trên bảng chấm điểm tự động của giao diện (`apps/dashboard/services/rule_pass_engine.py`), `VPB` chỉ đạt **`4/8`** tiêu chí: nhờ `NIM 5.09%` nên qua được cổng kết hợp `r4` (`NIM >= 3.0% OR CASA >= 20.0%`), nhưng trượt cả bốn cổng `r1` (`OLS residual +2.57% > -5%`), `r5` (`NPL 3.12%` / nợ nhóm 2 `3.68%`), `r6` (`LLR 53.99%`) và `r7` (`LDR 152.85%`). Tương tự, `SHB` (`P/B 0.66x`, `ROE 18.56%`) có mức giá thấp nhất thị trường nhưng trượt `NPL` (`2.22%`, nhỉnh hơn trần `2.2%`), `NIM` (`2.22%`), `CASA` (`7.08%`) và `LDR` (`103.70%`).
2. **Rút gọn về hai ứng viên cân bằng nổi bật nhất đặt cạnh chuẩn phòng thủ đầu ngành:**
   - **`CTG` (`P/B = 1.19x`, `ROE = 21.94%`):** Nằm trong Vùng Kim Cương ở cả hai chuẩn ngưỡng SQL (`ROE` vượt cả `15%` lẫn `18%`, còn `P/B` chỉ sát dưới mốc `1.2x`), đạt các ngưỡng đơn lẻ `ROE`, `P/B`, `CASA` (`23.38%`), `NPL` (`1.20%`) và `LLR` (`160.40%`), chỉ chưa đạt `NIM` (`2.81%` so với `3.0%`) và `LDR` thuần BCTC (`110.14%` so với trần `95%`). Trên bảng chấm điểm trực tiếp của `apps/dashboard/services/rule_pass_engine.py`, `CTG` đạt **`7/8`** tiêu chí vì vượt cả `r1` (`OLS residual = -11.34% <= -5%`) lẫn cổng `r4` (`NIM >= 3.0% OR CASA >= 20.0%` nhờ `CASA 23.38%`), chỉ trượt duy nhất cổng `r7` (`LDR 110.14%`).
   - **`MBB` (`P/B = 1.23x`, `ROE = 21.25%`):** `P/B` chỉ cao hơn mốc `1.20x` đúng `0.03` điểm (và vẫn thấp hơn trần `1.6x` của bộ lọc `Rẻ & An toàn`). `MBB` đạt các tiêu chí sinh lời – định giá – nguồn vốn – an toàn (`ROE 21.25%`, `P/B 1.23x`, `NIM 3.92%`, `CASA 34.24%`, `NPL 1.67%`, `LLR 84.67%`) cùng `OLS residual = -6.42% <= -5%` — đạt **`7/8`** tiêu chí trên `apps/dashboard/services/rule_pass_engine.py` và chỉ trượt duy nhất ở `r7` `LDR` thuần BCTC (`129.59%` so với trần `95%`).
   - Kiểm tra nhanh trên thẻ thứ ba (**máy tính Gordon** với mặc định giao diện `Ke = 14%, g = 6%`): mức `P/B` hợp lý của `CTG` là `1.99x` (so với thực tế `1.19x`) và của `MBB` là `1.91x` (so với thực tế `1.23x`) — cả hai đều đang giao dịch thấp hơn nhiều so với mức mô hình suy ra từ `ROE` hiện tại. Đây là kết quả của một mô hình rất nhạy với giả định `Ke`, `g` và với việc `ROE` hiện tại có duy trì được hay không, nên nó chỉ là một góc nhìn để đối chiếu chứ không phải kết luận về giá trị.

Để không bị thiên lệch bởi yếu tố "giá rẻ", ta chủ động đưa thêm **`VCB`** (`P/B = 1.78x`, `ROE = 17.34%`, `NPL = 0.71%`, `LLR = 243.17%`) — chuẩn mực an toàn cao nhất toàn ngành — vào cùng nhóm để đưa ba cái tên **`CTG – MBB – VCB`** sang vòng đối đầu trực diện ở `P3`.

---

### Bước 3 (`P3 So sánh`): Đối đầu trực diện `CTG – MBB – VCB` qua Phân vị CAMELS, Bảng thắng – thua và Chuỗi 11 quý

Mở trang **`P3 So sánh`** và chọn bộ ba **`CTG`, `MBB`, `VCB`**, bốn lớp bằng chứng lập tức phơi bày rõ thế mạnh riêng và sự đánh đổi của từng ngân hàng:

| Chỉ tiêu (`2026Q3`) | `CTG` (`STATE_BIG4`) | `MBB` (`TIER1_PRIVATE`) | `VCB` (`STATE_BIG4`) | Ngân hàng dẫn đầu bộ ba |
| :--- | ---: | ---: | ---: | :---: |
| `P/B` *(thấp hơn = rẻ tương đối hơn)* | **1.19x** | 1.23x | 1.78x | **`CTG`** |
| `P/E` *(thấp hơn)* | 5.76x | **5.47x** | 10.81x | **`MBB`** |
| `ROE (TTM)` *(cao hơn)* | **21.94%** | 21.25% | 17.34% | **`CTG`** |
| `NIM (TTM)` *(cao hơn)* | 2.81% | **3.92%** | 2.90% | **`MBB`** |
| `CIR` *(thấp hơn = gọn hơn)* | **25.08%** | 26.17% | 31.57% | **`CTG`** |
| `CASA` *(cao hơn = vốn rẻ hơn)* | 23.38% | **34.24%** | 33.07% | **`MBB`** |
| `NPL` *(thấp hơn = sạch hơn)* | 1.20% | 1.67% | **0.71%** | **`VCB`** |
| `LLR` *(cao hơn = đệm dày hơn)* | 160.40% | 84.67% | **243.17%** | **`VCB`** |
| `CAR` *(cao hơn = vốn tự có dày hơn)* | 10.29% | 11.10% | **12.01%** | **`VCB`** |
| `% Nợ nhóm 2` *(Thuyết minh PDF)* | 1.08% | 1.32% | **0.28%** | **`VCB`** |
| `% TPDN / Dư nợ` *(Thuyết minh PDF)* | 9.62% | 14.77% | **0.37%** | **`VCB`** |

*Bảng 8.2: Bảng đối đầu trực diện và rủi ro thuyết minh của bộ ba `CTG – MBB – VCB` kỳ `2026Q3`.*

Nhìn vào thẻ **`Mỗi ngân hàng đang mạnh và yếu ở trụ cột CAMELS nào? (Phân vị 0–100)`** và **`Bảng đối đầu trực diện: Mã nào thắng ở nhiều chỉ tiêu nhất? (Tô xanh ô Thắng)`**, cấu trúc đánh đổi giữa ba mã hiện ra khá rõ:
- **`MBB` là nhà vô địch về cấu trúc nguồn vốn và biên lãi trong nhóm:** `CASA = 34.24%` (phân vị `100.0` toàn ngành) kéo `NIM` lên `3.92%` (vượt hơn `1` điểm phần trăm so với hai ngân hàng quốc doanh). Đổi lại, bộ đệm dự phòng `LLR = 84.67%` mỏng hơn nhiều so với `CTG` và `VCB`, còn trên thẻ **`Đối chiếu các khoản mục rủi ro từ Thuyết minh BCTC (%)`**, tỷ trọng trái phiếu doanh nghiệp của `MBB` đạt `14.77%` và cho vay BĐS đạt `13.96%` — hai điểm cần theo dõi sát.
- **`CTG` là điểm giao cân bằng nhất giữa hiệu suất, chi phí, dự phòng và định giá:** Dẫn đầu bộ ba ở cả `ROE` (`21.94%`), `CIR` (`25.08%`) lẫn mức định giá `P/B` thấp nhất (`1.19x`), trong khi vẫn giữ được bộ đệm dự phòng `LLR = 160.40%` (phân vị `96.2`, đứng thứ hai toàn ngành) và `NPL = 1.20%`. Điểm hạn chế tương đối của `CTG` nằm ở `CAR` (`10.29%`) và `NIM` (`2.81%`).
- **`VCB` có bộ đệm an toàn dày nhất trong bộ ba:** Dẫn đầu bộ ba ở mọi thước đo an toàn (`NPL 0.71%`, `LLR 243.17%`, `CAR 12.01%`, nợ nhóm 2 `0.28%`, `TPDN 0.37%`); riêng `NPL` và `LLR` còn là mức tốt nhất của cả 27 ngân hàng. Cái giá đi kèm là mức `P/B = 1.78x` cao hơn `CTG` gần `50%` và cao hơn `MBB` khoảng `45%`, với `ROE` khiêm tốn hơn (`17.34%`).

Tiếp theo, ta kiểm chứng tính bền vững trên thẻ **`Phong độ tài chính 35 quý qua có bền vững hay chỉ đột biến 1 quý? (2018Q1–2026Q3)`** (lưu ý nếu kéo dài toàn chuỗi 35 quý, bảng tỷ số bị khuyết `23/27` ngân hàng tại `2021Q2`; nên phần đối chiếu chi tiết bên dưới tập trung vào quỹ đạo 11 quý liên tục gần nhất `2024Q1–2026Q3`):
- **`CTG`** cho thấy xu hướng cải thiện rõ rệt nhất: `ROE` tăng gần như đều từ `16.17%` (`2024Q1`) → `18.48%` (`2024Q4`) → `21.09%` (`2025Q4`) → `21.94%` (`2026Q3`), trong khi `NPL` giảm từ `1.57%` (`2024Q2`) về `1.20%` và `LLR` luôn trên `100%` (dao động `113.77%–176.48%`). Đáng chú ý, dù nền tảng sinh lời đi lên liên tục, `P/B` của `CTG` lại điều chỉnh từ đỉnh `1.91x` (`2025Q3`) về `1.19x` (`2026Q3`).
- **`MBB`** có kết quả khá ổn định: suốt cả 11 quý `ROE` không quý nào xuống dưới `19.38%` (dao động `19.38%–21.69%`), `CASA` luôn giữ vững trên `33%` (`33.12%–39.30%`), và `NPL` đã hạ từ `2.49%` (`2024Q1`) về `1.67%`. Tuy nhiên, cần lưu ý quỹ đạo `NIM` của `MBB` đã dịu dần từ `4.66%` (`2024Q1`) xuống `3.92%` (`2026Q3`).
- **`VCB`** giữ được vị thế phòng thủ ổn định: `NPL` có xu hướng giảm từ `1.22%` (`2024Q1`) xuống `0.58%` (`2025Q4`) rồi nhích lên `0.71%` (`2026Q3`), còn `LLR` dao động từ khoảng `200%` đến `279.28%`. Trong lúc `ROE` giảm nhẹ từ `19.97%` (`2024Q1`) về `17.34%` (`2026Q3`), `P/B` của `VCB` cũng co hẹp mạnh từ `2.82x` (`2024Q1`, và `2.85x` ở `2025Q3`) về `1.78x`.

---

### Bước 4 (`P6 Phân tích chuyên sâu ngân hàng`): Kiểm chứng dòng chảy lợi nhuận, 5 nhóm nợ và nhãn `Thuyết minh`

Trước khi chốt bất kỳ nhận định nào, ta mở từng mã trên **`P6 Phân tích chuyên sâu ngân hàng`** để kiểm tra tận gốc ba thẻ biểu đồ chuyên sâu (`Sức khỏe CAMELS & Quỹ đạo Nợ xấu – Dự phòng 35 Quý`, `Cơ cấu dư nợ 5 nhóm TT11 & Giải trình biến động LNST (Thuyết minh BCTC)` — ảnh chụp 1 kỳ `2026Q3` — và `Dòng chảy Thu nhập TOI → PBT & Cân đối Tín dụng / Huy động`):

1. **Kiểm chứng `CTG`:**
   - *Dòng chảy thu nhập `2026Q3`:* `TOI = 28.65` nghìn tỷ → trừ `OPEX 7.19` nghìn tỷ tạo `PPOP = 21.46` nghìn tỷ → chủ động trích `Dự phòng 7.78` nghìn tỷ (`36.25%` của `PPOP`) → giữ lại `PBT = 13.69` nghìn tỷ và `NPAT = 10.87` nghìn tỷ. Việc lãi ròng cao nhất trong ba mã **không** đến từ việc cắt xén dự phòng, mà đến từ sức tạo `PPOP` rất lớn.
   - *Cơ cấu 5 nhóm nợ & kiểm toán:* Nợ nhóm 1 `2,092,613.8` tỷ, nhóm 2 `23,062.7` tỷ (`1.08%`), nhóm 3 `7,522.9` tỷ, nhóm 4 `2,957.0` tỷ, nhóm 5 `15,301.3` tỷ (`% NPL PDF = 1.20%`, khớp tuyệt đối với bảng tỷ số). Đơn vị kiểm toán là Công ty TNHH Kiểm toán Deloitte Việt Nam với ý kiến chấp nhận toàn phần (`UNQUALIFIED`). Nhãn `Thuyết minh`: **`✓ 2026Q3`**.
2. **Kiểm chứng `MBB`:**
   - *Dòng chảy thu nhập `2026Q3`:* `TOI = 21.09` nghìn tỷ → trừ `OPEX 5.52` nghìn tỷ tạo `PPOP = 15.57` nghìn tỷ → trích `Dự phòng 5.24` nghìn tỷ (`33.65%` của `PPOP`) → đạt `PBT = 10.33` nghìn tỷ và `NPAT = 8.25` nghìn tỷ. Tỷ trọng trích dự phòng trên `PPOP` thấp hơn một chút so với `CTG` và `VCB`, chênh lệch không lớn nên chưa đủ để kết luận gì về chất lượng lợi nhuận.
   - *Cơ cấu 5 nhóm nợ & điểm lưu ý:* Nợ nhóm 1 `1,249,640.6` tỷ, nhóm 2 `17,013.5` tỷ (`1.32%`), nhóm 3 `7,230.9` tỷ, nhóm 4 `4,778.3` tỷ, nhóm 5 `9,465.1` tỷ (`% NPL PDF = 1.67%`). Kiểm toán KPMG (`UNQUALIFIED`). Tuy nhiên, trên cột trạng thái thuyết minh, `MBB` mang nhãn **`Đang rà soát`**, đồng thời `TPDN/Dư nợ = 14.77%` cao hơn rõ rệt so với `CTG` (`9.62%`) và `VCB` (`0.37%`); cho vay BĐS của `MBB` là `13.96%` (hai ngân hàng quốc doanh chưa có số liệu này trong thuyết minh). Nhãn `Đang rà soát` chỉ cho biết có chênh lệch nhỏ giữa thuyết minh PDF và số tổng hợp tự động, nên đây là điểm cần mở báo cáo PDF gốc kiểm tra thêm chứ chưa phải kết luận về chất lượng tín dụng.
3. **Kiểm chứng `VCB` (và đối chứng lại `VPB`):**
   - `VCB` tạo `TOI = 25.43` → `PPOP = 17.40` → trích `Dự phòng 6.18` (`35.52%` của `PPOP`) → `PBT = 11.22` nghìn tỷ; nợ nhóm 2 chỉ vỏn vẹn `4,994.5` tỷ (`0.28%`), kiểm toán Ernst & Young Việt Nam (`UNQUALIFIED`), nhãn **`✓ 2026Q3`**.
   - Nhìn đối chứng lại `VPB` trên `P6`: dù `PPOP = 17.27` nghìn tỷ gần ngang `VCB`, `VPB` có nợ nhóm 2 tới `43,181.6` tỷ (`3.68%`), cho vay BĐS `24.01%`, kiểm toán KPMG Việt Nam có đoạn nhấn mạnh (`EMPHASIS_OF_MATTER`) và nhãn **`Đang rà soát`** — củng cố thêm lý do `VPB` không nằm trong nhóm cân bằng ở Bước 2. Riêng nhãn `Đang rà soát` chỉ phản ánh độ lệch dữ liệu thuyết minh, còn lý do chính vẫn là `NPL`, `LLR`, nợ nhóm 2 và ý kiến kiểm toán.

---

### Chốt 3 phát hiện (Insights) khách quan từ Case Study `2026Q3`

Sau khi đi trọn phễu bốn bước `P1 → P2 → P3 → P6`, ta thu được ba kết luận khách quan có đầy đủ dẫn chứng số liệu (dừng đúng ở ranh giới mô tả dữ liệu, không phải khuyến nghị giao dịch):

1. **Phát hiện 1 — Lời giải đáp cho nghịch lý `VPB – VCB` từ Chương 1:** Biên lãi thuần dẫn đầu ngành (`VPB: NIM 5.09%, CIR 21.77%`) không tự động đồng nghĩa với chất lượng tài sản an toàn khi đi kèm `NPL = 3.12%`, `LLR = 53.99%`, nợ nhóm 2 `3.68%`, tỷ trọng cho vay BĐS `24.01%` và báo cáo kiểm toán có đoạn nhấn mạnh. Ngược lại, mức định giá `P/B = 1.78x` của `VCB` đi cùng vị thế phòng thủ dẫn đầu toàn ngành về `NPL` và `LLR` (`NPL 0.71%`, `LLR 243.17%`, nợ nhóm 2 `0.28%`, `TPDN 0.37%`).
2. **Phát hiện 2 — Sự đánh đổi rõ nét trong nhóm ứng viên cân bằng (`CTG – MBB – VCB`):** Tại kỳ `2026Q3`, **`CTG`** có hồ sơ cân bằng nhất trong bộ ba theo bốn trục đã chọn: `ROE` cải thiện qua 11 quý (từ `16.17%` lên `21.94%`), vận hành gọn (`CIR 25.08%`), bộ đệm dự phòng dày thứ hai ngành (`LLR 160.40%`, `NPL 1.20%`) và định giá thấp hơn đáng kể mặt bằng Gordon (`P/B 1.19x`, thuyết minh `✓ 2026Q3`). **`MBB`** có lợi thế nguồn vốn rẻ nhất ngành (`CASA 34.24%`, `NIM 3.92%`, `ROE 21.25%` ở `P/B 1.23x`) nhưng đòi hỏi người phân tích theo dõi sát hơn bộ đệm `LLR 84.67%`, tỷ trọng `TPDN 14.77%`, cho vay BĐS `13.96%` và trạng thái `Đang rà soát`.
3. **Phát hiện 3 — Giá trị của phễu 4 bước kết hợp dữ liệu "hộp trắng":** Nếu chỉ nhìn một bảng số duy nhất, người xem dễ bị cuốn theo `NIM 5.09%` của `VPB` hoặc `P/B 0.66x` của `SHB`. Chỉ khi ghép đủ bốn bước — quét ngành (`P1`), sàng lọc đa tiêu chí (`P2`), đối đầu lịch sử 11 quý (`P3`) và kiểm chứng dòng `PPOP` cùng 5 nhóm nợ thuyết minh (`P6`) — các điểm mạnh thực chất lẫn các vùng rủi ro ẩn mới lộ diện đầy đủ.

---

## Thực hành tự chạy Case Study mới & Cầu nối sang Chương 9

Để chắc chắn bạn đã làm chủ hoàn toàn phễu 4 bước chứ không chỉ nhớ thuộc lòng bộ `CTG – MBB – VCB`, hãy mở Dashboard và tự chạy lại đúng quy trình `P1 → P2 → P3 → P6` cho một cặp khác thuộc nhóm `TIER1_PRIVATE` kỳ `2026Q3`: **`ACB` vs `TCB`**.

Dưới đây là một vài mốc số liệu thật kỳ `2026Q3` để bạn tự đối chiếu sau khi bấm trên màn hình:
- **`ACB`:** `P/B = 1.14x`, `ROE = 16.23%`, `NIM = 2.92%`, `CIR = 31.17%`, `NPL = 1.19%`, `LLR = 90.94%`, `CASA = 19.94%`, `CAR = 10.97%`; Thuyết minh: nợ nhóm 2 `0.95%`, `TPDN/Dư nợ = 0.20%`, cho vay BĐS chỉ `2.37%`, nhãn `Đang rà soát`.
- **`TCB`:** `P/B = 1.22x`, `ROE = 15.22%`, `NIM = 3.65%`, `CIR = 31.92%`, `NPL = 1.27%`, `LLR = 107.10%`, `CASA = 32.53%`, `CAR = 15.83%`; Thuyết minh: nợ nhóm 2 `0.94%`, `TPDN/Dư nợ = 11.40%`, cho vay BĐS `25.12%`, nhãn `✓ 2026Q3 (NH Mẹ)`.

Hãy tự trả lời ba câu hỏi sau khi chạy xong cặp này: *(1) Giữa hai ngân hàng có `P/B` và `ROE` gần sát nhau, các chỉ số nào cho thấy cấu trúc nguồn vốn và biên lãi của `TCB` khác `ACB`? (2) Điểm rủi ro khẩu vị tín dụng khác biệt lớn nhất trong thuyết minh giữa `ACB` và `TCB` là gì? (3) Ý nghĩa của nhãn `✓ 2026Q3 (NH Mẹ)` ở `TCB` khác gì với `Đang rà soát` ở `ACB`?*

Đến lúc này, bạn đã đi trọn hành trình của một người làm DA–BI: hiểu bài toán thực tế, nắm chắc nghiệp vụ ngân hàng, hiểu kiến trúc dữ liệu và SQL tầng Gold, thiết kế và thực hành trên 4 trang Dashboard. Nhưng tất cả kiến thức đó sẽ chỉ phát huy hết giá trị trong buổi bảo vệ Đồ án II nếu bạn **đóng gói được thành một bài trình bày mạch lạc đúng 12 phút và trả lời thẳng thắn, vững vàng trước những câu hỏi xoáy của hội đồng**.

Đó là chặng cuối cùng của cuốn sách: **Chương 9 · Khoanh Phạm Vi, Kịch Bản Thuyết Trình 12 Slide & 20 Câu Hỏi Phản Biện**.

---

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

---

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

---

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
