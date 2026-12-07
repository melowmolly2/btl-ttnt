# BTL Trí Tuệ Nhân Tạo — Tic-Tac-Toe & Cờ Tướng AI

**Môn học:** Trí Tuệ Nhân Tạo  
**Nhóm thực hiện:** Phạm Thiên Minh, Lục Gia Bảo (UET-VNU)  
**Deadline:** 10/12/2026  
**Hình thức:** Report IEEE + GitHub repo + Demo + Vấn đáp

---

## Tài liệu trực tuyến (Overleaf)

- **Report IEEE (English):** https://www.overleaf.com/project/6b16c7f0d21ac1e5dc333de6/share#d3f34c1c5a889387ed8215e0b016ead70a3ea932aabb7073
- **Báo cáo IEEE (Tiếng Việt):** https://www.overleaf.com/project/6b16c83d837382f59f287deb/share#cecde6f4e877d672196b863551c924d97f1979e4de027f14
- **Slide thuyết trình (17 trang):** https://www.overleaf.com/project/6b16c86c34a3a3a0a2bc5c95/share#c3f693db183a185cdc9ca98338ce89c1f28876b81fae6c55

---

## Cấu trúc thư mục

```
btl-ttnt/
├── src/
│   ├── game/           # Logic bàn cờ Tic-Tac-Toe / Gomoku
│   │   ├── board.py        # Lớp Board: trạng thái bàn cờ, kiểm tra thắng/thua
│   │   └── game.py         # Vòng lặp game chính, giao diện console
│   ├── minimax/        # Thuật toán Minimax + Alpha-Beta (dùng chung cho cả 2 game)
│   │   ├── minimax.py      # Minimax thuần
│   │   └── alpha_beta.py   # Minimax + cắt tỉa Alpha-Beta
│   ├── mcts/           # Thuật toán MCTS + UCT (dùng chung cho cả 2 game)
│   │   ├── node.py         # Lớp Node của cây MCTS (5 biến thể UCT + Progressive Bias)
│   │   ├── mcts.py         # MCTS với UCT chính
│   │   └── rollout.py      # Rollout ngẫu nhiên và heuristic cho Tic-Tac-Toe
│   ├── xiangqi/        # [Bonus] Module Cờ Tướng (Xiangqi 10×9)
│   │   ├── engine.py       # Luật cờ tướng, Zobrist hash, PST & Engine AI (Negamax+TT+QS)
│   │   ├── board.py        # Lớp XiangqiBoard (adapter chuẩn Board), material_eval, XiangqiEngineAgent
│   │   ├── rollout.py      # Rollout ngẫu nhiên & heuristic (MVV-LVA + chọn k=3) cho Cờ Tướng
│   │   └── game.py         # Vòng lặp CLI chơi Cờ Tướng
│   └── utils/          # Tiện ích chung
│       ├── evaluate.py     # Hàm lượng giá Tic-Tac-Toe (evaluation function)
│       └── visualize.py    # Vẽ đồ thị kết quả thực nghiệm (Tic-Tac-Toe & Cờ Tướng)
├── tests/
│   ├── test_ttt.py     # Kiểm thử Tic-Tac-Toe (Board, evaluate, Minimax/AB, biến thể UCT)
│   └── test_xiangqi.py # Kiểm thử luật Cờ Tướng (perft 1-3/4) & tích hợp Minimax/AB/MCTS/Engine AI
├── experiments/        # Script chạy thực nghiệm, lưu kết quả
│   ├── run_minimax_experiment.py      # So sánh Minimax vs Alpha-Beta (Tic-Tac-Toe)
│   ├── run_mcts_experiment.py         # Khảo sát c, iterations, tỷ lệ thắng (Tic-Tac-Toe)
│   ├── run_rollout_experiment.py      # So sánh rollout ngẫu nhiên vs heuristic (Tic-Tac-Toe)
│   ├── run_never_lose_experiment.py   # Kiểm chứng MCTS không thua trên 3×3
│   ├── run_root_stats.py              # Thống kê W, N, W/N tại nút gốc
│   ├── run_uct_variants_experiment.py # So sánh biến thể UCT & Progressive Bias
│   ├── run_xiangqi_experiment.py      # Thực nghiệm Minimax/AB/Engine AI & MCTS trên Cờ Tướng
│   └── results/                       # JSON kết quả thực nghiệm
├── report/                            # Bản report IEEE conference paper
│   ├── report.md                      # Bản nháp Markdown
│   ├── report.tex / report.pdf        # Bản IEEE tiếng Anh (nộp chính)
│   └── report_vi.tex / report_vi.pdf  # Bản dịch tiếng Việt
├── slides/                            # Slide thuyết trình LaTeX Beamer (16:9)
│   ├── slides.tex                     # Mã nguồn Beamer tiếng Việt
│   └── slides.pdf                     # File PDF 17 trang sẵn sàng trình chiếu
├── assets/
│   └── figures/                       # Đồ thị kết quả & ảnh chụp giao diện
├── main.py                            # Entry point CLI (chọn Tic-Tac-Toe hoặc Cờ Tướng)
├── ui.py                              # Giao diện đồ họa Tkinter (hỗ trợ cả Tic-Tac-Toe & Cờ Tướng)
├── requirements.txt                   # Thư viện Python cần thiết
└── README.md                          # File này
```

---

## Giao diện đồ họa (Tkinter UI)

| Gomoku 15×15 (`MCTS + Progressive Bias`) | Cờ Tướng 10×9 (`Engine AI` & Gợi ý nước đi) |
|---|---|
| ![Gomoku 15x15 UI](assets/figures/ui_gomoku_15x15.png) | ![Xiangqi 10x9 UI](assets/figures/ui_xiangqi_10x9.png) |

---

## Yêu cầu cài đặt

```bash
pip install -r requirements.txt
```

## Chạy game, kiểm thử & thực nghiệm

```bash
# Chơi qua giao diện đồ họa Tkinter (hỗ trợ cả Cờ Caro/Tic-Tac-Toe & Cờ Tướng)
python ui.py

# Chơi qua terminal (CLI — menu chọn Tic-Tac-Toe hoặc Cờ Tướng)
python main.py

# Chạy unit & integration tests (Tic-Tac-Toe & Cờ Tướng)
python tests/test_ttt.py
python tests/test_xiangqi.py

# Chạy các thực nghiệm Tic-Tac-Toe
python experiments/run_minimax_experiment.py
python experiments/run_mcts_experiment.py
python experiments/run_rollout_experiment.py
python experiments/run_never_lose_experiment.py
python experiments/run_root_stats.py
python experiments/run_uct_variants_experiment.py

# Chạy thực nghiệm Cờ Tướng (thêm '--quick' để chạy kiểm tra nhanh)
python experiments/run_xiangqi_experiment.py
```

---

## Các thuật toán triển khai

### 1. Minimax + Alpha-Beta Pruning (Tic-Tac-Toe & Cờ Tướng)

- Duyệt cây trò chơi đệ quy (Minimax) và cắt tỉa Alpha-Beta để giảm số nút duyệt
- Có giới hạn độ sâu (`max_depth`) + hàm lượng giá (`evaluate` cho Tic-Tac-Toe, `material_eval` cho Cờ Tướng)
- Trên Cờ Tướng có thêm **Engine AI** chuyên biệt (`Negamax + Alpha-Beta + Iterative Deepening + Transposition Table Zobrist + Quiescence Search + MVV-LVA/Killer/History Move Ordering + Check Extension`)

### 2. MCTS + UCT

Lặp lại 4 bước:

1. **Selection:** chọn nút lá theo UCT (hoặc các biến thể / Progressive Bias)
2. **Expansion:** mở rộng nút mới
3. **Simulation:** rollout ngẫu nhiên / heuristic (giới hạn `MAX_ROLLOUT_STEPS = 30` cho Tic-Tac-Toe; `max_steps = 12` cho Cờ Tướng với phần thưởng `[0.05, 0.95]` theo `tanh`)
4. **Backpropagation:** cập nhật ngược W, N

Công thức UCT:

$$
UCT_i = \frac{W_i}{N_i} + c \sqrt{\frac{\ln N_{parent}}{N_i}}
$$

---

## Checklist hoàn thành

- [x] Tic-Tac-Toe 5 quân thẳng hàng (bàn N×N)
- [x] Minimax cơ bản
- [x] Alpha-Beta Pruning
- [x] MCTS + UCT
- [x] Thực nghiệm c ∈ {0.5, 1.0, 1.4, 2.0} (3×3 và 15×15)
- [x] Kiểm chứng không thua trên 3×3 (vs Alpha-Beta depth 9 & Random)
- [x] Rollout heuristic
- [x] Đồ thị kết quả & bảng W, N, W/N tại nút gốc
- [x] Giao diện Tkinter (`ui.py`) & CLI (`main.py`)
- [x] (Bonus) Phân tích toán học UCT (trong `report/report.md` & `report.tex`)
- [x] (Bonus) Thử nghiệm biến thể UCT & cải tiến Progressive Bias
- [x] (Bonus) Tích hợp & thực nghiệm mở rộng cho **Cờ Tướng (Xiangqi)** (`src/xiangqi/`, `ui.py`, `main.py`, `tests/test_xiangqi.py`, `experiments/run_xiangqi_experiment.py`)
- [x] Hoàn thiện PDF IEEE (`report/report.pdf` & `report/report_vi.pdf`)
- [ ] Demo & vấn đáp
