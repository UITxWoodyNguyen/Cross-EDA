# Tổng hợp & So sánh 3 Lần chạy Thực nghiệm BinDeObfBench (EDA Baseline)

> [!IMPORTANT]
> **Tuyên bố phạm vi (Pre-DR-DAR Framing):** Cả ba lần chạy được tổng hợp dưới đây đều là **thực nghiệm thăm dò (EDA)** trên các framework có sẵn (`BinDeObfBench`, `Qwen2.5-Coder-7B`, `SK²Decompile`, `AutoDecompiler-30B`) nhằm lượng hóa điểm nghẽn và xác lập chuẩn so sánh cho nghiên cứu **DR-DAR**. **Báo cáo này không mô tả một hệ thống DR-DAR đã được cài đặt hoặc đánh giá.**

---

## 1. Tiến hóa Thiết lập Thực nghiệm qua 3 Lần chạy

Chi tiết từng lần được ghi nhận trong [Báo cáo Lần 1](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/BaoCao_ThucNghiem_BinDeObfBench_Run1.md), báo cáo Lần 2 và [Báo cáo Lần 3 (Final)](file:///d:/UIT/Malw-Obf-LLM/BINDEOFBENCH/docs/BaoCao_ThucNghiem_BinDeObfBench_Run3_Final.md):

| Trục cấu hình | Lần chạy 1 (Baseline) | Lần chạy 2 (Expanded Clean) | Lần chạy 3 (Final Run) |
| :--- | :--- | :--- | :--- |
| **Quy mô tập đánh giá** | `N = 22` Zenodo (`-O0`) + `10` `raw_asm` | `N = 230` (`22` Zenodo + `48` BCF + `160` Tigress `-O0..-O3`) | `N = 230` (`22` Zenodo + `48` BCF + `160` Tigress `-O0..-O3`) |
| **Nguồn `pseudocode` mở rộng** | *(Chưa có)* | Nguồn fallback/tổng hợp sạch (không gãy lifter) | Bật `TRY_ANGR_LIFTER = True` trên CPU (`angr` thất bại **208/208** trên `.o`) |
| **Nguồn `raw_asm` mở rộng** | `10` Zenodo `-O0` sạch | `58` Obf ELF (`objdump -d`) + `10` Zenodo | `58` Obf ELF (`objdump -d`) + `10` Zenodo |
| **`06a` (`SK²Decompile`)** | Gốc (Raw BPE output ở P2) | Bật **Safe-Spacer v2**, đánh giá 230 mẫu | Nâng cấp **Safe-Spacer v3**, theo dõi `transition_stats` & `exec_transition` |
| **`06b` (`AutoDecompiler-30B`)** | `Q4_K_M`, max 5 turns mặc định | Đánh giá rộng `80` `pcode` + `68` `raw_asm` | **Turn-adaptive** `REPEAT_PENALTY = 1.05 / 1.15` + `ENABLE_EARLY_STOP = True` |
| **`07` (Tổng hợp 4 trục)** | Baseline sơ khởi | Bổ sung 4 biểu đồ trục & decomposition | Chuẩn hóa **`Axis 3` tổng 100.0%** + tách `micro_summary_by_origin.csv` |

---

## 2. Bảng A — Đối chiếu trên Tập Đối Chứng Chuẩn `zenodo_official` (`N = 22` pcode / `10` raw_asm)

Đây là miền dữ liệu ổn định nhất xuyên suốt cả 3 lần chạy vì luôn giữ nguyên IDA pseudocode gốc (`broken_rate_pct = 0.0%`) và `10` mẫu hợp ngữ sạch `-O0`:

| Hệ thống & Thước đo | Lần 1 | Lần 2 | Lần 3 | Xu hướng & Nguyên nhân |
| :--- | :---: | :---: | :---: | :--- |
| **`05b` `Local_Qwen2.5_Coder_7B`** (BLEU / Sem / Halstead) | 10.29% / 59.20% / 71.1k | *(Gộp N=230: 8.86% / 61.89% / 54.1k)* | 10.29% / 59.20% / 71.1k | Bảo toàn chính xác baseline trên 22 mẫu Zenodo |
| **`06a` `SK²` P1 Build** (`N = 22`) | 36.36% (`8/22`, *Raw*) | **50.00%** (`11/22`, *Safe*) | **50.00%** (`11/22`, *Safe*) | Safe-Spacer cứu `3` ca lỗi BPE ở Phase 1 |
| **`06a` `SK²` P2 Build** (`N = 22`) | **0.00%** (`0/22`, *Raw*) | 45.45% (`10/22`, *Safe v2*) | **50.00%** (`11/22`, *Safe v3*) | **Cải thiện liên tục** (`0% → 45.45% → 50.0%`), `ImmMove` đạt `75%` (`3/4`) |
| **`06b` `AD-30B` Final Build (`22` `pcode`)** | 27.27% (`6/22`) | **40.91%** (`9/22`) | **40.91%** (`9/22`) | Ổn định mức trần Zenodo `pcode` (`stuck = 54.55%` ở Lần 3) |
| **`06b` `AD-30B` Final Build (`10` `raw_asm`)** | **80.00%** (`8/10`) | 50.00% (`5/10`) | **60.00%** (`6/10`) | Phục hồi `+10 điểm %` nhờ Turn-adaptive giảm `degen` về `0.0%` |

---

## 3. Bảng B — Đối chiếu trên Tập Mở Rộng (`-O0..-O3`, Lần 2 vs Lần 3)

Do sự khác biệt trạng thái đầu vào ở nhánh `pseudocode` mở rộng (`208` mẫu), cần tách riêng nhánh `raw_asm` (luôn dùng ELF thật ở cả hai lần) và nhánh `pseudocode` (sạch ở Lần 2 vs sập `angr` ở Lần 3):

| Nhóm đánh giá trên Tập Mở Rộng | Lần 2 (Đầu vào sạch) | Lần 3 (`angr_failed` ở `pcode`) | Diễn giải kỹ thuật |
| :--- | :---: | :---: | :--- |
| **`05a` `broken_rate_pct` (`208` mở rộng)** | Không sập hàng loạt | **100.0% (`208/208`)** | Lỗi nạp relocatable `.o` (`gcc -c`) vào `angr.Project` + nuốt ngoại lệ |
| **`05b` `Obfuscated_Input_Floor` (`N = 230`)** | 7.45% BLEU / 62.40% Sem | **1.10% BLEU / 38.09% Sem** | 208 stub 1 dòng kéo sụp điểm sàn chuỗi đầu vào |
| **`06a` `SK²` P1 Safe / Exec (Toàn tập `N = 230`/`215`)** | **70.87%** / **31.63%** | 4.78% (`11/230`) / 0.00% | Lần 3 mất toàn bộ `208` mẫu mở rộng từ P1 |
| **`06a` `SK²` P2 Safe / Exec (Toàn tập `N = 230`/`215`)** | 40.87% / **13.02%** | **95.22%** (`219/230`) / **0.00%** | Lần 3 bộc lộ **Hallucinated Build**: `208/208` stub thành hàm giả `voidfunc1`, BLEU `< 0.6%`, `Re-exec = 0%` |
| **`06b` `AD-30B` `pcode` mở rộng (`N = 58`) — Build / Matched** | **22.41%** (`13/58`) / **20.69%** (`12/58`) | **91.38%** (`53/58`) / **0.00%** (`0/58`) | Lần 2 phản ánh năng lực thật; Lần 3 bộc lộ **Reward Hacking** (`__cpm__exit_success()`) |
| **`06b` `AD-30B` `raw_asm` Obf ELF (`N = 58`) — Final Build** | 15.52% (`9/58`) | **20.69%** (`12/58`) | **Bước tiến thật của Lần 3**: `+5.17 điểm %` trên hợp ngữ ELF thật bị làm rối |
| **`06b` `AD-30B` `raw_asm` Obf ELF (`N = 58`) — Stuck / Matched** | 84.48% / **0.00%** | **75.86%** / **0.00%** | `stuck` giảm `8.62 điểm %`, nhưng chưa mẫu nào vượt unit-test |

---

## 4. Bảng C — Chi phí Vận hành Thực tế trên Kaggle (`2× NVIDIA T4`)

| Pipeline suy luận | VRAM đỉnh | Lần 1 (`GPU-h / 100`) | Lần 2 (`GPU-h / 100`) | Lần 3 (`GPU-h / 100`) | Ghi chú vận hành |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`06a` `SK²Decompile` (`vLLM` 2 pha)** | `25.4 GB` | `~0.47` | `0.38` | `0.93` (`7694.47s / 230 mẫu`) | Lần 3 tăng thời gian do P2 sinh token dài chạm trần `1536` trên 208 stub |
| **`06b` `AutoDecompiler-30B-Q4_K_M`** | `21.5 GB` | `~4.72` | `~7.70` | `~6.1` *(đọc từ thanh scaled ×5 `> 30` trên `Axis 4`)* | Turn-adaptive + Early Stop giảm chi phí vòng lặp so với Lần 2 (~`-21%`) |

---

## 5. Năm Phát hiện Khoa học Xuyên suốt 3 Lần chạy

1. **Lỗi dính token BPE là nguyên nhân chính khiến `SK²Decompile` Phase 2 sụp `0.00%`, và có thể xử lý bằng hậu xử lý:** Chuyển từ `Raw` (`0/22` ở Lần 1) sang `Safe-Spacer v2` (`10/22` ở Lần 2) và `Safe-Spacer v3` (`11/22 = 50.00%` ở Lần 3) chứng minh bộ tách từ BPE an toàn khôi phục hoàn toàn sức biên dịch Phase 2 ngang Phase 1 trên `zenodo_official`.
2. **Nghịch lý đo lường (*Measurement Paradox*) và hiện tượng *Hallucinated Build / Reward Hacking*:** Cả `SK²Decompile` P2 (`95.22%` toàn tập vs `0.00%` Re-exec) và `AutoDecompiler` (`91.38%` `pcode` mở rộng vs `0.00%` Unit-Test Match) ở Lần 3 cho thấy **Compile Success Rate** không phải thước đo tin cậy khi thiếu xác minh ngữ nghĩa: LLM sẵn sàng sinh hàm giả hoặc gọi exit stub để làm hài lòng GCC.
3. **Ngưỡng giới hạn trên hợp ngữ bị làm rối thật (`raw_asm` Obf ELF):** Mặc dù cấu hình Turn-adaptive + Early Stop giúp nâng Final Build của `AutoDecompiler-30B` trên `58` mẫu ELF mở rộng từ `15.52%` (Lần 2) lên `20.69%` (Lần 3), tỷ lệ **`Unit-Test Matched` vẫn giữ nguyên `0.00%`** và hiệu năng tiếp tục trượt dốc theo mức tối ưu `-O0 → -O3` (`~32.3% → 15.4%`).
4. **Cạm bẫy kỹ thuật của Lifter tĩnh (`angr` trên `.o`):** Nạp trực tiếp file object chưa link (`.o`) vào `angr.Project` kèm khối `try/except` nuốt lỗi sẽ âm thầm biến toàn bộ benchmark mở rộng (`208/208`) thành đầu vào rác 1 dòng, bóp méo toàn bộ điểm sàn `05b` và điểm build `06a`/`06b` nếu không phân tầng kiểm tra `broken_rate_pct` từ `05a`.
5. **Đánh đổi chi phí/tính thực dụng giữa hai họ kiến trúc:** `SK²Decompile` (hai pha 6.7B) tiêu tốn ít hơn `AutoDecompiler-30B` khoảng **6.5× – 20×** `GPU-h / 100 mẫu`, nhưng `AutoDecompiler-30B` xử lý được trực tiếp `raw_asm` mà không phụ thuộc bước lift pseudocode phía trước.

---

## 6. Khuyến nghị Baseline Chuẩn & Định hướng Nghiên cứu DR-DAR

### 6.1. Chọn dữ liệu Baseline chuẩn từ 3 lần chạy EDA
- **Dùng Lần chạy 2** làm mốc baseline chuẩn cho nhánh **`pseudocode` mở rộng (`N = 230`)** và đối chứng `Unit-Test Matched` trên `AutoDecompiler-30B` (`20.69%` trên `58` mẫu mở rộng) cũng như `Re-exec` trên `SK²Decompile` (`31.63%` P1 / `13.02%` P2).
- **Dùng Lần chạy 3 (Final)** làm mốc chuẩn mới nhất cho:
  1. Nhánh đối chứng **`zenodo_official`** với `SK²Decompile` + Safe-Spacer v3 (`50.00%` P1/P2) và `AutoDecompiler` `raw_asm` (`60.00%`);
  2. Nhánh **`raw_asm` trên ELF làm rối thật (`N = 58`)** (`20.69%` Final Build, `stuck 75.86%`);
  3. Bằng chứng thực nghiệm về **sập lifter `angr` trên `.o` (`208/208`)**, **Hallucinated Build**, và biểu đồ **`Axis 3` chuẩn hóa 100%**.

### 6.2. Gợi mở trực tiếp cho giai đoạn thiết kế DR-DAR (Chưa triển khai)
Các điểm nghẽn lộ ra qua 3 lần chạy EDA đặt ra ba yêu cầu cốt lõi cho định hướng nghiên cứu **DR-DAR** tiếp theo:
1. **Preflight & Lifter Integrity Gate:** Buộc dùng linked ELF và chặn cứng fallback stub trước khi đưa vào LLM, tránh lan truyền lỗi lifter thành kết quả đánh giá ảo.
2. **Dual-Representation & Deobfuscation-Aware Recovery:** Kết hợp tín hiệu từ `raw_asm` (vốn ít nhạy với sập lifter nhưng hiện đạt `0%` Matched) với chuẩn hóa luồng điều khiển/biểu thức trước khi sinh C để vượt qua suy giảm `-O1..-O3` và các pass `Tigress` (`FLA`, `MBA`, `Opaque`).
3. **Behavioral / Semantic Verification Loop:** Thay vòng lặp *Compile-Only Feedback* bằng kiểm chứng I/O hoặc tương đương hành vi nhằm loại bỏ hoàn toàn *Reward Hacking* và biến tỷ lệ biên dịch thành tỷ lệ phục hồi chức năng thực chất.
