# Hướng Dẫn Triển Khai & Thực Thi BINDEOFBENCH — Lần Chạy 2 (`guide-v2.md`)

Tài liệu này hướng dẫn chi tiết từng bước thiết lập môi trường Kaggle (`2× NVIDIA Tesla T4`) / Google Colab, chuẩn bị **Input cho từng notebook**, cập nhật thư viện `bindeobf-utils` và thực thi **Lần chạy 2 (Run 2)** nhằm khắc phục toàn bộ 4 hạn chế đã chỉ ra trong [BaoCao_ThucNghiem_BinDeObfBench_Run1.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/BaoCao_ThucNghiem_BinDeObfBench_Run1.md).

---

## 1. Tổng Quan Nâng Cấp Run 1 → Run 2 & Danh Sách Tệp Thay Đổi

| Hạn chế ở Lần 1 (Run 1) | Nâng cấp kỹ thuật cho Lần 2 (Run 2) | Tệp đã cập nhật |
| :--- | :--- | :--- |
| **1. Tập mẫu Zenodo quá nhỏ** (`22` mẫu, toàn bộ `-O0`, đã tiền lọc *Survivorship Bias*) | Giữ nguyên `22` mẫu `zenodo_official` và mở rộng thêm biến thể làm rối đa mức tối ưu `-O0..-O3` (`BCF`, `FLA`, `MBA`, `Opaque`, `FLA_MBA_Opaque`) từ `HumanEval-C` (`tigress_compiled` / `synthetic_c_obf`), kèm kiểm định chạy pass `assert` & tùy chọn `TRY_ANGR_LIFTER` | [05a_bindeobf_data_eda_survivorship.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05a_bindeobf_data_eda_survivorship.ipynb) |
| **2. Nhánh `raw_asm` thiếu nhị phân làm rối thật** (`06b` phải tháo mã từ C sạch `-O0`) | `05a` biên dịch từng hàm đã làm rối qua `gcc -O0..-O3 -c`, `strip --strip-debug` và tháo hợp ngữ `objdump -d` (`asm_origin = "obfuscated_elf"`). `06b` giữ nguyên hợp ngữ làm rối thật này và đo trực tiếp `matched_rate_pct` qua `assert` unit-test | [05a](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05a_bindeobf_data_eda_survivorship.ipynb), [06b](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06b_cross_exp_autodecompiler_obf.ipynb), [bindeobf_metrics.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/bindeobf_metrics.py) |
| **3. `SK²Decompile` Phase 2 mất khoảng trắng không chứa `Ġ`** (`0/22` build dù Phase 1 đạt `8/22`) | Thêm `restore_compact_c_spacing()` (tách từ khóa dính tại biên khai báo/lệnh, bảo vệ `SAFE_PREFIX_PATTERN` như `int32_t`, `internal`, `charset`, `return_val`) và đo song song **Raw vs. Safe-Spaced** (`rescued_by_safe_spacer_p1/p2`) + `p1_exec_ok` vs. `p2_exec_ok` | [code_sanitizer.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/code_sanitizer.py), [06a_cross_exp_sk2decompile_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06a_cross_exp_sk2decompile_obf.ipynb) |
| **4. `AutoDecompiler-30B` lặp vô hạn (`edx_2..`, `x1..`) tại `Temp=0.0`** (`68.18%` stuck, `0` ca cứu sau Turn 1) | Thêm `REPEAT_PENALTY = 1.12`, `RETRY_TEMPERATURE = 0.2` cho Turn 2–3, nâng `MAX_TOKENS = 1536` / `MAX_TOKENS_LONG = 2048` khi `obf_loc > 100`, thêm `detect_degenerate_loop()` ép viết lại gọn khi lặp | [code_sanitizer.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/code_sanitizer.py), [06b_cross_exp_autodecompiler_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06b_cross_exp_autodecompiler_obf.ipynb) |
| **5. Biểu đồ & Bảng tổng hợp `07`** | Phân tách đường `pseudocode` vs. `raw_asm` vs. `SK²Decompile` trên `-O0..-O3` (Axis 1), thêm cột `Matched Rate %` (Axis 2), tính tự động `GPU-h/100 mẫu` từ `sk2_bindeobf_time.log` (Axis 4) | [07_cross_failure_analysis_and_drdar_charts.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/07_cross_failure_analysis_and_drdar_charts.ipynb) |

> [!NOTE]
> **Các tệp KHÔNG cần chỉnh sửa cho Run 2:**
> - [env_config.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/env_config.py): Hệ thống dò đường dẫn & quản lý `/kaggle/tmp/` đã ổn định.
> - [05b_bindeobf_baseline_metrics_repro.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05b_bindeobf_baseline_metrics_repro.ipynb): Hoàn toàn tương thích ngược với các cột mới trong `bindeobf_stratified_eval.jsonl` của Run 2 — chỉ cần chạy lại trên tập dữ liệu mới xuất từ `05a`.

---

## 2. Thiết Lập Môi Trường Kaggle Cloud (Env Setup)

### Bước 2.1. Cập nhật Kaggle Private Dataset `bindeobf-utils` (Bắt buộc)
Vì cả 5 notebook đều ưu tiên nạp module dùng chung từ `/kaggle/input/datasets/wood1enqxyn/bindeobf-utils`:
1. Mở Kaggle → **Datasets** → chọn Dataset Private **`bindeobf-utils`** (tạo từ Run 1).
2. Nhấn **New Version**.
3. Tải lên **cả 4 tệp** trong thư mục [BINDEOFBENCH/utils/](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/__init__.py) để thay thế bản cũ:
   - [__init__.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/__init__.py)
   - [env_config.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/env_config.py)
   - [code_sanitizer.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/code_sanitizer.py)
   - [bindeobf_metrics.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/bindeobf_metrics.py)
4. Ghi Version Note *(ví dụ: `Run 2: compact-C spacer, loop-detector, unit-test exec probe`)* và nhấn **Create**.
*(Lưu ý: Trên `06a`, `06b`, các cell fallback inline cũng đã được đồng bộ sẵn phòng trường hợp chạy lẻ, nhưng cập nhật `bindeobf-utils` đảm bảo `utils` đầy đủ tính năng `Type-Stubbing` và `fix_param_shadowing` nhất).*

### Bước 2.2. Kiểm tra danh sách Kaggle Input Datasets nền tảng
Đảm bảo 4 Datasets sau đã tồn tại trong tài khoản Kaggle (`wood1enqxyn`):

| Tên Dataset Kaggle | Đường dẫn mount trên Kaggle | Nội dung cốt lõi cho Run 2 |
| :--- | :--- | :--- |
| **`bindeobfbench`** | `/kaggle/input/datasets/wood1enqxyn/bindeobfbench` | `BinDeobfBench.gz` (~21.1 MB: `22` mẫu Zenodo + `tigress_4.0.11-1_all.deb`) |
| **`sk2decompile-autodecomp-repos`** | `/kaggle/input/datasets/wood1enqxyn/sk2decompile-autodecomp-repos` | Chứa `LLM4Decompile/sk2decompile/evaluation/data/humaneval_normsrcpseudo.json` (**Bắt buộc phải gắn vào `05a` ở Run 2!**) |
| **`AutoDecompiler-30B-pscode-Q4_K_M`** | `/kaggle/input/datasets/wood1enqxyn/autodecompiler-30b-pscode-q4-k-m` | Tệp `AutoDecompiler-30B-pscode-Q4_K_M.gguf` (`18.56 GB`) dùng riêng cho `06b` |
| **`bindeobf-utils`** *(v2 mới)* | `/kaggle/input/datasets/wood1enqxyn/bindeobf-utils` | Bộ 4 module Python trong `BINDEOFBENCH/utils/` |

### Bước 2.3. Quy tắc cấu hình Runtime & Quota trên Kaggle Notebook
- **Session Options (Sidebar phải):**
  - `Language`: **Python**
  - `Environment`: Mặc định Kaggle mới nhất (Python 3.10–3.13)
  - `Persistence`: Để `Files only` hoặc `No persistence` *(luôn dùng **Save Version → Save & Run All (Commit)** để giữ Output Dataset giữa các notebook)*
  - `HF_TOKEN` *(tùy chọn)*: Mở **Add-ons → Secrets**, bật nhãn **`HF_TOKEN`** để tải weight `SK²Decompile` / `Qwen2.5-Coder` nhanh hơn và tránh rate-limit của Hugging Face Hub.
- **Quy tắc tiết kiệm `30h GPU / tuần` & `20 GB /kaggle/working`:**
  - `05a`, `05b` (mặc định), `07`: Dùng **`Accelerator: None` (CPU)** → tiêu tốn **0 giờ GPU**.
  - `06a`, `06b` (và `05b` nếu bật `Qwen`): Dùng **`Accelerator: GPU T4 x2`** + **`Internet: On`**.
  - Trọng lượng HF cache (`HF_HOME`) và giải nén Zenodo đều tự động ghi vào `/kaggle/tmp/` (~50 GB); chỉ kết quả `.jsonl`, `.csv`, `.json`, `.png` được lưu vào `/kaggle/working/outputs/`.
  - **Luôn nhấn Stop Session** ngay khi phiên Interactive kết thúc, hoặc dùng **Save & Run All (Commit)** (tự tắt GPU ngay khi chạy xong).

---

## 3. Ma Trận Input — Cấu Hình — Output Cho Từng Notebook

### 3.1. Bảng gắn Input Datasets & Output Notebooks trên Kaggle (`+ Add Input`)

| Thứ tự | Notebook | Accelerator & Internet | Datasets cần gắn (`Your Work / Datasets`) | Notebook Outputs cần gắn (`Your Work / Notebooks`) | Thời gian ước tính |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **1** | **`05a_bindeobf_data_eda_survivorship.ipynb`** | **CPU (`None`)**<br>`Internet: Off` *(hoặc `On`)* | 1. `bindeobfbench`<br>2. **`sk2decompile-autodecomp-repos`** *(bắt buộc để mở rộng HumanEval-C)*<br>3. `bindeobf-utils` *(v2)* | *(Không có)* | ~5–12 phút (**0h GPU**) |
| **2** | **`05b_bindeobf_baseline_metrics_repro.ipynb`** | **CPU (`None`)** *(hoặc `GPU T4 x2` + `Internet: On` nếu bật Qwen/Emb)* | 1. `bindeobf-utils` *(v2)* | **`05a`** *(Run 2 Version)* | ~15–25 phút |
| **3** | **`06a_cross_exp_sk2decompile_obf.ipynb`** | **`GPU T4 x2`**<br>`Internet: On` | 1. `bindeobf-utils` *(v2)* | **`05a`** *(Run 2 Version)* | ~30 phút (Smoke) / ~1.5–3h (Full `~214` mẫu) |
| **4** | **`06b_cross_exp_autodecompiler_obf.ipynb`** | **`GPU T4 x2`**<br>`Internet: On` | 1. `AutoDecompiler-30B-pscode-Q4_K_M`<br>2. `bindeobf-utils` *(v2)* | **`05a`** *(Run 2 Version)* | ~45 phút (Smoke `20`) / ~3–4.5h (Run 2 `80` mẫu) |
| **5** | **`07_cross_failure_analysis_and_drdar_charts.ipynb`** | **CPU (`None`)**<br>`Internet: Off` | 1. `bindeobf-utils` *(v2)* | **`05a`** + **`05b`** + **`06a`** + **`06b`** *(các Version Run 2)* | ~3 phút (**0h GPU**) |

### 3.2. Bảng Tham Số Cell 2: Chế Độ Smoke Test vs. Run 2 Đầy Đủ

| Notebook | Tham số tại Cell 2 (`# ---- User Configurable Parameters ----`) | Smoke Test (~1.5h GPU) | Run 2 Chuẩn (Khuyến nghị) | Ghi chú |
| :--- | :--- | :---: | :---: | :--- |
| **`05a`** | `ENABLE_OBF_EXPANSION` / `EXPANSION_MAX_FUNCS` / `STRATIFIED_TARGET` | `True` / `4` / `80` | `True` / `12` / `240` | `12` hàm × `4` opt × `4` obf (+4×4 `FLA_MBA_Opaque`) + `22` Zenodo = ~`214–230` mẫu |
| **`05a`** | `TRY_TIGRESS_DEB` / `TRY_ANGR_LIFTER` | `True` / `False` | `True` / `False` *(bật `True` nếu muốn đo broken rate của angr)* | Nếu `tigress*.deb` không cài được trên Kaggle OS, tự fallback sang C-obf verified |
| **`05b`** | `RUN_LOCAL_QWEN_BASELINE` / `USE_TRANSFORMER_EMBEDDING` / `MAX_EVAL_SAMPLES` | `False` / `False` / `60` | `True` / `True` / `None` *(trên `T4 x2`)* hoặc `False` / `False` *(trên CPU)* | Để `True` dùng `T4 x2` (~25 phút cho `~214` mẫu) |
| **`06a`** | `MAX_SAMPLES` / `MAX_NEW_TOKENS` / `CHECKPOINT_EVERY` | `30` / `1536` / `25` | **`None`** *(toàn bộ ~`214` mẫu từ `05a`)* / `1536` / `25` | `SK²Decompile` chạy rất nhanh (~`0.5 GPU-h / 100 mẫu`) |
| **`06b`** | `MAX_SAMPLES` / `INPUT_MODES` / `MAX_TURNS` | `20` / `["pseudocode", "raw_asm"]` / `3` | **`80`** *(22 Zenodo + 58 mẫu `O0..O3`)* / `["pseudocode", "raw_asm"]` / `3` | Luôn giữ `MAX_TOKENS = 1536`, `MAX_TOKENS_LONG = 2048`, `RETRY_TEMPERATURE = 0.2`, `REPEAT_PENALTY = 1.12` |

---

## 4. Quy Trình Thực Thi Từng Bước Trên Kaggle (Bước 0 → Bước 5)

### Bước 0: Chuẩn bị & Kiểm tra trước khi chạy
1. Cập nhật xong Dataset Private **`bindeobf-utils`** (Bước 2.1).
2. Import 4 file notebook đã cập nhật (`05a`, `06a`, `06b`, `07`) và giữ bản `05b` lên Kaggle Workspace của bạn.

### Bước 1: Chạy `05a_bindeobf_data_eda_survivorship.ipynb` (`CPU`)
1. Mở notebook `05a`, chọn **`Accelerator: None`** (CPU).
2. Bấm **+ Add Input**, gắn đủ 3 datasets: **`bindeobfbench`**, **`sk2decompile-autodecomp-repos`**, **`bindeobf-utils`**.
3. Kiểm tra Cell 2 (`ENABLE_OBF_EXPANSION = True`, `EXPANSION_MAX_FUNCS = 12`, `STRATIFIED_TARGET = 240`).
4. Nhấn **Save Version → Save & Run All (Commit)**.
5. **Kiểm tra log thành công sau khi chạy:**
   - Log in `[INFO] Attached bindeobf-utils from: ...` và `[INFO] Loaded BINDEOFBENCH/utils successfully.`
   - Cell `05a-obf-expansion` in `[Run 2 Expansion] Added ... verified obfuscated records from 12 HumanEval-C functions across ['O0', 'O1', 'O2', 'O3'].`
   - Cell `05a-stratified-sample` in bảng phân bổ `By data_origin` (gồm `22` mẫu `zenodo_official` + các mẫu mở rộng) và `By optimization` (`O0`, `O1`, `O2`, `O3`).
   - Output có đủ: `/kaggle/working/outputs/bindeobf_stratified_eval.jsonl`, `bindeobf_eda_inventory.csv`, `bindeobf_survivorship_bias.csv`, `/kaggle/working/charts/05a_eda_distribution_and_bias.png`.

### Bước 2: Chạy `05b_bindeobf_baseline_metrics_repro.ipynb` (`CPU` hoặc `GPU T4 x2`)
1. Mở notebook `05b`:
   - Muốn **0h GPU**: chọn **`Accelerator: None`**, giữ `RUN_LOCAL_QWEN_BASELINE = False`, `USE_TRANSFORMER_EMBEDDING = False`.
   - Muốn tái lập đầy đủ cả **Qwen2.5-Coder-7B + Dual-Fusion 1.5B**: chọn **`Accelerator: GPU T4 x2`**, **`Internet: On`**, đặt `RUN_LOCAL_QWEN_BASELINE = True`, `USE_TRANSFORMER_EMBEDDING = True`.
2. Gắn Input: Dataset **`bindeobf-utils`** + Notebook Output **`05a`** (phiên bản Run 2 vừa chạy xong).
3. Nhấn **Save Version → Save & Run All (Commit)**.
4. Kiểm tra Output: `bindeobf_author_comparison.csv`, `bindeobf_4d_metrics_detail.csv`, `05b_4d_baseline_comparison.png`.

### Bước 3: Chạy `06a_cross_exp_sk2decompile_obf.ipynb` (`GPU T4 x2`)
1. Mở notebook `06a`, chọn **`Accelerator: GPU T4 x2`**, **`Internet: On`**.
2. Gắn Input: Dataset **`bindeobf-utils`** + Notebook Output **`05a`** (Run 2).
3. Kiểm tra Cell 2: `MAX_SAMPLES = None` (hoặc `30` nếu chạy Smoke Test trước).
4. Nhấn **Save Version → Save & Run All (Commit)** *(chạy nền an toàn nhờ `run_script_streaming()` + `multiprocessing.freeze_support()`, tự xóa `HF_CACHE` sau mỗi pha khi `rc == 0`)*.
5. **Kiểm tra log thành công sau khi chạy:**
   - Phase 1 & Phase 2 đều kết thúc với `[Phase 1 Done]` / `[Phase 2 Done]`.
   - Cell `06a-eval-ablation` in:
     - `Rescued by safe compact spacer: P1=..., P2=...` *(kiểm chứng số mẫu Run 1 bị dính từ khóa được cứu bởi `restore_compact_c_spacing()`)*
     - `Transitions (Raw): ...` vs. `Transitions (Safe-Spaced): ...`
     - `Exec Transitions (testable samples): ...` *(đối chứng Re-executability thật giữa Phase 1 IR và Phase 2)*
   - Output có đủ: `sk2_bindeobf_phase1.jsonl`, `sk2_bindeobf_results.jsonl`, `sk2_bindeobf_metrics.csv`, `logs/sk2_bindeobf_error_analysis.json`, `logs/sk2_bindeobf_time.log`.
6. Nhấn **Stop Session** ngay nếu mở Interactive.

### Bước 4: Chạy `06b_cross_exp_autodecompiler_obf.ipynb` (`GPU T4 x2`)
1. Mở notebook `06b`, chọn **`Accelerator: GPU T4 x2`**, **`Internet: On`**.
2. Gắn Input:
   - Dataset **`AutoDecompiler-30B-pscode-Q4_K_M`** *(chứa `AutoDecompiler-30B-pscode-Q4_K_M.gguf` — `18.56 GB`)*
   - Dataset **`bindeobf-utils`** *(v2)*
   - Notebook Output **`05a`** *(Run 2)*
3. Kiểm tra Cell 2:
   - `MAX_SAMPLES = 80` *(Run 2 cân bằng Zenodo + `-O0..-O3` vừa trong ~3–4.5h GPU; nếu vượt 9h Commit, chỉ cần tạo phiên mới gắn output `autodecomp_bindeobf_trace.jsonl` cũ hoặc hạ còn `60`)*
   - `MAX_TOKENS = 1536`, `MAX_TOKENS_LONG = 2048`, `TEMPERATURE = 0.0`, `RETRY_TEMPERATURE = 0.2`, `REPEAT_PENALTY = 1.12`.
4. Nhấn **Save Version → Save & Run All (Commit)**.
5. **Kiểm tra log thành công sau khi chạy:**
   - Cell 3 in: `llama_cpp version: 0.3.37 | GPU offload: True`.
   - Cell 4 in: `Using GGUF model (18.56 GB): ...AutoDecompiler-30B-pscode-Q4_K_M.gguf` và `Loaded 80 / ... samples for AutoDecompiler`.
   - Cell 5 (`06b-prepare-raw-asm`) in: `Samples with Raw Assembly available for E2E comparison: ... | breakdown={'obfuscated_elf': ...}` *(xác nhận dùng hợp ngữ bị làm rối thật từ ELF stripped!)*.
   - Cell 7 (`06b-export-summary`) in: `Rescued after Turn 1: ... | Degenerate loops: ...` và bảng summary có đủ các cột `rescued_after_turn1_cnt`, `matched_rate_pct`, `divergent_rate_pct`, `degenerate_loop_pct`.
6. Nhấn **Stop Session** ngay khi hoàn tất!

### Bước 5: Chạy `07_cross_failure_analysis_and_drdar_charts.ipynb` (`CPU`)
1. Mở notebook `07`, chọn **`Accelerator: None`** (CPU), **`Internet: Off`**.
2. Gắn Input: Dataset **`bindeobf-utils`** + toàn bộ 4 Notebook Outputs Run 2 (**`05a`**, **`05b`**, **`06a`**, **`06b`**).
3. Nhấn **Save Version → Save & Run All (Commit)**.
4. Kiểm tra Output tải về (`Output-Run2/`):
   - `/kaggle/working/outputs/cross_exp_degradation.csv` *(có tách `data_origin` và `ad_<mode>_matched`)*
   - `/kaggle/working/outputs/drdar_case_studies.md`
   - `/kaggle/working/charts/axis1_opt_impact.png` *(có đường cong `-O0..-O3` tách riêng `AutoDecompiler Pseudocode`, `AutoDecompiler Raw ASM`, `SK² P1`, `SK² P2`)*
   - `/kaggle/working/charts/axis2_measurement_paradox.png` *(có cột `Matched Rate %`)*
   - `/kaggle/working/charts/axis3_bindeobf_degradation_decomposition.png`
   - `/kaggle/working/charts/axis4_kaggle_operational_cost.png` *(tính `GPU-h/100 mẫu` thực tế từ `sk2_bindeobf_time.log`)*

---

## 5. Hướng Dẫn Chạy Trên Google Colab (`T4 / L4 / A100`)

Nếu chuyển từ Kaggle sang Google Colab:
1. Đặt toàn bộ thư mục `BINDEOFBENCH/` vào Google Drive tại `/content/drive/MyDrive/BINDEOFBENCH_EDA` (hoặc copy `utils/` và `humaneval_normsrcpseudo.json` vào đó); mọi notebook đã đặt sẵn `COLAB_DRIVE_ROOT = "/content/drive/MyDrive/BINDEOFBENCH_EDA"` nên output & checkpoint được lưu bền vững trên Drive.
2. Chọn **CPU Runtime** cho `05a`, `05b` (mặc định), `07`.
3. Ở `05a`, giữ `ALLOW_ZENODO_DOWNLOAD = True` để tự tải `BinDeobfBench.gz` vào `/content/tmp/`.
4. Ở `06a`, dùng tối thiểu **T4 GPU (16 GB)** (`MAX_MODEL_LEN` tự giảm về `4096`) hoặc khuyến nghị **L4 / A100** (`8192`).
5. Ở `06b`, **khuyến nghị dùng Kaggle `2× T4` hoặc Colab Pro `L4 (24GB)` / `A100 (40GB)`** với `ALLOW_HF_GGUF_DOWNLOAD = True` (hoặc đặt sẵn `AutoDecompiler-30B-pscode-Q4_K_M.gguf` trên Drive); **tránh chạy 30B trên Colab Free T4** vì System RAM (~12.7 GB) không đủ tải các layer CPU offload.

---

## 6. Xử Lý Sự Cố Thường Gặp Ở Lần Chạy 2 (Troubleshooting)

| Sự cố có thể gặp | Nguyên nhân | Cách xử lý |
| :--- | :--- | :--- |
| **`05a` báo `tigress*.deb` không cài được / thiếu `clang-obfus`** | Ảnh Kaggle CPU không có đủ thư viện 32-bit hoặc trình biên dịch Tigress tùy biến | **Bình thường:** `05a` tự động chuyển sang `apply_c_obfuscation_transform` (`synthetic_c_obf`) và kiểm tra chạy đúng qua `gcc` + `assert` + `strip` + `objdump`. Kết quả vẫn được gắn nhãn `data_origin` minh bạch. |
| **`05a` báo `humaneval_normsrcpseudo.json not found`** | Quên gắn dataset `sk2decompile-autodecomp-repos` vào `05a` | Bấm **+ Add Input → Your Work → Datasets → `sk2decompile-autodecomp-repos`** rồi Run All lại `05a`. |
| **Log không in `Loaded BINDEOFBENCH/utils ... Run 2` trên `06a`/`06b`** | Dataset `bindeobf-utils` chưa cập nhật lên Version mới | Vào Kaggle Datasets → `bindeobf-utils` → tải lại 4 file từ `BINDEOFBENCH/utils/`. Lưu ý `06a` và `06b` đều có fallback inline đồng bộ Run 2 nên vẫn chạy được ngay cả khi `bindeobf-utils` đang ở bản cũ. |
| **Thấy thông báo `Using inline Run 2 fallback helpers` trên `06a`/`06b`** | Dataset `bindeobf-utils` trên Kaggle vẫn ở bản Run 1 (chưa có `restore_compact_c_spacing` / `detect_degenerate_loop`) nên notebook tự chuyển sang hàm inline Run 2 | Cập nhật dataset `bindeobf-utils` lên bản Run 2 (Bước 2.1) để dùng đầy đủ `Type-Stubbing` và `fix_param_shadowing`; tuy nhiên fallback inline vẫn chạy an toàn không gãy phiên. |
| **`06b` chạy quá giới hạn `9h` Kaggle Commit khi tăng `MAX_SAMPLES`** | Chạy cả 2 chế độ (`pseudocode` + `raw_asm`) × `MAX_TURNS=3` với 30B mất ~3–4 phút/mẫu bị kẹt | Đặt `MAX_SAMPLES = 80` (hoặc `60`). Nếu phiên Commit ngắt giữa chừng, gắn file `autodecomp_bindeobf_trace.jsonl` đã checkpoint mỗi `10` mẫu vào Input hoặc hạ `MAX_SAMPLES` để chạy tiếp phần còn lại. |
| **`RuntimeError` `spawn` ở `06a` hoặc `GPU offload: False` ở `06b`** | Lỗi hạ tầng Python 3.13 / CUDA 13 của Kaggle | Đã giữ nguyên toàn bộ bản vá từ Run 1 (`if __name__ == '__main__': multiprocessing.freeze_support()`, `nvidia-cuda-runtime-cu12` preload bằng `RTLD_GLOBAL` + `--no-deps` + fallback build `GGML_CUDA=on`). |
