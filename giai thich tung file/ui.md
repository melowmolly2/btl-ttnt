# UI — Giao diện đồ họa Tkinter

Giao diện desktop hợp nhất chạy bằng `python ui.py` (dùng `tkinter` có sẵn trong Python, không cần cài thêm thư viện), hỗ trợ cả **Cờ Caro / Tic-Tac-Toe** và **Cờ Tướng (Xiangqi)**.

---

## `AgentWrapper`

Bọc các agent (`MinimaxAgent`, `AlphaBetaAgent`, `MCTSAgent`, `XiangqiEngineAgent`) để lưu thống kê sau mỗi nước đi và định dạng nước đi phù hợp (`(r, c)` cho Tic-Tac-Toe hoặc `h2e2` cho Cờ Tướng):

- **Minimax / Alpha-Beta**: lưu `nodes_visited` và nước đã chọn.
- **Xiangqi Engine AI**: lưu `nodes`, `depth`, `score`, `seconds` từ `SearchResult`.
- **MCTS**: đọc `agent.last_root_stats[:3]` (top 3 nước có `N` cao nhất từ chính lần tìm kiếm vừa chạy).

---

## `SetupScreen` — Màn hình cài đặt

Cửa sổ modal mở đầu tiên trước khi vào ván:

- **Chế độ trò chơi**: chọn `Cờ Caro / Tic-Tac-Toe` hoặc `Cờ Tướng (Xiangqi)`.
- **Bàn cờ**:
  - Tic-Tac-Toe: chỉnh `size` (3–19, mặc định 15) và `win_len` (3–9, mặc định 5).
  - Cờ Tướng: chỉnh `max_plies` (giới hạn số nước hòa, mặc định 200) và bật/tắt `Hiển thị chữ Hán`.
- **Hai panel người chơi**: chọn độc lập `Human`, `Engine AI` (riêng Cờ Tướng với mức `Dễ` / `Vừa` / `Khó`), `Minimax`, `Alpha-Beta`, hoặc `MCTS`.

---

## `GameScreen` (Tic-Tac-Toe) & `XiangqiGameScreen` (Cờ Tướng)

- **Panel trái**: hiển thị cấu hình hai bên, trạng thái (`THẮNG`, `HÒA`, `CHIẾU TƯỚNG!`), lượt hiện tại, nước trước và 2 hộp Stats riêng biệt để theo dõi cả hai bên khi chạy AI vs AI.
- **Canvas bàn cờ**:
  - `GameScreen`: lưới `n × n` kèm tọa độ `0..n-1`, highlight nước cuối.
  - `XiangqiGameScreen`: bàn Cờ Tướng $10 \times 9$ bằng gỗ với sông `SỞ HÀ / HÁN GIỚI`, cung Tướng, quân cờ 3D (chữ Hán hoặc chữ cái Latin `K/A/B/N/R/C/P`), chấm xanh nước đi hợp lệ, vòng đỏ nước ăn quân/đang bị chiếu, tự xoay bàn khi người chơi cầm Đen đấu với AI Đỏ, kèm nút **Đi lại (Undo)** và **Chữ Hán**.
- **Chạy AI trên thread riêng**: dùng `threading.Thread(daemon=True)` + `root.after(0, ...)` và `_game_id` để giao diện luôn mượt và hủy kết quả cũ nếu người dùng bắt đầu ván mới giữa chừng.
- **Ghi log ván đấu**: lưu tự động vào `logs/game_*.log` (Tic-Tac-Toe) hoặc `logs/xiangqi_*.log` (Cờ Tướng).
