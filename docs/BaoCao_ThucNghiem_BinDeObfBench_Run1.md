# Báo Cáo Thực Nghiệm BINDEOFBENCH-EDA — Lần Chạy 1 (Run 1)

> **Dự án:** `Malw-Obf-LLM / BINDEOFBENCH` *(Pha 4 Tasks 6–7 & Pha 5 Task 8 theo [plan.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/plan.md))*  
> **Đối tượng nghiên cứu:** Tập kiểm chuẩn giải làm rối mã nhị phân **BinDeObfBench** (*CodeNet + Malware + 6 kỹ thuật làm rối*), đối chứng chéo trên các framework sẵn có (**SK²Decompile 6.7B 2-Phase** và **AutoDecompiler-30B-Q4_K_M**).  
> **Định vị thực nghiệm (Tiền DR-DAR):** Đây là vòng thử nghiệm các framework và mô hình có sẵn nhằm khảo sát điểm nghẽn và **tìm kiếm định hướng nghiên cứu cho DR-DAR** (*Decompiler-Resilient LLM-Driven Assembly Recovery*) — **chưa phải là triển khai hay đánh giá hệ thống DR-DAR**.  
> **Nguồn dữ liệu Lần 1:** Toàn bộ tệp kết quả tải về tại `BINDEOFBENCH/Output-Run1/` (`05a`, `05b`, `06a`, `06b`, `07`).  
> **Nguyên tắc học thuật:** Mọi số liệu, log thời gian và ví dụ mã trong báo cáo được trích xuất nguyên văn từ các tệp đầu ra quan sát được; những giới hạn về cỡ mẫu Zenodo và phương pháp được trình bày tường minh, không ngoại suy.

---

## Mục Lục

1. [Thiết Lập Quá Trình Thực Nghiệm (Experimental Setup)](#1-thiết-lập-quá-trình-thực-nghiệm-experimental-setup)
2. [Pipeline Thực Thi (Execution Pipeline)](#2-pipeline-thực-thi-execution-pipeline)
3. [Phân Tích Dataset & Kiểm Toán Survivorship Bias (`05a`)](#3-phân-tích-dataset--kiểm-toán-survivorship-bias-05a)
4. [Kết Quả Thực Nghiệm Lần 1 (`05b`, `06a`, `06b`, `07`)](#4-kết-quả-thực-nghiệm-lần-1-05b-06a-06b-07)
   - [4.1. Tái Lập Bộ Thước Đo 4 Chiều & Baseline (`05b`)](#41-tái-lập-bộ-thước-đo-4-chiều--baseline-05b)
   - [4.2. Thực Nghiệm Chéo SK²Decompile 2 Pha (`06a`)](#42-thực-nghiệm-chéo-sk2decompile-2-pha-06a)
   - [4.3. Thực Nghiệm Chéo AutoDecompiler-30B Đa Lượt (`06b`)](#43-thực-nghiệm-chéo-autodecompiler-30b-đa-lượt-06b)
   - [4.4. Tổng Hợp 4 Trục, Phân Tích Lỗi & Case Studies (`07`)](#44-tổng-hợp-4-trục-phân-tích-lỗi--case-studies-07)
5. [So Sánh Với Bài Báo Gốc (Gap Analysis)](#5-so-sánh-với-bài-báo-gốc-gap-analysis)
6. [Đánh Giá Kết Quả, Hạn Chế & Gợi Mở Định Hướng Nghiên Cứu (Tiền DR-DAR)](#6-đánh-giá-kết-quả-hạn-chế--gợi-mở-định-hướng-nghiên-cứu-tiền-dr-dar)

---

## 1. Thiết Lập Quá Trình Thực Nghiệm (Experimental Setup)

### 1.1. Hạ tầng Phần cứng & Nền tảng Kaggle Cloud
Toàn bộ thực nghiệm được triển khai trên **Kaggle Cloud Notebook**, tuân thủ quy hoạch tài nguyên của [plan.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/plan.md) và [guide.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/guide.md):

| Thành phần | Cấu hình vận hành | Mục đích sử dụng |
| :--- | :--- | :--- |
| **GPU (Inference)** | `2 × NVIDIA Tesla T4` (`16 GB × 2 = 32 GB VRAM`, Turing `sm_75`) | Suy luận `Qwen2.5-Coder-7B / 1.5B` (`05b`), `SK²Decompile` (`06a`), `AutoDecompiler-30B` (`06b`) |
| **CPU & RAM** | Kaggle Cloud CPU Runtime (~`30 GB` System RAM) | Trích xuất EDA (`05a`), biên dịch `gcc -O0`, tổng hợp bảng & vẽ biểu đồ 300 DPI (`07`) |
| **Lưu trữ tạm (`/kaggle/tmp`)** | Dung lượng lớn (~`50 GB`) không giới hạn Output `20 GB` | Chứa giải nén `bindeobf_extracted/`, `HF_HOME=/kaggle/tmp/hf_cache` (xóa sau mỗi pha) |
| **Lưu trữ bền vững (`/kaggle/working`)** | Giới hạn `20 GB`, xuất sang Kaggle Output Dataset | Chứa `.jsonl`, `.csv`, `.json`, `.log`, `.md` và biểu đồ `.png` 300 DPI |
| **Công cụ biên dịch & Disasm** | `gcc` (`-O0 -std=gnu99` + `GCC_COMPAT_FLAGS`), `objdump -d` | Kiểm tra biên dịch lại, thực thi paired unit-test và tháo mã hợp ngữ x64 |

### 1.2. Kaggle Input Datasets & Thư viện Dùng chung
Bốn Kaggle Datasets đã được gắn và xác nhận nhận diện tự động qua hàm `attach_bindeobf_utils()` / tìm kiếm đệ quy `/kaggle/input`:
1. `wood1enqxyn/bindeobfbench`: Chứa gói dữ liệu `BinDeObfBench.gz` / mã nguồn công bố từ Zenodo.
2. `wood1enqxyn/sk2decompile-autodecomp-repos`: Chứa mã nguồn tham chiếu `LLM4Decompile/` và `AutoDecompilers/`.
3. `wood1enqxyn/AutoDecompiler-30B-pscode-Q4_K_M`: Chứa tệp weights lượng tử hóa `AutoDecompiler-30B-pscode-Q4_K_M.gguf` (`18.56 GB`).
4. `wood1enqxyn/bindeobf-utils`: Dataset Private đóng gói 4 module Python từ [utils/](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/__init__.py) (`__init__.py`, [env_config.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/env_config.py), [code_sanitizer.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/code_sanitizer.py), [bindeobf_metrics.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/bindeobf_metrics.py)).

### 1.3. Cấu hình Mô hình & Bộ Tham số Thực nghiệm

| Notebook | Mô hình / Hệ thống | Engine & Precision | Tham số cấu hình chính |
| :--- | :--- | :--- | :--- |
| **`05b`** | `Qwen/Qwen2.5-Coder-7B-Instruct` *(Baseline zero-shot)* | PyTorch Transformers FP16 | `DEFAULT_PROMPT` (BinDeObfBench), `max_length=3072`, `max_new_tokens=1536`, `do_sample=False`, checkpoint `qwen25_7b_baseline_cache.jsonl` + giải phóng toàn bộ VRAM (`del mdl, tok; empty_cache`) trước pha Embedding |
| **`05b`** | `Qwen/Qwen2.5-Coder-1.5B-Instruct` *(Dual-Fusion $\alpha=0.55$)* | PyTorch Transformers FP16 *(T4)* | `DualSemanticEvaluator`: `max_len=2048`, `batch_size=2`, `use_cache=False`, attention-mask mean pooling, tự hạ batch / fallback CPU khi OOM |
| **`06a`** | Phase 1: `LLM4Binary/sk2decompile-struct-6.7b`<br>Phase 2: `LLM4Binary/sk2decompile-ident-6.7b` | `vLLM` V1 (`tensor_parallel_size=2`, FP16, `spawn`) | `gpu_memory_utilization=0.85`, `MAX_MODEL_LEN=8192`, `MAX_NEW_TOKENS=1536`, `temperature=0.0`, cách ly 2 pha qua subprocess `def main()` + `multiprocessing.freeze_support()`, xóa `HF_CACHE` sau mỗi pha khi `rc == 0` |
| **`06b`** | `AutoDecompiler-30B-pscode-Q4_K_M.gguf` (`18.56 GB`) | `llama-cpp-python==0.3.37` (`cu121` + `RTLD_GLOBAL`) | `N_CTX=4096`, `MAX_TOKENS=1280`, `TEMPERATURE=0.0`, `MAX_TURNS=3` (Multi-turn GCC feedback), `INPUT_MODES=["pseudocode", "raw_asm"]`, OOM ladder `n_gpu_layers=[32, 28, 24, 18]` chia tải 2× T4 + RAM |

### 1.4. Các Bản Vá Mã Nguồn Gốc (`BinDeObfBench_rmGit`) & Hardening Hạ Tầng
Trước khi thu thập số liệu Lần 1, nhóm thực nghiệm đã kiểm toán [raw-source/BinDeObfBench_rmGit/](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/raw-source/BinDeObfBench_rmGit/README.md) và áp dụng **6 bản vá logic** vào [utils/](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/__init__.py) để loại bỏ sai số đo lường:
1. **`SemanticPreservation.py`:** Sửa lỗi cú pháp dict `BASELINE_SCORE`, sửa thiếu `+` trong regex `dword_[0-9A-Fa-f]+`, thay `mean(dim=1)` bằng **attention-mask-weighted mean pooling**, và chuẩn hóa `FP16 + batch_size=2` cho GPU T4 (`sm_75`).
2. **`CodeReadability.py` & `halstead.py`:** Gỡ bỏ giới hạn cắt ngầm `data[:50]`, thêm bước flush token cuối chuỗi sau EOF, thêm guard chống chia cho `0` khi `n2 == 0`.
3. **`CodeSimplicity.py`:** Tối ưu phép tính Delta Entropy từ $O(n^2)$ về $O(n)$ (giá trị toán học giữ nguyên: $\sum_{i=1}^n (H_i - H_{i-1}) = H_n$).
4. **Chuẩn hóa nhãn làm rối:** Gộp đồng nhất `Movobf` $\to$ `ImmMove` qua `normalize_record_schema()`.
5. **`SK²Decompile` Prompt & Giải mã BPE:** Dùng đúng template của `sk2decompile_inf.py` và giải mã sạch `Ġ/Ċ/ĉ` sau Phase 1 trước khi đưa `phase1_ir` sang Phase 2.
6. **Chống thoái lui Sanitizer:** Không sử dụng vòng lặp regex `\b(kw)([a-zA-Z0-9_])` để tránh cắt hỏng định danh hợp lệ (`int32_t`, `internal`, `charset`).

---

## 2. Pipeline Thực Thi (Execution Pipeline)

Luồng thực thi thực nghiệm gồm 5 notebook liên hoàn, kết nối thông qua các tệp Output Dataset bất biến trên Kaggle để mọi đánh giá chéo cùng chạy trên **chính xác cùng tập mẫu đầu vào** `bindeobf_stratified_eval.jsonl`:

```mermaid
flowchart TD
    IN["Kaggle Inputs: bindeobfbench + bindeobf-utils + repos + 30B-GGUF"] --> N05A["05a: Data Extract, EDA & Survivorship Audit (CPU)"]
    N05A -->|"bindeobf_stratified_eval.jsonl (22 mau)"| N05B["05b: 4D Metrics & Qwen-7B / 1.5B Fusion (T4 x2)"]
    N05A -->|"bindeobf_stratified_eval.jsonl (22 mau)"| N06A["06a: SK2Decompile P1 -> BPE Decode -> P2 (vLLM T4 x2)"]
    N05A -->|"bindeobf_stratified_eval.jsonl (22 pcode / 10 asm)"| N06B["06b: AutoDecompiler-30B Multi-Turn GCC (llama.cpp T4 x2)"]
    N05B -->|"author_comparison.csv & 4d_detail.csv"| N07["07: Failure Decomposition & 4-Axis DR-DAR Synthesis (CPU)"]
    N06A -->|"sk2_metrics.csv & error_analysis.json"| N07
    N06B -->|"autodecomp_trace.jsonl & metrics.csv"| N07
```

Chi tiết quy trình xử lý qua từng chặng:
- **Chặng 1 (`05a` — CPU):** Quét và giải nén toàn bộ JSON dưới `BinDeObfBench_rmGit`, loại trùng lặp theo khóa `(obfuscated_pseudo_code, obfuscation_type, architecture, optimization)`, chạy `detect_decompiler_artifacts()` kiểm tra `JUMPOUT(`, `__asm`, `MEMORY[`, `BADSPACEBASE`, thân hàm rỗng ($\le 2$ dòng), rồi lấy mẫu phân tầng xuất `bindeobf_stratified_eval.jsonl`.
- **Chặng 2 (`05b` — GPU `T4 x2`):** Đọc `bindeobf_stratified_eval.jsonl`; nếu bật `RUN_LOCAL_QWEN_BASELINE=True` thì suy luận `Qwen2.5-Coder-7B-Instruct` kèm checkpoint `qwen25_7b_baseline_cache.jsonl` rồi xóa sạch VRAM (`del mdl, tok`), sau đó nạp `Qwen2.5-Coder-1.5B-Instruct` để chấm bộ thước đo 4 chiều (**BLEU**, **Dual-Perspective Semantic** $\alpha=0.55$, **Delta Entropy**, **Halstead Effort**) cho 4 hệ thống so sánh.
- **Chặng 3 (`06a` — GPU `T4 x2`):** Cô lập Phase 1 (`sk2decompile-struct-6.7b`) và Phase 2 (`sk2decompile-ident-6.7b`) thành hai subprocess độc lập (`vLLM`), thực hiện giải mã BPE (`Ġ` $\to$ space, `Ċ` $\to$ `\n`) giữa hai pha, rồi đánh giá độc lập bằng trình biên dịch `gcc` (cả chế độ strict lẫn type-stubbing) và 4D metrics cho cả `Phase 1 IR` và `Phase 2 Output` (Ablation).
- **Chặng 4 (`06b` — GPU `T4 x2`):** Kiểm chứng đối xứng trên hai đầu vào: **Pseudocode bị làm rối** (`N = 22`) và **Raw Assembly** (`N = 10` khi có `source_code` biên dịch bằng `gcc -O0` + `objdump -d`). Mỗi mẫu chạy tối đa `3` lượt phản hồi lỗi biên dịch GCC (`Turn 1` $\to$ `Turn 3`), nhận diện vòng lặp kẹt (`stuck_loop` khi code sau sửa lặp nguyên văn hoặc lỗi không đổi), kiểm tra thực thi cặp hàm có `main()` (`check_execution_equivalence`) để đo `Matched Rate`, `Divergent` và `Crash Absence` (vá ẩn).
- **Chặng 5 (`07` — CPU):** Hợp nhất toàn bộ CSV/JSON/JSONL từ `05a`, `05b`, `06a`, `06b` cùng đường tham chiếu `SK²Decompile-EDA` Run 3 để tạo ma trận phân tách nguyên nhân lỗi (`cross_exp_degradation.csv`), trích xuất 3 Case Studies định tính (`drdar_case_studies.md`) và vẽ 4 biểu đồ tổng hợp 300 DPI (`axis1` đến `axis4`).

---

## 3. Phân Tích Dataset & Kiểm Toán Survivorship Bias (`05a`)

### 3.1. Kiểm kê Tệp Nguồn Thực Tế trong Gói Zenodo
Từ tệp kiểm kê [bindeobf_eda_inventory.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/05a/outputs/bindeobf_eda_inventory.csv), kho `BinDeObfBench_rmGit` công bố trên Zenodo (`~21.1 MB`, trong đó ~`20.5 MB` là tệp cài đặt `tigress_4.0.11-1_all.deb`) chứa **23 tệp `.json`**, gồm:
- **7 tệp cấu hình của công cụ D810** (`0` bản ghi mẫu).
- **16 tệp dữ liệu kết quả mẫu** thuộc `QueryLLMs/Exp1..Exp5/results/codellama-70b-instruct/` (mỗi tệp chứa chỉ `1–2` bản ghi minh họa):
  - `Exp1` (6 kỹ thuật đơn lẻ `BCF`, `FLA`, `ImmMove`, `MBA`, `Opaque`, `SUB` trên `x64_O0`): `6 × 2 = 12` bản ghi.
  - `Exp2` (`Level1` → `Level6` trên `x64_O0`): `6 × 1 = 6` bản ghi.
  - `Exp3` (`arm_O0` và `x64_O0`): `2 × 1 = 2` bản ghi.
  - `Exp4` (`one-shot/BCF_x64_O0`): `1` bản ghi.
  - `Exp5` (`Malware`, lưu dưới `BCF_x64_O0.json`): `1` bản ghi.

Tổng cộng sau khi giải nén và loại trùng có **22 mẫu hoàn chỉnh** (`19` hàm duy nhất; `21` mẫu `x64` và `1` mẫu `arm`; **`100%` ở mức tối ưu `-O0`**). Vì tổng số mẫu ít hơn `STRATIFIED_TARGET = 240`, toàn bộ **22/22 mẫu** được đưa vào tập đánh giá chuẩn `bindeobf_stratified_eval.jsonl`.

### 3.2. Phân Bố Mẫu, Độ Phình Mã & Kiểm Toán Survivorship Bias
Bảng số liệu nguyên văn từ [bindeobf_survivorship_bias.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/05a/outputs/bindeobf_survivorship_bias.csv):

| Nhóm dữ liệu | Cấu hình làm rối | Arch / Opt | Số mẫu (`unique`) | Tỷ lệ gãy Decompiler (%) | Mean Clean LOC | Mean Obf LOC | Tỷ lệ phình LOC | Độ phủ vs. mục tiêu 500 mẫu (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Malware` | `UNKNOWN` | `x64 / O0` | `1 (1)` | `0.0%` | `4.0` | `16.0` | `4.00×` | `0.2%` |
| `MultiLevel` | `BCF` | `x64 / O0` | `3 (3)` | `0.0%` | `9.0` | `66.33` | `7.37×` | `0.6%` |
| `MultiLevel` | `BCF_FLA_MBA_ImmMove_Opaque_SUB` *(L6)* | `x64 / O0` | `1 (1)` | `0.0%` | `4.0` | `67.0` | **`16.75×`** | `0.2%` |
| `MultiLevel` | `BCF_ImmMove_Opaque` *(L3)* | `x64 / O0` | `1 (1)` | `0.0%` | `12.0` | `255.0` | **`21.25×`** | `0.2%` |
| `MultiLevel` | `BCF_MBA_ImmMove_Opaque_SUB` *(L5)* | `x64 / O0` | `1 (1)` | `0.0%` | `5.0` | `35.0` | `7.00×` | `0.2%` |
| `MultiLevel` | `BCF_MBA_Opaque_SUB` *(L4)* | `x64 / O0` | `1 (1)` | `0.0%` | `4.0` | `39.0` | `9.75×` | `0.2%` |
| `MultiLevel` | `FLA` | `x64 / O0` | `2 (2)` | `0.0%` | `26.5` | `153.5` | `5.79×` | `0.4%` |
| `MultiLevel` | `ImmMove` | `x64 / O0` | `4 (2)` | `0.0%` | `44.5` | `37.75` | `0.85×` | `0.8%` |
| `MultiLevel` | `ImmMove_SUB` *(L2)* | `x64 / O0` | `1 (1)` | `0.0%` | `8.0` | `18.0` | `2.25×` | `0.2%` |
| `MultiLevel` | `MBA` | `x64 / O0` | `2 (1)` | `0.0%` | `36.0` | `262.0` | `7.28×` | `0.4%` |
| `MultiLevel` | `Opaque` | `x64 / O0` | `2 (2)` | `0.0%` | `19.5` | `135.5` | `6.95×` | `0.4%` |
| `MultiLevel` | `SUB` | `arm / O0` | `1 (1)` | `0.0%` | `296.0` | `32.0` | `0.11×` | `0.2%` |
| `MultiLevel` | `SUB` | `x64 / O0` | `2 (2)` | `0.0%` | `17.0` | `16.5` | `0.97×` | `0.4%` |
| **Tổng cộng** | **13 cấu hình (L1–L6 + Malware)** | **21 x64, 1 arm (`O0`)** | **`22 (19)`** | **`0.0% (0/22)`** | — | — | **Tới `21.25×`** | **`0.2%–0.8%`** |

![05a Phân bố dữ liệu và tỷ lệ phình LOC](../Output-Run1/05a/charts/05a_eda_distribution_and_bias.png)

### 3.3. Diễn giải Hiện tượng Survivorship Bias từ Kiểm toán `05a`
1. **Bằng chứng sống sót nhân tạo (`broken_decompiler_cnt = 0.0%`):** Toàn bộ 22 mẫu trong `QueryLLMs/*/results/` đều đã đi qua pipeline lọc của tác giả (`FilterRules/` + `MapToScode/` + `GPT-4o Verifier`), nơi các hàm bị IDA Pro dịch vỡ khung stack hoặc văng `JUMPOUT` đã bị loại bỏ từ trước khi suy luận LLM. Vì vậy, tỷ lệ `0.0%` phản ánh **mức độ tiền lọc của bộ sample công bố**, không phải năng lực thật của IDA Pro trước mã làm rối thô.
2. **Dấu hiệu suy biến ẩn trong Ground Truth sạch:** Dù không gắn cờ `JUMPOUT`, kiểm tra trực tiếp dữ liệu giải nén trong `sk2_bindeobf_phase1.jsonl` phát hiện hai bất thường đáng chú ý ngay trên mã giả "sạch":
   - Mẫu `ceil` (`1274c8c69d739067`, `BCF`): mã giả sạch bị IDA Pro tối ưu rỗng hoàn toàn thành `void __fastcall ceil(double x) { ; }`, trong khi bản làm rối dài `67` dòng.
   - Mẫu `SUB / arm` (`5f5117a4e9e8c063`): `mean_clean_loc = 296.0` nhưng `mean_obf_loc = 32.0` (tỷ lệ `0.11×`), cho thấy sự chênh lệch cách tách khối cơ bản của IDA ARM trên mẫu này.
3. **Độ phình cấu trúc cực đại (Code Bloat):** Các kỹ thuật làm rối điều khiển kết hợp dữ liệu như `BCF_ImmMove_Opaque` (`21.25×`, `255 LOC`) và tổ hợp Level-6 (`16.75×`, `67 LOC` từ `4 LOC` gốc) làm tăng mạnh độ phức tạp biểu thức, đẩy áp lực trực tiếp lên cửa sổ ngữ cảnh và giới hạn token sinh của LLM ở các chặng `06a` và `06b`.

---

## 4. Kết Quả Thực Nghiệm Lần 1 (`05b`, `06a`, `06b`, `07`)

### 4.1. Tái Lập Bộ Thước Đo 4 Chiều & Baseline (`05b`)
Số liệu tổng hợp từ [bindeobf_author_comparison.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/05b/outputs/bindeobf_author_comparison.csv) trên tập `Stratified_ALL` (`N = 22` mẫu):

| Hệ thống đánh giá | Nguồn / Vai trò | BLEU (%) ↑ | Semantic Fusion (%) ↑ | Delta Entropy ($\Delta H$) | Halstead Effort ($E$) ↓ |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`Clean_Reference`** | Mã giả IDA sạch (tham chiếu trần) | `100.00` | `99.97` | `4.50` | `62,605.62` |
| **`Obfuscated_Input_Floor`** | Mã giả làm rối đầu vào (mốc sàn) | `11.47` | `60.99` | **`5.13`** | **`204,528.50`** |
| **`Repo_Preexisting_LLM`** | Đầu ra sẵn có trong repo (`codellama-70b-instruct`) | **`13.54`** *(+2.07)* | **`62.01`** *(+1.02)* | **`4.85`** *(-0.28)* | **`47,830.65`** *(-76.6%)* |
| **`Local_Qwen2.5_Coder_7B`** | Zero-shot `Qwen2.5-Coder-7B-Instruct` (`T4 x2`) | `10.29` *(-1.18)* | `59.20` *(-1.79)* | `4.89` *(-0.24)* | `71,121.34` *(-65.2%)* |

![05b So sánh 4D Baseline Metrics](../Output-Run1/05b/charts/05b_4d_baseline_comparison.png)

**Phân tích chuyên sâu từ [bindeobf_4d_metrics_detail.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/05b/outputs/bindeobf_4d_metrics_detail.csv):**
- **Tác động của làm rối lên độ phức tạp đọc:** So với `Clean_Reference`, mã giả làm rối khiến `Halstead Effort` tăng **`3.27×`** (`62,605.62` $\to$ `204,528.50`), BLEU rơi xuống `11.47%` và Delta Entropy tăng từ `4.50` lên `5.13`. Đặc biệt ở mẫu `MBA` (`149a7cf093927f50`), `Halstead Effort` đầu vào vọt lên `1,672,940.94` (gấp `13.27×` mức sạch `126,050.62`).
- **Hiện tượng "Phá hủy khi viết lại" (*Destructive Rewriting*) ở Zero-shot `Qwen2.5-Coder-7B`:** Mặc dù `Qwen2.5-Coder-7B` ép `Halstead Effort` giảm mạnh **`-65.2%`** (từ `204,528.50` về `71,121.34`) và `Delta Entropy` giảm từ `5.13` về `4.89`, mô hình lại làm **giảm** cả **BLEU** (`11.47%` $\to$ `10.29%`) lẫn **Semantic Preservation** (`60.99%` $\to$ `59.20%`) xuống **thấp hơn cả mã giả đầu vào chưa xử lý**. Nguyên nhân là do khi không được SFT cho tác vụ giải làm rối (như `ChatDEOB`), mô hình tự ý đổi tên/tái viết cấu trúc quá mức hoặc cắt ngắn các mẫu MBA/BCF dài (`149a7cf093927f50`: Semantic tụt từ `83.38%` xuống `46.91%`; `69a7b3ac6412d327` Malware: Semantic chỉ đạt `32.52%`).
- **So với `Repo_Preexisting_LLM` (`codellama-70b-instruct`):** Hệ thống có sẵn trong repo (đặc biệt trên `MBA` với `BLEU 55.84%` và `FLA` với `21.13%`) đạt đồng thời BLEU cao hơn (`13.54%`), Semantic cao hơn (`62.01%`) và Halstead Effort thấp nhất (`47,830.65`), vượt mốc sạch trung bình nhờ rút gọn trực tiếp các nhánh dead code.

---

### 4.2. Thực Nghiệm Chéo `SK²Decompile` 2 Pha (`06a`)
Số liệu theo 12 nhóm làm rối từ [sk2_bindeobf_metrics.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/06a/outputs/sk2_bindeobf_metrics.csv):

| Nhóm / Kỹ thuật làm rối | Số mẫu | P1 Comp / Stub (%) | P2 Comp / Stub (%) | P1 BLEU (%) | P2 BLEU (%) | P1 Sem (%) | P2 Sem (%) | P1 $\Delta H$ / P2 $\Delta H$ | P1 Halstead / P2 Halstead |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Malware / UNKNOWN` | `1` | `0.00` | `0.00` | `0.99` | `0.99` | `50.00` | `50.00` | `4.54 / 4.54` | `9,752.66 / 9,752.66` |
| `BCF` | `3` | **`33.33`** | `0.00` | `2.69` | `3.55` | `25.00` | `25.00` | `4.58 / 4.58` | `18,826.02 / 16,590.00` |
| `Level-6` (`BCF_FLA_MBA_ImmMove_Opaque_SUB`) | `1` | `0.00` | `0.00` | `0.97` | `0.97` | `50.00` | `50.00` | `4.67 / 4.63` | `17,041.66 / 16,853.78` |
| `BCF_ImmMove_Opaque` | `1` | `0.00` | `0.00` | `3.67` | `5.07` | `50.00` | `50.00` | `5.22 / 5.00` | `136,251.73 / 92,707.53` |
| `BCF_MBA_ImmMove_Opaque_SUB` | `1` | `0.00` | `0.00` | `3.86` | `3.92` | `75.00` | `75.00` | `4.49 / 4.41` | `6,702.86 / 5,192.78` |
| `BCF_MBA_Opaque_SUB` | `1` | `0.00` | `0.00` | `0.83` | `0.82` | `50.00` | `75.00` | `4.11 / 4.08` | `23,423.87 / 16,120.40` |
| `FLA` | `2` | **`50.00`** | `0.00` | `1.88` | `1.97` | `25.00` | `25.00` | `4.40 / 4.46` | `38,115.62 / 39,541.55` |
| `ImmMove` | `4` | **`75.00`** | `0.00` | `11.20` | `14.22` | `53.12` | `31.25` | `4.48 / 4.49` | `26,440.38 / 19,592.02` |
| `ImmMove_SUB` | `1` | **`100.00`** | `0.00` | `5.63` | `5.07` | `50.00` | `50.00` | `3.66 / 3.56` | `4,071.34 / 2,260.37` |
| `MBA` | `2` | **`50.00`** | `0.00` | `23.00` | `25.56` | `12.50` | `12.50` | `4.87 / 4.86` | `46,150.50 / 43,864.18` |
| `Opaque` | `2` | **`50.00`** | `0.00` | `2.46` | `2.23` | `12.50` | `12.50` | `4.34 / 4.46` | `59,923.58 / 90,661.75` |
| `SUB` *(2 x64 + 1 arm)* | `3` | `0.00` | `0.00` | `5.76` | `5.77` | `16.67` | `16.67` | `4.31 / 4.31` | `12,284.39 / 12,392.21` |
| **Tổng hợp Micro (`N = 22`)** | **22** | **`36.36%` (`8/22`)** | **`0.00%` (`0/22`)** | — | — | — | — | — | — |

**Ma trận Phân loại Lỗi & Chuyển trạng thái (`06a` — [sk2_bindeobf_error_analysis.json](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/06a/logs/sk2_bindeobf_error_analysis.json)):**
- **Phase 1 IR (`sk2decompile-struct-6.7b`):** `8` mẫu biên dịch thành công (`36.36%`), `12` lỗi `type_or_symbol_error`, `2` lỗi `other_compile_error` (`load_s = 421.48s`, `inf_s = 251.76s`, `34.72 tok/s` theo [sk2_bindeobf_time.log](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/06a/logs/sk2_bindeobf_time.log)).
- **Phase 2 Skin (`sk2decompile-ident-6.7b`):** **`0` mẫu thành công (`0.00%`)**, `18` lỗi `type_or_symbol_error`, `4` lỗi `other_compile_error` (`load_s = 387.27s`, `inf_s = 120.96s`, `60.14 tok/s`).
- **Chuyển trạng thái Phase 1 $\to$ Phase 2:**
  - `broken_compile_by_phase2 = 8` *(toàn bộ 8/8 ca thành công ở Phase 1 đều bị Phase 2 phá hỏng)*
  - `fixed_compile_by_phase2 = 0` | `both_ok = 0` | `both_fail = 14`

**Truy vết Nguyên nhân Gốc rễ từ `sk2_bindeobf_results.jsonl`:**
1. **Rò rỉ / Mất khoảng trắng BPE không chứa ký tự `Ġ` ở Phase 2:** Kiểm tra nguyên văn 8 ca `broken_examples` trong `sk2_bindeobf_error_analysis.json` và `sk2_bindeobf_results.jsonl` cho thấy **100% đầu ra Phase 2 (`recovered_code_raw`) bị dính liền toàn bộ từ khóa và định danh mà không hề có ký tự `Ġ` để giải mã**:
   - Mẫu `1274c8c69d739067` (`BCF`): `intfunc1(doublex,intn,intm){inti;intj;intk;booll;intresult;...returnresult;}` $\to$ GCC báo `'inti' undeclared`.
   - Mẫu `0d630db11b1c134c` (`ImmMove`): `intfunc1(intmin,intmax,intnum){intarr[3];...}elseif(...)` $\to$ GCC báo `'intarr' undeclared`.
   - Mẫu `c07e445e5ff661ca` (`MBA`): `voidmain(intargc,char**argv,char**envp){...}` $\to$ GCC báo `expected ')' before 'char'`.
   - Trong khi đó, một số mẫu ở `phase1_ir_raw` *có* `Ġ/Ċ` và được giải mã chuẩn (như `df0d81a70a23a9b7`), nhưng ngay cả ở `phase1_ir_raw` một số mẫu (`69a7b3ac6412d327`, `06bb45d4b36850e4`, `e611a2c2e057eeb7`) cũng bị dính liền như `unsignedlonglongfunc1`, và khi qua Phase 2 toàn bộ 22/22 mẫu mất dấu phân cách từ khóa (`int`, `void`, `unsigned long long`, `static`, `return`, `else if`).
2. **Ảo giác hằng số & sai lệch tên hàm ở tổ hợp Level-6:** Ở mẫu `e611a2c2e057eeb7` (`compr`), Phase 1 sinh trạng thái giả `0xC0FFEE00` / `0xDEADBEEF` / `0x55555555` không có trong mã giả làm rối, còn Phase 2 tự động chèn lời gọi `strlen(str2)` làm biến dạng hàm so sánh mảng `int` thành xử lý chuỗi.

---

### 4.3. Thực Nghiệm Chéo `AutoDecompiler-30B` Đa Lượt (`06b`)
Số liệu từ [autodecomp_bindeobf_metrics.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/06b/outputs/autodecomp_bindeobf_metrics.csv) và [autodecomp_bindeobf_stuck_cases.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/06b/outputs/autodecomp_bindeobf_stuck_cases.csv):

#### Nhánh A: Đầu vào `pseudocode` (Mã giả IDA làm rối, `N = 22` mẫu)

| Kỹ thuật làm rối | Số mẫu | Turn 1 Build (%) | Final Build (%) | Stuck Rate (%) | Crash Absence (%) | BLEU (%) | Semantic (%) | Halstead Effort |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Malware / UNKNOWN` | `1` | `0.00` | `0.00` | `100.00` | `0.0` | `0.14` | `50.00` | `97,908.91` |
| `BCF` | `3` | `0.00` | `0.00` | `100.00` | `0.0` | `1.47` | `33.33` | `44,603.30` |
| `BCF_FLA_MBA_ImmMove_Opaque_SUB` *(L6)* | `1` | `0.00` | `0.00` | `100.00` | `0.0` | `0.25` | `41.67` | `63,108.54` |
| `BCF_ImmMove_Opaque` *(L3)* | `1` | `0.00` | `0.00` | `100.00` | `0.0` | `0.48` | `25.00` | `142,825.40` |
| `BCF_MBA_ImmMove_Opaque_SUB` *(L5)* | `1` | `0.00` | `0.00` | `0.00` | `0.0` | `0.17` | `50.00` | `60,619.60` |
| `BCF_MBA_Opaque_SUB` *(L4)* | `1` | `0.00` | `0.00` | `100.00` | `0.0` | `0.23` | `50.00` | `36,883.55` |
| `FLA` | `2` | `0.00` | `0.00` | `100.00` | `0.0` | `2.49` | `25.00` | `50,977.08` |
| `ImmMove` | `4` | `25.00` | `25.00` | `75.00` | `0.0` | `4.78` | `30.73` | `34,675.70` |
| `ImmMove_SUB` | `1` | `100.00` | `100.00` | `0.00` | `0.0` | `7.13` | `50.00` | `31,564.46` |
| `MBA` | `2` | `50.00` | `50.00` | `50.00` | `0.0` | `12.83` | `12.50` | `92,816.58` |
| `Opaque` | `2` | `50.00` | `50.00` | `50.00` | `0.0` | `3.23` | `12.50` | `70,717.52` |
| `SUB` | `3` | `66.67` | `66.67` | `33.33` | `0.0` | `2.35` | `33.33` | `20,930.57` |
| **Tổng hợp Micro (`N = 22`) / Macro (`12 nhóm`)** | **22** | **`27.27%` (`6/22`)**<br>*(Macro: `24.31%`)* | **`27.27%` (`6/22`)**<br>*(Macro: `24.31%`)* | **`68.18%` (`15/22`)** | **`0.0%`** | — | — | — |

#### Nhánh B: Đầu vào `raw_asm` (`N = 10` mẫu có `source_code` tháo mã qua `gcc -O0` + `objdump`)

> [!NOTE]
> **Lưu ý phương pháp quan trọng cho nhánh `raw_asm`:** Vì gói Zenodo `BinDeobfBench.gz` không chứa nhị phân ELF/PE đã làm rối (`asm == ""`), cell `06b-prepare-raw-asm` trong [06b](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06b_cross_exp_autodecompiler_obf.ipynb#L254-L277) đã tổng hợp mã hợp ngữ x64 cho `10/22` mẫu có `source_code` sạch bằng lệnh `gcc -O0 -c` + `objdump -d`. Do đó, tỷ lệ build của `raw_asm` (`80.00%`) phản ánh **năng lực dịch ngược trực tiếp từ mã máy sạch `-O0`** làm cận trên đối chứng, không phải trên nhị phân bị OLLVM/Tigress làm rối.

| Kỹ thuật gốc (nhãn mẫu) | Số mẫu | Turn 1 Build (%) | Final Build (%) | Stuck Rate (%) | Crash Absence (%) | BLEU (%) | Semantic (%) | Halstead Effort |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `BCF` | `1` | `100.00` | `100.00` | `0.00` | `0.0` | `0.59` | `25.00` | `13,074.80` |
| `BCF_FLA_MBA_ImmMove_Opaque_SUB` | `1` | `100.00` | `100.00` | `0.00` | `0.0` | `3.77` | `50.00` | `2,411.58` |
| `BCF_ImmMove_Opaque` | `1` | `100.00` | `100.00` | `0.00` | `0.0` | `4.55` | `50.00` | `7,564.21` |
| `FLA` | `1` | `100.00` | `100.00` | `0.00` | `0.0` | `2.63` | `25.00` | `20,061.19` |
| `ImmMove` | `2` | `50.00` | `50.00` | `50.00` | `0.0` | `2.57` | `12.50` | `67,406.05` |
| `ImmMove_SUB` | `1` | `100.00` | `100.00` | `0.00` | `0.0` | `19.21` | `50.00` | `8,122.88` |
| `MBA` | `1` | `0.00` | `0.00` | `100.00` | `0.0` | `5.33` | `25.00` | `58,294.67` |
| `SUB` | `2` | `100.00` | `100.00` | `0.00` | `0.0` | `3.22` | `29.17` | `5,632.11` |
| **Tổng hợp Micro (`N = 10`) / Macro (`8 nhóm`)** | **10** | **`80.00%` (`8/10`)**<br>*(Macro: `81.25%`)* | **`80.00%` (`8/10`)**<br>*(Macro: `81.25%`)* | **`20.00%` (`2/10`)** | **`0.0%`** | — | — | — |

**4 Phát hiện Quan trọng từ Nhật ký Sửa lỗi & Thực thi ([autodecomp_bindeobf_trace.jsonl](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/06b/outputs/autodecomp_bindeobf_trace.jsonl)):**
1. **Multi-turn GCC Feedback đạt mức cứu lỗi `0/22` (`Turn 1 == Turn 3`):** Trên cả hai nhánh (`pseudocode`: `6/22` $\to$ `6/22`; `raw_asm`: `8/10` $\to$ `8/10`), không có bất kỳ mẫu nào lỗi ở Turn 1 được sửa thành công qua Turn 2 và Turn 3. Trong `17` ca ghi vào [autodecomp_bindeobf_stuck_cases.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/06b/outputs/autodecomp_bindeobf_stuck_cases.csv) (`15` ca `pseudocode` + `2` ca `raw_asm`), phân bổ lỗi cuối gồm **`10` lỗi `type_or_symbol_error`**, **`4` lỗi `syntax_error`** và **`3` lỗi `other_compile_error`**. Riêng ca `1ed641731e9bb8da` (`pseudocode`) không bị gắn `stuck_loop=True` dù thất bại cả 3 lượt vì lỗi biến đổi từ sai kiểu (`int64`) sang lỗi dấu ngoặc `}` (`other_compile_error`).
2. **Bệnh lý suy biến lặp khai báo biến chạm ngưỡng `MAX_TOKENS=1280`:** Trên các hàm phình dài (`sub_493590`, `sub_140005010`, `sub_140001720`, `0d630db11b1c134c`, `149a7cf093927f50`), `AutoDecompiler-30B` (nhất là ở `TEMPERATURE=0.0` không có `repeat_penalty`) rơi vào vòng lặp sinh hàng trăm khai báo tuần tự (`edx_2..edx_280`, `g3..g272`, `v6..v190`, `x1..x385`, `mem_0x40920..`) cho tới khi bị cắt cụt giữa chừng tại token thứ `1280` (`~93–137s`/lượt), gây lỗi `expected declaration or statement at end of input`.
3. **Bằng chứng *Measurement Paradox* (`Build Rate` cao nhưng `Matched Rate = 0%`):** Trong `22` mẫu `pseudocode`, có `7` mẫu mang cờ `exec_testable=True`, trong đó `3` mẫu build được (`0d630db11b1c134c` `ImmMove`, `c07e445e5ff661ca` `MBA`, `a9d5b2036fb6a8c5` `Opaque` — `0d630db11b1c134c` cho `matched=False`, hai ca còn lại cho `matched=null` vì phụ thuộc hàm ngoài/`argc`), không có mẫu nào đạt `matched=True`. Trong `10` mẫu `raw_asm`, có **3 mẫu có `main()` thực thi được (`exec_testable=True`)**, trong đó **2/2 mẫu build thành công (`18b7da1624f80ee0`, `e45a420e74a873b5`) đều cho `final_comp_ok=True` nhưng `matched=False, divergent=True`**:
   - Với `18b7da1624f80ee0` (bảng cửu chương `main()` in `%dx%d=%d`), mô hình bỏ toàn bộ lệnh `printf` và thay bằng vòng lặp nhân tích lũy `*x_ref = *x_ref * *y_ref`.
   - Với `df0d81a70a23a9b7` (`cmp_str`, `raw_asm`), mô hình đạt `comp_ok=True` bằng cách chèn **inline assembly nguyên khối** `asm("... call 0x2d")`, lách qua trình biên dịch GCC nhưng không thể khôi phục logic so sánh chuỗi C cấp cao.
4. **Biên dịch đỗ giả (*Deceptive Build*) ở `a9d5b2036fb6a8c5` (`Opaque`):** Mô hình đạt `final_comp_ok=True` nhờ chỉ khai báo `struct x *ptr`... tới `struct x *ptr139;` mà không sinh bất kỳ câu lệnh thân hàm nào cho tới khi hết token; hoặc trên `e45a420e74a873b5` (`pseudocode`), sinh chuỗi UTF-8 vỡ encoding lặp vô tận gây `stray 'u'`.

---

### 4.4. Tổng Hợp 4 Trục, Phân Tích Lỗi & Case Studies (`07`)

#### Trục 1 & Trục 2: Tác động Mức Tối ưu hóa & Nghịch lý Đo lường
![Axis 1 Tác động của tối ưu hóa trình biên dịch](../Output-Run1/07/charts/axis1_opt_impact.png)

![Axis 2 Nghịch lý đo lường và đánh đổi Phase 1 vs Phase 2](../Output-Run1/07/charts/axis2_measurement_paradox.png)

- **Axis 1:** Các cột `-O0` đến `-O3` đối chiếu đường baseline `SK²Decompile-EDA` Run 3 trên `HumanEval-C` (Re-exec giảm từ `86.59%` Paper / `53.05%` P1 / `37.20%` P2 ở `-O0` xuống `57.52%` / `24.78%` / `17.70%` ở `-O3`). Điểm đỏ duy nhất tại `-O0` (`43.75%` = `(6 + 8) / (22 + 10)`) thể hiện Build Rate trung bình của `AutoDecompiler-30B` trên `BinDeObfBench` Run 1 *(vì Run 1 chỉ có dữ liệu `-O0` từ Zenodo nên chưa có đường nối sang `-O1..-O3`)*.
- **Axis 2:** Cho thấy sự tương phản giữa hiện tượng **Phase 2 phá vỡ Phase 1** ở `SK²Decompile` (`142` compile & `56` exec broken trên `HumanEval-C`; và `8/8` broken tại `06a` Run 1) với bức tường **Build Rate không hội tụ qua Multi-turn** của `AutoDecompiler-30B` (`Turn 1 == Turn K`: `24.31%` macro trên `pseudocode` vs `81.25%` macro trên `raw_asm` sạch). *Lưu ý:* `crash_absence_pct = 0.0%` trên toàn bộ bảng Run 1 do chỉ các ca crash ở `main()` không cần tham số/hàm phụ mới có thể chạy paired probe tự động.

#### Trục 3: Ma trận Phân tách Nguyên nhân Thất bại (`Decompiler Lifting vs. LLM Reasoning`)
![Axis 3 Phân tách nguyên nhân thất bại theo kỹ thuật làm rối](../Output-Run1/07/charts/axis3_bindeobf_degradation_decomposition.png)

Từ [cross_exp_degradation.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/07/outputs/cross_exp_degradation.csv):
- **100% lỗi trên tập Zenodo 22 mẫu rơi vào tầng `LLM Reasoning Failure`** (`decompiler_broken = 0.0` cho cả 12 nhóm cấu hình).
- Khi đầu vào chỉ có **1 lớp làm rối số học / thay thế hằng** (`ImmMove_SUB`: `100%`, `SUB`: `66.7%`, `MBA`/`Opaque`: `50.0%`), `AutoDecompiler` (`pseudocode`) vẫn khôi phục biên dịch được một phần. Nhưng ngay khi **kỹ thuật làm rối luồng điều khiển (`BCF`, `FLA`) xuất hiện — đơn lẻ hoặc tổ hợp đa tầng (`L3..L6`) — tỷ lệ build của `AutoDecompiler` trên `pseudocode` sụp xuống `0.0%` (`0/10` mẫu chứa `BCF`/`FLA`!)**, còn `SK²Decompile Phase 1` cũng chỉ cứu được `2/10` mẫu (`1/3 BCF` và `1/2 FLA`, đạt `0/5` trên toàn bộ tổ hợp `L3..L6`).

#### Tóm tắt 3 Case Studies Định tính ([drdar_case_studies.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run1/07/outputs/drdar_case_studies.md))
1. **Case 1 — `ext64b_r_offset` (`Malware / UNKNOWN / 16 LOC`):** Mã giả IDA chứa biểu thức MBA bit phức tạp biến đổi phép đảo byte `_byteswap_uint64`. `SK²Decompile` nhận diện được phép ghép byte `<< 56..<< 8` nhưng **sai ngữ nghĩa logic** khi gộp bằng `^` thay vì `|`, đồng thời xuất mã mất khoảng trắng ở P2. `AutoDecompiler-30B` sinh 27 biến `edx_2..edx_54+` tràn `1280` tokens và vỡ dấu `}` cả 3 lượt.
2. **Case 2 — `sub_4011C0` (`cmp_str`, `MultiLevel / BCF / 22 LOC`):** Vòng lặp giả `BCF` có biến toàn cục `dword_404078 / dword_40405C` làm `AutoDecompiler` lặp nguyên văn `g_dat` chưa khai báo qua cả 3 lượt (`stuck_loop=True`) kèm ép kiểu pointer sang `signed int`. `SK²Decompile` dịch sạch sang `strcmp(s.a->s, s.b->s)` nhưng vẫn giữ biến toàn cục giả `g_cont`, `g_r` và mất khoảng trắng P2.
3. **Case 3 — `sub_4011B0` (`pay_count`, `MultiLevel / BCF / 110 LOC`):** Làm rối `BCF` khiến số dòng tăng `5.79×` (`19` $\to$ `110` LOC) kèm con trỏ chồng stack (`*v18..*v22`). `AutoDecompiler` sinh biểu thức giải tham chiếu địa chỉ tĩnh `*(int*)(0x404094)` sai cú pháp (`& (...) != 0`) và tràn token lặp lại 3 lượt; `SK²Decompile` phục hồi tương đối đúng vòng lặp chia tham lam nhưng sót định danh mảng `denominators`/`numerators` chưa khai báo.

#### Trục 4: Chi phí Vận hành Thực tế trên Kaggle `2× Tesla T4`
![Axis 4 Chi phí tài nguyên và GPU-hours trên Kaggle 2x T4](../Output-Run1/07/charts/axis4_kaggle_operational_cost.png)

| Hệ thống | Đỉnh VRAM (`2× T4 = 32 GB`) | Log thời gian / Thông lượng Run 1 | Chi phí chuẩn hóa (`GPU-h / 100 mẫu`) |
| :--- | :---: | :--- | :---: |
| **`SK²Decompile` P1+P2 (`6.7B vLLM FP16`)** | `25.4 GB` *(tham chiếu profiling `07`)* | Load P1 `421.48s` + Inf P1 `251.76s` (`34.72 tok/s`)<br>Load P2 `387.27s` + Inf P2 `120.96s` (`60.14 tok/s`)<br>Tổng `22` mẫu: **`1,181.47s` (`~19.7 phút`)** | **`~0.47`** *(tính thuần inf `372.72s / 22` mẫu; tham chiếu `07` ghi `0.45`)* |
| **`AutoDecompiler-30B` (`Q4_K_M Multi-Turn`)** | `21.5 GB` *(offload `2× T4` + RAM)* | Trung bình `14–137s`/lượt; phần lớn mẫu kẹt chạy đủ `3` lượt (`~170s/mẫu` trên `32` lượt chạy ghép) | **`~4.72`** *(cao hơn **~10×** so với `SK²Decompile`)* |

---

## 5. So Sánh Với Bài Báo Gốc (Gap Analysis)

| Chỉ số / Hệ thống | Bài báo gốc (`BinDeObfBench` / `SK²Decompile`) | Kết quả Run 1 (`Output-Run1`) | Chênh lệch (Gap) & Ghi chú |
| :--- | :--- | :--- | :--- |
| **`Clean_Reference` (`ΔH` / `Halstead`)** | `5.61` / `77,500.0` | `4.50` / `62,605.62` | `-1.11` / `-14,894.4` *(tập Zenodo nhỏ, hàm ngắn hơn trung bình `2,092` chương trình CodeNet)* |
| **BLEU / Semantic (Single-Obf & MultiLevel)** | `ChatDEOB-7B (BCF)`: `63.97%` / `72.45%`<br>`D810 (BCF)`: `82.96%` BLEU<br>`ReCopilot-7B (BCF)`: `33.10%` / `71.17%`<br>`ChatDEOB (L6)`: `58.30%` Sem (`401.5k` E)<br>`DeepSeek-R1 (L6)`: `62.89%` Sem (`369.2k` E) | `Obfuscated_Input`: `11.47%` / `60.99%` (`204.5k` E)<br>`Repo_Preexisting_LLM`: `13.54%` / `62.01%` (`47.8k` E)<br>`Qwen2.5-Coder-7B`: `10.29%` / `59.20%` (`71.1k` E)<br>`SK²Decompile P1/P2`: Semantic `12.5%–75.0%` theo nhóm | Chênh **-50% đến -53%** BLEU và **-10% đến -13%** Semantic so với `ChatDEOB-7B` SFT (`05b`) |
| **`SK²Decompile` Re-Compilation / Re-Exec** | `HumanEval-C` Paper (clean): **`69.00%` Re-exec**<br>`SK²Decompile-EDA` Run 3 (clean, `-O0`..`-O3`): **`76.90%` P1 / `53.62%` P2 Re-comp**; **`38.45%` P1 / `29.28%` P2 Re-exec** | `BinDeObfBench` Run 1 (obf `-O0`):<br>P1: **`36.36%` (`8/22`)** Re-comp<br>P2: **`0.00%` (`0/22`)** Re-comp | P1 giảm **`-40.54%`** Re-comp khi gặp làm rối; P2 sụp về **`0%`** do dính liền từ khóa không có `Ġ` |
| **`AutoDecompiler-30B` Multi-turn Build Rate** | Không có mốc chính thức trên `BinDeObfBench` (đây là **đóng góp thực nghiệm chéo mới** theo `plan.md`) | `pseudocode (N=22)`: **`27.27%`** (`24.31%` macro), `68.18%` stuck<br>`raw_asm (N=10, -O0 sạch)`: **`80.00%`** (`81.25%` macro), `2/2` `divergent=True` | Chứng minh đầu vào làm rối đánh sập multi-turn feedback (`0` ca sửa qua Turn 2–3) |

### 5 Nguyên Nhân Gốc Rễ Của Khoảng Cách (Gap Analysis)
1. **Quy mô & Độ lệch của gói Zenodo (`22` mẫu `-O0` vs. `2.1M` đa tầng/đa mức tối ưu):** Tập sample Zenodo chỉ là `16` tệp ví dụ nhỏ lẻ (`0.2%–0.8%` mục tiêu `500` mẫu/cấu hình), toàn bộ ở `-O0`, hàm ngắn và thuộc tập `codellama-70b-instruct`. Ngoài ra trong `05b`, việc không dùng trọng số fine-tuned contrastive cho `Qwen2.5-Coder-1.5B` (chỉ có trên máy tác giả) và dùng công thức fusion trên tập chuẩn `22` mẫu tạo độ nhạy khác với bộ `500` mẫu/cấu hình của bài báo.
2. **Khoảng cách Zero-shot vs. SFT chuyên biệt (`Qwen2.5-Coder-7B` vs. `ChatDEOB-7B`):** Cả hai dùng cùng kiến trúc nền `Qwen2.5-Coder-7B`, nhưng `ChatDEOB` trong bài báo được SFT chuyên biệt cho giải làm rối (giữ nguyên tên biến/luồng đúng chuẩn IDA) nên đạt `63.97%` BLEU, trong khi `Qwen2.5-Coder-7B` zero-shot viết lại tự do làm giảm BLEU (`10.29%`) dưới cả sàn đầu vào (`11.47%`).
3. **Sụp đổ OOD & Lỗi Tokenization Phase 2 của `SK²Decompile` (`8/22` $\to$ `0/22`):** `sk2decompile-ident-6.7b` được huấn luyện trên IR xuất ra từ dữ liệu sạch `ida_pseudo_norm`; khi gặp các cấu trúc làm rối (`switch` phẳng `FLA`, `dword_` `BCF`, `alloca`), Phase 2 sinh ra mã C bỏ toàn bộ khoảng trắng (mà cũng không dùng token `Ġ`), phá hủy toàn bộ `8/8` ca vừa biên dịch được ở Phase 1.
4. **Suy biến lặp vô hạn tại `TEMPERATURE=0.0` & giới hạn `MAX_TOKENS=1280` của `AutoDecompiler-30B`:** Trước các hàm `MBA`/`BCF`/`ImmMove` bị phình tới `67–262 LOC` (với hàng loạt biến stack `v1..v100`), `AutoDecompiler-30B` rơi vào vòng lặp khai báo `edx_2..edx_280` hoặc `x1..x385`, cạn `1280` tokens ở cả 3 lượt nên GCC feedback không giúp hội tụ (`0` ca được cứu).
5. **Thiên lệch nguồn `raw_asm` sạch (`10` mẫu):** Vì không có binary làm rối gốc, nhánh `raw_asm` chạy trên hợp ngữ `-O0` sạch nên build cao (`80%`), nhưng vẫn phơi bày *Measurement Paradox* (`100%` ca thực thi được `18b7da1624f80ee0` và `e45a420e74a873b5` sai logic hoàn toàn).

---

## 6. Đánh Giá Kết Quả, Hạn Chế & Gợi Mở Định Hướng Nghiên Cứu (Tiền DR-DAR)

### 6.1. Đánh giá Kết quả Đạt được ở Lần 1
- **Thành công về mặt kỹ thuật pipeline:** Toàn bộ 5 notebook (`05a` $\to$ `07`) đã vận hành trơn tru đầu-cuối trên Kaggle Cloud (`2× T4`) sau khi xử lý triệt để các sự cố `05b` VRAM OOM, `06a` vLLM `spawn`, `06b` CUDA 12/13 `llama-cpp-python` và gắn tự động `bindeobf-utils`.
- **Thành công về phát hiện khoa học (tạo dữ liệu khảo sát ban đầu để tìm kiếm định hướng cho DR-DAR):**
  1. Định lượng chính xác chi phí tính toán trên Kaggle (`AutoDecompiler-30B` tốn `~4.72 GPU-h/100 mẫu`, đắt gấp **~10×** so với `SK²Decompile`).
  2. Tái khẳng định **Nghịch lý Readability–Correctness** của `SK²Decompile`: Phase 2 phá hủy `100%` (`8/8`) mẫu biên dịch được của Phase 1 dưới tác động của mã làm rối.
  3. Chứng minh thực nghiệm sự bất lực của **Multi-turn GCC Feedback** khi gặp mã giả làm rối nặng (`0/22` ca được sửa thêm sau Turn 1, `68.18%` `stuck_loop`), đặc biệt sụp đổ `0%` khi gặp `BCF`/`FLA` — bác bỏ giả định rằng chỉ cần dùng mô hình 30B + compiler loop trên mã giả IDA là đủ vượt qua obfuscation.
  4. Ghi nhận bằng chứng trực tiếp của **Measurement Paradox** trên `AutoDecompiler`: build đỗ nhưng sai hoàn toàn hành vi (`divergent=True` trên `2/2` ca thực thi) hoặc lách trình biên dịch bằng inline `asm(...)`.

### 6.2. Hạn chế Cần Khắc phục & Đề xuất Tinh chỉnh cho Lần Chạy 2 (Run 2)

| Hạn chế ở Lần 1 | Phương án Tinh chỉnh Đề xuất cho Lần 2 (Run 2) | Tác động kỳ vọng |
| :--- | :--- | :--- |
| **1. Cỡ mẫu Zenodo quá nhỏ (`22` mẫu, toàn bộ `-O0`, đã tiền lọc)** | Dùng trực tiếp trình cài đặt `tigress_4.0.11-1_all.deb` + OLLVM (trong `ObfuscatedCompilation/`) biên dịch và làm rối `200–300` hàm C chuẩn từ `HumanEval-C` / `CodeNet` trên **đủ 4 mức `-O0..-O3`** | Có quy mô thống kê vững chắc, đo được **Survivorship Bias thật** của IDA/Ghidra/angr trên binary chưa lọc, và phủ đủ đường cong `Axis 1` từ `-O0` đến `-O3` |
| **2. Thiếu binary làm rối thật cho nhánh `raw_asm` (`06b`)** | Xuất trực tiếp tệp ELF/PE nhị phân đã làm rối ở bước trên, tháo mã `objdump -d` để đưa **Raw Assembly bị làm rối thực sự** vào `06b` và gắn kèm unit-test (`assert`) | Đối chứng công bằng `Obf Pseudocode` vs. `Obf Raw ASM`, đo trực tiếp **`Matched Rate`** và **`Crash Absence`** trên toàn bộ tập mẫu |
| **3. Phase 2 `SK²Decompile` dính từ khóa không có `Ġ` (`0/22` build)** | Kiểm tra lại cấu hình prompt/tokenizer `sk2decompile-ident-6.7b` (đối chiếu cách gọi từ `SK2Decompile-EDA`), bổ sung bộ **AST-preserving C formatter / keyword-type spacer có kiểm chứng `tree-sitter`** chỉ chèn khoảng trắng sau kiểu chuẩn khi không chạm định danh, và giữ báo cáo tách riêng P1 IR vs. P2 | Cứu lại biên dịch cho những ca P1 đã đúng cấu trúc (`>= 36%`), đánh giá đúng đóng góp thật của P2 mà không làm hỏng từ khóa C |
| **4. `AutoDecompiler-30B` lặp vô hạn (`edx_2..`, `x1..x385`) ở `Temp=0.0`** | Thêm `repeat_penalty=1.12` (trong `llm.create_completion`) + detector phát hiện vòng lặp khai báo quá 25 dòng liên tiếp để dừng sớm / ép tái sinh ở `temperature=0.2` ở Turn 2–3; nâng `MAX_TOKENS=2048` với hàm $>100$ LOC | Giảm tỷ lệ `stuck_loop` (`68.18%`), kiểm chứng công bằng liệu multi-turn GCC có cứu được lỗi kiểu đơn giản khi hết suy biến lặp |

### 6.3. Gợi Mở Định Hướng Nghiên Cứu Cho DR-DAR (Chưa Triển Khai)
Thực nghiệm Lần 1 **chỉ là bước chạy thử nghiệm các framework sẵn có (`BinDeObfBench`, `SK²Decompile`, `AutoDecompiler-30B`), chưa phải là hệ thống DR-DAR**. Tuy nhiên, các điểm gãy thu được gợi mở 3 hướng nghiên cứu tiềm năng cần cân nhắc khi thiết kế DR-DAR ở giai đoạn sau:
1. **Tiền xử lý chuẩn hóa ranh giới & lược nhiễu làm rối (thay cho phụ thuộc IDA Pseudocode thô):** Vì `100%` mẫu chứa `BCF`/`FLA` trên `pseudocode` đánh sập `AutoDecompiler` (`0%` build) và làm `SK²Decompile` sụp về `0%` ở Phase 2, một hướng đáng khảo sát cho DR-DAR là chuẩn hóa CFG và cắt bỏ nhánh bất biến mờ (Opaque/BCF) **trước khi** đưa vào LLM thay vì đẩy toàn bộ `255 LOC` phình to trực tiếp.
2. **Khôi phục khung stack & bí danh con trỏ (Stack Frame & Pointer Alias Reconstruction):** Case Study 3 (`sub_4011B0`) và `cmp_str` (`sub_4011C0`) cho thấy phép trỏ chồng stack `*(&v8 - 4)` và địa chỉ hằng `0x404094` khiến cả LLM 6.7B lẫn 30B phát sinh `type_or_symbol_error` lặp vô hạn; đây là nút thắt tiềm năng cần xử lý ở tầng tiền xử lý trước suy luận LLM.
3. **Kết hợp kiểm định tương đương thực thi / IR (khắc phục Measurement Paradox):** Hai pha tách biệt của `SK²Decompile` cho thấy ý tưởng *Structure $\to$ Naming* giảm chi phí khoảng **~10×**, nhưng thiếu bước kiểm định tương đương thực thi sau Phase 2 và cơ chế chống phá vỡ cú pháp khiến tỷ lệ đúng tụt về `0%`. Do đó, hướng kết hợp kiểm định IR và chạy đối chứng cặp thực thi là giả thuyết quan trọng cần thử nghiệm cho DR-DAR để nâng `Matched Rate` thực sự thay vì tối ưu ảo `Build Rate`.
