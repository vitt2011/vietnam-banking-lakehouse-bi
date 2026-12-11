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
