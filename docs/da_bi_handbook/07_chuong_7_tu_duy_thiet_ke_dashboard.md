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
