# Xiangqi Rollout (`src/xiangqi/rollout.py`)

Chiến lược mô phỏng (Simulation) cho `MCTSAgent` trên bàn Cờ Tướng ($10 \times 9$), giới hạn tối đa `max_steps = 12` nước và chuẩn hóa kết quả cắt bước trong đoạn `[0.05, 0.95]`.

---

## Hai chiến lược

1. **`xiangqi_random_rollout`**:
   - Dùng `_pick_random_legal`: thử bốc ngẫu nhiên tối đa `6` nước giả hợp lệ trước khi fallback sang xáo trộn đầy đủ nếu cần (tránh shuffle 44 nước trên đa số lượt đi).
   - Trả về `1.0` / `0.0` nếu chiếu bí trong rollout, `0.5` nếu lặp thế 3 lần, hoặc `0.5 + 0.45 * tanh(diff / 1000.0)` khi chạm `max_steps`.
2. **`xiangqi_heuristic_rollout`**:
   - Quét `gen_moves(captures_only=True)` theo chênh lệch `MATERIAL[victim] - MATERIAL[attacker]` giảm dần; ưu tiên chọn nước ăn quân không lỗ chất (hoặc khi bị chiếu / xác suất khám phá `0.25`).
   - Nếu không có nước ăn quân phù hợp, bốc tối đa `k = 3` nước yên tĩnh hợp lệ và chọn nước có `pos.score` tốt nhất (cập nhật $O(1)$).
   - Giới hạn điểm cắt bước trong `[0.05, 0.95]` bảo đảm MCTS luôn ưu tiên chiếu hết (`1.0`) hơn là giữ lợi thế vật chất kéo dài tới hòa.
