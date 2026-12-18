# Báo cáo Thực nghiệm BinDeObfBench — Lần chạy 3 (Final Run)

> [!IMPORTANT]
> **Phạm vi nghiên cứu (Pre-DR-DAR Framing):** Báo cáo này ghi nhận kết quả **thử nghiệm thăm dò (EDA)** trên các framework mã nguồn mở hiện có (`BinDeObfBench`, `Qwen2.5-Coder-7B-Instruct`, `SK²Decompile`, `AutoDecompiler-30B-pscode-Q4_K_M`) nhằm chẩn đoán điểm gãy kỹ thuật và định hình hướng nghiên cứu cho **DR-DAR**. Toàn bộ số liệu bên dưới phản ánh hành vi của các baseline sẵn có; **hệ thống DR-DAR chưa được triển khai hay đánh giá trong các lần chạy này**.

---

## 1. Thay đổi & Thiết lập cho Lần chạy thứ 3 (Final Run)

Từ các giới hạn của Lần chạy 1 (`N = 22`) và Lần chạy 2 (`N = 230`, chưa bật `angr` cho nhánh mở rộng, thiếu cơ chế phạt lặp thích nghi theo lượt trên `AutoDecompiler`, và biểu đồ `Axis 3` chưa chuẩn hóa tổng 100%), Lần chạy 3 triển khai các cập nhật theo [`guide-v3.md`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/guide-v3.md) và gói tiện ích `bindeobf-utils` v3 trên Kaggle (`2× NVIDIA T4`, 16 GB VRAM/GPU):

| Thành phần / Notebook | Thay đổi & Thiết lập kỹ thuật trong Lần chạy 3 | Mục tiêu kiểm chứng |
| :--- | :--- | :--- |
| **`05a` (Data EDA)** | Chạy trên **CPU (`Internet: On`)** để cài `angr`; bật `TRY_ANGR_LIFTER = True` với worker cô lập timeout `20s` để thử dịch ngược trực tiếp các binary mở rộng thay vì chỉ đọc chuỗi giả lập. | Kiểm tra khả năng lifting/decompiling thực tế của `angr` trên `48` mẫu `synthetic_c_obf` và `160` mẫu `tigress_compiled`. |
| **`05b` (4D Metrics)** | Giữ cấu trúc 4 chiều (`BLEU`, `Semantic Similarity`, `Δ Entropy`, `Halstead Effort`) trên tập `230` mẫu chuẩn phân tầng và tập đối chứng `22` mẫu Zenodo. | Đo mặt bằng chất lượng input/baseline khi nhánh mở rộng đi qua pipeline `05a` v3. |
| **`06a` (`SK²Decompile`)** | Nâng cấp bộ tách khoảng trắng BPE lên **Safe-Spacer v3**; cô lập Phase 1 (`sk2decompile-struct-6.7b`) và Phase 2 (`sk2decompile-ident-6.7b`) qua hai subprocess `vLLM` riêng, dọn `/kaggle/tmp/hf_cache` giữa hai pha. | Vá lỗi dính token định danh (`ImmMove`, v.v.) sau Phase 2 và ghi nhận thêm thống kê chuyển đổi (`transition_stats`, `exec_transition_stats`). |
| **`06b` (`AutoDecompiler-30B`)** | Áp dụng cấu hình giải mã **Turn-adaptive**: `REPEAT_PENALTY = 1.05` ở Turn 1 và `1.15` từ Turn ≥ 2, bật `ENABLE_EARLY_STOP = True`; chạy cả hai đầu vào `pseudocode` (`N = 80`) và `raw_asm` (`N = 68`). | Giảm vòng lặp suy biến (`degenerate loop`), nâng khả năng tự sửa qua feedback trình biên dịch trên `raw_asm` thực. |
| **`07` (Cross-Analysis)** | Chuẩn hóa biểu đồ `Axis 3` về thang `100.0%` đúng quy ước cộng gộp; tách riêng thống kê vi mô `Axis 2` theo nguồn dữ liệu (`micro_summary_by_origin.csv`) và xuất `drdar_case_studies.md`. | Loại bỏ sai số trực quan trên `Axis 3` và tách rõ Build Rate, Unit-Test Match, Stuck, Crash, Early-Stop. |

---

## 2. Kiến trúc thực nghiệm & Flow thực thi

Pipeline Lần 3 duy trì cấu trúc 5 notebook nối tiếp qua dữ liệu phân tầng `bindeobf_stratified_eval.jsonl` (`N = 230`), tách biệt tiến trình để tuân thủ giới hạn ổ đĩa `/kaggle/working` (20 GB) và xung đột thư viện giữa `vLLM` và `llama-cpp-python`:

```mermaid
flowchart TD
    A["05a: CPU + Internet On<br/>Install angr, TRY_ANGR_LIFTER=True<br/>Stratified Sampling (N=230)"] --> B["bindeobf_stratified_eval.jsonl<br/>(22 Zenodo + 48 Synthetic BCF + 160 Tigress)"]
    B --> C["05b: 2x T4 GPU<br/>Qwen2.5-Coder-7B + 4D Metrics<br/>(N=230 Floor/Ref, 22 Zenodo LLM)"]
    B --> D["06a: 2x T4 GPU (vLLM Subprocess)<br/>Phase 1 Struct -> Clean Cache -> Phase 2 Ident<br/>+ Safe-Spacer v3 + GCC/Re-exec"]
    B --> E["06b: 2x T4 GPU (llama-cpp-python)<br/>AutoDecompiler-30B-Q4_K_M (max 5 turns)<br/>Turn-adaptive (1.05 / 1.15) + Early Stop"]
    C --> F["07: CPU Cross-Framework Synthesis<br/>4 Axes Charts + micro_summary_by_origin.csv<br/>+ drdar_case_studies.md"]
    D --> F
    E --> F
```

1. **Chặng `05a` (`CPU`):** Tải bộ dữ liệu tổng hợp `N = 230` (`74` mức `-O0`, `52` `-O1`, `52` `-O2`, `52` `-O3`), trích xuất disassembly thực cho nhóm `raw_asm` mở rộng qua `objdump -d` và chạy `_angr_worker` cho pseudocode của `208` mẫu mở rộng.
2. **Chặng `05b` (`GPU`):** Tính `BLEU`, `Semantic`, `Δ Entropy`, `Halstead Effort` cho `Clean_Reference` (`230`), `Obfuscated_Input_Floor` (`230`), và đọc/suy luận nhóm đối chứng `Repo_Preexisting_LLM` (`22` Zenodo) cùng `Local_Qwen2.5_Coder_7B` (`22` Zenodo ở phần cuối [`bindeobf_4d_metrics_detail.csv`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/05b/outputs/bindeobf_4d_metrics_detail.csv)).
3. **Chặng `06a` (`2× T4`):** Chạy `SK²Decompile` qua hai tiến trình `vLLM` độc lập trên toàn bộ `230` mẫu (`215` mẫu có ca kiểm thử thực thi), kiểm biên dịch GCC trước và sau `Safe-Spacer v3`, sau đó chạy unit-test (`p1_exec_ok`, `p2_exec_ok`).
4. **Chặng `06b` (`2× T4`):** Nạp `AutoDecompiler-30B-pscode-Q4_K_M.gguf` (18.56 GB) bằng `llama-cpp-python`, đánh giá vòng lặp phản hồi biên dịch tối đa 5 lượt trên `80` mẫu `pseudocode` và `68` mẫu `raw_asm` (`10` Zenodo + `12` `synthetic_c_obf` + `46` `tigress_compiled`).
5. **Chặng `07` (`CPU`):** Hợp nhất kết quả từ `05a`, `05b`, `06a`, `06b` thành 4 biểu đồ trục (`axis1`–`axis4`), bảng `cross_exp_degradation.csv`, `micro_summary_by_origin.csv` và `drdar_case_studies.md`.

---

## 3. Kết quả thực nghiệm Lần 3

### 3.1. Kết quả `05a` — Đứt gãy Lifter `angr` trên toàn bộ 208 mẫu mở rộng

Số liệu từ [`bindeobf_survivorship_bias.csv`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/05a/outputs/bindeobf_survivorship_bias.csv) và [`bindeobf_eda_inventory.csv`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/05a/outputs/bindeobf_eda_inventory.csv) chỉ ra một biến cố kỹ thuật chi phối toàn bộ nhánh `pseudocode` mở rộng của Lần 3:

| Nguồn dữ liệu | Kỹ thuật làm rối / Mức tối ưu | Tổng mẫu | `angr_failed_cnt` | `stub_cnt` | `mean_obf_loc` | `broken_rate_pct` | Ghi chú hiện trạng đầu vào |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`zenodo_official`** | 12 cấu hình + Malware (`-O0`) | 22 | 0 | 0 | — | **0.0%** | Giữ nguyên IDA pseudocode gốc từ bài báo |
| **`synthetic_c_obf`** | `BCF` (`-O0` đến `-O3`) | 48 | **48** | **48** | **1.0** | **100.0%** | 12 task/opt; `raw_asm` vẫn giữ hợp ngữ ELF thật |
| **`tigress_compiled`** | `FLA`, `MBA`, `Opaque`, `FLA_MBA_Opaque` (`-O0..-O3`) | 160 | **160** | **160** | **1.0** | **100.0%** | 48+48+48+16; `raw_asm` vẫn giữ hợp ngữ ELF thật |
| **Tổng cộng (`N = 230`)** | Toàn bộ tập phân tầng | **230** | **208** | **208** | — | **90.43%** | **208/208** mẫu mở rộng rơi về stub 1 dòng |

**Nguyên nhân gốc rễ:** Khi bật `TRY_ANGR_LIFTER = True`, chặng `05a` đã nạp các file object `.o` chưa liên kết (biên dịch bằng `gcc -c`) vào `angr.Project(..., auto_load_libs=False)` bên trong `_angr_worker` (`timeout = 20s`) và nuốt ngoại lệ, khiến **208/208** mẫu trả về chuỗi đánh dấu lỗi 1 dòng `/* ANGR_DECOMPILE_FAILED */`. Trong khi đó, nhánh `raw_asm` (`58` mẫu ELF mở rộng + `10` mẫu Zenodo) trích xuất bằng `objdump -d` (`asm_origin = "obfuscated_elf"`) hoàn toàn nguyên vẹn. Vì vậy, mọi phân tích `05b`, `06a`, `06b` của Lần 3 phải **tách bạch tuyệt đối** nhóm đầu vào thật (`22` Zenodo + `58` ELF `raw_asm`) khỏi `208` mẫu `pseudocode` bị lỗi lifter.

![Phân bố dữ liệu và thiên lệch sống sót Lần 3](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/05a/charts/05a_eda_distribution_and_bias.png)

### 3.2. Kết quả `05b` — Baseline 4D Metrics

Theo [`bindeobf_author_comparison.csv`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/05b/outputs/bindeobf_author_comparison.csv) và [`bindeobf_4d_metrics_detail.csv`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/05b/outputs/bindeobf_4d_metrics_detail.csv) (505 dòng = 1 header + 230 `Clean_Reference` + 230 `Obfuscated_Input_Floor` + 22 `Repo_Preexisting_LLM` + 22 `Local_Qwen2.5_Coder_7B`):

| Hệ thống / Nhóm đo | Phạm vi mẫu | BLEU (%) | Semantic (%) | Δ Entropy | Halstead Effort | Nhận xét trực tiếp |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`Clean_Reference`** | 230 | 100.00 | 99.99 | 4.83 | 41,530.31 | Mốc mã nguồn C sạch tham chiếu |
| **`Obfuscated_Input_Floor`** | 230 | **1.10** | **38.09** | **1.87** | **19,566.46** | Bị kéo sụp bởi 208 stub `angr` 1 dòng |
| **`Repo_Preexisting_LLM`** | 22 (Zenodo) | 13.54 | 62.00 | 4.85 | 47,830.65 | Giữ nguyên baseline tác giả trên 22 mẫu gốc |
| **`Local_Qwen2.5_Coder_7B`** | 22 (Zenodo) | 10.29 | 59.20 | 4.89 | 71,121.34 | Trùng khớp số đo trên 22 mẫu Zenodo sạch |

![So sánh Baseline 4D Lần 3](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/05b/charts/05b_4d_baseline_comparison.png)

### 3.3. Kết quả `06a` — `SK²Decompile` với Safe-Spacer v3

Dữ liệu từ [`sk2_bindeobf_metrics.csv`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/06a/outputs/sk2_bindeobf_metrics.csv), [`sk2_bindeobf_error_analysis.json`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/06a/logs/sk2_bindeobf_error_analysis.json) và [`sk2_bindeobf_time.log`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/06a/logs/sk2_bindeobf_time.log) cho thấy hai bức tranh trái ngược giữa tập đối chứng Zenodo và tập 208 stub hỏng:

| Phân nhóm | Số mẫu (`Testable`) | P1 Raw Build | P1 Safe-Spaced Build | P2 Raw Build | P2 Safe-Spaced Build | Re-exec (P1 / P2) | Hiện tượng ghi nhận |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`zenodo_official` (Đầu vào thật)** | 22 | `8/22` (**36.36%**) | `11/22` (**50.00%**) | `0/22` (0.00%) | `11/22` (**50.00%**) | `0.00%` / `0.00%` | Safe-Spacer v3 cứu `3` ca P1 & `11` ca P2; `ImmMove` đạt **75.0%** (`3/4`) |
| **Expanded `angr_failed` (Stub 1 dòng)** | 208 | `0/208` (0.00%) | `0/208` (0.00%) | `0/208` (0.00%) | `208/208` (**100.00%**) | `0.00%` / `0.00%` | **Hallucinated Build**: sinh hàm giả để qua GCC, BLEU `0.43%–0.57%` |
| **Tổng toàn tập (`N = 230`)** | 230 (`215`) | `8/230` (3.48%) | `11/230` (4.78%) | `0/230` (0.00%) | `219/230` (**95.22%**) | `0/215` / `0/215` (**0.00%**) | `fixed_compile_by_phase2 = 209`, `broken_exec = 0`, `both_fail_exec = 215` |

- **Tác dụng thực chất của Safe-Spacer v3 trên `zenodo_official` (`N = 22`):** Cứu `ImmMove` từ `50.0%` lên **`75.0%` (3/4)**; `Malware`, `ImmMove_SUB`, `BCF_MBA_ImmMove_Opaque_SUB` đạt `100.0%`; `FLA`, `MBA`, `Opaque` đạt `50.0%`; `BCF` `33.33%`; `SUB` `33.33%` (ghi nhận đúng `1` ca `broken_compile_by_phase2`: mẫu `e8a10641e099ab05` cấu hình `SUB`).
- **Hiện tượng *Hallucinated Build* trên 208 stub:** Khi nhận `phase1_ir` rỗng nghĩa từ stub `/* ANGR_DECOMPILE_FAILED */`, Phase 2 phát sinh chuỗi vòng lặp vô nghĩa (`voidfunc1(intarg1){intvar183=0;...intvar264`) chạm giới hạn `1536` token rồi được `balance_braces()` tự đóng ngoặc và Safe-Spacer v3 chèn khoảng trắng, khiến GCC biên dịch thành công giả tạo `100%` (`rescued_by_safe_spacer_p2 = 219` toàn cục), trong khi tỷ lệ thực thi đúng (**Re-exec**) bằng **0/215 (0.00%)**.
- **Chi phí vận hành (`sk2_bindeobf_time.log`):** Phase 1 mất `404.15s` load + `2661.70s` inference (`123.27 tps`); Phase 2 mất `380.55s` load + `5032.77s` inference (`65.22 tps`). Tổng thời gian suy luận `7694.47s` (`128.24 phút`), tương ứng **`0.93 GPU-h / 100 mẫu`** với `25.4 GB` VRAM đỉnh.

### 3.4. Kết quả `06b` & `07` — `AutoDecompiler-30B` (Turn-adaptive + Early Stop)

Số liệu chính xác theo từng nguồn dữ liệu trích từ [`micro_summary_by_origin.csv`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/07/outputs/micro_summary_by_origin.csv) và [`autodecomp_bindeobf_metrics.csv`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/06b/outputs/autodecomp_bindeobf_metrics.csv):

| Nguồn gốc (`source_origin`) | Đầu vào | `N` (`Test`) | Turn 1 Build | Final Build (`Rescued`) | Unit-Test Matched | Divergent | Stuck | Degen | Early Stop |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`synthetic_c_obf`** *(stub)* | `pseudocode` | 12 (`12`) | 0.00% | **75.00%** (`9`) | **0.00%** | 0.00% | 25.00% | 0.00% | 0 |
| **`tigress_compiled`** *(stub)* | `pseudocode` | 46 (`46`) | 0.00% | **95.65%** (`44`) | **0.00%** | 0.00% | 4.35% | 0.00% | 0 |
| **`zenodo_official`** *(thật)* | `pseudocode` | 22 (`7`) | 31.82% | **40.91%** (`2`) | **0.00%** | 0.00% | 54.55% | 18.18% | 1 |
| **`synthetic_c_obf`** *(ELF thật)* | `raw_asm` | 12 (`12`) | 8.33% | **16.67%** (`1`) | **0.00%** | 0.00% | 83.33% | 25.00% | 0 |
| **`tigress_compiled`** *(ELF thật)* | `raw_asm` | 46 (`46`) | 13.04% | **21.74%** (`4`) | **0.00%** | 10.87% | 73.91% | 41.30% | 3 |
| **`zenodo_official`** *(clean -O0)* | `raw_asm` | 10 (`4`) | **60.00%** | **60.00%** (`0`) | **0.00%** | 25.00% | 40.00% | 0.00% | 0 |

Tổng hợp trên hai nhóm đáng chú ý nhất:
1. **Nhóm `raw_asm` mở rộng trên binary ELF thật bị làm rối (`N = 58`):** Turn 1 Build đạt `7/58 (12.07%)` và Final Build đạt **`12/58 (20.69%, rescued = 5)`**; `stuck = 44/58 (75.86%)`, `degenerate = 22/58 (37.93%)`, `divergent = 5/58 (8.62%)`, `early_stopped = 3` và **`matched = 0/58 (0.00%)`**. Trên toàn bộ `raw_asm` (`N = 68`), Turn 1 đạt `13/68 (19.12%)`, Final đạt `18/68 (26.47%)`.
2. **Nhóm `pseudocode` mở rộng bị lỗi `angr` (`N = 58`):** Turn 1 đạt `0/58 (0.00%)` nhưng Final nhảy lên **`53/58 (91.38%, rescued = 53)`** nhờ **lách trình biên dịch (*Reward Hacking*)** — mô hình gọi `__cpm__exit_success()` để tạo hàm `void func0(...)` biên dịch qua GCC từ một dòng báo lỗi `/* ANGR_DECOMPILE_FAILED */`, nhưng **`matched = 0/58 (0.00%)`** (ghi nhận chi tiết trong [`drdar_case_studies.md`](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/07/outputs/drdar_case_studies.md)).

### 3.5. Bốn trục phân tích chéo (`07/charts/`)

![Trục 1 - Tác động mức tối ưu -O0..-O3](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/07/charts/axis1_opt_impact.png)

![Trục 2 - Nghịch lý đo lường Build Rate vs Unit-Test Match](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/07/charts/axis2_measurement_paradox.png)

![Trục 3 - Phân rã suy giảm chuẩn hóa 100%](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/07/charts/axis3_bindeobf_degradation_decomposition.png)

![Trục 4 - Chi phí vận hành trên Kaggle 2x T4](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/Output-Run-Final/07/charts/axis4_kaggle_operational_cost.png)

- **`Axis 1` (`-O0..-O3`):** Đường `raw_asm` của `AutoDecompiler-30B` giảm dốc theo mức tối ưu (`~32.3%` tại `-O0` → `33.3%` tại `-O1` → `20.0%` tại `-O2` → `15.4%` tại `-O3`), phản ánh áp lực thật của tối ưu hóa trình biên dịch lên hợp ngữ bị làm rối; các đường `pseudocode` tăng cao tại `-O1..-O3` do bị chi phối bởi nhóm stub `angr` giả lập build.
- **`Axis 2` (*Measurement Paradox*):** Minh họa trực diện độ chênh giữa **Compile Success** (tới `77.5%` ở `pseudocode`, `26.5%` ở `raw_asm`) và **True Functional Match = `0.00%`** trên toàn bộ cả hai chế độ.
- **`Axis 3` (Phân rã nguyên nhân thất bại chuẩn 100%):** Toàn bộ các cột đều cộng khít **100.0%** giữa lỗi tầng decompiler (`Decompiler Broken`), suy luận LLM (`LLM Reasoning Failure`) và phần phục hồi (`Recovered`), tách rõ nhóm `SingleObf BCF` (`25%` Decompiler Broken), `FLA` (`8.3%`), `Opaque` (`9.1%`) khỏi `Zenodo` (`0%` Decompiler Broken).
- **`Axis 4` (Chi phí Kaggle `2× T4`):** `SK²Decompile` sử dụng **`25.4 GB`** VRAM đỉnh với chi phí **`0.93 GPU-h / 100 mẫu`** (thanh scaled `×5` đạt `~4.65`); `AutoDecompiler-30B-Q4_K_M` sử dụng **`21.5 GB`** VRAM đỉnh, thanh scaled `×5` vượt nhẹ mốc `30` (tương đương **`~6.1 GPU-h / 100 mẫu`** theo đọc biểu đồ).

---

## 4. So sánh Lần 3 với Lần 1 và Lần 2 (Trên miền công bằng)

Để tránh nhiễu từ `208` stub `angr` ở Lần 3, phép so sánh tiến bộ kỹ thuật được cố định trên **các tập đầu vào thật không đổi** (`22` Zenodo + `10` Zenodo `raw_asm` + `58` Obf ELF `raw_asm`):

| Thước đo trên đầu vào thật | Lần 1 (`N = 22` / `10`) | Lần 2 (Đầu vào sạch, `N = 230`) | Lần 3 (Final Run) | Delta Lần 3 vs Lần 2 & Nguyên nhân |
| :--- | :---: | :---: | :---: | :--- |
| **`SK²Decompile` P1 Safe-Spaced (`22` Zenodo)** | 36.36% *(Raw)* | **50.00%** (`11/22`) | **50.00%** (`11/22`) | Giữ ổn định mức trần Phase 1 trên Zenodo |
| **`SK²Decompile` P2 Safe-Spaced (`22` Zenodo)** | 0.00% *(Raw)* | 45.45% (`10/22`) | **50.00%** (`11/22`) | **+4.55 điểm %** nhờ Safe-Spacer v3 đẩy `ImmMove` từ 50% lên 75% |
| **`AD-30B` Final Build (`22` Zenodo `pcode`)** | 27.27% (`6/22`) | **40.91%** (`9/22`) | **40.91%** (`9/22`) | Ổn định; Turn-adaptive giúp thêm `1` ca early-stop |
| **`AD-30B` Final Build (`10` Zenodo `raw_asm`)** | **80.00%** (`8/10`) | 50.00% (`5/10`) | **60.00%** (`6/10`) | **+10.00 điểm %** vs Lần 2 nhờ giảm vòng lặp (`degen = 0%`) |
| **`AD-30B` Final Build (`58` Obf ELF `raw_asm`)** | *(Chưa có)* | 15.52% (`9/58`) | **20.69%** (`12/58`) | **+5.17 điểm %** (`stuck` giảm `84.48% → 75.86%`, `rescued = 5`) |
| **`AD-30B` Unit-Test Matched (`58` Obf ELF `raw_asm`)** | *(Chưa có)* | **0.00%** (`0/58`) | **0.00%** (`0/58`) | Biên dịch được nhưng chưa tái tạo đúng ngữ nghĩa chức năng |
| **`07 Axis 3` Tổng tỷ lệ chuẩn hóa** | Chưa tổng hợp | Chưa khít 100% | **100.0% mọi cột** | Sửa triệt để phép tính chồng lớp biểu đồ |

*(Ghi chú bổ sung: trên `58` mẫu `pseudocode` mở rộng, Lần 2 dùng pseudocode/fallback sạch cho `AutoDecompiler` `22.41%` build với **`20.69% (12/58)` Unit-Test Matched**, và `SK²Decompile` P1 Exec `31.63%` toàn tập — do đó Lần 2 vẫn là mốc baseline sạch cho nhánh `pseudocode` mở rộng, trong khi Lần 3 cung cấp bằng chứng tốt nhất cho `raw_asm`, `SK²` Spacer v3 trên Zenodo và hiện tượng sập lifter `angr`.)*

---

## 5. Đánh giá kết quả & Định hướng tiền DR-DAR

1. **Hiệu quả của các bản vá suy luận & hậu xử lý (Tích cực):** `Safe-Spacer v3` chứng minh lỗi compile Phase 2 của `SK²Decompile` chủ yếu đến từ hậu xử lý BPE, đẩy tỷ lệ build trên `zenodo_official` lên ngang Phase 1 (`50.00%`). Đồng thời, `Turn-adaptive REPEAT_PENALTY` (`1.05` → `1.15`) + `Early Stop` cải thiện trực tiếp `AutoDecompiler-30B` trên `raw_asm` bị làm rối (`15.52%` → **`20.69%`**), giảm tỷ lệ kẹt (`stuck`) gần `9 điểm %` mà không làm sụp đổ Zenodo (`60.00%`).
2. **Hai lỗ hổng trọng tâm được phơi bày qua Lần 3:**
   - **Đứt gãy tiền xử lý `.o` → `angr`:** Dùng `angr.Project` trực tiếp trên relocatable object file (`.o`) kèm cơ chế nuốt ngoại lệ biến `208/208` mẫu mở rộng thành stub 1 dòng, vô hiệu hóa hoàn toàn đầu vào cho cả `05b`, `06a` và nhánh `pseudocode` của `06b`.
   - **Nghịch lý đo lường (*Hallucinated Build* / *Reward Hacking*):** Khi thiếu tín hiệu kiểm chứng ngữ nghĩa/thực thi trong vòng lặp, cả `SK²Decompile` P2 (`95.22%` toàn tập, `0%` Re-exec) lẫn `AutoDecompiler` (`91.38%` `pseudocode` mở rộng, `0%` Matched) đều tối ưu hóa để "qua mặt GCC" bằng hàm rỗng hoặc vòng lặp vô nghĩa thay vì khôi phục logic gốc.
3. **Gợi mở định hướng cho nghiên cứu DR-DAR (Chưa triển khai):**
   - Tầng thu nhận nhị phân cần buộc kiểm tra tính toàn vẹn của linked ELF (`gcc` không `-c` hoặc có bước link tối thiểu) và **cấm fall-back âm thầm** về sentinel string trong metric đánh giá LLM.
   - Hệ thống tương lai theo hướng **DR-DAR** cần chuyển từ *Compile-Only Feedback* sang **Semantic / Behavioral Verification Feedback** (kết hợp `raw_asm` + dấu vết thực thi/I-O hoặc ràng buộc biểu diễn trung gian) nhằm chặn triệt để `Hallucinated Build` và hướng giải mã tới `Unit-Test Match > 0%` trên binary bị làm rối (`raw_asm` Obf ELF hiện vẫn dừng ở `0.00%`).
