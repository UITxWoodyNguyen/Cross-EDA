# BINDEOBFBENCH: Tổng hợp Toàn diện Nghiên cứu Đánh giá Hệ thống Giải làm rối Mã nhị phân bằng LLM

Giải làm rối mã nhị phân (binary code deobfuscation) đóng vai trò then chốt trong kỹ thuật ngược (reverse engineering), phân tích mã độc và kiểm toán lỗ hổng phần mềm. Khi các kỹ thuật bảo vệ phần mềm và mã độc ngày càng kết hợp nhiều lớp biến đổi phức tạp, các công cụ truyền thống dựa trên quy tắc thủ công bộc lộ sự giòn gãy rõ rệt. Công trình nghiên cứu **BINDEOBFBENCH** đặt ra nền tảng đánh giá hệ thống đầu tiên đối với năng lực giải làm rối giả mã nhị phân (decompiled pseudocode) của các Mô hình Ngôn ngữ Lớn (LLMs). Tài liệu này tổng hợp toàn diện từ khâu mô hình hóa bài toán, quy trình xây dựng tập dữ liệu quy mô hơn 2,1 triệu chương trình, khung chỉ số đánh giá đa chiều, cho đến các phát hiện thực nghiệm cốt lõi và những hạn chế mở cho nghiên cứu tương lai.

---

## 1. Bối cảnh, Khoảng trống Nghiên cứu và Mô hình hóa Bài toán

Trong thực tế bảo mật, mã nhị phân sau khi biên dịch và tước ký hiệu (stripping) bị mất toàn bộ tên biến, kiểu dữ liệu cấp cao và cấu trúc điều khiển tường minh. Sự xuất hiện đồng thời của các kỹ thuật làm rối nhiều tầng khiến giả mã trích xuất từ trình giải biên dịch (như IDA Pro hay Ghidra) trở nên phình to, chứa nhiều nhánh giả và biểu thức số học phức tạp, tạo ra rào cản lớn cho cả chuyên gia phân tích lẫn các hệ thống tự động.

### 1.1. Ba Khoảng trống Lớn Trước BINDEOBFBENCH

Trước khi BINDEOBFBENCH ra đời, lĩnh vực giải làm rối mã nhị phân tự động và đánh giá LLM tồn tại ba khoảng trống nghiên cứu rõ rệt làm hạn chế khả năng ứng dụng thực tế.

* **Sự giòn gãy của công cụ quy tắc truyền thống:** Các công cụ như D810 hay GooMBA dựa vào luật viết tay, khớp mẫu (pattern matching), thực thi mô phỏng hoặc rút gọn biểu thức đại số. Dù hoạt động chính xác trong phạm vi luật định sẵn, chúng dễ dàng thất bại trước các tổ hợp làm rối chồng lấp hoặc biến thể chưa từng gặp, đồng thời tạo ra mã đầu ra dày đặc cú pháp mà không cải thiện độ dễ đọc cho con người.
* **Phạm vi hẹp của các nghiên cứu LLM tiền nhiệm:** Phần lớn các công trình trước tập trung vào mã nguồn cấp cao hoặc các đoạn hợp ngữ (assembly) nhỏ lẻ trên một kiến trúc đơn nhất (như x86) và từng kỹ thuật làm rối riêng lẻ. Chưa có một đánh giá định lượng quy mô lớn nào khảo sát khả năng của LLM trước sự kết hợp đa giai đoạn và độ lệch phân phối (distribution shift) giữa giả mã bị làm rối với mã nguồn sạch trong dữ liệu tiền huấn luyện.
* **Thiếu khung đánh giá đa chiều:** Các thước đo trước đây quá thiên về độ chính xác ngữ nghĩa đơn lẻ hoặc trùng khớp từ vựng, bỏ qua sự đánh đổi thực tế giữa việc bảo tồn logic, mức độ loại bỏ mã rác (simplicity) và gánh nặng nhận thức của chuyên gia kỹ thuật ngược (readability).

### 1.2. Mô hình hóa Toán học Chuỗi Làm rối và Nhiệm vụ của LLM

Để chuẩn hóa bài toán, nghiên cứu mô hình hóa quy trình biến đổi từ mã nguồn gốc $S$ sang mã biểu diễn trung gian (IR) $I$ qua bộ biên dịch $C_{S \to I}$, và từ IR sang mã nhị phân $B$ qua $C_{I \to B}$. Quá trình làm rối được biểu diễn dưới dạng chuỗi tuần tự ba giai đoạn:

$$S' = O_S(S, T_S); \quad I' = O_I(C_{S \to I}(S'), T_I); \quad B' = O_B(C_{I \to B}(I'), T_B)$$

Trong đó, các phép biến đổi $T_S, T_I, T_B$ lần lượt tác động tại giai đoạn tiền biên dịch (mã nguồn), trong khi biên dịch (IR) và hậu biên dịch (tệp nhị phân). Sau đó, trình giải biên dịch $D$ chuyển đổi tệp nhị phân bị làm rối $B'$ thành giả mã bị làm rối $P'' = D(B')$. Nhiệm vụ của mô hình ngôn ngữ lớn $M$ là ánh xạ giả mã đầu vào này thành phiên bản giải làm rối $\hat{P} = M(P'')$ sao cho vừa khôi phục tối đa ngữ nghĩa của $S$, vừa giảm thiểu độ phức tạp cấu trúc và nâng cao độ dễ đọc.

Từ định nghĩa toán học này, bài toán đặt ra yêu cầu một tập dữ liệu kiểm chuẩn đủ lớn để bao phủ cả ba giai đoạn biến đổi trên đa dạng kiến trúc phần cứng.

---

## 2. Quy trình Xây dựng Tập dữ liệu BINDEOBFBENCH (2,1M+ Chương trình)

Để đảm bảo tính đại diện, khả năng kiểm soát thực nghiệm và tính tái lập, nhóm tác giả thiết kế một đường ống xây dựng dữ liệu chặt chẽ từ khâu chọn lọc mã nguồn sạch đến khâu kiểm định chất lượng đầu ra.

### 2.1. Lựa chọn Cấp độ Tệp và Đường ống Lọc 3 Bước

Nghiên cứu lựa chọn mã nguồn C/C++ ở **cấp độ tệp (file-level)** thay vì cấp độ dự án (repository-level). Quyết định này giúp tránh các lỗi biên dịch khó kiểm soát, xung đột phụ thuộc chéo giữa nhiều tệp và chi phí tài nguyên quá lớn, đồng thời đảm bảo tính hợp lệ ngữ nghĩa và khả năng mở rộng quy mô. Nguồn mã gốc được trích xuất từ bộ dữ liệu **CodeNet** (gồm 754.058 chương trình C/C++ thuộc 3.366 bài toán thuật toán).

Tập dữ liệu thô đi qua ba bước lọc nghiêm ngặt để loại bỏ nhiễu:

1. **Ràng buộc độ dài token:** Chỉ giữ lại các tệp có độ dài từ 256 đến 8.000 tokens (chiếm khoảng 95% dữ liệu), phù hợp với kích thước phần mềm điển hình và cửa sổ ngữ cảnh của LLM.
2. **Kiểm tra tính hợp lệ biên dịch:** Loại bỏ toàn bộ các mã nguồn không thể biên dịch thành công.
3. **Loại bỏ trùng lặp (Redundancy Elimination):** Chọn duy nhất một lời giải đại diện cho mỗi bài toán thuật toán, thu gọn tập gốc xuống còn **2.092 chương trình C/C++ sạch**.

### 2.2. Sáu Kỹ thuật Làm rối, 63 Tổ hợp và Ma trận Biên dịch

Tập dữ liệu mô phỏng quy trình bảo vệ phần mềm thực tế bằng cách sử dụng bốn công cụ làm rối phổ biến (**OLLVM, Hikari, Tigress, Alcatraz**) để triển khai các kỹ thuật biến đổi xuyên suốt ba giai đoạn. Bảng dưới đây tổng hợp các công cụ, phép biến đổi và giai đoạn tác động tương ứng trong quá trình xây dựng dữ liệu.

| Công cụ | Các phép biến đổi hỗ trợ | Giai đoạn tác động | Trọng tâm trong 6 kỹ thuật cốt lõi |
| :--- | :--- | :--- | :--- |
| **Tigress** | Virtualize, Opaque Predicate, Encode Branches, JitDynamic, Mixed Boolean-Arithmetic Expression | Mã nguồn (Source Code) | Mixed Boolean-Arithmetic (MBA), Opaque Predicate |
| **OLLVM** | Bogus Control Flow, Instruction Substitution, Control Flow Flattening | Biểu diễn trung gian (IR) | Bogus Control Flow (BCF), Instruction Substitution (SUB), Control Flow Flattening (FLA) |
| **Hikari** | Anti-Class Dump, String Encryption, Indirect Branching | Biểu diễn trung gian (IR) | Hỗ trợ đa dạng hóa biến đổi cấp IR |
| **Alcatraz** | Obfuscation of Immediate Moves, ADD Mutation, Lea Obfuscation | Hậu biên dịch (Binary) | Immediate Move (ImmMov) |

Thay vì chỉ đánh giá từng kỹ thuật đơn lẻ, nghiên cứu tổ hợp sáu kỹ thuật cốt lõi (BCF, SUB, FLA, MBA, Opaque Predicate, ImmMov) từ mức độ đơn lẻ (Level-1) đến kết hợp đồng thời cả sáu kỹ thuật (Level-6), tạo ra **63 cấu hình làm rối khác nhau** ($\sum_{k=1}^6 C_6^k = 63$). Khi biên dịch chéo trên **4 kiến trúc tập lệnh (ISA)** gồm x86, x64, ARM, MIPS và **4 mức tối ưu hóa** (O0, O1, O2, O3), hệ thống tạo ra **1.564.816 tệp nhị phân bị tước ký hiệu** (trong tổng quy mô **2.108.736 chương trình làm rối**). Quá trình biên dịch, làm rối và giải biên dịch toàn bộ tập dữ liệu tiêu tốn khoảng 15 ngày tính toán liên tục trên hệ thống máy chủ 256 nhân CPU, 436 GB RAM, 100 TB lưu trữ và 8 GPU NVIDIA RTX A6000.

### 2.3. Kiểm định Chất lượng bằng GPT-4o và Tập Mã độc Thực tế

Để loại bỏ các trường hợp quá trình làm rối không tạo ra thay đổi thực chất, nhóm tác giả áp dụng quy trình xác minh hai bước: khớp chuỗi (loại bỏ các mẫu có giả mã giống hệt bản gốc) và sử dụng **GPT-4o Verifier** để kiểm tra bộ ba `<giả mã gốc, loại làm rối, giả mã bị làm rối>`.

Trong một nghiên cứu thử nghiệm (pilot study) trên 500 mẫu ngẫu nhiên được đánh giá độc lập bởi 3 chuyên gia kỹ thuật ngược (đạt hệ số đồng thuận Fleiss' $\kappa = 0,83$), GPT-4o đạt độ chính xác tổng thể **95,2%** (xác nhận đúng 468 mẫu làm rối và 8 mẫu không làm rối). Đáng chú ý, mô hình thể hiện thiên hướng bảo thủ tích cực: ưu tiên độ chuẩn xác (precision), thỉnh thoảng từ chối nhầm mẫu hợp lệ nhưng rất hiếm khi để lọt mẫu chưa được làm rối. Từ tập ứng viên đạt chuẩn, phương pháp lấy mẫu ngẫu nhiên phân tầng (stratified random sampling) chọn 500 hàm giả mã riêng biệt cho mỗi cấu hình ISA, mức tối ưu và loại làm rối.

Bên cạnh mã nguồn thuật toán, nghiên cứu còn xây dựng một **Tập dữ liệu Mã độc (Malware Dataset)** gồm **500 hàm mã độc thực tế** đã qua xác minh (thuộc các họ Backdoors, Botnets, Trojans từ kho `theZoo` và `MalwareSourceCode`). Các mẫu này được biên dịch lại kèm kỹ thuật làm rối và tước bỏ hoàn toàn thông tin ký hiệu để phản ánh sát kịch bản đe dọa thực tế.

---

## 3. Khung Đánh giá Đa chiều và Thiết lập Thực nghiệm

Để giải quyết sự thiếu hụt công cụ đo lường toàn diện trước đây, BINDEOBFBENCH thiết kế một tập hợp các mô hình đối sánh đa dạng cùng một khung đánh giá bốn chiều hoạt động theo nguyên tắc lấy giả mã bị làm rối làm mốc cơ sở (baseline) để đo lường mức độ cải thiện tiến về mã gốc.

### 3.1. Hệ thống LLM Thử nghiệm, Chiến lược Prompt và Baselines

Thử nghiệm bao phủ **9 mô hình LLM đại diện thuộc các nhóm kiến trúc khác nhau cùng phiên bản tái lập ChatDEOB làm baseline tinh chỉnh chuyên biệt**, kết hợp cùng 2 công cụ truyền thống mã nguồn mở là **D810** (dựa trên Hex-Rays microcode và thực thi mô phỏng) và **GooMBA** (rút gọn cây biểu thức AST và kiểm chứng SMT). Các mô hình được đánh giá trong cả hai bối cảnh **Zero-shot** và **Few-shot In-Context Learning (ICL)**, với kết quả được lấy trung bình qua 3 lần chạy độc lập.

| Nhóm mô hình | Các mô hình đại diện | Đặc điểm huấn luyện & Vai trò đánh giá |
| :--- | :--- | :--- |
| **General-Purpose** | Qwen3 (32B), Llama-3.1 (70B), DeepSeek-V3 (671B), GPT-4o | Mô hình đa dụng quy mô từ trung bình đến cực lớn |
| **Code-Specific** | Qwen2.5-Coder (32B), CodeLlama (70B) | Chuyên biệt hóa cho cú pháp và ngữ nghĩa mã nguồn |
| **Reasoning-Optimized** | DeepSeek-R1 (671B), OpenAI-o1 | Tối ưu hóa suy luận từng bước tại thời điểm suy diễn (test-time scaling) |
| **Domain-Specific Expert** | ReCopilot (7B) | Tiền huấn luyện diện rộng trên nhiều tác vụ phân tích nhị phân (trừ giải làm rối) |
| **Task-Specific Expert (Baseline)** | ChatDEOB (7B) | Tinh chỉnh có giám sát (SFT) chuyên biệt cho giải làm rối (tái lập trên nền Qwen2.5-Coder-7B-Instruct) |

### 3.2. Bốn Chiều Đo lường Chất lượng Giải làm rối

Khung đánh giá của BINDEOBFBENCH lượng hóa đồng thời độ chính xác bề mặt, tính toàn vẹn logic, mức độ tinh gọn và chi phí nhận thức của con người thông qua bốn chỉ số bổ trợ lẫn nhau.

**1. Lexical Consistency (Tính nhất quán từ vựng):** Đo lường mức độ trùng khớp văn bản ($n$-gram overlap) về tên định danh, chữ ký hàm và cấu trúc cú pháp giữa giả mã khôi phục và giả mã gốc chưa làm rối bằng điểm **BLEU**.

**2. Semantic Preservation (Bảo tồn ngữ nghĩa qua Dual-Perspective Semantic Fusion):** Vì giả mã giải biên dịch không thể thực thi trực tiếp để chạy test case động, tác giả đề xuất phương pháp hợp nhất ngữ nghĩa hai góc nhìn giữa nhúng neural tiềm ẩn ($S_{\text{emb}}$) và chữ ký cấu trúc tường minh ($S_{\text{jac}}$):

$$S_{\text{final}} = \alpha \cdot S_{\text{emb}} + (1 - \alpha) \cdot S_{\text{jac}}$$

Trong đó, $S_{\text{emb}}$ là độ tương đồng cosine được tính từ mô hình **Qwen2.5-Coder-1.5B-Instruct** đã được tinh chỉnh thích ứng miền trên 112.000 mẫu giả mã và học tương phản (contrastive learning) trên 62.400 cặp `<bị làm rối, chưa làm rối>`. Còn $S_{\text{jac}}$ tính độ tương đồng Jaccard trên các thực thể ít bị biến dạng bởi làm rối gồm tham số đầu vào, biến toàn cục, lời gọi hàm và giá trị trả về. Quá trình tìm kiếm lưới (grid search) trên tập kiểm định 24.960 mẫu cho thấy đồ thị hiệu năng có dạng chữ U ngược: nếu chỉ dùng một góc nhìn ($\alpha = 0,00$ hoặc $\alpha = 1,00$), điểm ROC-AUC chỉ đạt lần lượt 84,30% và 75,45%. Tại điểm cân bằng tối ưu **$\alpha = 0,55$**, mô hình đạt **ROC-AUC = 88,51%** và **PR-AUC = 89,29%** trên tập kiểm định, và tiếp tục đạt **ROC-AUC = 92,53%**, **PR-AUC = 92,57%** trên tập kiểm thử độc lập.

**3. Code Simplicity (Độ đơn giản mã nguồn):** Sử dụng **Token-wise Delta Entropy** để đo lượng thông tin bất định tăng thêm của từng token trong chuỗi giả mã $P = [t_1, t_2, \dots, t_n]$:

$$\Delta H(t_i) = H([t_1, \dots, t_i]) - H([t_1, \dots, t_{i-1}]), \quad \Delta H(P) = \sum_{i=1}^n \Delta H(t_i)$$

Giả mã gốc chưa làm rối có giá trị Delta Entropy tham chiếu là **5,61**. Sự sụt giảm của $\Delta H(P)$ sau giải làm rối cho thấy mô hình đã loại bỏ hiệu quả các lệnh rác và cấu trúc dư thừa.

**4. Code Readability (Độ dễ đọc):** Áp dụng **Halstead Complexity Effort ($E$)** làm thước đo đại diện tự động cho gánh nặng trí tuệ mà chuyên gia phân tích phải bỏ ra dựa trên số lượng và sự đa dạng của toán tử (operators) cùng toán hạng (operands), với giá trị tham chiếu của giả mã gốc chưa làm rối là **$7,75 \times 10^4$**.

Với hệ thống thước đo đa chiều đã được hiệu chuẩn chặt chẽ, phần tiếp theo phân tích các kết quả thực nghiệm qua năm câu hỏi nghiên cứu (RQ1–RQ5).

---

## 4. Kết quả Thực nghiệm Cốt lõi: Bác bỏ Scaling Law và Ưu thế của Suy luận (RQ1 – RQ2)

Các thí nghiệm trên x64 (O0) và xuyên suốt 6 cấp độ tổ hợp làm rối đã làm thay đổi nhận thức truyền thống về mối quan hệ giữa kích thước mô hình và năng lực phân tích mã nhị phân.

### 4.1. RQ1: Năng lực Suy luận và Chuyên môn Miền Vượt trội Quy mô Tham số

Kết quả đánh giá tổng quan bác bỏ giả định mở rộng quy mô (scaling law) trong phân tích mã nhị phân: việc tăng số lượng tham số thô không đảm bảo hiệu năng giải làm rối tốt hơn. Thay vào đó, **khả năng suy luận từng bước** và **tri thức chuyên sâu theo tác vụ** đóng vai trò quyết định.

> **Phát hiện cốt lõi (RQ1):** Các mô hình suy luận như DeepSeek-R1 và OpenAI-o1 vượt trội trên các phép biến đổi luồng điều khiển phức tạp nhờ cơ chế suy luận trung gian (test-time scaling). Song song đó, mô hình chuyên mã quy mô vừa vượt xa mô hình đa dụng khổng lồ, và tinh chỉnh chuyên biệt tác vụ (SFT) hiệu quả hơn tiền huấn luyện miền diện rộng.

Cụ thể, trên phép biến đổi phẳng hóa luồng điều khiển (**FLA**), **DeepSeek-R1** đạt mức tăng **+18,89%** điểm BLEU, **+3,95%** bảo tồn ngữ nghĩa và giảm mạnh độ phức tạp Halstead ($\downarrow 7,20 \times 10^4$) so với giả mã đầu vào, trong khi **Llama-3.1** (70B) bị suy giảm **-5,31%** điểm BLEU. Tương tự, trên kỹ thuật **BCF**, **Qwen2.5-Coder (32B)** cải thiện **+16,14%** điểm BLEU và **+2,30%** ngữ nghĩa, vượt trội hoàn toàn so với **Llama-3.1 (70B)** (giảm -7,98% BLEU và -9,14% ngữ nghĩa). Các mô hình đa dụng như GPT-4o có xu hướng viết lại mã quá mạnh tay ("destructive rewriting"), làm giảm phức tạp nhưng đôi khi đánh mất tính toàn vẹn ngữ nghĩa.

Khi so sánh hai mô hình cùng kích thước 7B, **ChatDEOB** (tinh chỉnh chuyên biệt giải làm rối) liên tục vượt qua **ReCopilot** (tiền huấn luyện đa tác vụ nhị phân) trên hầu hết kỹ thuật—ví dụ trên BCF, ChatDEOB đạt 63,97% BLEU và 72,45% ngữ nghĩa so với 33,10% và 71,17% của ReCopilot. Trong khi đó, các công cụ quy tắc như **D810** (đạt 82,96% BLEU trên BCF) và **GooMBA** chỉ hoạt động trong phạm vi luật hẹp, không thể xử lý các phép làm rối tổ hợp và tạo ra giả mã dày đặc cú pháp, ít cải thiện độ dễ đọc.

### 4.2. RQ2: Chuyển dịch Ưu thế khi Cường độ Làm rối Tăng từ Level-1 đến Level-6

Khi kết hợp tăng dần từ 1 kỹ thuật (Level-1) lên đồng thời 6 kỹ thuật (Level-6), hiệu năng của các mô hình suy giảm theo đường cong phi tuyến tính: điểm từ vựng (BLEU) sụt giảm rất nhanh rồi đi ngang, trong khi độ bảo tồn ngữ nghĩa giảm chậm hơn nhiều. Hiện tượng phân kỳ này chứng minh LLM ưu tiên **tái cấu trúc tương đương về chức năng** thay vì khôi phục chính xác từng ký tự cú pháp.

Bảng dưới đây đối chiếu sự thay đổi hiệu năng giữa mức làm rối nhẹ nhất và nặng nhất của các nhóm mô hình tiêu biểu.

| Mô hình đại diện | Nhóm mô hình | Semantic Level-1 | Semantic Level-6 | Halstead Level-6 ($\times 10^4$) | Nhận xét hành vi |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **ChatDEOB (7B)** | Task-Specific SFT | **78,24%** | 58,30% | 40,15 | Dẫn đầu ở mức rối nhẹ nhờ khớp phân phối trực tiếp, nhưng giòn gãy khi tổ hợp nặng |
| **ReCopilot (7B)** | Domain Expert | 74,18% | 54,62% | — | Sụt giảm mạnh nhất khi các kỹ thuật làm rối chồng chéo lên nhau |
| **DeepSeek-R1 (671B)** | Reasoning-Optimized | ~69,6% | **62,89%** | **36,92** | Duy trì độ bền vững ngữ nghĩa và khả năng rút gọn logic tốt nhất dưới áp lực cực đại |

Sự đảo chiều thứ hạng giữa ChatDEOB và DeepSeek-R1 từ Level-1 sang Level-6 khẳng định rằng tri thức bề mặt từ SFT tiêu chuẩn không đủ để bóc tách các lớp làm rối chồng lấp; chỉ có năng lực suy luận đa bước mới giải mã được cấu trúc logic ẩn sâu bên dưới.

---

## 5. Khả năng Tổng quát hóa Môi trường, Tác động Few-Shot và Mã độc Thực tế (RQ3 – RQ5)

Ngoài cấu hình mặc định, BINDEOBFBENCH kiểm tra tính bền vững của LLM trước sự thay đổi kiến trúc phần cứng, mức tối ưu trình biên dịch, kỹ thuật học trong ngữ cảnh và kịch bản mã độc thực tế.

### 5.1. RQ3: Thích ứng Kiến trúc CISC/RISC và Tối ưu hóa Mức cao (O0–O3)

Thử nghiệm đối sánh giữa **CodeLlama** và **DeepSeek-R1** trên 4 kiến trúc (x86, x64, ARM, MIPS) và 4 mức tối ưu (O0–O3) tại Level-1 bộc lộ sự khác biệt rõ rệt về khả năng tổng quát hóa. CodeLlama mang thiên vị nặng nề về các kiến trúc CISC (x86/x64) do phân phối dữ liệu huấn luyện tiền kỳ, khiến điểm bảo tồn ngữ nghĩa trên RISC (ARM, MIPS) sụt giảm rõ rệt. Ngược lại, **DeepSeek-R1** xóa bỏ độ lệch này nhờ suy luận bản chất logic chương trình, đạt **72,31%** bảo tồn ngữ nghĩa trên ARM (và đỉnh 74,20% ở O1-ARM).

Khi mức tối ưu hóa tăng lên **O3** (nơi trình biên dịch thực hiện mở vòng lặp và chèn nội tuyến hàm gây rối loạn cấu trúc), các chỉ số bề mặt đều suy giảm. CodeLlama bị cuốn theo sự hỗn loạn của giả mã đầu vào, tạo ra đầu ra rườm rà với độ phức tạp Halstead lên tới **$31,23 \times 10^4$** trên O3-ARM. Trong khi đó, DeepSeek-R1 tái cấu trúc hiệu quả logic phức tạp thành mã sạch gọn hơn, giữ độ phức tạp Halstead ở mức **$27,08 \times 10^4$** trong cùng điều kiện.

### 5.2. RQ4: Hiện tượng Phân kỳ Nghịch lý trong Học trong Ngữ cảnh (Few-Shot ICL)

Khi cung cấp các cặp ví dụ `<giả mã rối, giả mã sạch>` từ 0-shot đến 5-shot cho CodeLlama và DeepSeek-R1, nghiên cứu phát hiện hai xu hướng trái ngược nhau về khả năng bảo tồn ngữ nghĩa.

Về mặt đơn giản hóa mã, cả hai mô hình đều giảm độ phức tạp Halstead từ mốc $25,74 \times 10^4$ xuống dưới $10 \times 10^4$ và giữ Delta Entropy ổn định bất kể số lượng ví dụ, chứng tỏ năng lực dọn dẹp mã rác là **khả năng nội tại (intrinsic capability)** của LLM. Tuy nhiên, xét về bảo tồn ngữ nghĩa, **CodeLlama** hưởng lợi rõ rệt từ việc khớp mẫu theo ngữ cảnh, tăng đều và đạt đỉnh **72,92%** ở cấu hình 5-shot. Trái lại, **DeepSeek-R1** bị bão hòa và chững lại ở mức **70,29%** dù điểm từ vựng (BLEU) tăng cao. Nguyên nhân là các ví dụ few-shot vô tình **can thiệp vào các bước suy luận nội bộ (internal reasoning steps)** của mô hình suy luận, khiến nó ưu tiên bắt chước hình thức bề ngoài của ví dụ thay vì phân tích ngữ nghĩa sâu.

### 5.3. RQ5: Hiệu quả trên 500 Hàm Mã độc Thực tế

Trên tập dữ liệu 500 hàm mã độc thực tế chứa các kỹ thuật làm rối thủ công có entropy cao và chiến lược chống phân tích, các công cụ truyền thống như D810 và GooMBA thể hiện sự giòn gãy nghiêm trọng trước các biến thể chưa từng gặp. Ngược lại, LLM cho thấy khả năng tổng quát hóa vượt trội:

* **DeepSeek-R1** nâng cao mạnh mẽ độ dễ đọc bằng cách **giảm gần 60% độ phức tạp Halstead** và đơn giản hóa các luồng điều khiển đánh lừa, dù vẫn gặp khó khăn về bảo tồn ngữ nghĩa trước các phép làm rối số học có entropy cực cao.
* **ChatDEOB** lấp đầy khoảng trống này nhờ tinh chỉnh có giám sát (SFT), đạt **độ bảo tồn ngữ nghĩa cao nhất và entropy thấp nhất**, vô hiệu hóa hiệu quả mã rác và các kỹ thuật chống phân tích.

Sự bổ trợ giữa hai nhóm mô hình này cho thấy một hướng kết hợp tiềm năng: dùng mô hình suy luận để tái cấu trúc luồng điều khiển và mô hình SFT chuyên biệt để khôi phục chính xác logic tính toán của mã độc.

---

## 6. Ảnh hưởng của Thuộc tính Mã nguồn: Độ dài Giả mã và Thông tin Ký hiệu

Trong phần thảo luận chuyên sâu, nhóm tác giả phân tích tác động của hai thuộc tính nội tại trong mã giả đầu vào là độ dài chương trình và sự tồn tại của thông tin ký hiệu (symbolic information).

### 6.1. Độ bền vững trước Độ dài Mã giả (LOC)

Dựa trên tham vấn của 3 chuyên gia kỹ thuật ngược, các hàm giả mã được chia thành ba nhóm theo số dòng lệnh (LOC): Ngắn (1–50 LOC, 564 mẫu), Trung bình (50–200 LOC, 1.342 mẫu) và Dài (>200 LOC, 1.094 mẫu). Khi chuyển từ nhóm Ngắn sang Dài, độ phức tạp Halstead của đầu vào tăng vọt lên **$45,20 \times 10^4$**. Trong điều kiện áp lực ngữ cảnh lớn này, CodeLlama gặp khó khăn khi lọc bỏ lệnh dư thừa (chỉ hạ Halstead về $12,56 \times 10^4$). Trái lại, **DeepSeek-R1** duy trì khả năng cô đọng logic tốt hơn, giảm độ phức tạp xuống **$11,29 \times 10^4$** và bảo tồn **68,8%** ngữ nghĩa ngay cả trên các hàm dài trên 200 dòng.

### 6.2. Nghịch lý Điểm Từ vựng trên Tệp Bị tước Ký hiệu (Stripped Binaries)

Khi đối chiếu hiệu năng giữa nhị phân còn ký hiệu (with symbols) và bị tước ký hiệu (without symbols), kết quả cho thấy LLM **không phụ thuộc vào tên biến hay tên hàm để hiểu logic chương trình**. Điểm bảo tồn ngữ nghĩa của DeepSeek-R1 gần như không đổi giữa hai trường hợp (**69,7%** ở bản bị tước ký hiệu so với **70,1%** ở bản còn ký hiệu).

Tuy nhiên, một hiện tượng bất ngờ xảy ra ở chiều từ vựng: điểm BLEU trên bản bị tước ký hiệu lại **cao hơn hẳn** bản còn ký hiệu (**48,2%** so với **31,1%** ở DeepSeek-R1; và **43,8%** so với **28,4%** ở CodeLlama). Lý do nằm ở quy ước đặt tên: khi còn ký hiệu, LLM cố gắng đoán tên định danh gốc nhưng thường lệch khỏi nguyên bản; khi bị tước ký hiệu, mô hình mặc định sinh ra các tên giữ chỗ chuẩn hóa, vô tình khớp chính xác hơn với định dạng đầu ra chuẩn của trình giải biên dịch.

---

## 7. Bài học Kinh nghiệm, Hạn chế và Định hướng Nghiên cứu Tương lai

Từ toàn bộ dữ liệu thực nghiệm, nghiên cứu rút ra ba bài học thực tiễn quan trọng cho cộng đồng an toàn thông tin và trí tuệ nhân tạo:

* **Đánh giá đa chiều mới phản ánh đúng giá trị sử dụng:** Việc chỉ đo một chỉ số đơn lẻ sẽ che khuất sự đánh đổi giữa bảo tồn logic và độ dễ đọc; đánh giá giải làm rối bắt buộc phải kết hợp cả từ vựng, ngữ nghĩa, độ đơn giản và nỗ lực nhận thức.
* **Sức mạnh viết lại ngữ nghĩa của LLM:** Dù chưa đạt độ chính xác từng ký tự như công cụ quy tắc ở phạm vi hẹp, LLM vượt trội ở khả năng đơn giản hóa mã và cải thiện độ dễ đọc, mở ra công cụ hỗ trợ đắc lực cho phân tích lỗ hổng và dịch ngược mã độc.
* **Tối ưu hóa động cơ suy diễn:** Kết hợp suy luận từng bước, huấn luyện chuyên biệt về mã nguồn và tinh chỉnh theo tác vụ là con đường hiệu quả nhất để nâng cao năng lực giải làm rối, đồng thời cần thận trọng khi dùng few-shot cho mô hình suy luận.

### Các Hạn chế (Threats to Validity) và Lộ trình Mở rộng

Nghiên cứu thẳng thắn chỉ ra ba nhóm thách thức đối với tính hợp lệ của benchmark, đồng thời xác định đây là các khoảng trống mở cho nghiên cứu kế tiếp:

| Nhóm hạn chế | Vấn đề cụ thể trong BINDEOBFBENCH | Hướng phát triển tương lai |
| :--- | :--- | :--- |
| **External Validity (Hợp lệ bên ngoài)** | Sử dụng đơn vị cấp tệp từ CodeNet (thiếu đồ thị gọi hàm liên dự án); chưa thể bao phủ toàn bộ các kỹ thuật làm rối mới xuất hiện liên tục và sự tiến hóa nhanh của các thế hệ LLM tương lai. | Mở rộng sang benchmark cấp repository, bổ sung thêm các kỹ thuật làm rối mới và cập nhật liên tục các mô hình nền tảng mới. |
| **Internal Validity (Hợp lệ bên trong)** | Chỉ đối sánh với các công cụ mã nguồn mở tái lập được (D810, GooMBA), loại trừ các nguyên mẫu đóng nguồn; chưa khảo sát sâu sự biến thiên của các chiến lược dữ liệu SFT khác nhau. | Bổ sung các baseline mới khi được công bố mã nguồn và nghiên cứu cơ chế tạo dữ liệu SFT tối ưu cho giải làm rối. |
| **Construct Validity (Hợp lệ cấu trúc)** | Xác minh ngữ nghĩa dựa trên xấp xỉ tĩnh (ROC-AUC 92,53%) do giả mã không chạy được trực tiếp; các chỉ số tự động (Halstead, Delta Entropy) chưa phản ánh 100% gánh nặng trí tuệ thực tế của chuyên gia và tác động trực tiếp đến tác vụ hạ nguồn. | Phát triển phương pháp kiểm chứng ngữ nghĩa nâng cao và thực hiện nghiên cứu người dùng đo hiệu quả trên các tác vụ hạ nguồn như tìm kiếm lỗ hổng. |

Tóm lại, **BINDEOBFBENCH** khẳng định rằng giải làm rối mã nhị phân bằng LLM không phải là bài toán chạy đua kích thước tham số, mà là bài toán kết hợp giữa **suy luận từng bước** để bóc tách cấu trúc phức hợp và **tinh chỉnh chuyên biệt tác vụ** để bảo tồn trọn vẹn logic tính toán.
