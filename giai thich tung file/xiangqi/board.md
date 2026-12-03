# XiangqiBoard (`src/xiangqi/board.py`)

Lớp adapter bọc `Position` của `engine.py` thành giao diện chuẩn giống `src/game/board.py`, giúp tái sử dụng nguyên vẹn `MinimaxAgent`, `AlphaBetaAgent` và `MCTSAgent` mà không cần sửa thuật toán tìm kiếm.

---

## Thành phần chính

- **Quy ước người chơi**: `RED_P = 1` (Đỏ, đi trước) và `BLACK_P = -1` (Đen, đi sau), khớp với `X = 1, O = -1`.
- **Quản lý trạng thái & cache**:
  - `clone()`: sao chép độc lập `Position`, `max_plies`, `move_history` để phục vụ mô phỏng cây.
  - `get_legal_moves()`: cache danh sách nước hợp lệ trên mỗi trạng thái, tự trả về `[]` khi `is_terminal`.
  - `make_move(frm, to)` & `undo_move()`: cập nhật `Position` và lịch sử nước đi, xóa cache.
  - `is_terminal`, `winner`, `is_draw`: kiểm tra hết nước/chiếu bí, lặp thế cờ 3 lần, hoặc chạm ngưỡng `max_plies` (mặc định `200`).
- **Hàm lượng giá**:
  - `material_eval(board, me)`: dùng cho `MinimaxAgent` và `AlphaBetaAgent` (`±1,000,000` khi kết thúc, `±pos.score` ở trạng thái chưa kết thúc).
  - `evaluate_heuristic(perspective)`: chuẩn hóa `pos.score` về `[0.05, 0.95]` qua `0.5 + 0.45 * tanh(raw / 1200.0)` để `MCTSNode` dùng cho **Progressive Bias** (giữ khoảng cách an toàn với phần thưởng chiếu bí `1.0`).
- **`XiangqiEngineAgent`**: bọc `engine.AI` theo giao diện `get_move(board)` thống nhất cho CLI, GUI và script thực nghiệm.
