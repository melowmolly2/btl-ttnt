# Xiangqi Engine (`src/xiangqi/engine.py`)

Cài đặt đầy đủ luật Cờ Tướng (Xiangqi $10 \times 9$) bằng Python thuần và engine tìm kiếm chuyên biệt (`AI`).

---

## Biểu diễn bàn cờ & Sinh nước đi (`Position`)

- **Bàn cờ 1D kích thước 90 ô** (`square = row * 9 + col`, `RED = 0`, `BLACK = 1`), hỗ trợ nhập/xuất **FEN** (`START_FEN`).
- **Zobrist Hashing (64-bit)**: cập nhật tăng dần $O(1)$ trong `make()`/`unmake()` để tra Transposition Table và phát hiện lặp thế cờ 3 lần (`rep`).
- **Điểm vị trí + chất quân (`VAL`)**: cập nhật tăng dần $O(1)$ với giá trị quân (`K=0, A=200, B=200, N=400, R=900, C=450, P=100`) và bonus vị trí (tốt qua sông, mã/pháo kiểm soát trung lộ).
- **Luật Cờ Tướng đầy đủ**: cản chân Mã (`HORSE_MOVES`), cản mắt Tượng & không qua sông (`ELEPHANT_MOVES`), Pháo nhảy ngòi ăn quân (`RAYS`), chống hai Tướng đối mặt (`king_attacked` kiểm tra cả `eR` và `eK` trên tia trực giao), chiếu hết/hết nước đi (`result()`).
- **Kiểm chứng `perft`**: khớp chuẩn từ thế khai cuộc (`1: 44`, `2: 1.920`, `3: 79.666`, `4: 3.290.240`).

---

## Thuật toán `AI` chuyên biệt

- **Negamax + Alpha-Beta Pruning**: dạng rút gọn đối xứng của Minimax cho trò chơi tổng bằng không.
- **Iterative Deepening + Time Limit**: tìm sâu dần từ `1..max_depth`, ngắt sạch khi chạm `time_limit` nhưng vẫn giữ nước tốt nhất của vòng hoàn chỉnh trước đó.
- **Transposition Table (`self.tt`)**: tối đa `400.000` mục, lưu `(depth, flag, score, best_move)` với chuẩn hóa khoảng cách chiếu bí (`MATE_BOUND`).
- **Quiescence Search (`_quiesce`)**: ở lá chỉ mở rộng các nước ăn quân sắp theo MVV-LVA để tránh hiệu ứng chân trời (horizon effect).
- **Move Ordering (`_order`)**: ưu tiên `TT move` → ăn quân `MVV-LVA` → `Killer moves` → `History heuristic`.
- **Check Extension**: khi đang bị chiếu (với `ply < 30`), cộng thêm `1` tầng tìm kiếm.
