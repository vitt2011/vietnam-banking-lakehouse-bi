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
