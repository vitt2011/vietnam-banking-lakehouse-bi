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
