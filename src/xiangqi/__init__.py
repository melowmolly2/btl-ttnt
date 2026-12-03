"""
src/xiangqi — Module Cờ tướng (Xiangqi) tích hợp vào BTL TTNT.
"""
from src.xiangqi.board import (
    BLACK_P,
    MAX_PLIES_DEFAULT,
    RED_P,
    XiangqiBoard,
    XiangqiEngineAgent,
    material_eval,
    random_agent,
)
from src.xiangqi.engine import (
    AI,
    BLACK,
    RED,
    START_FEN,
    Position,
    SearchResult,
    move_to_str,
    perft,
    str_to_move,
)
from src.xiangqi.game import play_xiangqi_game
from src.xiangqi.rollout import xiangqi_heuristic_rollout, xiangqi_random_rollout

__all__ = [
    "AI",
    "BLACK",
    "BLACK_P",
    "MAX_PLIES_DEFAULT",
    "Position",
    "RED",
    "RED_P",
    "START_FEN",
    "SearchResult",
    "XiangqiBoard",
    "XiangqiEngineAgent",
    "material_eval",
    "move_to_str",
    "perft",
    "play_xiangqi_game",
    "random_agent",
    "str_to_move",
    "xiangqi_heuristic_rollout",
    "xiangqi_random_rollout",
]
