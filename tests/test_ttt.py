"""
tests/test_ttt.py — Unit tests cho Tic-Tac-Toe / Gomoku và các agent dùng chung.
Chạy: python tests/test_ttt.py
"""
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from src.game.board import Board, O, X
from src.mcts.mcts import MCTSAgent
from src.mcts.node import MCTSNode, UCT_VARIANTS
from src.mcts.rollout import heuristic_rollout, random_rollout
from src.minimax.alpha_beta import AlphaBetaAgent
from src.minimax.minimax import MinimaxAgent
from src.utils.evaluate import evaluate


def test_board_3x3_win_and_undo():
    b = Board(size=3, win_len=3)
    assert b.get_legal_moves() == [(1, 1)]
    assert b.make_move(1, 1)
    assert b.make_move(0, 0)
    assert b.make_move(0, 1)
    assert b.make_move(2, 2)
    assert b.make_move(2, 1)
    assert b.is_terminal and b.winner == X
    b.undo_move()
    assert not b.is_terminal and b.winner is None


def test_board_3x3_draw():
    b = Board(size=3, win_len=3)
    moves = [(1, 1), (0, 0), (0, 1), (2, 1), (2, 0), (0, 2), (1, 2), (1, 0), (2, 2)]
    for r, c in moves:
        assert b.make_move(r, c)
    assert b.is_draw and b.is_terminal and b.winner is None


def test_board_15x15_radius2_candidates():
    b = Board(size=15, win_len=5)
    assert b.make_move(7, 7)
    legal = set(b.get_legal_moves())
    assert (5, 5) in legal and (9, 9) in legal
    assert (4, 4) not in legal and (7, 7) not in legal


def test_evaluate_symmetry_and_threats():
    b = Board(size=15, win_len=5)
    for c in range(4, 8):
        b.board[7, c] = X
    b.board[8, 8] = O
    assert evaluate(b, X) > 40_000
    assert evaluate(b, O) < -40_000


def test_minimax_equals_alphabeta_and_prunes():
    b = Board(size=3, win_len=3)
    b.make_move(1, 1)
    b.make_move(0, 0)
    mm = MinimaxAgent(max_depth=4, eval_fn=evaluate)
    ab = AlphaBetaAgent(max_depth=4, eval_fn=evaluate)
    m1 = mm.get_move(b)
    m2 = ab.get_move(b)
    assert m1 == m2
    assert ab.nodes_visited < mm.nodes_visited


def test_mcts_all_uct_variants():
    b = Board(size=3, win_len=3)
    b.make_move(1, 1)
    b.make_move(0, 0)
    legal = set(b.get_legal_moves())
    for variant in UCT_VARIANTS:
        rfn = heuristic_rollout if variant == "progressive_bias" else random_rollout
        ag = MCTSAgent(iterations=40, c=1.0, rollout_fn=rfn, uct_variant=variant)
        mv = ag.get_move(b)
        assert mv in legal
        assert len(ag.last_root_stats) > 0


def test_board_out_of_bounds_rejected():
    b = Board(size=3, win_len=3)
    assert not b.make_move(-1, 0)
    assert not b.make_move(0, -1)
    assert not b.make_move(3, 0)
    assert not b.make_move(0, 3)
    assert len(b.move_history) == 0


def test_mcts_root_repr():
    b = Board(size=3, win_len=3)
    root = MCTSNode(b)
    root.N = 10
    root.W = 5.5
    assert "root" in repr(root)


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("OK  ", t.__name__)
    print(f"Tất cả {len(tests)} test Tic-Tac-Toe đều qua.")
