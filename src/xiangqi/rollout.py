"""
rollout.py — Chiến lược Simulation (rollout) cho MCTS trên Cờ tướng.

Hai chiến lược:
1. xiangqi_random_rollout    — đi ngẫu nhiên các nước hợp lệ
2. xiangqi_heuristic_rollout — ưu tiên ăn quân hợp lý (MATERIAL) kết hợp chọn nhanh
                               trong k=3 nước yên tĩnh theo điểm vị trí-chất quân.
"""
import math
import random
from src.xiangqi.board import RED_P, XiangqiBoard
from src.xiangqi.engine import BLACK, MATERIAL, RED


def _pick_random_legal(pos, rng) -> tuple[int, int] | None:
    side = pos.side
    moves = pos.gen_moves()
    n = len(moves)
    if n == 0:
        return None
    # Thử nhanh tối đa 6 lần bốc ngẫu nhiên đều để tránh shuffle toàn bộ 44 nước
    for _ in range(min(6, n)):
        m = moves[rng.randrange(n)]
        pos.make(m)
        if pos.king_attacked(side):
            pos.unmake()
            continue
        return m
    # Fallback quét đầy đủ khi bị chiếu hoặc tỷ lệ nước hợp lệ thấp
    rng.shuffle(moves)
    for m in moves:
        pos.make(m)
        if pos.king_attacked(side):
            pos.unmake()
            continue
        return m
    return None


def xiangqi_random_rollout(
    board: XiangqiBoard,
    player: int,
    max_steps: int = 12,
    scale: float = 1000.0,
    rng=random,
) -> float:
    """Mô phỏng ngẫu nhiên tối đa max_steps nước trên bàn Cờ tướng."""
    pos = board.pos.copy()
    for _ in range(max_steps):
        if pos.rep.get(pos.hash, 0) >= 3:
            return 0.5
        side = pos.side
        played = _pick_random_legal(pos, rng)
        if played is None:
            red_wins = (side == BLACK)
            return 1.0 if red_wins == (player == RED_P) else 0.0
        if pos.rep.get(pos.hash, 0) >= 3:
            return 0.5

    diff = pos.score if player == RED_P else -pos.score
    return 0.5 + 0.45 * math.tanh(diff / scale)


def xiangqi_heuristic_rollout(
    board: XiangqiBoard,
    player: int,
    max_steps: int = 12,
    scale: float = 1000.0,
    rng=random,
) -> float:
    """
    Mô phỏng có định hướng chiến thuật cho Cờ tướng:
    1. Ưu tiên nước ăn quân không bị lỗ chất quân (MATERIAL[victim] >= MATERIAL[attacker])
       hoặc khi đang bị chiếu / xác suất khám phá 0.25.
    2. Nếu không có nước ăn quân phù hợp, bốc tối đa k=3 nước hợp lệ và chọn nước có
       điểm `pos.score` tốt nhất (được cập nhật O(1) trong engine).
    3. Kết quả cắt bước giới hạn trong [0.05, 0.95] để giữ khoảng cách với chiếu bí (1.0).
    """
    pos = board.pos.copy()
    for _ in range(max_steps):
        if pos.rep.get(pos.hash, 0) >= 3:
            return 0.5
        side = pos.side
        b = pos.board
        played = False

        caps = pos.gen_moves(captures_only=True)
        if caps:
            caps.sort(
                key=lambda m: MATERIAL[b[m[1]].upper()] - MATERIAL[b[m[0]].upper()],
                reverse=True,
            )
            in_chk = pos.in_check()
            for m in caps:
                if MATERIAL[b[m[1]].upper()] < MATERIAL[b[m[0]].upper()] and not in_chk:
                    if rng.random() < 0.75:
                        continue
                pos.make(m)
                if pos.king_attacked(side):
                    pos.unmake()
                    continue
                played = True
                break

        if not played:
            moves = pos.gen_moves()
            best_m = None
            best_sc = -10**9
            checked = 0
            if moves and not pos.in_check():
                candidates = rng.sample(moves, min(6, len(moves)))
                for m in candidates:
                    pos.make(m)
                    if pos.king_attacked(side):
                        pos.unmake()
                        continue
                    sc = pos.score if side == RED else -pos.score
                    pos.unmake()
                    if sc > best_sc:
                        best_sc = sc
                        best_m = m
                    checked += 1
                    if checked >= 3:
                        break
            if best_m is None:
                rng.shuffle(moves)
                for m in moves:
                    pos.make(m)
                    if pos.king_attacked(side):
                        pos.unmake()
                        continue
                    sc = pos.score if side == RED else -pos.score
                    pos.unmake()
                    if sc > best_sc:
                        best_sc = sc
                        best_m = m
                    checked += 1
                    if checked >= 3:
                        break
            if best_m is None:
                red_wins = (side == BLACK)
                return 1.0 if red_wins == (player == RED_P) else 0.0
            pos.make(best_m)

        if pos.rep.get(pos.hash, 0) >= 3:
            return 0.5

    diff = pos.score if player == RED_P else -pos.score
    return 0.5 + 0.45 * math.tanh(diff / scale)
