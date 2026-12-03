"""
main.py — Entry point chính (CLI) cho Tic-Tac-Toe & Cờ Tướng.
"""
import math
from src.game.game import play_game
from src.game.board import X, O
from src.minimax.minimax import MinimaxAgent
from src.minimax.alpha_beta import AlphaBetaAgent
from src.mcts.mcts import MCTSAgent
from src.mcts.node import UCT_VARIANTS
from src.mcts.rollout import random_rollout, heuristic_rollout
from src.utils.evaluate import evaluate
from src.xiangqi.board import (
    BLACK_P,
    RED_P,
    XiangqiEngineAgent,
    material_eval,
)
from src.xiangqi.game import play_xiangqi_game
from src.xiangqi.rollout import xiangqi_heuristic_rollout, xiangqi_random_rollout


# ── Tạo agent Tic-Tac-Toe ────────────────────────────────────────────────────

def make_minimax_agent(eval_fn=evaluate, default_depth=3):
    try:
        depth = int(input(f"    Depth [{default_depth}]: ").strip() or str(default_depth))
    except ValueError:
        depth = default_depth
    agent = MinimaxAgent(max_depth=depth, eval_fn=eval_fn)
    return lambda board: agent.get_move(board)


def make_ab_agent(eval_fn=evaluate, default_depth=3):
    try:
        depth = int(input(f"    Depth [{default_depth}]: ").strip() or str(default_depth))
    except ValueError:
        depth = default_depth
    agent = AlphaBetaAgent(max_depth=depth, eval_fn=eval_fn)
    return lambda board: agent.get_move(board)


def make_mcts_agent(xiangqi: bool = False):
    default_iters = 300 if xiangqi else 1000
    default_heur = "y" if xiangqi else "n"
    try:
        iters = int(input(f"    Iterations [{default_iters}]: ").strip() or str(default_iters))
        c = float(input("    C [1.414]: ").strip() or "1.414")
        h_inp = input(f"    Heuristic rollout? ({'Y/n' if xiangqi else 'y/N'}): ").strip().lower()
        h = (h_inp or default_heur) == "y"
        v = input(f"    UCT variant {UCT_VARIANTS} [standard]: ").strip() or "standard"
        if v not in UCT_VARIANTS:
            v = "standard"
    except ValueError:
        iters, c, h, v = default_iters, math.sqrt(2), xiangqi, "standard"

    if xiangqi:
        rollout = xiangqi_heuristic_rollout if h else xiangqi_random_rollout
    else:
        rollout = heuristic_rollout if h else random_rollout
    agent = MCTSAgent(iterations=iters, c=c, rollout_fn=rollout, uct_variant=v)
    return lambda board: agent.get_move(board)


def make_xiangqi_engine_agent():
    try:
        depth = int(input("    Max depth [4]: ").strip() or "4")
        tlim = float(input("    Time limit (s) [2.0]: ").strip() or "2.0")
    except ValueError:
        depth, tlim = 4, 2.0
    agent = XiangqiEngineAgent(max_depth=depth, time_limit=tlim)
    return lambda board: agent.get_move(board)


# ── Menu chọn người chơi ─────────────────────────────────────────────────────

PLAYER_MENU = """\
  1. Human
  2. Minimax
  3. Alpha-Beta
  4. MCTS
Chọn: """

PLAYER_NAMES = {
    "1": "Human",
    "2": "Minimax",
    "3": "Alpha-Beta",
    "4": "MCTS",
}

XIANGQI_PLAYER_MENU = """\
  1. Human
  2. Engine AI (Negamax+TT+QS)
  3. Minimax
  4. Alpha-Beta
  5. MCTS
Chọn: """

XIANGQI_PLAYER_NAMES = {
    "1": "Human",
    "2": "Engine AI",
    "3": "Minimax",
    "4": "Alpha-Beta",
    "5": "MCTS",
}


def pick_player(label: str):
    """Hiện menu chọn người chơi Tic-Tac-Toe, trả về (agent_or_None, tên)."""
    print(f"\n  [ {label} ]")
    while True:
        choice = input(PLAYER_MENU).strip()
        if choice not in PLAYER_NAMES:
            print("  Lựa chọn không hợp lệ.")
            continue
        name = PLAYER_NAMES[choice]
        if choice == "1":
            return None, name
        elif choice == "2":
            return make_minimax_agent(evaluate, 3), name
        elif choice == "3":
            return make_ab_agent(evaluate, 3), name
        elif choice == "4":
            return make_mcts_agent(xiangqi=False), name


def pick_xiangqi_player(label: str):
    """Hiện menu chọn người chơi Cờ tướng, trả về (agent_or_None, tên)."""
    print(f"\n  [ {label} ]")
    while True:
        choice = input(XIANGQI_PLAYER_MENU).strip()
        if choice not in XIANGQI_PLAYER_NAMES:
            print("  Lựa chọn không hợp lệ.")
            continue
        name = XIANGQI_PLAYER_NAMES[choice]
        if choice == "1":
            return None, name
        elif choice == "2":
            return make_xiangqi_engine_agent(), name
        elif choice == "3":
            return make_minimax_agent(material_eval, 2), name
        elif choice == "4":
            return make_ab_agent(material_eval, 2), name
        elif choice == "5":
            return make_mcts_agent(xiangqi=True), name


# ── Tiện ích ─────────────────────────────────────────────────────────────────

def ask_board():
    try:
        size = int(input("\n  Kích thước bàn cờ [15]: ").strip() or "15")
        win_len = int(input("  Số quân liên tiếp để thắng [5]: ").strip() or "5")
    except ValueError:
        size, win_len = 15, 5
    return size, win_len


def ask_max_plies():
    try:
        return int(input("\n  Giới hạn số nước hòa [200]: ").strip() or "200")
    except ValueError:
        return 200


def ask_benchmark():
    try:
        n = int(input("  Số ván [1]: ").strip() or "1")
    except ValueError:
        n = 1
    return n


def run_benchmark(ai_x, ai_o, n, board_size, win_len):
    results = {X: 0, O: 0, 0: 0}
    for i in range(1, n + 1):
        verbose = (n == 1)
        result = play_game(ai_x=ai_x, ai_o=ai_o,
                           board_size=board_size, win_len=win_len,
                           verbose=verbose)
        results[result] += 1
        if n > 1:
            label = "X thắng" if result == X else "O thắng" if result == O else "Hòa"
            print(f"  Ván {i}/{n}: {label}")
    if n > 1:
        print(f"\n  Kết quả {n} ván:")
        print(f"    X thắng : {results[X]}")
        print(f"    O thắng : {results[O]}")
        print(f"    Hòa     : {results[0]}")


def run_xiangqi_benchmark(ai_red, ai_black, n, max_plies):
    results = {RED_P: 0, BLACK_P: 0, 0: 0}
    for i in range(1, n + 1):
        verbose = (n == 1)
        result = play_xiangqi_game(ai_red=ai_red, ai_black=ai_black,
                                   max_plies=max_plies, verbose=verbose)
        results[result] += 1
        if n > 1:
            label = "Đỏ thắng" if result == RED_P else "Đen thắng" if result == BLACK_P else "Hòa"
            print(f"  Ván {i}/{n}: {label}")
    if n > 1:
        print(f"\n  Kết quả {n} ván Cờ Tướng:")
        print(f"    Đỏ thắng  : {results[RED_P]}")
        print(f"    Đen thắng : {results[BLACK_P]}")
        print(f"    Hòa       : {results[0]}")


# ── Main ─────────────────────────────────────────────────────────────────────

MAIN_MENU = """
╔══════════════════════════════════════════╗
║  GAME AI — Tic-Tac-Toe & Cờ Tướng (TTNT) ║
╠══════════════════════════════════════════╣
║  1. Chơi Tic-Tac-Toe / Cờ Caro           ║
║  2. Chơi Cờ Tướng (Xiangqi)              ║
║  3. Thoát                                ║
╚══════════════════════════════════════════╝
Chọn: """


def main():
    while True:
        choice = input(MAIN_MENU).strip()

        if choice == "1":
            agent_x, name_x = pick_player("Người chơi X (đi trước)")
            agent_o, name_o = pick_player("Người chơi O (đi sau)")
            print(f"\n  {name_x} (X)  vs  {name_o} (O)")

            size, win_len = ask_board()
            n = ask_benchmark() if (agent_x is not None and agent_o is not None) else 1
            print()
            run_benchmark(agent_x, agent_o, n, size, win_len)

        elif choice == "2":
            agent_r, name_r = pick_xiangqi_player("Quân Đỏ (đi trước)")
            agent_b, name_b = pick_xiangqi_player("Quân Đen (đi sau)")
            print(f"\n  {name_r} (Đỏ)  vs  {name_b} (Đen)")

            max_plies = ask_max_plies()
            n = ask_benchmark() if (agent_r is not None and agent_b is not None) else 1
            print()
            run_xiangqi_benchmark(agent_r, agent_b, n, max_plies)

        elif choice == "3":
            print("Tạm biệt!")
            break

        else:
            print("  Lựa chọn không hợp lệ.")


if __name__ == "__main__":
    main()
