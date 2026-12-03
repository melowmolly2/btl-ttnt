"""
run_xiangqi_experiment.py
Thực nghiệm cờ tướng (bonus): so sánh Minimax vs Alpha-Beta và MCTS-UCT.

  1) Số nút duyệt Minimax vs Alpha-Beta theo độ sâu (thế khai cuộc).
  2) MCTS (các giá trị c, số vòng lặp) đấu Random agent.
  3) MCTS vs Alpha-Beta độ sâu 2.

Mỗi cấu hình đổi lượt đi trước luân phiên. Ván dài quá MAX_PLIES nước tính hòa.
Chạy song song bằng ProcessPoolExecutor.
"""
import json
import os
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "cotuong"))

from adapter import (XiangqiBoard, material_eval, random_agent,  # noqa: E402
                     xiangqi_rollout, RED_P)
from src.mcts.mcts import MCTSAgent                               # noqa: E402
from src.minimax.alpha_beta import AlphaBetaAgent                 # noqa: E402
from src.minimax.minimax import MinimaxAgent                      # noqa: E402

MAX_PLIES = 120
RESULTS = os.path.join(HERE, "results")


def count_nodes(depths=(1, 2, 3)):
    out = {"minimax": {}, "alpha_beta": {}}
    for d in depths:
        mm = MinimaxAgent(max_depth=d, eval_fn=material_eval)
        ab = AlphaBetaAgent(max_depth=d, eval_fn=material_eval)
        mm.get_move(XiangqiBoard())
        ab.get_move(XiangqiBoard())
        out["minimax"][d], out["alpha_beta"][d] = mm.nodes_visited, ab.nodes_visited
        red = (1 - ab.nodes_visited / mm.nodes_visited) * 100
        print(f"  depth {d}: Minimax={mm.nodes_visited:>7} | Alpha-Beta={ab.nodes_visited:>6} | giảm {red:.1f}%")
    return out


def _make_opponent(kind):
    if kind == "random":
        return random_agent
    depth = int(kind.split(":")[1])
    ab = AlphaBetaAgent(max_depth=depth, eval_fn=material_eval)
    return lambda b: ab.get_move(b)


def _play(args):
    idx, iters, c, opp_kind, seed = args
    random.seed(seed)
    mcts = MCTSAgent(iterations=iters, c=c, rollout_fn=xiangqi_rollout)
    opp = _make_opponent(opp_kind)
    board = XiangqiBoard(max_plies=MAX_PLIES)
    mcts_player = RED_P if idx % 2 == 0 else -RED_P
    times = []
    while not board.is_terminal:
        if board.current_player == mcts_player:
            t0 = time.perf_counter()
            mv = mcts.get_move(board)
            times.append((time.perf_counter() - t0) * 1000)
        else:
            mv = opp(board)
        board.make_move(*mv)
    out = 1 if board.winner == mcts_player else (0 if board.is_draw else -1)
    return out, (sum(times) / len(times) if times else 0.0), board.plies


def match(executor, iters, c, opp_kind, n_games, base_seed=7):
    tasks = [(i, iters, c, opp_kind, base_seed + i) for i in range(n_games)]
    res = list(executor.map(_play, tasks))
    w = sum(1 for o, _, _ in res if o == 1)
    d = sum(1 for o, _, _ in res if o == 0)
    l = sum(1 for o, _, _ in res if o == -1)
    return {"wins": w, "draws": d, "losses": l, "games": n_games,
            "winrate": round(w / n_games * 100, 1),
            "avg_move_ms": round(sum(t for _, t, _ in res) / n_games, 1),
            "avg_plies": round(sum(p for _, _, p in res) / n_games, 1)}


def run(n_games=30, quick=False):
    os.makedirs(RESULTS, exist_ok=True)
    workers = max(1, (os.cpu_count() or 4) - 2)
    print("=== 1) Số nút: Minimax vs Alpha-Beta (cờ tướng, khai cuộc) ===")
    nodes = count_nodes()

    configs = ([(100, 1.0)] if quick else
               [(100, 0.5), (100, 1.0), (100, 1.4), (300, 0.5), (300, 1.0), (300, 1.4)])
    out = {"nodes": nodes, "vs_random": {}, "vs_alphabeta2": {}}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        print(f"\n=== 2) MCTS vs Random ({n_games} ván/cấu hình) ===")
        for iters, c in configs:
            r = match(ex, iters, c, "random", n_games)
            out["vs_random"][f"iters={iters},c={c}"] = r
            print(f"  iters={iters:<4} c={c:<4}: W={r['wins']:>3} D={r['draws']:>3} L={r['losses']:>3} "
                  f"| {r['winrate']:>5}% | {r['avg_move_ms']} ms/nước | {r['avg_plies']} nước/ván")
        print(f"\n=== 3) MCTS vs Alpha-Beta depth 2 ({n_games} ván/cấu hình) ===")
        for iters, c in configs:
            r = match(ex, iters, c, "ab:2", n_games)
            out["vs_alphabeta2"][f"iters={iters},c={c}"] = r
            print(f"  iters={iters:<4} c={c:<4}: W={r['wins']:>3} D={r['draws']:>3} L={r['losses']:>3} "
                  f"| {r['winrate']:>5}% | {r['avg_move_ms']} ms/nước | {r['avg_plies']} nước/ván")

    path = os.path.join(RESULTS, "xiangqi_quick.json" if quick else "xiangqi.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("\nĐã lưu:", path)


if __name__ == "__main__":
    q = "--quick" in sys.argv
    run(n_games=6 if q else 30, quick=q)
