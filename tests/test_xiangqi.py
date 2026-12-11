"""
tests/test_xiangqi.py — Kiểm thử luật Cờ tướng và tích hợp AI trong src/.
Chạy: python tests/test_xiangqi.py (thêm 'full' để chạy perft depth 4)
"""
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from src.mcts.mcts import MCTSAgent
from src.minimax.alpha_beta import AlphaBetaAgent
from src.minimax.minimax import MinimaxAgent
from src.xiangqi.board import (
    BLACK_P,
    RED_P,
    XiangqiBoard,
    XiangqiEngineAgent,
    material_eval,
)
from src.xiangqi.engine import (
    AI,
    START_FEN,
    Position,
    move_to_str,
    perft,
    str_to_move,
)
from src.xiangqi.rollout import xiangqi_heuristic_rollout, xiangqi_random_rollout


def moves_of(fen):
    return sorted(move_to_str(m) for m in Position(fen).legal_moves())


def test_perft():
    expected = {1: 44, 2: 1920, 3: 79666}
    if "full" in sys.argv:
        expected[4] = 3290240
    for depth, n in expected.items():
        assert perft(Position(), depth) == n, f"perft({depth}) sai"


def test_flying_general():
    ms = moves_of("4k4/9/9/9/9/4R4/9/9/9/4K4 w")
    assert "e4a4" not in ms and "e4e3" in ms


def test_horse_leg_block():
    ms = moves_of("3k5/9/9/9/9/9/9/9/1P7/1N2K4 w")
    assert "b0a2" not in ms and "b0c2" not in ms and "b0d1" in ms


def test_cannon_capture():
    ms = moves_of("3k5/9/9/p8/9/9/P8/9/9/C3K4 w")
    assert "a0a6" in ms and "a0a3" not in ms
    ms2 = moves_of("3k5/9/9/p8/9/9/9/9/9/C3K4 w")
    assert "a0a6" not in ms2 and "a0a5" in ms2


def test_elephant_no_cross_river():
    ms = moves_of("3k5/9/9/9/9/2B6/9/9/9/4K4 w")
    from_c4 = [m for m in ms if m.startswith("c4")]
    assert "c4a2" in from_c4 and "c4e2" in from_c4
    assert all(m[3] in "01234" for m in from_c4)


def test_make_unmake_restores():
    p = Position()
    h, s, fen = p.hash, p.score, p.to_fen()
    for m in p.legal_moves():
        p.make(m)
        p.unmake()
        assert (p.hash, p.score, p.to_fen()) == (h, s, fen)
    assert fen == START_FEN


def test_move_text():
    assert str_to_move("h2e2") == (7 * 9 + 7, 7 * 9 + 4)
    assert move_to_str(str_to_move("b0c2")) == "b0c2"


def test_checkmate_and_result():
    p = Position("3k5/9/9/9/9/9/9/9/3RR4/4K4 b")
    assert p.result() == "red"


def test_ai_finds_forced_mate():
    p = Position("4k4/9/9/9/9/9/9/R8/1R7/4K4 w")
    r = AI(max_depth=4, time_limit=5).find_best_move(p.copy())
    p.make(r.move)
    assert p.result() in (None, "red")
    assert r.score > 90000


def test_ai_finds_immediate_mate_in_1():
    p = Position("4k4/9/9/9/9/9/9/4R4/9/4K4 w")
    r = AI(max_depth=2, time_limit=5).find_best_move(p.copy())
    p.make(r.move)
    assert p.result() == "red"
    assert r.score > 90000


def test_board_wrapper_and_undo():
    b = XiangqiBoard()
    assert b.current_player == RED_P
    assert len(b.get_legal_moves()) == 44
    m = str_to_move("h2e2")
    assert b.make_move(*m)
    assert b.current_player == BLACK_P
    assert b.plies == 1
    assert b.undo_move()
    assert b.current_player == RED_P
    assert b.plies == 0


def test_minimax_and_alphabeta_integration():
    b = XiangqiBoard()
    mm = MinimaxAgent(max_depth=2, eval_fn=material_eval)
    ab = AlphaBetaAgent(max_depth=2, eval_fn=material_eval)
    m1 = mm.get_move(b)
    m2 = ab.get_move(b)
    assert m1 in b.get_legal_moves()
    assert m2 in b.get_legal_moves()
    assert ab.nodes_visited <= mm.nodes_visited


def test_mcts_progressive_bias_and_rollouts():
    b = XiangqiBoard()
    mcts_rand = MCTSAgent(iterations=20, c=1.414, rollout_fn=xiangqi_random_rollout)
    mcts_pb = MCTSAgent(
        iterations=20,
        c=1.414,
        rollout_fn=xiangqi_heuristic_rollout,
        uct_variant="progressive_bias",
    )
    m1 = mcts_rand.get_move(b)
    m2 = mcts_pb.get_move(b)
    legal = set(b.get_legal_moves())
    assert m1 in legal and m2 in legal
    assert len(mcts_pb.last_root_stats) > 0


def test_engine_agent_wrapper():
    b = XiangqiBoard()
    ag = XiangqiEngineAgent(max_depth=2, time_limit=1.0)
    mv = ag.get_move(b)
    assert mv in b.get_legal_moves()
    assert ag.nodes_visited > 0
    assert ag.last_result is not None


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("OK  ", t.__name__)
    print(f"Tất cả {len(tests)} test đều qua.")
