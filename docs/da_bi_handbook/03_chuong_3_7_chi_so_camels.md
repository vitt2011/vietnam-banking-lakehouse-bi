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
