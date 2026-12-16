Dưới đây là tài liệu **Markdown tổng quan chi tiết nhất** cho toàn bộ kế hoạch thực nghiệm 18 ngày trên Kaggle, được tổng hợp đồng bộ từ bảng kế hoạch (`Lộ trình 18 ngày`, `Danh mục File & Dữ liệu`, `Khung đánh giá & Kết quả`, `Quản lý rủi ro & Kaggle`) và báo cáo định hướng nghiên cứu **DR-DAR**.

Bạn có thể copy toàn bộ khối Markdown bên dưới để lưu thành file `README.md` hoặc tài liệu quản lý dự án của nhóm.

-----

``` markdown
# KẾ HOẠCH THỰC NGHIỆM 18 NGÀY TRÊN KAGGLE (BÁM SÁT ĐỊNH HƯỚNG DR-DAR)

> **Mục tiêu cốt lõi:** Kiểm chứng thực nghiệm **Điểm nghẽn phụ thuộc Decompiler** (trong `BINDEOBFBENCH`) & **Nghịch lý đo lường (Measurement Paradox)** thông qua đối chứng hai mô hình SOTA năm 2026 (`SK²Decompile` vs. `AutoDecompiler`) — làm cơ sở định lượng và baseline sụp đổ cho kiến trúc tiền xử lý mã máy 3 pha **DR-DAR (Decompiler-Resilient LLM-Driven Assembly Recovery)**.

---

## 1. Định vị Khoa học & Mạch Nghiên cứu

Kế hoạch 18 ngày trên Kaggle đóng vai trò **Giai đoạn I (Kiểm chứng Gap & Xây dựng Baseline)**:
1. **Bài báo gốc (`BINDEOBFBENCH`):** Đánh giá 1,56M mẫu nhị phân làm rối nhưng tồn tại **2 điểm mù**: phụ thuộc hoàn toàn vào mã giả từ IDA Pro và áp dụng *Compilation Validity Check* (loại bỏ các mẫu lỗi dịch ngược $\rightarrow$ gây thiên lệch sống sót **Survivorship Bias**).
2. **Nhánh đối chứng 1 (`SK²Decompile` - 2 Pha):** Đại diện hướng tinh chỉnh mã giả (*Skeleton $\rightarrow$ Skin*), giúp đo lường mức độ lan truyền lỗi khi gặp tối ưu hóa cao (`-O2`, `-O3`) và mã làm rối.
3. **Nhánh đối chứng 2 (`AutoDecompiler` - Đa lượt):** Đại diện hướng phản hồi trình biên dịch (*Multi-turn Feedback RL*) với cả **Pseudocode** và **Raw Assembly (E2E)**, giúp kiểm chứng **Nghịch lý đo lường**: tăng tỷ lệ biên dịch lại (`Build Rate`) nhưng giảm tỷ lệ giữ đúng hành vi (`Matched Rate`) và gây hiện tượng **"vá ẩn" lỗ hổng (`Crash Absence`)**.
4. **Đích đến (`DR-DAR` - Giai đoạn II sau 18 ngày):** Bộ số liệu sụp đổ và các ca lỗi từ Pha 3–4 sẽ là cơ sở trực tiếp để thiết kế 3 phân hệ tiền xử lý Raw Assembly của DR-DAR: *(1) Boundary Normalizer*, *(2) Stack Frame Reconstructor*, và *(3) Verified Neural Lifting sang LLVM IR*.

---

## 2. Hạ tầng & Giới hạn Tài nguyên (100% Kaggle Cloud)

Toàn bộ quá trình suy luận, biên dịch và phân tích chạy **100% trên Kaggle** (không dùng CPU/GPU máy cá nhân, máy cá nhân chỉ dùng để backup file kết quả nhẹ):

| Tài nguyên | Cấu hình Kaggle | Giới hạn nền tảng | Quy tắc vận hành bắt buộc |
| :--- | :--- | :--- | :--- |
| **GPU & VRAM** | Dual NVIDIA Tesla T4 (`16GB x 2 = 32GB VRAM`) | **30 giờ GPU/tuần** (reset 0h UTC thứ Hai); Interactive tối đa 12h, Background tối đa 9h | Chỉ bật GPU khi chạy suy luận; viết code, lọc JSON, vẽ biểu đồ chạy trên **CPU (`None`)**. Luôn `Stop Session` ngay khi xong. |
| **Tổng quỹ GPU** | **49 giờ GPU** dự kiến | **90 giờ / 3 chu kỳ tuần** | Chia đều qua các chu kỳ tuần; chạy ngầm dài bằng `Save & Run All (Commit)` kèm checkpoint. |
| **Ổ làm việc (`/kaggle/working`)** | SSD đệm **~20 GB** | Bị xóa sạch nếu session terminate | Chỉ lưu code, file kết quả (`.jsonl`, `.csv`, `.log`). Tuyệt đối **không** lưu weights hay ELF lớn vào đây. |
| **Ổ tạm (`/kaggle/tmp`)** | Đĩa đệm **~50 GB** | Không lưu vào Output khi tắt phiên | Thiết lập `HF_HOME=/kaggle/tmp` và `TRANSFORMERS_CACHE=/kaggle/tmp` để chứa model weights; xóa cache cũ sau mỗi pha. |

---

## 3. Lộ trình Thực nghiệm Chi tiết (5 Pha – 8 Nhiệm vụ)

### Pha 1: Môi trường (Ngày 1–2 | Dự kiến: 2h GPU) — *Trạng thái: Đã hoàn thành*
* **Task 1 — Thiết lập pipeline & nạp dữ liệu:**
  * **Việc cần làm:** Đóng gói 2 repo (`LLM4Decompile`, `AutoDecompilers`) và dữ liệu `BinDeobfBench.gz` (21,1 MB từ Zenodo) thành Private Kaggle Dataset. Viết notebook test cài đặt `vllm`, `llama-cpp-python` (wheel CUDA 12.1), `tree-sitter==0.24.0`, `gcc/clang`, `clang-format` và xác nhận nhận đủ 2 GPU T4.
  * **Đầu vào:** `sk2decompile-autodecomp-repos`, `BinDeobfBench.gz`.
  * **Công cụ:** `00_setup_environment_test.ipynb`.

### Pha 2: SK²Decompile (Ngày 3–6 | Dự kiến: 13h GPU) — *Trạng thái: Đã hoàn thành*
* **Task 2 (Ngày 3–4 | 10h GPU) — Chạy suy luận 2 pha (Skeleton $\rightarrow$ Skin):**
  * **Việc cần làm:** Lọc tập con phân tầng 500–1.000 mẫu ngôn ngữ C (`-O0` đến `-O3`) từ `LLM4Binary/decompile-eval` và chuẩn hóa thành `decompile-eval-subset-1000.jsonl`. Chạy tuần tự 2 script độc lập bằng `vllm` (FP16, `tensor_parallel_size=2`) để giải phóng 100% VRAM giữa 2 pha:
    * *Pha 1:* `sk2decompile-struct-6.7b` $\rightarrow$ xuất IR trung gian (`sk2_phase1_ir.jsonl`).
    * *Pha 2:* `sk2decompile-ident-6.7b` $\rightarrow$ xuất mã C hoàn chỉnh (`sk2_recovered_code_c.jsonl`) và log thời gian/VRAM (`sk2_inference_time.log`).
* **Task 3 (Ngày 5–6 | 3h GPU) — Đánh giá & phân tích lỗi SK²Decompile:**
  * **Việc cần làm:** Chạy `evaluate_exe.py` (đo *Re-compilation*, *Re-executability*) và `evaluate_r2i.py` (đo độ dễ đọc *R2I*, *Edit Similarity*). Thống kê sự lan truyền lỗi cú pháp, kiểu dữ liệu, logic giữa Pha 1 và Pha 2.
  * **Đầu ra:** `sk2_metrics_summary.csv`, `sk2_error_classification.json`.

### Pha 3: AutoDecompiler (Ngày 7–11 | Dự kiến: 17h GPU) — *Trạng thái: Đang thực hiện (Task 4 xong, Task 5 đang làm)*
* **Task 4 (Ngày 7–9 | 15h GPU) — Triển khai mô hình 30B & đối chứng Raw Assembly (E2E) vs. Pseudocode:**
  * **Việc cần làm:**
    * Dùng `llama-cpp-python` nạp `AutoDecompiler-30B-pscode-Q4_K_M.gguf` (~18–20 GB, `n_ctx=4096`, `n_gpu_layers=28–33` chia tải 2x T4 + RAM).
    * Chạy 200–300 mẫu từ `HumanEval-Decompile` / `ExeBench` trên **cả 2 đầu vào đối chứng**: **Pseudocode** và **Raw Assembly (E2E)**.
    * So sánh chế độ **1 lượt (Single-turn)** vs. **3–5 lượt phản hồi (Multi-turn GCC/execution feedback)**, ghi nhận checkpoint định kỳ mỗi 20–50 mẫu.
  * **Đầu ra:** `autodecomp_repair_trace.jsonl` (mã qua các lượt và lịch sử sửa mã).
* **Task 5 (Ngày 10–11 | 2h GPU) — Đo lường Multi-turn & Kiểm chứng Nghịch lý đo lường:**
  * **Việc cần làm:**
    * Phân tích tốc độ hội tụ sửa lỗi qua từng lượt (`Turn 1` $\rightarrow$ `Turn 3+`).
    * **Tách bạch chỉ số:** So sánh **Biên dịch lại (`Build Rate`)** với **Đúng hành vi (`Matched Rate / Divergence`)**.
    * **Phân tích lỗi đặc thù:** Thống kê các ca **"vá ẩn" (`Crash Absence`)** (code gốc bị crash/lỗi tràn bộ đệm nhưng code LLM tự thêm guard làm mất crash) và các ca bị kẹt lặp vô hạn do tin quá mức vào mã giả (**điểm yếu W2**).
  * **Đầu ra:** `04_multiturn_convergence_analysis.ipynb`, `multiturn_stuck_cases.csv`.

### Pha 4: BinDeObfBench & Thực nghiệm chéo (Ngày 12–15 | Dự kiến: 17h GPU) — *Trạng thái: Chưa làm*
* **Task 6 (Ngày 12–13 | 5h GPU) — Khảo sát BinDeObfBench & Đo tỷ lệ gãy ranh giới hàm (Survivorship Bias):**
  * **Việc cần làm:**
    * Giải nén `BinDeobfBench.gz` ra `/kaggle/working/data/bindeobf_extracted/`, chạy script đánh giá gốc trên các mẫu làm rối ở **3 tầng**: tiền biên dịch (*Identifier/Macro*), trong biên dịch (*Control Flow Flattening - CFF*), hậu biên dịch (*Dead Code, Instruction Substitution*).
    * **Thống kê cổng vào:** Đo chính xác tỷ lệ mẫu bị loại do Decompiler truyền thống (IDA/RetDec/Ghidra) không dịch được hoặc gãy ranh giới hàm nhằm định lượng trực tiếp **Survivorship Bias** của `BINDEOBFBENCH`.
  * **Đầu ra:** `05_bindeobf_baseline_repro.ipynb`, `bindeobf_author_comparison.csv`.
* **Task 7 (Ngày 14–15 | 12h GPU) — Thực nghiệm chéo & Phân tách nguyên nhân sụp đổ (Decompiler vs. LLM):**
  * **Việc cần làm:**
    * Đưa tập mẫu làm rối nặng (*CFF, Bogus Code, Anti-Decompilation*) từ `bindeobf_extracted/` vào **cả `SK²Decompile` và `AutoDecompiler`** (trên cả đầu vào Pseudocode và Raw Assembly E2E).
    * **Phân tách ma trận lỗi sụp đổ:** Tách rõ tỷ lệ thất bại do **(1) Decompiler trích xuất sai IR/CFG hoặc vỡ ranh giới hàm** vs. **(2) LLM suy luận sai**.
  * **Đầu ra:** `06_cross_experiment_robustness.ipynb`, `cross_exp_degradation.csv`.

### Pha 5: Tổng hợp & Báo cáo DR-DAR (Ngày 16–18 | 0h GPU – Chạy CPU) — *Trạng thái: Chưa làm*
* **Task 8 — Tổng hợp định lượng 4 luận điểm & Đề xuất kiến trúc DR-DAR:**
  * **Việc cần làm:** Gom toàn bộ file `.csv` và `.json` từ Pha 2–4 vào `07_quantitative_analysis_charts.ipynb` (chạy CPU), vẽ hệ thống **biểu đồ 4 trục** (`matplotlib`/`seaborn`), trích xuất các **Case Study** minh họa (Code gốc vs. Mã giả lỗi vs. Output 2 mô hình) và viết báo cáo cấu trúc theo **4 luận điểm**:
    1. Điểm mù phụ thuộc Decompiler (*Survivorship Bias* & đối chứng *E2E vs. Pseudocode*).
    2. Bản đồ lỗi Anti-Decompilation (*CFF, Bogus Code, Stack Spoofing*).
    3. Nghịch lý đo lường (*Build Rate* vs. *Matched Rate / Crash Absence*).
    4. Cơ sở thiết kế 3 pha tiền xử lý Raw Assembly của **DR-DAR**.
  * **Đầu ra:** `07_quantitative_analysis_charts.ipynb`, `Bao_cao_thuc_nghiem_18_ngay.pdf`.

---

## 4. Hệ thống Đánh giá Định lượng theo 4 Trục

Mọi số liệu thu thập sẽ được tổng hợp vào tab `Khung đánh giá & Kết quả` theo 4 trục:
1. **Trục 1 — Tác động của mức tối ưu hóa trình biên dịch (`-O0` $\rightarrow$ `-O3`):** Đo *Re-compilation (%)*, *Re-executability (%)*, *R2I Readability*, và *Edit Similarity (ES %)* giữa `SK²Decompile` và `AutoDecompiler`.
2. **Trục 2 — Đối chứng 2 Pha vs. Đa lượt & Nghịch lý đo lường:** Đo *Tỷ lệ lỗi cú pháp*, *Lỗi kiểu dữ liệu*, *Tỷ lệ lan truyền/cứu lỗi*, *Pass Unit Test*, cùng tỷ lệ *Divergence / Crash Absence*.
3. **Trục 3 — Thực nghiệm chéo `BinDeObfBench` & Phân tách sụp đổ:** Đo mức suy giảm hiệu năng qua 3 tầng làm rối và tách biệt lỗi do *Decompiler Lifting* vs. *LLM Reasoning*.
4. **Trục 4 — Hiệu năng vận hành trên Kaggle (`2x T4`):** Đo *VRAM đỉnh (GB/GPU)*, *Tốc độ (tokens/s)*, *Thời gian TB (s/hàm)*, và *Giờ GPU / 100 mẫu*.

---

## 5. Danh mục Toàn bộ Tài nguyên, File & Trạng thái Backup

| Pha / Task | Tên File / Dataset / Notebook | Loại | Đường dẫn Kaggle | Backup? | Trạng thái |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Pha 1 - T1** | `sk2decompile-autodecomp-repos` | Dataset Input | `/kaggle/input/sk2decompile-autodecomp-repos` | Có | Đã hoàn thành |
| **Pha 1 - T1** | `BinDeobfBench.gz` | Benchmark | `/kaggle/input/bindeobfbench/BinDeobfBench.gz` | Có | Đã hoàn thành |
| **Pha 1 - T1** | `00_setup_environment_test.ipynb` | Notebook | `/kaggle/working/00_setup_environment_test.ipynb` | Có | Đã hoàn thành |
| **Pha 2 - T2** | `decompile-eval-subset-1000.jsonl` | Dữ liệu mẫu | `/kaggle/input/llm4binary-subset/decompile-eval-subset-1000.jsonl` | Không | Đã hoàn thành |
| **Pha 2 - T2** | `01_sk2decompile_inference.ipynb` | Notebook | `/kaggle/working/01_sk2decompile_inference.ipynb` | Có | Đã hoàn thành |
| **Pha 2 - T2** | `sk2_recovered_code_c.jsonl` | Output | `/kaggle/working/outputs/sk2_recovered_code_c.jsonl` | Có | Đã hoàn thành |
| **Pha 2 - T2** | `sk2_inference_time.log` | Log | `/kaggle/working/logs/sk2_inference_time.log` | Không | Đã hoàn thành |
| **Pha 2 - T3** | `02_sk2_evaluate_exe_r2i.ipynb` | Notebook | `/kaggle/working/02_sk2_evaluate_exe_r2i.ipynb` | Có | Đã hoàn thành |
| **Pha 2 - T3** | `sk2_metrics_summary.csv` | Bảng chỉ số | `/kaggle/working/outputs/sk2_metrics_summary.csv` | Có | Đã hoàn thành |
| **Pha 2 - T3** | `sk2_error_classification.json` | Log lỗi | `/kaggle/working/logs/sk2_error_classification.json` | Có | Đã hoàn thành |
| **Pha 3 - T4** | `AutoDecompiler-30B-pscode-Q4_K_M.gguf` | Weights | `/kaggle/input/autodecompiler-30b-gguf/...` | Không | Đã hoàn thành |
| **Pha 3 - T4** | `03_autodecomp_multiturn.ipynb` | Notebook | `/kaggle/working/03_autodecomp_multiturn.ipynb` | Có | Đã hoàn thành |
| **Pha 3 - T4** | `autodecomp_repair_trace.jsonl` | Output | `/kaggle/working/outputs/autodecomp_repair_trace.jsonl` | Có | Đã hoàn thành |
| **Pha 3 - T5** | `04_multiturn_convergence_analysis.ipynb` | Notebook | `/kaggle/working/04_multiturn_convergence_analysis.ipynb` | Có | **Đang tạo** |
| **Pha 3 - T5** | `multiturn_stuck_cases.csv` | Bảng chỉ số | `/kaggle/working/outputs/multiturn_stuck_cases.csv` | Có | Chưa tạo |
| **Pha 4 - T6** | `05_bindeobf_baseline_repro.ipynb` | Notebook | `/kaggle/working/05_bindeobf_baseline_repro.ipynb` | Có | Chưa tạo |
| **Pha 4 - T6** | `bindeobf_extracted/` | Dữ liệu | `/kaggle/working/data/bindeobf_extracted/` | Không | Chưa tạo |
| **Pha 4 - T6** | `bindeobf_author_comparison.csv` | Bảng chỉ số | `/kaggle/working/outputs/bindeobf_author_comparison.csv` | Có | Chưa tạo |
| **Pha 4 - T7** | `06_cross_experiment_robustness.ipynb` | Notebook | `/kaggle/working/06_cross_experiment_robustness.ipynb` | Có | Chưa tạo |
| **Pha 4 - T7** | `cross_exp_degradation.csv` | Bảng chỉ số | `/kaggle/working/outputs/cross_exp_degradation.csv` | Có | Chưa tạo |
| **Pha 5 - T8** | `07_quantitative_analysis_charts.ipynb` | Notebook | `/kaggle/working/07_quantitative_analysis_charts.ipynb` | Có | Chưa tạo |
| **Pha 5 - T8** | `Bao_cao_thuc_nghiem_18_ngay.pdf` | Báo cáo | `/kaggle/working/reports/Bao_cao_thuc_nghiem_18_ngay.pdf` | Có | Chưa tạo |

*(Lưu ý đường dẫn thực tế trên Kaggle của bạn có thêm tiền tố username: `/kaggle/input/datasets/wood1enqxyn/...`).*

---

## 6. Ma trận Quản lý Rủi ro & Biện pháp Ứng phó

| Mã | Rủi ro | Mức độ | Biện pháp xử lý chuẩn |
| :--- | :--- | :---: | :--- |
| **R-01** | Tràn VRAM (`CUDA OOM`) khi chạy 30B | Cao | Dùng `Q4_K_M`, giới hạn `n_ctx=4096`, offload một phần layer sang 30GB RAM (`n_gpu_layers=28–33`), nếu vẫn tràn hạ xuống `Q3_K_M`. |
| **R-02** | Ngắt phiên do vượt quá 9–12 giờ | Cao | Ghi checkpoint `.jsonl` sau mỗi 20–50 mẫu, viết hàm `load_checkpoint()` để resume, chia tập lớn thành batch ~250 mẫu (~4–6h/lượt). |
| **R-03** | Hết hạn mức 30h GPU/tuần | Trung bình | Canh theo chu kỳ reset 0h UTC thứ Hai; dồn mọi bước tiền xử lý, `evaluate_exe`, vẽ biểu đồ sang **CPU**; tận dụng tài khoản đồng đội khi cần. |
| **R-04** | Tràn 20 GB ổ `/kaggle/working` | Trung bình | Luôn trỏ `HF_HOME=/kaggle/tmp`; xóa binary ELF trung gian sau khi lấy pseudocode; nén log `.gz`. |
| **R-05** | Xung đột CUDA / Torch | Thấp | Cố định wheel `cu121` cho `llama-cpp-python` hoặc đóng gói sẵn `.whl` vào Dataset riêng để cài offline. |

```
