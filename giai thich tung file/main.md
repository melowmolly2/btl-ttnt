# Main — Giao diện dòng lệnh (CLI)

Entry point chạy game trên terminal (`python main.py`), hỗ trợ chọn giữa **Tic-Tac-Toe / Cờ Caro** và **Cờ Tướng (Xiangqi)**, cho phép chơi Human vs AI hoặc chạy benchmark nhiều ván AI vs AI.

---

## Tạo Agent

| Hàm | Tham số nhập | Agent tạo ra |
|---|---|---|
| `make_minimax_agent(eval_fn, default_depth)` | `depth` (3 cho Tic-Tac-Toe, 2 cho Cờ Tướng) | `MinimaxAgent(max_depth=depth, eval_fn=eval_fn)` |
| `make_ab_agent(eval_fn, default_depth)` | `depth` (3 cho Tic-Tac-Toe, 2 cho Cờ Tướng) | `AlphaBetaAgent(max_depth=depth, eval_fn=eval_fn)` |
| `make_mcts_agent(xiangqi)` | `iterations`, `c`, `heuristic`, `uct_variant` | `MCTSAgent` dùng rollout tương ứng với chế độ chơi (`random_rollout`/`heuristic_rollout` hoặc `xiangqi_random_rollout`/`xiangqi_heuristic_rollout`) |
| `make_xiangqi_engine_agent()` | `max_depth` (4), `time_limit` (2.0s) | `XiangqiEngineAgent` (Negamax + TT + Quiescence Search + Move Ordering) |

Mỗi hàm trả về một closure `lambda board: agent.get_move(board)` để truyền trực tiếp vào `play_game()` hoặc `play_xiangqi_game()`.

---

## Menu & Cấu hình

- **Menu chính (`MAIN_MENU`)**: `1. Chơi Tic-Tac-Toe / Cờ Caro`, `2. Chơi Cờ Tướng (Xiangqi)`, `3. Thoát`.
- `pick_player(label)`: Chọn người chơi cho Tic-Tac-Toe (`Human`, `Minimax`, `Alpha-Beta`, `MCTS`).
- `pick_xiangqi_player(label)`: Chọn người chơi cho Cờ Tướng (`Human`, `Engine AI`, `Minimax`, `Alpha-Beta`, `MCTS`).
- `ask_board()` / `ask_max_plies()`: Nhập cấu hình bàn cờ Tic-Tac-Toe hoặc giới hạn số nước hòa cho Cờ Tướng.
- `ask_benchmark()`: Chỉ hỏi số ván `n` khi **cả hai bên đều là AI** (nếu có Human thì mặc định `n = 1`).

---

## `run_benchmark` & `run_xiangqi_benchmark`

Chạy `n` ván liên tiếp qua `play_game()` hoặc `play_xiangqi_game()`:
- Nếu `n == 1`: bật `verbose=True` để in bàn cờ từng nước.
- Nếu `n > 1`: tắt `verbose`, chỉ in kết quả từng ván và tổng kết tỷ số thắng/hòa/thua.
