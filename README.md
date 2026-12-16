# BINDEOFBENCH: Independent EDA, Cross-Model Deobfuscation & DR-DAR Baseline

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![vLLM](https://img.shields.io/badge/vLLM-Spawn--Safe-orange.svg)](https://github.com/vllm-project/vllm)
[![llama.cpp](https://img.shields.io/badge/llama--cpp--python-0.3.37%20CUDA-yellow.svg)](https://github.com/abetlen/llama-cpp-python)
[![Hardware](https://img.shields.io/badge/GPU-2x%20NVIDIA%20Tesla%20T4%20(32GB)-green.svg)](https://www.kaggle.com/)
[![Institution](https://img.shields.io/badge/Institution-UIT%20%7C%20VNU--HCM-005696.svg)](https://www.uit.edu.vn/)

Thư mục triển khai thực nghiệm độc lập **BinDeObfBench**, tái lập bộ thước đo 4 chiều đã vá lỗi và thực hiện đối chứng chéo trên hai mô hình dịch ngược thế hệ mới (**SK²Decompile** vs. **AutoDecompiler-30B**), thuộc **Pha 4 (Tasks 6–7) & Pha 5 (Task 8)** trong lộ trình nghiên cứu 18 ngày hướng tới kiến trúc **DR-DAR (*Decompiler-Resilient LLM-Driven Assembly Recovery*)** tại Trường Đại học Công nghệ Thông tin – ĐHQG-HCM (UIT).

---

## 📌 MỤC LỤC
1. [Định vị Khoa học & Mục tiêu Nghiên cứu (DR-DAR)](#-định-vị-khoa-học--mục-tiêu-nghiên-cứu-dr-dar)
2. [Khung Đánh giá 4 Chiều & Các Lỗi Mã Nguồn Gốc Đã Vá](#-khung-đánh-giá-4-chiều--các-lỗi-mã-nguồn-gốc-đã-vá)
   * [Tham chiếu Kết quả Công bố trong Bài báo Gốc](#tham-chiếu-kết-quả-công-bố-trong-bài-báo-gốc)
   * [6 Lỗi Nghiêm trọng trong `raw-source/BinDeObfBench_rmGit` Đã Khắc phục](#6-lỗi-nghiêm-trọng-trong-raw-sourcebindeobfbench_rmgit-đã-khắc-phục)
3. [Kết Quả Thực Nghiệm Lần 1 (Run 1 Summary)](#-kết-quả-thực-nghiệm-lần-1-run-1-summary)
4. [Hệ thống 5 Notebook Thực nghiệm & Thư viện Dùng chung (`utils/`)](#-hệ-thống-5-notebook-thực-nghiệm--thư-viện-dùng-chung-utils)
5. [Cấu trúc Thư mục (`BINDEOFBENCH`)](#-cấu-trúc-thư-mục-bindeofbench)
6. [Hướng dẫn Chạy Nhanh trên Kaggle (`2× T4`) & Google Colab](#-hướng-dẫn-chạy-nhanh-trên-kaggle-2-t4--google-colab)
7. [Trích dẫn & Tài liệu Tham khảo](#-trích-dẫn--tài-liệu-tham-khảo)

---

## 🔬 ĐỊNH VỊ KHOA HỌC & MỤC TIÊU NGHIÊN CỨU (DR-DAR)

Nghiên cứu gốc **BINDEOBFBENCH** (*"Can LLMs Deobfuscate Binary Code? A Systematic Analysis of Large Language Models into Pseudocode Deobfuscation"*) xây dựng tập chuẩn quy mô lớn từ **CodeNet** (lọc từ **754.058** bài nộp về **2.092** chương trình C/C++ sạch, kèm **500** hàm mã độc từ `theZoo` và `MalwareSourceCode`), áp dụng 6 kỹ thuật làm rối qua 3 giai đoạn (**Tigress**, **OLLVM**, **Hikari**, **Alcatraz**) với **63 tổ hợp** ($\sum_{k=1}^{6} C_6^k$), **4 kiến trúc ISA** (`x86`, `x64`, `ARM`, `MIPS`) và **4 mức tối ưu** (`-O0` → `-O3`), tạo ra **1.564.816** nhị phân tước ký hiệu (tổng **2.108.736** chương trình làm rối).

Tuy nhiên, theo lộ trình [plan.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/plan.md), bộ benchmark này còn 2 điểm mù thực nghiệm quan trọng cần kiểm chứng làm cơ sở cho **DR-DAR**:

1. **Điểm mù phụ thuộc Decompiler & Thiên lệch sống sót (*Survivorship Bias*):** Đường ống gốc phụ thuộc hoàn toàn vào mã giả từ IDA Pro (`BinDeObfBench.gz` phát hành trên Zenodo cũng chỉ đính kèm 16 file sample JSON trong `QueryLLMs/Exp1..Exp5/results/` ~22 hàm thực tế cùng gói cài `tigress_4.0.11-1_all.deb`) và loại bỏ các mẫu gãy biên dịch/gãy ranh giới hàm ngay cổng vào. Notebook `05a` kiểm toán trực tiếp tỷ lệ `decompiler_broken_flag` (`JUMPOUT`, `__asm`, `MEMORY[`, `BADSPACEBASE`, hàm rỗng).
2. **Suy giảm chéo giữa 2 mô hình SOTA (`SK²Decompile` vs. `AutoDecompiler-30B`):** Notebook `06a` và `06b` đưa chính xác cùng tập mẫu làm rối qua:
   - **`SK²Decompile` (2 Pha: `struct-6.7b` → `ident-6.7b`):** Đo mức lan truyền lỗi từ mã giả rối qua Pha 1 IR và Pha 2 Skin.
   - **`AutoDecompiler-30B-Q4_K_M` (Đa lượt GCC Feedback):** Đối chứng trực tiếp đầu vào **Pseudocode** vs. **Raw Assembly (E2E)**.
3. **Nghịch lý Đo lường (*Measurement Paradox*):** Phân tách **`Build Rate`** (biên dịch qua GCC) khỏi **`Matched Rate`** (đúng ngữ nghĩa thực thi) và phát hiện hiện tượng **vá ẩn (`Crash Absence` / Silent Patching)** khi LLM tự chèn guard `if (ptr == NULL)` làm sai lệch hành vi gốc của mã nhị phân.

---

## 📊 KHUNG ĐÁNH GIÁ 4 CHIỀU & CÁC LỖI MÃ NGUỒN GỐC ĐÃ VÁ

### Tham chiếu Kết quả Công bố trong Bài báo Gốc
*Nguồn đối chiếu:* [bindeobfbench-comprehensive-summary.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/bindeobfbench-comprehensive-summary.md) | `PAPER_BENCHMARKS` trong [bindeobf_metrics.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/bindeobf_metrics.py#L20-L60)

| Chiều đánh giá | Thước đo cụ thể | Giá trị Clean Reference | Tham chiếu công bố (Paper) |
| :--- | :--- | :---: | :--- |
| **1. Lexical Consistency** | CodeBLEU / Sentence BLEU (%) | `100.0%` | `D810` (`82.96%` BCF), `ChatDEOB-7B` (`63.97%` BCF), `ReCopilot-7B` (`33.10%` BCF), `DeepSeek-R1` (`+18.89%` FLA gain) |
| **2. Semantic Preservation** | Dual-Perspective Fusion ($\alpha=0.55$ Emb + $0.45$ Jaccard) | `100.0%` *(ROC-AUC 92.53%)* | `ChatDEOB-7B` (`72.45%` BCF; `78.24%` L1 → `58.30%` L6), `ReCopilot-7B` (`71.17%` BCF), `DeepSeek-R1` (`62.89%` L6) |
| **3. Code Simplicity** | Token-wise Delta Entropy ($\Delta H$) | **`5.61`** | Giảm $\Delta H$ sau giải làm rối chứng tỏ loại bỏ được lệnh rác và nhánh giả |
| **4. Code Readability** | Halstead Complexity Effort ($E$, thấp = dễ đọc) | **`7.75 × 10⁴`** (`77,500`) | `DeepSeek-R1` L6 (`36.92 × 10⁴`), `ChatDEOB` L6 (`40.15 × 10⁴`) |

---

### 6 Lỗi Nghiêm trọng trong `raw-source/BinDeObfBench_rmGit` Đã Khắc phục

Khi kiểm tra mã nguồn gốc tại [Metrics/](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/raw-source/BinDeObfBench_rmGit/Metrics) và [QueryLLMs/](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/raw-source/BinDeObfBench_rmGit/QueryLLMs), các script trong [utils/](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/) đã tự động vá các lỗi sau:

1. **`SemanticPreservation.py` (`SyntaxError` & Logic Pooling):** Vá lỗi cú pháp dict `BASELINE_SCORE`, sửa regex thiếu dấu `+` ở `dword_[0-9A-Fa-f]+`, thay `mean(dim=1)` bằng **attention-mask-weighted mean pooling**, và tối ưu `DualSemanticEvaluator` cho Kaggle T4 (`FP16`, `use_cache=False`, `batch_size=2`, tự động hạ batch / fallback CPU khi OOM).
2. **`CodeReadability.py` & `halstead.py` (Cắt ngầm 50 mẫu & Lỗi toán tử):** Gỡ bỏ giới hạn cắt ngầm `data[:50]`, thêm bước flush token cuối chuỗi sau EOF và thêm guard `n2 == 0` chống lỗi chia cho `0`.
3. **`CodeSimplicity.py` (Độ phức tạp $O(n^2)$):** Tối ưu tổng sai phân telescoping $\sum_{i=1}^n (H_i - H_{i-1})$ về tính trực tiếp $H_n$ trong $O(n)$ với giá trị toán học tương đương tuyệt đối.
4. **Chuẩn hóa nhãn `Movobf` vs. `ImmMove`:** Thống nhất về `ImmMove` trong `normalize_record_schema()`.
5. **`SK²Decompile` Prompt & Rò rỉ token BPE (`Ġ/Ċ/ĉ`):** Giải mã sạch BPE ngay sau Phase 1 trước khi đưa `phase1_ir` sang Phase 2, tránh làm gãy biên dịch hàng loạt như đã phát hiện tại `SK2Decompile-EDA`.
6. **Chống thoái lui Sanitizer:** Tuyệt đối **không** dùng regex tách từ khóa `\b(kw)([a-zA-Z0-9_])` vốn cắt hỏng `int32_t`, `internal`, `charset`, `return_val`.

---

## 📈 KẾT QUẢ THỰC NGHIỆM LẦN 1 (RUN 1 SUMMARY)

Toàn bộ kết quả chạy Lần 1 trên tập Zenodo (`22` mẫu thuộc `13` cấu hình làm rối L1–L6 + Malware, `100% -O0`) đã được lưu tại `BINDEOFBENCH/Output-Run1/` và phân tích chi tiết trong **[BaoCao_ThucNghiem_BinDeObfBench_Run1.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/BaoCao_ThucNghiem_BinDeObfBench_Run1.md)**.

| Chặng | Hệ thống / Thiết lập | Chỉ số chính (Run 1) | Phát hiện cốt lõi |
| :---: | :--- | :--- | :--- |
| **`05a`** | Data Extract & Audit (`22` mẫu) | `broken_decompiler = 0.0%` (`0/22`); phình LOC tới **`21.25×`** | Tập mẫu Zenodo đã tiền lọc qua `FilterRules` & `GPT-4o Verifier` (*Survivorship Bias*) |
| **`05b`** | 4D Baseline (`N = 22`) | `Obf Floor`: `11.47%` BLEU / `60.99%` Sem / `204.5k` Halstead<br>`Local Qwen-7B`: `10.29%` BLEU / `59.20%` Sem / `71.1k` Halstead<br>`Repo Preexisting`: `13.54%` BLEU / `62.01%` Sem / `47.8k` Halstead | Zero-shot `Qwen2.5-Coder-7B` gây *Destructive Rewriting* (BLEU & Sem thấp hơn cả đầu vào làm rối) |
| **`06a`** | `SK²Decompile` 6.7B (`N = 22`) | Phase 1 IR Build: **`36.36%` (`8/22`)**<br>Phase 2 Skin Build: **`0.00%` (`0/22`)** *(19.7 phút tổng)* | Phase 2 sinh mã C mất khoảng trắng (không kèm `Ġ`), phá hỏng **`8/8`** ca vừa biên dịch được ở Phase 1 |
| **`06b`** | `AutoDecompiler-30B` Multi-turn | `pseudocode (N=22)`: **`27.27%`** build (`6/22`), **`68.18%` stuck**, **`0` ca được cứu ở Turn 2–3**<br>`raw_asm (N=10, -O0 sạch)`: **`80.00%`** build (`8/10`), **`2/2`** ca `main()` thực thi bị `divergent=True` | Làm rối luồng (`BCF`/`FLA`) đánh sập `pseudocode` xuống **`0%`**; lặp khai báo biến chạm `1280` tokens; *Measurement Paradox* trên `raw_asm` |
| **`07`** | Chi phí & Tổng hợp DR-DAR | `SK²Decompile ~0.47` vs. `AutoDecompiler-30B ~4.72 GPU-h/100` | Mô hình 30B multi-turn đắt gấp **~10×** GPU-h nhưng vẫn kẹt vòng lặp nếu thiếu tiền xử lý CFG & Stack |

---

## 🧪 HỆ THỐNG 5 NOTEBOOK THỰC NGHIỆM & THƯ VIỆN DÙNG CHUNG (`utils/`)

| Thứ tự | Notebook | Ánh xạ `plan.md` | Accelerator | Cơ chế Hardening & Điểm nổi bật | Đầu ra chính |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **1** | [05a_bindeobf_data_eda_survivorship.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05a_bindeobf_data_eda_survivorship.ipynb) | Pha 4 — Task 6A | **CPU (`None`)** *(0h GPU)* | Giải nén `BinDeobfBench.gz` vào `/kaggle/tmp/`, lấy mẫu phân tầng `STRATIFIED_TARGET`, kiểm toán `decompiler_broken_flag` (Survivorship Bias) | `bindeobf_stratified_eval.jsonl`, `bindeobf_eda_inventory.csv`, `bindeobf_survivorship_bias.csv`, `05a_eda_distribution_and_bias.png` |
| **2** | [05b_bindeobf_baseline_metrics_repro.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05b_bindeobf_baseline_metrics_repro.ipynb) | Pha 4 — Task 6B | **CPU (`None`)** *(hoặc `T4 x2` nếu bật Qwen-7B / 1.5B Emb)* | Tái lập 4D metrics vs. paper; checkpoint `qwen25_7b_baseline_cache.jsonl`, tự giải phóng VRAM Qwen-7B trước pha Embedding + vá nóng T4 OOM-safe | `bindeobf_author_comparison.csv`, `bindeobf_4d_metrics_detail.csv`, `05b_4d_baseline_comparison.png` |
| **3** | [06a_cross_exp_sk2decompile_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06a_cross_exp_sk2decompile_obf.ipynb) | Pha 4 — Task 7A (`SK²Decompile`) | **GPU (`T4 x2`)** | Tách 2 pha bằng subprocess `def main():` + `multiprocessing.freeze_support()` (vá lỗi `vLLM V1 spawn`), stream log realtime, xóa `HF_CACHE` khi `rc == 0`, checkpoint mỗi 25 mẫu, ablation P1 IR vs. P2 | `sk2_bindeobf_phase1.jsonl`, `sk2_bindeobf_results.jsonl`, `sk2_bindeobf_metrics.csv`, `sk2_bindeobf_error_analysis.json`, `sk2_bindeobf_time.log` |
| **4** | [06b_cross_exp_autodecompiler_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06b_cross_exp_autodecompiler_obf.ipynb) | Pha 4 — Task 7B (`AutoDecompiler`) | **GPU (`T4 x2`)** | Nạp `AutoDecompiler-30B-pscode-Q4_K_M.gguf` (18.56 GB) bằng `llama-cpp-python==0.3.37` (`cu121` + preload `libcudart.so.12` + fallback build CUDA 13 `GGML_CUDA=on`), multi-turn GCC feedback (`pseudocode` vs. `raw_asm`), kiểm tra Execution Equivalence & Silent Patch | `autodecomp_bindeobf_trace.jsonl`, `autodecomp_bindeobf_metrics.csv`, `autodecomp_bindeobf_stuck_cases.csv` |
| **5** | [07_cross_failure_analysis_and_drdar_charts.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/07_cross_failure_analysis_and_drdar_charts.ipynb) | Pha 4 Task 7C + Pha 5 Task 8 | **CPU (`None`)** *(0h GPU)* | Tổng hợp ma trận phân tách lỗi *(Decompiler Lifting vs. LLM Reasoning vs. P2 Skin vs. Silent Patch)* và xuất 4 biểu đồ 300 DPI + case studies làm baseline DR-DAR | `cross_exp_degradation.csv`, `drdar_case_studies.md`, `axis1..axis4_*.png` |

### Thư viện Dùng chung (`BINDEOFBENCH/utils/`)
- [env_config.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/env_config.py): Tự động nhận diện môi trường (`kaggle` / `colab` / `local`), định tuyến cache sang `/kaggle/tmp/`, giải nén Zenodo, và đọc/ghi checkpoint `.jsonl`.
- [code_sanitizer.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/code_sanitizer.py): Giải mã BPE an toàn, cân bằng ngoặc, sửa parameter shadowing, phát hiện `decompiler_broken_flag` và phát hiện silent patch (`detect_silent_patch_or_guard`).
- [bindeobf_metrics.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/bindeobf_metrics.py): Chứa `PAPER_BENCHMARKS`, `DualSemanticEvaluator`, `compute_delta_entropy` $O(n)$, `calculate_halstead_safe`, `compile_and_classify_c`, `generate_type_stubs` và `check_execution_equivalence`.
- [__init__.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/__init__.py): Đóng gói export chuẩn; cả 5 notebook đều tích hợp `attach_bindeobf_utils()` để **tự động phát hiện dataset Kaggle `bindeobf-utils`** (dù Kaggle giữ thư mục `utils/` hay làm phẳng file) và giữ sẵn fallback inline để chạy độc lập.

---

## 📂 CẤU TRÚC THƯ MỤC (`BINDEOFBENCH`)

```text
BINDEOFBENCH/
├── README.md                                              # Tổng quan dự án, 6 bản vá & bản đồ thực nghiệm (tệp này)
├── guide.md                                               # Hướng dẫn từng bước chạy trên Kaggle & Google Colab + Troubleshooting
├── docs/
│   ├── plan.md                                            # Kế hoạch thực nghiệm 18 ngày (5 Pha - 8 Tasks) định hướng DR-DAR
│   ├── bindeobfbench-comprehensive-summary.md             # Tổng hợp chi tiết bài báo gốc BinDeObfBench (RQ1-RQ5)
│   └── BaoCao_ThucNghiem_BinDeObfBench_Run1.md            # Báo cáo thực nghiệm 6 phần cho Lần chạy 1 (Output-Run1)
├── Output-Run1/                                           # Toàn bộ dữ liệu, log & 6 biểu đồ PNG tải về từ Lần chạy 1
│   ├── 05a/                                               # bindeobf_stratified_eval.jsonl, survivorship_bias.csv, chart
│   ├── 05b/                                               # bindeobf_author_comparison.csv, 4d_metrics_detail.csv, chart
│   ├── 06a/                                               # sk2_bindeobf_phase1/results.jsonl, metrics.csv, error_analysis.json
│   ├── 06b/                                               # autodecomp_bindeobf_trace.jsonl, metrics.csv, stuck_cases.csv
│   └── 07/                                                # cross_exp_degradation.csv, drdar_case_studies.md, axis1..axis4.png
├── utils/                                                 # Thư viện Python dùng chung (đóng gói Kaggle dataset `bindeobf-utils`)
│   ├── __init__.py
│   ├── env_config.py                                      # Cấu hình Kaggle/Colab path, checkpoint JSONL, giải nén dữ liệu
│   ├── code_sanitizer.py                                  # BPE decoder an toàn, C sanitizer, phát hiện gãy decompiler & silent patch
│   └── bindeobf_metrics.py                                # 4D metrics đã vá lỗi, GCC type-stubbing & execution equivalence probe
├── notebook/                                              # 5 Notebook triển khai tuần tự trên Kaggle / Colab
│   ├── 05a_bindeobf_data_eda_survivorship.ipynb           # EDA dữ liệu Zenodo & kiểm toán Survivorship Bias (CPU)
│   ├── 05b_bindeobf_baseline_metrics_repro.ipynb          # Tái lập 4D Baseline Metrics & Qwen-7B optional (CPU/GPU)
│   ├── 06a_cross_exp_sk2decompile_obf.ipynb               # Thực nghiệm chéo SK²Decompile 2 Pha với vLLM (2x T4 GPU)
│   ├── 06b_cross_exp_autodecompiler_obf.ipynb             # Thực nghiệm chéo AutoDecompiler-30B Đa lượt Pseudocode vs Raw ASM (2x T4 GPU)
│   └── 07_cross_failure_analysis_and_drdar_charts.ipynb   # Phân tách nguyên nhân sụp đổ & 4 biểu đồ 300 DPI DR-DAR (CPU)
└── raw-source/
    └── BinDeObfBench_rmGit/                               # Mã nguồn gốc từ nhóm tác giả BinDeObfBench (Baselines, Metrics, QueryLLMs, ...)
        ├── Baselines/                                     # Scripts D810 & GooMBA
        ├── FilterRules/                                   # Bộ lọc 3 bước từ CodeNet
        ├── IDAScript/                                     # Script tự động trích xuất pseudocode qua IDA Pro Linux
        ├── MapToScode/                                    # Căn chỉnh giả mã với mã nguồn gốc
        ├── Metrics/                                       # Script gốc đo BLEU, Semantic Fusion, Delta Entropy, Halstead
        ├── ObfuscatedCompilation/                         # Pipeline OLLVM / Tigress / Alcatraz (kèm tigress_4.0.11-1_all.deb)
        ├── QueryLLMs/                                     # Scripts Exp1–Exp5 và 16 file sample results JSON
        ├── environment.yml                                # Cấu hình Conda gốc (Python 3.9, Torch 2.8)
        └── README.md                                      # Tài liệu gốc của repository BinDeObfBench
```

---

## 🚀 HƯỚNG DẪN CHẠY NHANH TRÊN KAGGLE (`2× T4`) & GOOGLE COLAB

### 1. Input Datasets cần gắn trên Kaggle
- `wood1enqxyn/bindeobfbench` *(chứa `BinDeobfBench.gz` hoặc file JSON đã giải nén)*
- `wood1enqxyn/sk2decompile-autodecomp-repos` *(chứa mã nguồn `LLM4Decompile/` và `AutoDecompilers/`)*
- `wood1enqxyn/AutoDecompiler-30B-pscode-Q4_K_M` *(chứa `AutoDecompiler-30B-pscode-Q4_K_M.gguf` — `18.56 GB` cho `06b`)*
- `wood1enqxyn/bindeobf-utils` *(dataset Private chứa 4 file trong [utils/](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/) — tự động gắn vào `sys.path` trên cả 5 notebook)*

### 2. Thứ tự thực thi & Nối Output
```text
[05a (CPU)] ──▶ (Save Version) ──┬──▶ [05b (CPU / T4 nếu bật Qwen)] ──────────────┐
                                ├──▶ [06a SK²Decompile (2x T4 GPU)] ────────────┼──▶ [07 Synthesis & Charts (CPU)]
                                └──▶ [06b AutoDecompiler-30B (2x T4 GPU)] ───────┘
```

- Nên chạy thử ở chế độ **Smoke Test** (`STRATIFIED_TARGET = 60`, `MAX_SAMPLES = 20–30`) trước khi chạy Full Batch, luôn **Stop Session** ngay sau khi kết thúc để tiết kiệm hạn mức `30h GPU/tuần`.
- Xem chi tiết đầy đủ cấu hình từng cell, hướng dẫn Google Colab (`L4 / A100`), và bảng xử lý các lỗi đã vá (`vLLM spawn`, `CUDA 12/13 llama-cpp-python`, `05b OOM`) tại **[guide.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/guide.md)**.

---

## 📚 TRÍCH DẪN & TÀI LIỆU THAM KHẢO

1. **BinDeObfBench:** *"Can LLMs Deobfuscate Binary Code? A Systematic Analysis of Large Language Models into Pseudocode Deobfuscation."* *(Tài liệu tổng hợp nội bộ: [bindeobfbench-comprehensive-summary.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/bindeobfbench-comprehensive-summary.md)).*
2. **SK²Decompile:** Hanzhuo Tan et al. *"SK²Decompile: LLM-based Two-Phase Binary Decompilation from Skeleton to Skin."* [arXiv:2509.22114](https://arxiv.org/abs/2509.22114).
3. **LLM4Decompile:** Ningke Li et al. *"LLM4Decompile: Decompiling Binary Code with Large Language Models."* EMNLP 2024.
4. **Kế hoạch Thực nghiệm 18 ngày (DR-DAR Baseline):** [plan.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/plan.md).
