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

### Tài Liệu Tham Chiếu Nền & Hồ Sơ Báo Cáo Đồ Án II
- [00_MASTER_PLAN_AND_ROLES.md](00_MASTER_PLAN_AND_ROLES.md) — Kế hoạch tổng thể, quy chuẩn biên soạn & bảng theo dõi tiến độ trong repo.
- [00_project_facts.md](00_project_facts.md) — Toàn bộ số liệu thật `2026Q3` của 27 ngân hàng, chuỗi lịch sử Case Study, công thức & toàn văn 4 SQL Views tầng Gold.
- [PHAM_VI_DO_AN_CHOT.md](file:///D:/Do_an_II/PHAM_VI_DO_AN_CHOT.md) — Phạm vi sản phẩm đã chốt (**5 trang · 19 thẻ**, tỷ trọng 65% DA–BI / 35% nền dữ liệu).
- [MUC_LUC_BAO_CAO_CHOT.md](file:///D:/Do_an_II/MUC_LUC_BAO_CAO_CHOT.md) — Mục lục báo cáo Đồ án II bản chốt gửi giảng viên hướng dẫn.
- [BAO_CAO_DO_AN_II.md](file:///D:/Do_an_II/BAO_CAO_DO_AN_II.md) — Bản thảo báo cáo Đồ án II (đã khởi tạo Chương 1).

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
