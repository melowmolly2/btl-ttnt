"""
run_never_lose_experiment.py
Kiểm chứng: MCTS-UCT không bao giờ thua trên Tic-Tac-Toe 3x3.

Đối thủ:
  - Alpha-Beta depth 9 (đủ duyệt hết cây 3x3 -> chơi tối ưu)
  - Random agent (baseline)

Mỗi cấu hình đổi lượt đi trước từng ván (chạy song song ProcessPoolExecutor).
"""
import json
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.game.board import Board, O, X
from src.mcts.mcts import MCTSAgent
from src.mcts.rollout import random_rollout
from src.minimax.alpha_beta import AlphaBetaAgent
from src.utils.evaluate import evaluate

BOARD_SIZE, WIN_LEN = 3, 3


def _play_one_game(args) -> int:
    game_idx, iters, c, opp_kind, seed = args
    random.seed(seed)
    agent = MCTSAgent(iterations=iters, c=c, rollout_fn=random_rollout)
    ab = AlphaBetaAgent(max_depth=9, eval_fn=evaluate) if opp_kind == "alpha_beta_perfect" else None
    board = Board(BOARD_SIZE, WIN_LEN)
    mcts_is_x = (game_idx % 2 == 0)

    while not board.is_terminal:
        if (board.current_player == X) == mcts_is_x:
            move = agent.get_move(board)
        else:
            move = ab.get_move(board) if ab is not None else random.choice(board.get_legal_moves())
        board.make_move(*move)

    mcts_player = X if mcts_is_x else O
    if board.winner == mcts_player:
        return 1
    if board.is_draw:
        return 0
    return -1


def play_match(executor: ProcessPoolExecutor, iters: int, c: float, opp_kind: str, n_games: int, base_seed: int = 300) -> dict:
    """Chạy song song n_games ván, trả về dict wins/draws/losses."""
    tasks = [(i, iters, c, opp_kind, base_seed + i) for i in range(n_games)]
    outcomes = list(executor.map(_play_one_game, tasks))
    wins = sum(1 for o in outcomes if o == 1)
    draws = sum(1 for o in outcomes if o == 0)
    losses = sum(1 for o in outcomes if o == -1)
    return {"wins": wins, "draws": draws, "losses": losses, "games": n_games}


def run_experiment(
    c_values=(1.0, 1.414),
    iteration_list=(100, 500, 1000, 2000, 5000),
    n_games=50,
    supplement_only=False,
):
    out_dir = os.path.join(os.path.dirname(__file__), "results")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "mcts_never_lose_3x3.json")

    if supplement_only and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            results = json.load(f)
        target_iters = (5000,)
    else:
        results = {}
        target_iters = iteration_list

    workers = max(1, (os.cpu_count() or 4) - 2)
    with ProcessPoolExecutor(max_workers=workers) as executor:
        for opp_name in ("alpha_beta_perfect", "random"):
            results.setdefault(opp_name, {})
            print(f"\n=== Đối thủ: {opp_name} ({n_games} ván/cấu hình) ===", flush=True)
            for c in c_values:
                results[opp_name].setdefault(str(c), {})
                for iters in target_iters:
                    r = play_match(executor, iters, c, opp_name, n_games)
                    results[opp_name][str(c)][str(iters)] = r
                    print(
                        f"  c={c:<5} iters={iters:>5}: "
                        f"W={r['wins']:>3} D={r['draws']:>3} L={r['losses']:>3}",
                        flush=True,
                    )

    with open(path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\nĐã lưu: {path}", flush=True)

    total_losses_ab = sum(
        r["losses"]
        for per_c in results["alpha_beta_perfect"].values()
        for r in per_c.values()
    )
    print(f"Tổng số ván THUA trước Alpha-Beta hoàn hảo: {total_losses_ab}", flush=True)


if __name__ == "__main__":
    run_experiment(supplement_only="--supplement-5000" in sys.argv)
