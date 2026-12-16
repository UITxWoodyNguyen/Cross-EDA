# Hướng Dẫn Triển Khai & Chạy Thực Nghiệm BINDEOFBENCH (Kaggle & Google Colab)

Tài liệu này hướng dẫn từng bước cách chạy bộ 5 notebook thực nghiệm EDA thuộc **Pha 4 (Tasks 6–7) & Pha 5 (Task 8)** trong [plan.md](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/plan.md) trên **Kaggle Cloud (Khuyến nghị chính: `2× NVIDIA T4`)** hoặc **Google Colab (`T4 / L4 / A100`)**.

---

## 1. Cấu Trúc Thư Mục & Ánh Xạ Với `plan.md`

| Thứ tự chạy | Notebook / Module | Ánh xạ `plan.md` | Accelerator | Thời gian ước tính | Đầu ra chính |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **1** | [05a_bindeobf_data_eda_survivorship.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05a_bindeobf_data_eda_survivorship.ipynb) | Pha 4 — Task 6A | **CPU (`None`)** | ~5 phút (**0h GPU**) | `bindeobf_stratified_eval.jsonl`, `bindeobf_eda_inventory.csv`, `bindeobf_survivorship_bias.csv` |
| **2** | [05b_bindeobf_baseline_metrics_repro.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/05b_bindeobf_baseline_metrics_repro.ipynb) | Pha 4 — Task 6B | **CPU (`None`)** *(hoặc 1× T4 nếu bật Qwen)* | ~20 phút (**0h GPU** mặc định) | `bindeobf_author_comparison.csv`, `bindeobf_4d_metrics_detail.csv` |
| **3** | [06a_cross_exp_sk2decompile_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06a_cross_exp_sk2decompile_obf.ipynb) | Pha 4 — Task 7A (`SK²Decompile`) | **GPU (`T4 x2` / `A100`)** | ~1h (60 mẫu) – ~4h (240 mẫu) | `sk2_bindeobf_phase1.jsonl`, `sk2_bindeobf_results.jsonl`, `sk2_bindeobf_metrics.csv`, `sk2_bindeobf_error_analysis.json` |
| **4** | [06b_cross_exp_autodecompiler_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06b_cross_exp_autodecompiler_obf.ipynb) | Pha 4 — Task 7B (`AutoDecompiler`) | **GPU (`T4 x2` / `L4` / `A100`)** | ~2h (30 mẫu) – ~7h (120 mẫu) | `autodecomp_bindeobf_trace.jsonl`, `autodecomp_bindeobf_metrics.csv`, `autodecomp_bindeobf_stuck_cases.csv` |
| **5** | [07_cross_failure_analysis_and_drdar_charts.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/07_cross_failure_analysis_and_drdar_charts.ipynb) | Pha 4 Task 7C + Pha 5 Task 8 | **CPU (`None`)** | ~3 phút (**0h GPU**) | `cross_exp_degradation.csv`, `drdar_case_studies.md`, 4 biểu đồ PNG 300 DPI (`axis1..axis4`) |

> [!TIP]
> **Dùng chung thư viện chuẩn hóa (`bindeobf-utils`):** Các module [env_config.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/env_config.py), [code_sanitizer.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/code_sanitizer.py), và [bindeobf_metrics.py](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/bindeobf_metrics.py) có sẵn logic sạch đầy đủ nhất (gồm kiểm tra Execution Equivalence trên `06b` và tạo Type-Stub). Cả 5 notebook đã được cấu hình **tự động phát hiện dataset `bindeobf-utils` trong `/kaggle/input`** (hỗ trợ cả trường hợp Kaggle giữ nguyên thư mục `utils/` lẫn trường hợp Kaggle làm phẳng 4 file `.py` ra thư mục gốc dataset), và vẫn giữ sẵn hàm fallback inline nếu bạn chạy lẻ không gắn dataset.

---

## 2. Các Lỗi Trong Mã Nguồn Gốc (`raw-source/BinDeObfBench_rmGit`) Đã Được Tự Động Vá

Khi triển khai lại bộ thước đo của bài báo `BinDeObfBench`, các script trong [utils/](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/utils/) và 5 notebook đã khắc phục sẵn 6 lỗi nghiêm trọng tìm thấy trong mã nguồn gốc:
1. **`SemanticPreservation.py`:** Sửa lỗi cú pháp dict `BASELINE_SCORE`, sửa thiếu dấu `+` trong regex `dword_[0-9A-Fa-f]+`, và thay `mean(dim=1)` bằng **attention-mask-weighted mean pooling**.
2. **`CodeReadability.py` & `halstead.py`:** Gỡ bỏ giới hạn cắt ngầm `data[:50]`, thêm bước flush token cuối chuỗi sau EOF và thêm guard chống chia cho `0`.
3. **`CodeSimplicity.py`:** Thay vòng lặp $O(n^2)$ tính tổng sai phân telescoping $\sum (H_i - H_{i-1})$ bằng phép tính trực tiếp $H_n$ trong $O(n)$ (giá trị toán học giữ nguyên tuyệt đối).
4. **Lệch tên nhóm làm rối `Movobf` vs `ImmMove`:** Chuẩn hóa thống nhất về `ImmMove` trong `normalize_record_schema()`.
5. **`SK²Decompile` Prompt & Rò rỉ BPE:** Dùng đúng template gốc của `sk2decompile_inf.py` và **giải mã sạch ký tự `Ġ/Ċ/ĉ` ngay sau Phase 1** trước khi đưa `phase1_ir` sang Phase 2 (tránh làm gãy biên dịch hàng loạt như đã phát hiện ở `SK2Decompile-EDA`).
6. **Chống thoái lui Regex:** Tuyệt đối **không** dùng vòng lặp regex `\b(kw)([a-zA-Z0-9_])` để tránh cắt hỏng `int32_t`, `internal`, `charset`.

---

## 3. Hướng Dẫn Chạy Trên Kaggle Cloud (Khuyến Nghị: `2× NVIDIA T4`)

### Bước 3.1. Chuẩn bị Input Datasets trên Kaggle
Đảm bảo tài khoản Kaggle của bạn đã gắn đúng các Datasets từ tài khoản `wood1enqxyn` (như đã cấu hình trong `plan.md`):
- `/kaggle/input/datasets/wood1enqxyn/bindeobfbench` *(chứa `BinDeobfBench.gz` hoặc file JSON đã giải nén)*
- `/kaggle/input/datasets/wood1enqxyn/sk2decompile-autodecomp-repos` *(chứa `LLM4Decompile/` và `AutoDecompilers/`)*
- `/kaggle/input/datasets/wood1enqxyn/autodecompiler-30b-pscode-q4-k-m/AutoDecompiler-30B-pscode-Q4_K_M.gguf` *(dataset **`AutoDecompiler-30B-pscode-Q4_K_M`**, 18.56 GB cho notebook `06b`)*
- `/kaggle/input/datasets/wood1enqxyn/bindeobf-utils` *(dataset Private **`bindeobf-utils`** chứa 4 file trong `BINDEOFBENCH/utils/` — gắn cho cả 5 notebook; tự động nhận diện dù còn thư mục `utils/` hay bị làm phẳng, khi chạy thành công sẽ in `[INFO] Attached bindeobf-utils from: ...` và `[INFO] Loaded BINDEOFBENCH/utils ...`)*

> [!IMPORTANT]
> **Nối Output giữa các Notebook Kaggle:** Kaggle xóa `/kaggle/working` giữa các phiên notebook khác nhau! Sau khi chạy xong `05a`, hãy bấm **Save Version → Save & Run All** (hoặc **Save & Quick Save**), sau đó ở `05b`, `06a`, `06b` bấm **+ Add Input → Your Work → Notebooks → chọn notebook `05a`** *(hoặc tạo Dataset riêng nếu muốn)*. Cả 3 notebook `05b`, `06a`, `06b` đều đã tự động quét đệ quy `/kaggle/input` để tìm `bindeobf_stratified_eval.jsonl`. Làm tương tự để gắn output của `05a + 05b + 06a + 06b` vào notebook `07`.

### Bước 3.2. Cấu hình Accelerator & Chạy Tuần Tự
1. **Chạy `05a` (CPU):**
   - `Settings → Accelerator: None`, bật `Internet: On` (chỉ cần nếu muốn dự phòng tải Zenodo).
   - Notebook tự động giải nén `BinDeobfBench.gz` vào **`/kaggle/tmp/bindeobf_extracted/`** để **không** làm tràn 20 GB ổ `/kaggle/working`.
   - Kiểm tra file `/kaggle/working/outputs/bindeobf_stratified_eval.jsonl` được sinh ra thành công.
2. **Chạy `05b` (CPU mặc định, hoặc GPU `T4 x2` nếu bật Qwen/Embedding):**
   - Gắn output từ `05a` và dataset `bindeobf-utils`. Để `RUN_LOCAL_QWEN_BASELINE = False` để giữ **0h GPU**.
   - Nếu bật `RUN_LOCAL_QWEN_BASELINE = True` và/hoặc `USE_TRANSFORMER_EMBEDDING = True`, hãy bật `Accelerator: GPU T4 x2` và `Internet: On`. Bản `05b` mới đã vá triệt để lỗi CUDA OOM giữa pha Qwen-7B và Dual-Fusion 1.5B: tự động lưu checkpoint `qwen25_7b_baseline_cache.jsonl` sau mỗi mẫu, giải phóng toàn bộ VRAM Qwen-7B trước khi chạy Cell 5, dùng `FP16 + batch_size=2 + use_cache=False` trên T4 kèm fallback CPU tự động (hoạt động ngay cả khi chưa kịp cập nhật lại `bindeobf_metrics.py` trên dataset Kaggle `bindeobf-utils`, dù nên đồng bộ để dùng lâu dài).
3. **Chạy `06a` (GPU `T4 x2`):**
   - Bật `Accelerator: GPU T4 x2`, `Internet: On` (để tải weights HuggingFace `sk2decompile-struct-6.7b` & `sk2decompile-ident-6.7b` vào `/kaggle/tmp/hf_cache`).
   - Có thể chọn **Save & Run All (Commit)** để chạy nền không sợ mất kết nối trình duyệt (giới hạn 9h/phiên, checkpoint mỗi 25 mẫu).
   - Xong việc nhấn **Stop Session** ngay!
4. **Chạy `06b` (GPU `T4 x2`):**
   - Gắn Dataset **`AutoDecompiler-30B-pscode-Q4_K_M`** (`AutoDecompiler-30B-pscode-Q4_K_M.gguf`, 18.56 GB) và Output của **`05a`**. Bật `Accelerator: GPU T4 x2` và `Internet: On`.
   - Notebook tự động thử `n_gpu_layers` theo bậc `[32, 28, 24, 18]` nếu gặp thiếu VRAM, ghi checkpoint mỗi 20 mẫu vào `autodecomp_bindeobf_trace.jsonl`.
   - Xong việc nhấn **Stop Session** ngay!
5. **Chạy `07` (CPU):**
   - Bật `Accelerator: None`, `Internet: Off` đều chạy được.
   - Gắn tất cả các output dataset của `05a`, `05b`, `06a`, `06b` làm Input rồi **Run All**. Thu về `cross_exp_degradation.csv`, `drdar_case_studies.md` và 4 ảnh biểu đồ 300 DPI.

### Bước 3.3. Hướng Dẫn Chạy Lại `06a` (Đã Vá Lỗi `vLLM` `multiprocessing.spawn`)

Khi chạy `06a` trên Python 3.13 / vLLM V1 với `VLLM_WORKER_MULTIPROC_METHOD=spawn`, bản cũ gặp `RuntimeError: An attempt has been made to start a new process before the current process has finished its bootstrapping phase` vì `LLM(...)` nằm ở top-level file `/kaggle/tmp/run_sk2_obf_p1.py` không có `if __name__ == '__main__': multiprocessing.freeze_support()`, đồng thời `!python` không dừng cell nên xóa nhầm `HF_CACHE`.

Bản mới của [06a_cross_exp_sk2decompile_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06a_cross_exp_sk2decompile_obf.ipynb) đã sửa triệt để:
- Bọc toàn bộ logic Phase 1 & Phase 2 vào `def main():` kèm `if __name__ == '__main__': multiprocessing.freeze_support(); main()`.
- Thực thi subprocess qua hàm `run_script_streaming()` (`subprocess.Popen` stream log trực tiếp ra cell Interactive/Commit) và kiểm tra `exit code == 0` trước khi xóa `HF_CACHE`.

**Quy trình chạy lại `06a`:**
1. **Cách 1 (Khuyến nghị):** Upload lại file [06a_cross_exp_sk2decompile_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06a_cross_exp_sk2decompile_obf.ipynb) mới lên Kaggle (gắn lại Output của `05a`, bật `GPU T4 x2` + `Internet: On`), rồi **Run All** từ đầu (Cell 1 → Cell 8). Bản mới cũng thu gọn `!pip install -q vllm nltk` (tránh xung đột `huggingface-hub 2.7.0` với `datasets`/`litellm`), bỏ qua `apt-get` nếu đã có `gcc`, và dùng `run_script_streaming()` để in log trực tiếp ra cell Interactive lẫn Commit.
2. **Cách 2 (Nếu đang mở sẵn session Kaggle cũ):** Chỉ cần thay nội dung 4 cell: **Cell 3 (`06a-setup`)**, **Cell 5 (`06a-write-p1-script`)**, **Cell 6 (`06a-run-p1`)**, và **Cell 7 (`06a-write-run-p2`)**, rồi chạy lại từ **Cell 3**. Do `sk2_bindeobf_phase1.jsonl` và `sk2_bindeobf_results.jsonl` tự động checkpoint mỗi 25 mẫu, nếu dừng giữa chừng bạn có thể chạy lại mà không mất tiến độ.

> [!NOTE]
> **Lưu ý dữ liệu thực tế từ Zenodo & Warning khi chạy Kaggle:**
> - **Tại sao `05a` chỉ xuất 22 mẫu (`Prepared 22 obfuscated samples`)?** Gói `BinDeobfBench.gz` công khai trên Zenodo (~21,1 MB) thực chất dành 20,5 MB cho file cài đặt `tigress_4.0.11-1_all.deb` và chỉ đính kèm 16 file sample JSON (~22 hàm thực tế trong `QueryLLMs/Exp1..Exp5/results/`). Vì vậy `06a` sẽ chạy xong rất nhanh (**~5–15 phút** cho cả 2 pha). Nếu muốn mở rộng lên quy mô 200–300+ mẫu để đánh giá dày hơn theo `plan.md`, bạn có thể biên dịch/làm rối trực tiếp tập mã C từ `SK2Decompile-EDA` bằng `tigress_4.0.11-1_all.deb` + OLLVM (trong `ObfuscatedCompilation/`) hoặc gắn dataset mở rộng bên ngoài.
> - **Cảnh báo `HF_TOKEN` (vô hại):** Dòng `Warning: You are sending unauthenticated requests to the HF Hub` không ảnh hưởng tới việc tải model công khai; nếu muốn tải weights nhanh hơn, bạn có thể thêm token vào Kaggle **Add-ons → Secrets** với tên `HF_TOKEN`.

### Bước 3.4. Hướng Dẫn Chạy Lại `06b` (Đã Vá Lỗi `GPU offload: False` & Tìm File `.gguf`)

Khi chạy `06b` trên Kaggle trước đây gặp đồng thời 3 sự cố trong log:
1. **`llama_cpp version: 0.3.38 | GPU offload: False`:** PyPI ra bản `0.3.38` mã nguồn chưa có wheel `cu121`, khiến pip tự biên dịch bản CPU.
2. **`OSError: libcudart.so.12: cannot open shared object file` + xung đột `numpy 2.5.5`:** Kaggle đang chạy **CUDA 13.0** (`libcudart.so.13`), nên wheel `llama-cpp-python==0.3.37` `cu121` cần thư viện CUDA 12 runtime (`nvidia-cuda-runtime-cu12`, `nvidia-cublas-cu12`) được nạp trước bằng `RTLD_GLOBAL`, hoặc tự biên dịch nguồn với `GGML_CUDA=on` trực tiếp trên CUDA 13.0 — đồng thời dùng `--no-deps` để tránh làm hỏng `numpy` của Kaggle.
3. **`FileNotFoundError: Could not find AutoDecompiler GGUF`:** Notebook cũ chỉ tìm cứng 2 thư mục slug thay vì quét đệ quy `/kaggle/input`.

Bản mới của [06b_cross_exp_autodecompiler_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06b_cross_exp_autodecompiler_obf.ipynb) đã sửa triệt để:
- Cài sẵn `nvidia-cuda-runtime-cu12` + `nvidia-cublas-cu12` + `diskcache`, preload `libcudart.so.12` / `libcublasLt.so.12` / `libcublas.so.12` bằng `ctypes.RTLD_GLOBAL`, cài wheel với `--only-binary=llama-cpp-python --no-deps` (tránh nâng cấp `numpy`), bọc `try/except` quanh `import llama_cpp` để nếu wheel CUDA 12 vẫn không nạp được trên host CUDA 13 thì tự biên dịch bản CUDA 13 gốc (`CMAKE_ARGS="-DGGML_CUDA=on -DCMAKE_CUDA_ARCHITECTURES=75;80;89"`), và dừng ngay nếu `GPU offload == False`.
- Quét ưu tiên đúng file `AutoDecompiler-30B-pscode-Q4_K_M.gguf` (18.56 GB) trong dataset **`AutoDecompiler-30B-pscode-Q4_K_M`** (`/kaggle/input/datasets/wood1enqxyn/autodecompiler-30b-pscode-q4-k-m/...`) hoặc đệ quy toàn bộ `/kaggle/input`, giữ mặc định `ALLOW_HF_GGUF_DOWNLOAD = False` để tránh chạy nhầm bản nhỏ nếu quên gắn Input.
- Cắt prompt an toàn theo số token thực tế (`llm.tokenize`) thay vì cắt theo ký tự.

**Quy trình chạy lại `06b`:**
1. Upload lại file [06b_cross_exp_autodecompiler_obf.ipynb](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/notebook/06b_cross_exp_autodecompiler_obf.ipynb) mới lên Kaggle.
2. Trong sidebar **Input**, bấm **+ Add Input**:
   - Gắn Output notebook **`05a`** (`bindeobf_stratified_eval.jsonl`).
   - Gắn Dataset **`AutoDecompiler-30B-pscode-Q4_K_M`** (chứa `AutoDecompiler-30B-pscode-Q4_K_M.gguf` — 18.56 GB).
3. Bật **`Accelerator: GPU T4 x2`** + **`Internet: On`** rồi bấm **Save & Run All (Commit)**. Xong việc nhớ nhấn **Stop Session** ngay.

---

## 4. Hướng Dẫn Chạy Trên Google Colab (`T4 / L4 / A100`)

1. **Tải dữ liệu & Lưu bền vững bằng Google Drive:**
   - Trong mỗi notebook, giữ `COLAB_DRIVE_ROOT = "/content/drive/MyDrive/BINDEOFBENCH_EDA"`. Khi chạy Cell cấu hình, Colab sẽ xin quyền mount Google Drive — toàn bộ output, checkpoint `.jsonl` và biểu đồ sẽ được ghi thẳng vào thư mục Drive này nên **không bị mất khi Colab reset GPU**.
   - Ở `05a`, bật `ALLOW_ZENODO_DOWNLOAD = True`: notebook tự tải `BinDeobfBench.gz` (21,1 MB, MD5 `0bf0a8fda94b105054e8b3ceaabaf0ea`) từ Zenodo vào `/content/tmp/` và giải nén.
2. **Chọn Runtime phù hợp:**
   - `05a`, `05b` (chế độ mặc định), `07`: Chọn **CPU Runtime** (miễn phí, không tốn Compute Units).
   - `06a` (`SK²Decompile` 6.7B vLLM FP16): Chọn **T4 GPU (16GB)** trở lên (notebook tự hạ `MAX_MODEL_LEN = 4096` khi VRAM < 28GB). Khuyến nghị **L4 (24GB)** hoặc **A100 (40GB)** nếu muốn `MAX_MODEL_LEN = 8192`.
   - `06b` (`AutoDecompiler-30B-Q4_K_M` ~18–20 GB):
     - **Colab Pro (L4 24GB / A100 40GB):** Chạy mượt (`n_gpu_layers` tự chọn `26` trên L4 hoặc `-1` full GPU trên A100). Đặt `ALLOW_HF_GGUF_DOWNLOAD = True` nếu chưa copy file `.gguf` lên Google Drive.
     - **Colab Free (T4 16GB + RAM hệ thống ~12.7 GB):** **Cảnh báo:** Colab Free chỉ có ~12.7 GB System RAM, không đủ gánh phần layer CPU offload của model 30B Q4_K_M (~18–20 GB). Trên Free tier, hãy chạy `06b` trên **Kaggle `2× T4` (32GB VRAM + 30GB RAM)** theo `plan.md`.

---

## 5. Chế Độ Chạy Thử Nhanh (Smoke Test) vs Chạy Đầy Đủ (Full Batch)

Trước khi tiêu tốn nhiều giờ GPU, luôn chạy **Smoke Test (~15–30 phút)** bằng cách chỉnh các biến ở **Cell 2 (`# ---- User Configurable Parameters ----`)**:

| Notebook | Biến cấu hình | Smoke Test (Nhanh) | Full Run (Khuyến nghị `plan.md`) |
| :--- | :--- | :---: | :---: |
| `05a` | `STRATIFIED_TARGET` | `60` | `240` (hoặc `300`) |
| `05b` | `MAX_EVAL_SAMPLES` | `60` | `None` (toàn bộ `05a`) |
| `06a` | `MAX_SAMPLES` | `30` | `None` (toàn bộ `240`) |
| `06b` | `MAX_SAMPLES` / `INPUT_MODES` / `MAX_TURNS` | `20` / `["pseudocode"]` / `2` | `120`–`240` / `["pseudocode", "raw_asm"]` / `3` |

---

## 6. Xử Lý Sự Cố Thường Gặp (Troubleshooting)

| Lỗi gặp phải | Nguyên nhân | Cách xử lý ngay |
| :--- | :--- | :--- |
| **`RuntimeError: An attempt has been made to start a new process before the current process has finished its bootstrapping phase`** ở `06a` | vLLM V1 dùng `spawn` trên Python 3.13 nhưng script subprocess gọi `LLM(...)` ở top-level không có `if __name__ == '__main__':` | Đã vá trong `06a`: bọc `main()` sau `if __name__ == '__main__': multiprocessing.freeze_support()` và kiểm tra `returncode == 0` trước khi xóa `HF_CACHE`. Upload lại `06a` (hoặc thay 3 cell Phase 1/2) rồi chạy lại từ Cell 5. |
| **`FileNotFoundError` trên Kaggle** | Đường dẫn Dataset Kaggle khác username hoặc chưa Add Input | Kiểm tra sidebar phải **Input** (`+ Add Input -> Your Work -> Notebooks -> 05a`); các notebook `05b/06a/06b/07` mới tự quét đệ quy `/kaggle/input`. |
| **`CUDA OutOfMemoryError` ở `06a`** | Hàm làm rối quá dài với `max_model_len = 8192` | Giảm `GPU_MEM_UTIL` xuống `0.80` hoặc đặt `MAX_MODEL_LEN = 4096` trong Cell cấu hình `06a`. |
| **`OSError: libcudart.so.12: cannot open shared object file`** ở `06b` | Host Kaggle chạy CUDA 13.0 không có sẵn `libcudart.so.12` cho wheel `cu121` | Đã vá trong `06b`: cài `nvidia-cuda-runtime-cu12 nvidia-cublas-cu12` + preload bằng `RTLD_GLOBAL` (`--no-deps` giữ nguyên `numpy`), kèm fallback bọc `try/except` tự build native `GGML_CUDA=on` cho CUDA 13.0. |
| **`llama_cpp GPU offload: False`** ở `06b` (pip build `0.3.38` mất ~5 phút) | PyPI ra `0.3.38` source-only làm pip bỏ qua wheel `0.3.37` `cu121` | Đã vá trong Cell 3 của `06b`: ép `--only-binary=llama-cpp-python --no-deps "llama-cpp-python==0.3.37"` (`cu121` / `cu124`) + fallback build `GGML_CUDA=on` và assert `llama_supports_gpu_offload() == True`. |
| **`FileNotFoundError: Missing 'AutoDecompiler-30B-pscode-Q4_K_M.gguf'`** ở `06b` | Chưa gắn Dataset **`AutoDecompiler-30B-pscode-Q4_K_M`** vào Input | Bấm **+ Add Input → Your Work → Datasets → `AutoDecompiler-30B-pscode-Q4_K_M`** trong sidebar Kaggle. |
| **`CUDA OOM` / sập kernel khi load GGUF ở `06b`** | `n_gpu_layers` quá cao với 2× T4 | Notebook đã có bậc fallback `[32, 28, 24, 18]` (cho 30B) và `[-1, 35, 28]` (cho <10GB); nếu vẫn tràn RAM, giảm `N_CTX = 2048`. |
| **Cài `llama-cpp-python` biên dịch lâu hoặc không có CUDA** | `pip` tải bản source thay vì wheel CUDA sẵn | Giữ nguyên hàm `ensure_llama_cpp_cuda()` trong Cell 3 của `06b` (dùng `--only-binary=llama-cpp-python`). |
| **Session bị ngắt sau 9h/12h trên Kaggle** | Vượt quá thời gian phiên liên tục | Mở lại phiên mới và chạy lại bình thường — hàm `load_checkpoint_jsonl()` trong `06a` (mỗi 25 mẫu) và `06b` (mỗi 20 mẫu) sẽ **tự động bỏ qua các mẫu đã xong** và chạy tiếp! |
| **Báo đầy dung lượng `/kaggle/working` (20 GB)** | Lưu nhầm cache HuggingFace hoặc giải nén dữ liệu vào `/kaggle/working` | Kiểm tra lại biến `HF_HOME` phải trỏ về `/kaggle/tmp/hf_cache` và `CLEAN_HF_CACHE_AFTER_PHASE = True` luôn được bật ở `06a`. |
