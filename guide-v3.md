# Hướng Dẫn Triển Khai & Thực Thi BINDEOFBENCH — Lần Chạy 3 / Final Run (`guide-v3.md`)

Tài liệu này hướng dẫn cấu hình môi trường Kaggle (`2× NVIDIA Tesla T4`) / Google Colab, gắn **Input cho từng notebook**, cập nhật `bindeobf-utils` v3 và chạy **Lần chạy 3 (Final Run — Phương án A)** nhằm hoàn tất bộ thực nghiệm khảo sát các framework hiện hành (`BinDeObfBench`, `Qwen2.5-Coder`, `SK²Decompile`, `AutoDecompiler-30B`) làm cơ sở tìm kiếm định hướng cho **DR-DAR** *(chưa phải triển khai DR-DAR)*.

---

## 1. Tổng Quan Nâng Cấp Run 2 → Run 3 (Phương án A)

| Vấn đề ở Lần 2 (Run 2) | Nâng cấp kỹ thuật cho Lần 3 (Final Run) | Tệp đã cập nhật |
| :--- | :--- | :--- |
| **1. `TRY_ANGR_LIFTER = False` & dương tính giả `__asm__` của Tigress** (`broken_rate=100%` trên `Opaque` / `FLA_MBA_Opaque`) | Bật **`TRY_ANGR_LIFTER = True`** + **`ANGR_TIMEOUT_S = 20`** (`lift_with_angr_timeout` bằng tiến trình `fork`) để dịch ngược thật các ELF đã `strip --strip-debug` ở `-O0..-O3`; lọc `__asm__ volatile ("##_ANNOTATION_...")` trong `_extract_tigress_function()` & `detect_decompiler_artifacts(..., lifter_backend=...)`; bổ sung `unique_tasks=("file", "nunique")` & `angr_failed_cnt` | [05a_bindeobf_data_eda_survivorship.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05a_bindeobf_data_eda_survivorship.ipynb), [code_sanitizer.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/code_sanitizer.py) |
| **2. Cạnh sót của `restore_compact_c_spacing()` đánh rớt `48/48` mẫu `BCF` ở `SK² P2`** (`static inta`, `volatileintk`, `returnarg0-...`) | Thêm `staticvolatileint`, `volatilelong`, `volatileint`, `staticint` vào `_COMPOUND_CTYPES`; thêm `"volatile"` + qualifier lookbehind `static\|const\|volatile\|unsigned\|signed\|register\|extern`; mở rộng tách `return<ident>` trước toán tử (vẫn giữ `_SAFE_PREFIX_PATTERN`); đồng bộ vào fallback inline của `06a` | [code_sanitizer.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/code_sanitizer.py), [06a_cross_exp_sk2decompile_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06a_cross_exp_sk2decompile_obf.ipynb) |
| **3. Chi phí `06b` tăng (`~7.70 GPU-h/100`) & tụt nhẹ Turn 1 do phạt lặp cố định** | Chuyển sang **Turn-adaptive penalty**: `REPEAT_PENALTY = 1.05` (Turn 1) $\to$ `REPEAT_PENALTY_RETRY = 1.15` + `RETRY_TEMPERATURE = 0.2` (Turn 2–3), và **`ENABLE_EARLY_STOP = True`** (dừng trước Turn 3 khi lặp 2 lần hoặc lỗi `(err_type, first_err_line)` trùng lượt trước) | [06b_cross_exp_autodecompiler_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06b_cross_exp_autodecompiler_obf.ipynb) |
| **4. Biểu đồ `Axis 3` cộng vượt `108.3%` & `Axis 2` tính macro** | Tính 3 cột loại trừ lẫn nhau (`axis3_lift_fail`, `axis3_llm_fail`, `axis3_recovered`) giúp **Axis 3 luôn cộng đúng `100%`**, vẽ **Axis 2** theo tỷ lệ **micro** từ trace gốc, và xuất bảng `micro_summary_by_origin.csv` | [07_cross_failure_analysis_and_drdar_charts.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/07_cross_failure_analysis_and_drdar_charts.ipynb) |

> [!NOTE]
> **Các tệp KHÔNG thay đổi ở Run 3:** [__init__.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/__init__.py), [env_config.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/env_config.py), [bindeobf_metrics.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/bindeobf_metrics.py), và [05b_bindeobf_baseline_metrics_repro.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05b_bindeobf_baseline_metrics_repro.ipynb) (chỉ cần chạy lại `05b` trên đầu ra `05a` mới của Run 3 để có điểm 4D trên pseudocode do `angr` dịch ngược).

---

## 2. Thiết Lập Môi Trường Kaggle Cloud (Env Setup)

### Bước 2.1. Cập nhật Kaggle Private Dataset `bindeobf-utils` (v3 — Bắt buộc)
1. Mở Kaggle → **Datasets** → chọn Private Dataset **`bindeobf-utils`**.
2. Nhấn **New Version** → tải lên lại **cả 4 tệp** trong [BINDEOFBENCH/utils/](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/) ([__init__.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/__init__.py), [env_config.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/env_config.py), [code_sanitizer.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/code_sanitizer.py), [bindeobf_metrics.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/bindeobf_metrics.py)).
3. Ghi Version Note *(ví dụ: `Run 3: qualifier+return compact spacer & Tigress annotation-safe artifact detector`)* → **Create**.

### Bước 2.2. Kiểm tra 4 Kaggle Datasets nền tảng (`wood1enqxyn`)
| Tên Dataset Kaggle | Đường dẫn mount | Vai trò trong Run 3 |
| :--- | :--- | :--- |
| **`bindeobfbench`** | `/kaggle/input/datasets/wood1enqxyn/bindeobfbench` | `22` mẫu Zenodo + `tigress_4.0.11-1_all.deb` |
| **`sk2decompile-autodecomp-repos`** | `/kaggle/input/datasets/wood1enqxyn/sk2decompile-autodecomp-repos` | Chứa `humaneval_normsrcpseudo.json` (**bắt buộc gắn cho `05a`**) |
| **`AutoDecompiler-30B-pscode-Q4_K_M`** | `/kaggle/input/datasets/wood1enqxyn/autodecompiler-30b-pscode-q4-k-m` | `AutoDecompiler-30B-pscode-Q4_K_M.gguf` (`18.56 GB`, gắn cho `06b`) |
| **`bindeobf-utils`** *(v3 mới)* | `/kaggle/input/datasets/wood1enqxyn/bindeobf-utils` | 4 module Python dùng chung trong `BINDEOFBENCH/utils/` |

### Bước 2.3. Quy tắc Runtime & Quỹ GPU (`30h / tuần`)
- **Lưu ý thay đổi quan trọng ở Run 3 (`05a`):** Dù dùng **`Accelerator: None` (CPU — 0h GPU)**, phiên **`05a` bắt buộc bật `Internet: On`** để notebook tự cài `pip install -q angr` cho bước dịch ngược ELF thật.
- **Tổng GPU ước tính cho Run 3 (~4.5–5.5h `GPU T4 x2`):** `05a` (`0h`), `05b` (`~0.4h`), `06a` (`~1.1h`), `06b` (`~3–3.5h` nhờ `ENABLE_EARLY_STOP = True`), `07` (`0h`).
- Luôn dùng **Save Version → Save & Run All (Commit)** hoặc nhấn **Stop Session** ngay sau khi hoàn tất phiên Interactive; giữ **`HF_HOME=/kaggle/tmp/hf_cache`** để không tràn hạn mức `20 GB` của `/kaggle/working/`. Tùy chọn thêm Secret **`HF_TOKEN`** khi chạy `05b`/`06a`.

---

## 3. Ma Trận Input — Cấu Hình Cell 2 — Output (`05a` → `07`)

### 3.1. Bảng gắn Input cho từng Notebook (`+ Add Input`)

| Bước | Notebook | Accelerator & Internet | Datasets (`Your Work / Datasets`) | Notebook Outputs (`Your Work / Notebooks`) | Thời gian ước tính |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **1** | **`05a_bindeobf_data_eda_survivorship.ipynb`** | **CPU (`None`)**<br>**`Internet: On`** *(cài `angr`)* | 1. `bindeobfbench`<br>2. `sk2decompile-autodecomp-repos`<br>3. `bindeobf-utils` *(v3)* | *(Không)* | ~15–25 phút (**0h GPU**) |
| **2** | **`05b_bindeobf_baseline_metrics_repro.ipynb`** | **`GPU T4 x2`**<br>`Internet: On` | 1. `bindeobf-utils` *(v3)* | **`05a`** *(Run 3 Version)* | ~20–25 phút |
| **3** | **`06a_cross_exp_sk2decompile_obf.ipynb`** | **`GPU T4 x2`**<br>`Internet: On` | 1. `bindeobf-utils` *(v3)* | **`05a`** *(Run 3 Version)* | ~1.1 giờ *(~`230` mẫu)* |
| **4** | **`06b_cross_exp_autodecompiler_obf.ipynb`** | **`GPU T4 x2`**<br>`Internet: On` | 1. `AutoDecompiler-30B-pscode-Q4_K_M`<br>2. `bindeobf-utils` *(v3)* | **`05a`** *(Run 3 Version)* | ~2.5–3.5 giờ *(`80` mẫu)* |
| **5** | **`07_cross_failure_analysis_and_drdar_charts.ipynb`** | **CPU (`None`)**<br>`Internet: Off` | 1. `bindeobf-utils` *(v3)* | **`05a`** + **`05b`** + **`06a`** + **`06b`** *(Run 3)* | ~3 phút (**0h GPU**) |

### 3.2. Tham số cấu hình Cell 2 (Smoke Test vs. Final Run 3)

| Notebook | Tham số chính tại Cell 2 | Smoke Test (~1h GPU) | Final Run 3 (Mặc định) |
| :--- | :--- | :---: | :---: |
| **`05a`** | `ENABLE_OBF_EXPANSION` / `EXPANSION_MAX_FUNCS` / `STRATIFIED_TARGET` | `True` / `4` / `80` | `True` / `12` / `240` |
| **`05a`** | `TRY_TIGRESS_DEB` / **`TRY_ANGR_LIFTER`** / **`ANGR_TIMEOUT_S`** | `True` / `True` / `20` | **`True` / `True` / `20`** |
| **`05b`** | `RUN_LOCAL_QWEN_BASELINE` / `USE_TRANSFORMER_EMBEDDING` / `MAX_EVAL_SAMPLES` | `True` / `True` / `60` | **`True` / `True` / `None`** |
| **`06a`** | `MAX_SAMPLES` / `MAX_NEW_TOKENS` / `CHECKPOINT_EVERY` | `30` / `1536` / `25` | **`None` / `1536` / `25`** |
| **`06b`** | `MAX_SAMPLES` / `INPUT_MODES` / `MAX_TURNS` | `20` / `["pseudocode", "raw_asm"]` / `3` | **`80` / `["pseudocode", "raw_asm"]` / `3`** |
| **`06b`** | **`REPEAT_PENALTY`** / **`REPEAT_PENALTY_RETRY`** / `RETRY_TEMPERATURE` / **`ENABLE_EARLY_STOP`** | `1.05` / `1.15` / `0.2` / `True` | **`1.05` / `1.15` / `0.2` / `True`** |

---

## 4. Quy Trình Thực Thi Từng Bước (`Bước 0 → Bước 5`)

1. **Bước 0 — Cập nhật & Import:** Upload **`bindeobf-utils` v3** (Bước 2.1), sau đó import 4 notebook vừa sửa (`05a`, `06a`, `06b`, `07`) lên Kaggle (giữ nguyên `05b`).
2. **Bước 1 — Chạy `05a` (`CPU`, `Internet: On`):**
   - Nhấn **Save & Run All (Commit)**.
   - **Log cần kiểm chứng:**
     - `[INFO] angr lifter enabled (timeout=20s per binary).`
     - `[Run 3 Expansion] Added ... verified obfuscated records from 12 HumanEval-C functions ... | Lifters: {'angr_decompiler': ..., 'angr_failed': ...}`
     - Bảng `bindeobf_survivorship_bias.csv` hiển thị đủ hai cột mới `unique_tasks` và `angr_failed_cnt` (`unique_tasks = 12` cho các nhóm mở rộng, không còn gộp thành `1`).
3. **Bước 2 — Chạy `05b` (`GPU T4 x2`, `Internet: On`):**
   - Gắn `bindeobf-utils` (v3) + Output **`05a`** (Run 3). Chờ hoàn tất để lấy `bindeobf_author_comparison.csv` và `bindeobf_4d_metrics_detail.csv` trên dữ liệu mới có `angr`.
4. **Bước 3 — Chạy `06a` (`GPU T4 x2`, `Internet: On`):**
   - Gắn `bindeobf-utils` (v3) + Output **`05a`** (Run 3).
   - **Log cần kiểm chứng:** Nhóm `synthetic_c_obf / BCF` ở Phase 2 thoát khỏi mức `0.00%` cũ (nhờ sửa `static inta` & `returnarg0`), và log in đầy đủ `Rescued by safe compact spacer: P1=..., P2=...` + `Exec Transitions (testable samples)`.
5. **Bước 4 — Chạy `06b` (`GPU T4 x2`, `Internet: On`):**
   - Gắn `AutoDecompiler-30B-pscode-Q4_K_M` + `bindeobf-utils` (v3) + Output **`05a`** (Run 3).
   - **Log cần kiểm chứng:** Cell 3 xác nhận `GPU offload: True`; Cell 5 xác nhận `asm_origin = 'obfuscated_elf'`; trace `autodecomp_bindeobf_trace.jsonl` có cột `early_stopped`. Nhấn **Stop Session** ngay nếu chạy Interactive.
6. **Bước 5 — Chạy `07` (`CPU`, `Internet: Off`):**
   - Gắn `bindeobf-utils` (v3) + toàn bộ 4 Output Run 3 (**`05a`**, **`05b`**, **`06a`**, **`06b`**).
   - **Kết quả cần kiểm tra & tải về `BINDEOFBENCH/Output-Run3/`:**
     - `outputs/micro_summary_by_origin.csv` *(bảng micro mới, đối chiếu trực tiếp với `Axis 2`)*
     - `outputs/cross_exp_degradation.csv` *(có `axis3_lift_fail`, `axis3_llm_fail`, `axis3_recovered`)*
     - `charts/axis1_opt_impact.png` *(đường `SK²` phản ánh biến thiên thật `-O0..-O3` từ `angr`)*
     - `charts/axis2_measurement_paradox.png` *(tỷ lệ micro khớp với trace)*
     - `charts/axis3_bindeobf_degradation_decomposition.png` *(tổng chiều cao mọi cột đúng `100%`, nhãn `Upstream Decompiler Broken (IDA/angr) (%)`)*
     - `charts/axis4_kaggle_operational_cost.png`

---

## 5. Lưu Ý Google Colab & Xử Lý Sự Cố Run 3

- **Google Colab (`L4 / A100`):** Cấu hình giống [guide-v2.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/guide-v2.md#L156-L163) (lưu thư mục vào `/content/drive/MyDrive/BINDEOFBENCH_EDA`, tránh chạy 30B trên Colab Free T4 vì thiếu System RAM cho layer CPU offload).

| Sự cố có thể gặp ở Run 3 | Nguyên nhân | Cách xử lý |
| :--- | :--- | :--- |
| **`05a` in `[WARN] angr install failed; skipping angr decompiler lifting.`** | Quên bật **`Internet: On`** ở phiên CPU `05a` | Bật `Internet: On` ở Sidebar phải của `05a` và **Save & Run All** lại. |
| **`angr_failed_cnt` cao trên `FLA` / `FLA_MBA_Opaque`** | Biến thể `FLA_MBA_Opaque` vượt `ANGR_TIMEOUT_S = 20` hoặc làm gãy `CFGFast`/Decompiler của `angr` | **Kết quả hợp lệ:** Đây chính là *Survivorship Bias* thật của decompiler trước mã làm rối nặng; nếu muốn thử nới ngưỡng thời gian, tăng `ANGR_TIMEOUT_S = 30` ở Cell 2 `05a`. |
| **Log `06a` không cứu thêm được nhóm `BCF` ở Phase 2** | Dataset `bindeobf-utils` trên Kaggle chưa cập nhật lên bản v3 *(nhưng nếu còn bản cũ v1 không có `restore_compact_c_spacing`, `06a` vẫn tự rơi về inline fallback mới)* | Kiểm tra Bước 2.1 đã upload `code_sanitizer.py` mới vào `bindeobf-utils` v3 và chọn phiên bản Dataset mới nhất trong tab Input của `06a`. |
| **`06b` dừng giữa chừng sát hạn mức `9h` Commit** | Mạng HF tải chậm hoặc mẫu quá dài | Checkpoint ghi mỗi `10` mẫu vào `autodecomp_bindeobf_trace.jsonl`; giữ nguyên file trace cũ (gắn từ output phiên ngắt) hoặc giảm `MAX_SAMPLES = 60` để chạy tiếp phần còn lại. |
