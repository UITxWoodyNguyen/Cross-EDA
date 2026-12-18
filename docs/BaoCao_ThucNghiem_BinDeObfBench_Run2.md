# Báo Cáo Thực Nghiệm BINDEOFBENCH-EDA — Lần Chạy 2 (Run 2)

> **Dự án:** `Malw-Obf-LLM / BINDEOFBENCH` *(Pha 4 Tasks 6–7 & Pha 5 Task 8 theo [plan.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/plan.md))*  
> **Đối tượng nghiên cứu:** Tập kiểm chuẩn giải làm rối mã nhị phân **BinDeObfBench** mở rộng đa mức tối ưu (`-O0..-O3`, **`230` mẫu**: `22` `zenodo_official` + `160` `tigress_compiled` + `48` `synthetic_c_obf`), đánh giá chéo **SK²Decompile (6.7B 2-Phase)** và **AutoDecompiler-30B-Q4_K_M (`pseudocode` vs. `raw_asm` ELF làm rối)**.  
> **Định vị thực nghiệm (Tiền DR-DAR):** Đây là vòng chạy thử nghiệm các framework và mô hình sẵn có (`BinDeObfBench`, `Qwen2.5-Coder`, `SK²Decompile`, `AutoDecompiler-30B`) nhằm khảo sát giới hạn thực tế và **tìm kiếm định hướng nghiên cứu cho DR-DAR** — **chưa phải là triển khai hay đánh giá hệ thống DR-DAR**.  
> **Nguồn dữ liệu Lần 2:** Toàn bộ tệp kết quả lưu tại `BINDEOFBENCH/Output-Run2/` (`05a`, `05b`, `06a`, `06b`, `07`) và đối chứng với [BaoCao_ThucNghiem_BinDeObfBench_Run1.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/BaoCao_ThucNghiem_BinDeObfBench_Run1.md).  
> **Nguyên tắc học thuật:** Mọi con số, tỷ lệ, log thời gian và trích đoạn lỗi đều lấy nguyên văn từ các tệp đầu ra thực tế; các giới hạn kỹ thuật (như dương tính giả từ marker `__asm__` của Tigress và trùng tên hàm `func0`) được chỉ rõ minh bạch.

---

## Mục Lục

1. [Thay Đổi & Thiết Lập Cho Lần Chạy Thứ 2](#1-thay-đổi--thiết-lập-cho-lần-chạy-thứ-2)
2. [Kiến Trúc Thực Nghiệm & Flow Thực Thi](#2-kiến-trúc-thực-nghiệm--flow-thực-thi)
3. [Kết Quả Thực Nghiệm Lần 2 (`05a`, `05b`, `06a`, `06b`, `07`)](#3-kết-quả-thực-nghiệm-lần-2-05a-05b-06a-06b-07)
4. [So Sánh Chi Tiết Lần 1 vs. Lần 2](#4-so-sánh-chi-tiết-lần-1-vs-lần-2)
5. [Đánh Giá Kết Quả, Hạn Chế & Gợi Mở Định Hướng Nghiên Cứu (Tiền DR-DAR)](#5-đánh-giá-kết-quả-hạn-chế--gợi-mở-định-hướng-nghiên-cứu-tiền-dr-dar)

---

## 1. Thay Đổi & Thiết Lập Cho Lần Chạy Thứ 2

### 1.1. Các nâng cấp kỹ thuật khắc phục 4 hạn chế của Lần 1
Các nâng cấp được triển khai theo [guide-v2.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/guide-v2.md) mà giữ nguyên không sửa [env_config.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/env_config.py) và [05b_bindeobf_baseline_metrics_repro.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05b_bindeobf_baseline_metrics_repro.ipynb):

| Vấn đề ở Lần 1 | Thay đổi kỹ thuật ở Lần 2 | Tệp thực hiện |
| :--- | :--- | :--- |
| **1. Cỡ mẫu Zenodo quá nhỏ** (`22` mẫu, `100% -O0`) | Giữ nguyên `22` mẫu `zenodo_official` và mở rộng `208` biến thể `-O0..-O3` từ `12` bài `HumanEval-C` (`humaneval_normsrcpseudo.json`): cài trực tiếp **`tigress_4.0.11-1_all.deb`** tạo `160` mẫu `tigress_compiled` (`FLA`, `MBA`, `Opaque`, `FLA_MBA_Opaque`) + `48` mẫu `synthetic_c_obf` (`BCF`). Vá lỗi `TypeError` khóa `index` dạng chuỗi, bổ sung `--InitOpaqueStructs=list`, trích riêng phần hàm giữa `BEGIN/END FUNCTION-DEF` để tránh nhét ~3.200 dòng glibc headers vào `obfuscated_pseudo_code` | [05a_bindeobf_data_eda_survivorship.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05a_bindeobf_data_eda_survivorship.ipynb) |
| **2. Nhánh `raw_asm` thiếu nhị phân làm rối thật** (`06b` phải dùng `-O0` sạch) | `05a` biên dịch từng biến thể qua `gcc -O0..-O3 -c`, chạy `strip --strip-debug`, trích đoạn hợp ngữ hàm `<func0>:` từ `objdump -d` (`asm_origin = "obfuscated_elf"`). Bổ sung nhánh chạy unit-test `assert` (`test_code`) vào `check_execution_equivalence()` để đo trực tiếp `Matched Rate` | [05a](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05a_bindeobf_data_eda_survivorship.ipynb), [bindeobf_metrics.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/bindeobf_metrics.py), [06b](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06b_cross_exp_autodecompiler_obf.ipynb) |
| **3. `SK²Decompile` P2 dính liền từ khóa không có `Ġ`** (`0/22` build) | Thêm `restore_compact_c_spacing()` bảo vệ `_SAFE_PREFIX_PATTERN` (`int32_t`, `internal`, `charset`, `return_val`), tách đo song song **Raw vs. Safe-Spaced** (`rescued_by_safe_spacer_p1/p2`) và re-exec `assert` (`p1_exec_ok` vs. `p2_exec_ok`) | [code_sanitizer.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/code_sanitizer.py), [06a_cross_exp_sk2decompile_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06a_cross_exp_sk2decompile_obf.ipynb) |
| **4. `AutoDecompiler-30B` lặp vô hạn tại `Temp=0.0`** (`68.18%` stuck) | Nâng `MAX_SAMPLES = 80` (`22` Zenodo + `58` mẫu `-O0..-O3`), đặt `REPEAT_PENALTY = 1.12`, `RETRY_TEMPERATURE = 0.2`, `MAX_TOKENS = 1536` (`MAX_TOKENS_LONG = 2048` khi `obf_loc > 100`), thêm `detect_degenerate_loop()` ép viết lại gọn | [code_sanitizer.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/code_sanitizer.py), [06b_cross_exp_autodecompiler_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06b_cross_exp_autodecompiler_obf.ipynb) |
| **5. Biểu đồ & Bảng tổng hợp `07`** | Tách 4 đường `-O0..-O3` trên Axis 1, thêm cột `Matched Rate %` trên Axis 2, tính `GPU-h/100 mẫu` thực tế từ `sk2_bindeobf_time.log` trên Axis 4 | [07_cross_failure_analysis_and_drdar_charts.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/07_cross_failure_analysis_and_drdar_charts.ipynb) |

### 1.2. Thiết lập hạ tầng Kaggle Cloud (`2× NVIDIA Tesla T4`)
- **Phân tách GPU/CPU:** `05a` và `07` chạy **CPU (`None`)** (0h GPU); `05b` (với `Qwen2.5-Coder-7B` + `1.5B` Embedding), `06a` (`vLLM` FP16 TP=2), và `06b` (`llama-cpp-python==0.3.37` CUDA `cu121`) chạy **`2 × NVIDIA Tesla T4` (`32 GB` VRAM)**.
- **4 Kaggle Datasets Input:** `bindeobfbench` (`BinDeobfBench.gz` + `tigress_4.0.11-1_all.deb`), `sk2decompile-autodecomp-repos` (cần cho `humaneval_normsrcpseudo.json`), `AutoDecompiler-30B-pscode-Q4_K_M` (`18.56 GB`), và `bindeobf-utils` (v2). Cache HF và giải nén đều ghi vào `/kaggle/tmp/`.

---

## 2. Kiến Trúc Thực Nghiệm & Flow Thực Thi

Luồng thực thi 5 chặng liên hoàn sử dụng chung một bản chụp đầu vào chuẩn hóa `bindeobf_stratified_eval.jsonl` xuất từ `05a` để đảm bảo đối chứng nhất quán:

```mermaid
flowchart TD
    SRC["Kaggle Datasets: BinDeObfBench + HumanEval-C + Tigress 4.0.11"] --> N05A["05a CPU: Trich xuat + Bien dich O0..O3 + ELF strip/objdump"]
    N05A -->|"230 mau: 22 Zenodo + 160 Tigress + 48 Synthetic BCF"| N05B["05b T4x2: Qwen-7B / 1.5B Fusion & 4D Metrics (N=230)"]
    N05A -->|"230 mau (215 test assert)"| N06A["06a vLLM T4x2: SK2 P1 -> BPE Decode -> P2 + Safe Spacer (N=230)"]
    N05A -->|"80 mau pcode + 68 mau raw_asm (58 obf ELF + 10 Zenodo)"| N06B["06b llama.cpp T4x2: AutoDecompiler-30B Multi-Turn + Anti-Loop"]
    N05B --> N07["07 CPU: Tong hop 4 Truc + Phan tach Loi + 6 Case Studies"]
    N06A --> N07
    N06B --> N07
```

- **Chặng 1 (`05a`):** Hợp nhất `22` mẫu Zenodo và `208` mẫu mở rộng `-O0..-O3` đã xác thực qua chạy thử `test_code` (`assert`), xuất `bindeobf_stratified_eval.jsonl` (`230` mẫu) cùng [bindeobf_eda_inventory.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/05a/outputs/bindeobf_eda_inventory.csv) và [bindeobf_survivorship_bias.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/05a/outputs/bindeobf_survivorship_bias.csv).
- **Chặng 2 (`05b`):** Chấm 4 thước đo (BLEU, Dual-Semantic $\alpha=0.55$, $\Delta H$, Halstead Effort) trên đủ `230` mẫu cho `Clean_Reference`, `Obfuscated_Input_Floor`, `Local_Qwen2.5_Coder_7B`, cùng `Repo_Preexisting_LLM` (`22` mẫu Zenodo).
- **Chặng 3 (`06a`):** Chạy tuần tự 2 subprocess `vLLM` độc lập (`sk2decompile-struct-6.7b` $\to$ BPE decode $\to$ `sk2decompile-ident-6.7b`), chấm biên dịch ở hai chế độ **Raw vs. Safe-Spaced** và re-executability qua `test_code` trên `215` mẫu có `assert`.
- **Chặng 4 (`06b`):** Lấy `80` mẫu (`22` Zenodo + `58` mẫu mở rộng cân bằng `-O0..-O3`), chạy song song `pseudocode` (`N = 80`) và `raw_asm` (`N = 68`, gồm `58` ELF làm rối thật + `10` Zenodo `-O0`) qua tối đa 3 lượt GCC feedback với `REPEAT_PENALTY = 1.12`.
- **Chặng 5 (`07`):** Gom log và CSV từ 4 notebook vào [cross_exp_degradation.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/07/outputs/cross_exp_degradation.csv), [drdar_case_studies.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/07/outputs/drdar_case_studies.md) *(ghi nhận các case lỗi của hai framework sẵn có `SK²Decompile` & `AutoDecompiler-30B`, không phải đầu ra DR-DAR)* và 4 biểu đồ 300 DPI.

---

## 3. Kết Quả Thực Nghiệm Lần 2 (`05a`, `05b`, `06a`, `06b`, `07`)

### 3.1. Phân bố Dữ liệu & Kiểm toán Survivorship (`05a`)
Tổng hợp từ [bindeobf_survivorship_bias.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/05a/outputs/bindeobf_survivorship_bias.csv): tổng cộng **`230` mẫu** (`O0: 74`, `O1: 52`, `O2: 52`, `O3: 52`), tăng **`10.45×`** so với Lần 1:

| Nguồn dữ liệu (`data_origin`) | Kỹ thuật làm rối | Mức tối ưu | Tổng mẫu | Tỷ lệ phình LOC (trung bình) | Broken flag (%) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `zenodo_official` | 12 cấu hình (L1–L6 + Malware) | `O0` | `22` | `0.11×–21.25×` | `0.0%` (`0/22`) |
| `synthetic_c_obf` | `BCF` (`12` hàm × `4` opt) | `O0..O3` | `48` | `22.08` LOC (`0.56×–0.95×`) | `0.0%` (`0/48`) |
| `tigress_compiled` | `MBA` (`12` hàm × `4` opt) | `O0..O3` | `48` | `35.67` LOC (`0.91×–1.53×`) | `0.0%` (`0/48`) |
| `tigress_compiled` | `FLA` (`12` hàm × `4` opt) | `O0..O3` | `48` | `103.58` LOC (`2.64×–4.46×`) | `0.0%` (`0/48`) |
| `tigress_compiled` | `Opaque` (`12` hàm × `4` opt) | `O0..O3` | `48` | `81.00` LOC (`2.07×–3.48×`) | `100.0%`* (`inline_asm`) |
| `tigress_compiled` | `FLA_MBA_Opaque` (`4` hàm × `4` opt) | `O0..O3` | `16` | `147.25` LOC (`5.21×–7.18×`) | `100.0%`* (`inline_asm`) |
| **Tổng cộng** | **17 cấu hình** | **`O0: 74`, `O1..O3: 52/mức`** | **`230`** | — | — |

*\*Lưu ý kiểm toán minh bạch:* Do `TRY_ANGR_LIFTER = False`, `obfuscated_pseudo_code` của `tigress_compiled` là mã nguồn C sau Tigress; cờ `broken_rate_pct = 100%` trên `Opaque` và `FLA_MBA_Opaque` là **dương tính giả** vì Tigress `InitOpaque` chèn chú thích `__asm__ volatile ("##_ANNOTATION_...")` kích hoạt bộ dò `has_inline_asm`, không phải vỡ khung stack IDA Pro. Ngoài ra, cột `unique_functions = 1` ở các nhóm mở rộng vì cả 12 bài `HumanEval-C` đều dùng tên hàm `func0`.

![05a Phân bố mẫu và độ phình LOC Lần 2](../Output-Run2/05a/charts/05a_eda_distribution_and_bias.png)

### 3.2. Bộ Thước Đo 4 Chiều & Baseline (`05b`)
Số liệu từ [bindeobf_author_comparison.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/05b/outputs/bindeobf_author_comparison.csv) trên tập `Stratified_ALL` (`N = 230` mẫu):

| Hệ thống đánh giá | Vai trò / Tập mẫu | BLEU (%) ↑ | Semantic Fusion (%) ↑ | Delta Entropy ($\Delta H$) | Halstead Effort ($E$) ↓ |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`Clean_Reference`** | Mã giả sạch tham chiếu (`N=230`) | `100.00` | `99.99` | `4.83` | `41,530.31` |
| **`Obfuscated_Input_Floor`** | Mã làm rối đầu vào (`N=230`) | `7.45` | `62.40` | `4.85` | `84,796.50` |
| **`Local_Qwen2.5_Coder_7B`** | Zero-shot `Qwen2.5-Coder-7B` (`N=230`) | **`8.86`** *(+1.41)* | `61.89` *(-0.51)* | **`4.72`** *(-0.13)* | **`54,125.22`** *(-36.2%)* |
| **`Repo_Preexisting_LLM`** | Đầu ra sẵn có (`22` mẫu Zenodo) | `13.54` | `62.00` | `4.85` | `47,830.65` |
| *Mốc bài báo (`SingleObf BCF`)* | `ChatDEOB-7B` / `D810` | `63.97` / `82.96` | `72.45` / — | — | — |

Trên tập `230` mẫu có độ dài hàm đồng đều hơn, `Qwen2.5-Coder-7B` zero-shot lần đầu **vượt mốc sàn BLEU** (`8.86%` so với `7.45%`) và giảm Halstead Effort **`-36.2%`**, nhưng vẫn giữ điểm yếu suy giảm ngữ nghĩa nhẹ (`61.89%` so với `62.40%`) do viết lại tự do không qua SFT chuyên biệt.

![05b So sánh 4D Baseline Metrics Lần 2](../Output-Run2/05b/charts/05b_4d_baseline_comparison.png)

### 3.3. Thực Nghiệm Chéo `SK²Decompile` 2 Pha (`06a`)
Số liệu từ [sk2_bindeobf_error_analysis.json](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/06a/logs/sk2_bindeobf_error_analysis.json) và [sk2_bindeobf_metrics.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/06a/outputs/sk2_bindeobf_metrics.csv) trên toàn tập `N = 230` mẫu (`215` mẫu có unit-test `assert`):

- **Toàn tập (`N = 230`):**
  - **Phase 1 IR:** Raw Build **`160/230` (`69.57%`)** $\to$ Safe-Spaced Build **`163/230` (`70.87%`)** (`rescued_by_safe_spacer_p1 = 3`); Re-executability: **`68/215` (`31.63%`)**.
  - **Phase 2 Skin:** Raw Build **`0/230` (`0.00%`)** (`210` `type_or_symbol_error` + `20` `other_compile_error`) $\to$ Safe-Spaced Build **`94/230` (`40.87%`)** (**`rescued_by_safe_spacer_p2 = 94`**); Re-executability: **`28/215` (`13.02%`)**.
  - **Chuyển trạng thái (Safe-Spaced):** `both_ok = 93`, `fixed_compile_by_phase2 = 1`, `broken_compile_by_phase2 = 70`, `both_fail = 66` *(so với Raw: `both_ok = 0`, `broken_compile_by_phase2 = 160`)*. Trên thực thi `assert` (`215` mẫu): `both_pass = 28`, **`broken_exec_by_phase2 = 40`**, `fixed_exec_by_phase2 = 0`, `both_fail = 147`.

| Nhóm nguồn & Kỹ thuật | Số mẫu | P1 Raw Build (%) | P1 Safe-Spaced (%) | P2 Raw Build (%) | P2 Safe-Spaced (%) | P1 Exec (%) | P2 Exec (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `synthetic_c_obf / BCF` (`O0..O3`) | `48` | `66.67` | `66.67` | `0.00` | `0.00` | `66.67` | `0.00` |
| `tigress_compiled / MBA` (`O0..O3`) | `48` | `100.00` | `100.00` | `0.00` | **`91.67`** | `33.33` | `33.33` |
| `tigress_compiled / FLA` (`O0..O3`) | `48` | `83.33` | `83.33` | `0.00` | **`58.33`** | `33.33` | `25.00` |
| `tigress_compiled / Opaque` (`O0..O3`) | `48` | `41.67` | `41.67` | `0.00` | `8.33` | `8.33` | `0.00` |
| `tigress_compiled / FLA_MBA_Opaque` (`O0..O3`) | `16` | `75.00` | `75.00` | `0.00` | `50.00` | `0.00` | `0.00` |
| `zenodo_official` *(12 cấu hình, `O0`)* | `22` | `36.36` (`8/22`) | **`50.00`** (`11/22`) | `0.00` (`0/22`) | **`45.45`** (`10/22`) | `0.00` *(testable)* | `0.00` *(testable)* |
| **Tổng cộng (`N = 230`)** | **230** | **`69.57%`** | **`70.87%`** | **`0.00%`** | **`40.87%`** | **`31.63%`** (`68/215`) | **`13.02%`** (`28/215`) |

- **Hai nguyên nhân Phase 2 vẫn hỏng `70` ca dù có `restore_compact_c_spacing()`:**
  1. **Cạnh sót sau từ khóa qualifier (`48/48` mẫu `BCF`):** `static inta=7;`, `static int__gcov_array_size=11;`, `for(volatileintk=0;...)`, `returnarg0` — dấu cách sau `static`/`volatile` khiến regex neo đầu câu/khối chưa tách được `int...`, còn từ khóa `returnarg0` không nằm trong bảng từ khóa tách.
  2. **Suy biến cấu trúc thật của Phase 2:** Trên `FLA_MBA_Opaque` và `Opaque`, Phase 2 rơi vào vòng lặp ngoặc `{{{{...`, `while(1){while(1){...` hoặc khai báo lại tham số hàm (`int func0(int*a,int n){...int n;...}`).
- **Hiệu năng ([sk2_bindeobf_time.log](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/06a/logs/sk2_bindeobf_time.log)):** P1 (`load=426.29s`, `inf=1899.67s`, `67.08 tok/s`); P2 (`load=390.50s`, `inf=1253.51s`, `87.61 tok/s`); tổng inference **`3,153.18s` (`52.55 phút`)**, chuẩn hóa **`0.38 GPU-h / 100 mẫu`**.

### 3.4. Thực Nghiệm Chéo `AutoDecompiler-30B` Đa Lượt (`06b`)
Tổng hợp từ [autodecomp_bindeobf_metrics.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/06b/outputs/autodecomp_bindeobf_metrics.csv) và [autodecomp_bindeobf_stuck_cases.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/06b/outputs/autodecomp_bindeobf_stuck_cases.csv):

| Chế độ & Nguồn dữ liệu | Số mẫu | Turn 1 Build (%) | Final Build (%) | Rescued (>T1) | Matched (%) | Divergent (%) | Stuck (%) | Degen Loop (%) | Crash Absence (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`pseudocode` — Mở rộng (`O0..O3`)** | `58` | `20.69` (`12/58`) | `22.41` (`13/58`) | `1` *(FLA_MBA_O0)* | **`20.69`** (`12/58`) | `1.72` (`1/58`) | `77.59` (`45/58`) | `6.90` (`4/58`) | `0.00` |
| **`pseudocode` — `zenodo_official`** | `22` | `36.36` (`8/22`) | **`40.91`** (`9/22`) | `1` *(SUB)* | `0.00` *(testable)* | — | `59.09` (`13/22`) | `9.09` (`2/22`) | `4.55` (`1/22`) |
| **Tổng `pseudocode` (`N = 80`)** | **80** | **`25.00%`** (`20/80`) | **`27.50%`** (`22/80`) | **`2`** | **`20.69%`** *(trên 58 mẫu)* | — | **`72.50%`** | **`7.50%`** | **`1.25%`** |
| **`raw_asm` — ELF làm rối thật (`O0..O3`)** | `58` | `13.79` (`8/58`) | **`15.52`** (`9/58`) | `1` *(MBA O1)* | **`0.00%`** (`0/58`) | `6.90` (`4/58`) | `84.48` (`49/58`) | `20.69` (`12/58`) | **`3.45%`** (`2/58`) |
| **`raw_asm` — `zenodo_official` (`-O0` sạch)** | `10` | `50.00` (`5/10`) | `50.00` (`5/10`) | `0` | `0.00` *(testable)* | `0.00` | `50.00` (`5/10`) | `10.00` (`1/10`) | `0.00` |
| **Tổng `raw_asm` (`N = 68`)** | **68** | **`19.12%`** (`13/68`) | **`20.59%`** (`14/68`) | **`1`** | **`0.00%`** | — | **`79.41%`** | **`19.12%`** | **`2.94%`** |

**Ba phát hiện trọng tâm của `06b` Lần 2:**
1. **Thực chất năng lực `raw_asm` trên nhị phân làm rối thật:** Khi loại bỏ điều kiện "hợp ngữ `-O0` sạch" của Run 1 để đưa `58` ELF stripped làm rối thật (`O0..O3`) vào `06b`, Final Build rơi xuống **`15.52%`** (`9/58`) và **`Matched Rate = 0.00%`** (`0/58` vượt qua bài kiểm thử `assert`).
2. **Bằng chứng sắc nét nhất của *Measurement Paradox* trên `tigress / MBA / raw_asm`:** Nhờ trình biên dịch `gcc -O2/-O3` tự rút gọn một phần biểu thức đại số MBA ở tầng assembly, Build Rate tăng từ `0.0%` (`-O0`) $\to$ `66.67%` (`-O1`, `-O2`) $\to$ `100.0%` (`-O3`), **nhưng `Matched Rate` giữ nguyên `0.0%` ở cả 4 mức** và tỷ lệ **"vá ẩn" (`Crash Absence`) tăng vọt lên `33.33%` (`-O2`) và `50.0%` (`-O3`)**.
3. **Hiệu quả có chừng mực của Anti-loop:** `REPEAT_PENALTY = 1.12` + `RETRY_TEMPERATURE = 0.2` khống chế tỷ lệ vòng lặp suy biến trên `pseudocode` xuống **`7.50%`** (`6/80`) và tạo ra những ca cứu lỗi sau Turn 1 đầu tiên (`2` ca `pseudocode`, `1` ca `raw_asm`), nhưng **`72.50%–79.41%`** số mẫu vẫn kẹt do sai cấu trúc kiểu và ngữ nghĩa hàm khi gặp `Opaque` / `FLA_MBA_Opaque`.

### 3.5. Tổng Hợp 4 Trục & Case Studies (`07`)

![Axis 1 Tác động của tối ưu hóa trình biên dịch -O0 đến -O3](../Output-Run2/07/charts/axis1_opt_impact.png)

![Axis 2 Nghịch lý đo lường trên AutoDecompiler và SK2Decompile](../Output-Run2/07/charts/axis2_measurement_paradox.png)

![Axis 3 Phân tách nguyên nhân thất bại theo cấu hình làm rối](../Output-Run2/07/charts/axis3_bindeobf_degradation_decomposition.png)

![Axis 4 Chi phí VRAM và GPU-hours trên Kaggle 2x T4](../Output-Run2/07/charts/axis4_kaggle_operational_cost.png)

- **Trục 1 (`axis1_opt_impact.png`):** Lần đầu phủ đủ đường cong `-O0..-O3` cho cả 4 hệ thống. Nhánh `AutoDecompiler Raw ASM` phản ánh biến thiên thật của ELF ở `-O0..-O3` (`~24%` $\to$ `~20%` $\to$ `~13%` $\to$ `~23%`), trong khi hai đường `SK²` phẳng trên `-O1..-O3` (`P1 ~73.1%`, `P2 ~41.7%`) do đầu vào `obfuscated_pseudo_code` của tập mở rộng giống nhau ở tầng mã nguồn (`TRY_ANGR_LIFTER = False`).
- **Trục 2 (`axis2_measurement_paradox.png`):** Khắc họa rõ độ lệch giữa Build Rate và Matched Rate: ở `raw_asm`, trung bình macro Build đạt `~26%` nhưng `Matched Rate = 0.0%` và `Crash Absence ~3.0%`; ở `pseudocode`, Build đạt `~24.5%`, `Matched ~17.4%` và `Crash Absence ~1.6%`.
- **Trục 3 (`axis3_bindeobf_degradation_decomposition.png` & [cross_exp_degradation.csv](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/07/outputs/cross_exp_degradation.csv)):** Phân tách rõ lỗi tầng `LLM Reasoning` ở mọi nhóm không gắn cờ `__asm__`, nhưng đồng thời cho thấy thanh đỏ `100%` (cộng vượt `108.3%` tại `FLA_MBA_Opaque` vì một ca vừa gắn cờ broken vừa được `AutoDecompiler` build) bắt nguồn từ chú thích `__asm__` của Tigress.
- **Trục 4 (`axis4_kaggle_operational_cost.png`):** Với `N=230`, `SK²Decompile` đạt **`~0.38 GPU-h / 100 mẫu`** (`25.4 GB` VRAM); trong khi `AutoDecompiler-30B` sau khi nâng `MAX_TOKENS = 1536/2048` tăng lên **`~7.70 GPU-h / 100 mẫu`** (`21.5 GB` VRAM) — **đắt gấp ~20×**.
- **Tóm tắt Case Studies ([drdar_case_studies.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run2/07/outputs/drdar_case_studies.md) — tổng hợp case lỗi của `SK²Decompile` & `AutoDecompiler-30B`, phục vụ khảo sát tiền DR-DAR):** Trong 6 case trích xuất (Cases 1–5 `Tigress FLA_MBA_Opaque` trên `func0` và Case 6 `sub_4011C0` Zenodo `BCF`), Case 1–3 minh họa hiện tượng `SK²` lặp `while(1){` hoặc mất dấu cách `intintfunc0`, Case 4 cho thấy `SK²` giữ nguyên chuỗi `__asm__volatile("##_ANNOTATION_...")` rồi `int` dính liền khiến GCC báo lỗi, còn Case 1 ở `AutoDecompiler` minh họa một ca **build đỗ ở Turn 2 bằng chuỗi khai báo `_TIG_iO_...__i3..__i17` nhưng sai hoàn toàn hành vi (`divergent=True`)**.

---

## 4. So Sánh Chi Tiết Lần 1 vs. Lần 2

| Chỉ tiêu so sánh | Lần 1 (`Output-Run1`) | Lần 2 (`Output-Run2`) | Biến động & Ý nghĩa |
| :--- | :---: | :---: | :--- |
| **Tổng cỡ mẫu & mức tối ưu** | `22` mẫu (`100% -O0`) | **`230` mẫu** (`-O0..-O3`: `74/52/52/52`) | **`+10.45×` quy mô**, có `160` ELF Tigress 4.0.11 thật |
| **`05b` `Qwen2.5-Coder-7B` BLEU vs. Floor** | `10.29%` vs. `11.47%` *(dưới sàn `-1.18%`)* | **`8.86%` vs. `7.45%`** *(vượt sàn **`+1.41%`**)* | Halstead giảm `-36.2%`, nhưng Sem vẫn giảm nhẹ (`-0.51%`) |
| **`06a` `SK²` — Tập chuẩn `Zenodo (N=22)`** | P1: `36.36%` (`8/22`)<br>P2: **`0.00%`** (`0/22`) | P1: **`50.00%`** (`11/22`)<br>P2: **`45.45%`** (`10/22`) | `restore_compact_c_spacing()` cứu **`+13.64%`** P1 và **`+45.45%`** P2 trên cùng 22 mẫu |
| **`06a` `SK²` — Toàn tập (`N=22` vs. `N=230`)** | P1: `36.36%`, P2: `0.00%` | P1: **`70.87%`** (`31.63%` exec)<br>P2: **`40.87%`** (`13.02%` exec) | Cứu `94` ca P2 (`0` $\to$ `94`); xác nhận P2 làm hỏng `40/68` ca đã pass `assert` ở P1 |
| **`06b` `AutoDecompiler` `pseudocode` (`Zenodo N=22`)** | Build: `27.27%` (`6/22`)<br>Stuck: `68.18%`, Rescued: `0` | Build: **`40.91%`** (`9/22`)<br>Stuck: **`59.09%`**, Rescued: `1` | Anti-loop + `MAX_TOKENS=1536/2048` tăng **`+13.64%`** build trên chính tập cũ |
| **`06b` `AutoDecompiler` `pseudocode` (Toàn tập)** | `27.27%` (`6/22`), `0` cứu | **`27.50%`** (`22/80`), **`20.69%` matched**, `2` cứu | Tỷ lệ suy biến lặp `degen` giảm xuống `7.50%` |
| **`06b` `AutoDecompiler` `raw_asm`** | `80.00%` (`8/10` `-O0` sạch), `0` cứu | **ELF làm rối thật (`58`): `15.52%` build, `0.00%` matched** (`Zenodo 10`: `50.0%`) | Run 2 chứng minh `80%` ở Run 1 là ảo giác từ assembly sạch |
| **Chi phí GPU (`GPU-h / 100 mẫu`)** | `SK²`: `~0.47` \| `AutoDecomp`: `~4.72` | `SK²`: **`0.38`** \| `AutoDecomp`: **`~7.70`** | Khoảng cách chi phí tăng từ `~10×` lên **`~20×`** |

---

## 5. Đánh Giá Kết Quả, Hạn Chế & Gợi Mở Định Hướng Nghiên Cứu (Tiền DR-DAR)

### 5.1. Những kết quả quan trọng đã đạt được ở Lần 2 (Khảo sát các framework hiện hành)
1. **Triển khai thành công pipeline nhị phân làm rối đa `-O0..-O3` trên Kaggle CPU:** Cài đặt và vận hành trực tiếp `Tigress 4.0.11` tạo `160` mẫu ELF làm rối thật cùng `215` unit-test `assert` tự động, loại bỏ hoàn toàn điểm mù chỉ có `-O0` và thiếu `raw_asm` làm rối của Lần 1.
2. **Kiểm chứng định lượng hiệu quả và giới hạn của hậu xử lý từ vựng (`restore_compact_c_spacing`):** Cứu được **`94/230` mẫu Phase 2** (từ `0%` lên `40.87%`) và `3` mẫu Phase 1 của `SK²Decompile`, nhưng ngay cả sau khi tách khoảng trắng hoàn chỉnh, Phase 2 vẫn đánh hỏng **`40/68` ca đã pass `assert` ở Phase 1** — khẳng định vấn đề nằm ở **biến đổi cấu trúc/tên hàm của Phase 2**, không chỉ ở tokenizer.
3. **Bác bỏ triệt để hiệu quả End-to-End Raw Assembly trên LLM đa lượt khi gặp làm rối:** `AutoDecompiler-30B` tốn **`7.70 GPU-h/100 mẫu`** trên hợp ngữ làm rối thật (`58` ELF) nhưng chỉ build được `15.52%`, **`Matched Rate = 0.00%`** và sinh thêm **`3.45%` ca "vá ẩn" (`Crash Absence`)** (tới `50%` trên `MBA -O3`).

### 5.2. Hạn chế của phép đo Lần 2 & Gợi mở hướng tìm kiếm cho DR-DAR (Chưa triển khai)
1. **Lỗ hổng nhỏ ở `restore_compact_c_spacing()` (`06a`):** Cần bổ sung tách tiền tố sau qualifier `static`/`volatile` (`static inta`, `volatile intk`) và từ khóa `return<ident>` (`returnarg0`) để không làm rớt oan toàn bộ `48/48` mẫu `BCF` ở Phase 2.
2. **Tách biệt tín hiệu dịch ngược thật (`TRY_ANGR_LIFTER = True`) & lọc dương tính giả `__asm__`:** Ở Lần 2, `obfuscated_pseudo_code` trên tập mở rộng chưa qua một decompiler nhị phân thực thụ (như `angr` hoặc Ghidra/IDA headless) nên đường `SK²` phẳng qua `-O1..-O3`, đồng thời `__asm__ volatile ("##_ANNOTATION_...")` của Tigress cần được tách khỏi nhóm lỗi `has_inline_asm` của IDA/angr.
3. **Định danh duy nhất cho hàm `HumanEval-C`:** Gắn thêm hậu tố chỉ số (`func0_he0`, hoặc gom nhóm theo `(file, function_name)`) để `unique_functions` phản ánh đúng `12` hàm khác nhau thay vì `1`.
4. **Gợi mở định hướng nghiên cứu cho DR-DAR (chưa xây dựng trong thực nghiệm này):** Thất bại `0.00% matched` của `AutoDecompiler` trên `raw_asm` và tỷ lệ gãy cấu trúc cao của các framework sẵn có khi gặp `FLA`/`Opaque` gợi ý các giả thuyết đáng khảo sát cho DR-DAR ở giai đoạn thiết kế tiếp theo: (a) tiền xử lý lọc nhiễu annotation/khối chết làm rối (`Opaque`), (b) khôi phục cấu trúc stack và bộ điều phối `switch` làm phẳng (`FLA`) trước khi sinh mã C, và (c) tích hợp kiểm định hành vi qua unit-test ở từng pha để phòng tránh *Measurement Paradox*.
