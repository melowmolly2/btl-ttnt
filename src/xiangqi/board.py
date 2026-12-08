"""
board.py — Lớp XiangqiBoard bọc engine cờ tướng (src/xiangqi/engine.py)
theo giao diện Board dùng chung cho MinimaxAgent, AlphaBetaAgent và MCTSAgent.

Quy ước: Đỏ = +1 (RED_P), Đen = -1 (BLACK_P) (tương đương X = +1, O = -1).
Nước đi là tuple (from_square, to_square) với square = row * 9 + col.
"""
import math
import random
from src.xiangqi.engine import BLACK, RED, AI, Position, move_to_str

RED_P, BLACK_P = 1, -1
MAX_PLIES_DEFAULT = 200


class XiangqiBoard:
    """Giao diện Board cờ tướng tương thích với các agent trong src/."""

    def __init__(
        self,
        fen: str | None = None,
        max_plies: int = MAX_PLIES_DEFAULT,
        _pos: Position | None = None,
        _move_history: list[tuple[int, int]] | None = None,
        _base_plies: int = 0,
    ):
        self.pos = _pos if _pos is not None else (Position(fen) if fen else Position())
        self.max_plies = max_plies
        self.move_history: list[tuple[int, int]] = list(_move_history) if _move_history else []
        self._base_plies = _base_plies
        self._legal: list[tuple[int, int]] | None = None
        self._outcome: str | None = None
        self._outcome_known = False

    @property
    def plies(self) -> int:
        return self._base_plies + len(self.move_history)

    @property
    def current_player(self) -> int:
        return RED_P if self.pos.side == RED else BLACK_P

    @property
    def in_check(self) -> bool:
        return self.pos.in_check()

    def clone(self) -> "XiangqiBoard":
        """Trả về bản sao độc lập để tìm kiếm."""
        return XiangqiBoard(
            max_plies=self.max_plies,
            _pos=self.pos.copy(),
            _move_history=self.move_history,
            _base_plies=self._base_plies,
        )

    def _legal_moves(self) -> list[tuple[int, int]]:
        if self._legal is None:
            self._legal = self.pos.legal_moves()
        return self._legal

    def _get_outcome(self) -> str | None:
        if not self._outcome_known:
            out = None
            if not self._legal_moves():
                out = "black" if self.pos.side == RED else "red"
            elif self.pos.rep.get(self.pos.hash, 0) >= 3:
                out = "draw"
            elif self.plies >= self.max_plies:
                out = "draw"
            self._outcome, self._outcome_known = out, True
        return self._outcome

    @property
    def is_terminal(self) -> bool:
        return self._get_outcome() is not None

    @property
    def winner(self) -> int | None:
        out = self._get_outcome()
        if out == "red":
            return RED_P
        if out == "black":
            return BLACK_P
        return None

    @property
    def is_draw(self) -> bool:
        return self._get_outcome() == "draw"

    def get_legal_moves(self) -> list[tuple[int, int]]:
        """Trả về danh sách nước đi hợp lệ `(frm, to)`, hoặc rỗng nếu ván đã kết thúc."""
        if self.is_terminal:
            return []
        return list(self._legal_moves())

    def make_move(self, frm: int, to: int) -> bool:
        """Thực hiện nước đi `(frm, to)` và xóa cache kết quả/nước đi cũ."""
        move = (frm, to)
        if self.is_terminal or move not in self._legal_moves():
            return False
        self.pos.make(move)
        self.move_history.append(move)
        self._legal = None
        self._outcome_known = False
        return True

    def undo_move(self) -> bool:
        """Hoàn tác nước đi cuối cùng trên bàn Cờ tướng."""
        if not self.pos.stack:
            return False
        self.pos.unmake()
        if self.move_history:
            self.move_history.pop()
        self._legal = None
        self._outcome_known = False
        return True

    def evaluate_heuristic(self, perspective: int) -> float:
        """Điểm heuristic chuẩn hóa về [0, 1] từ góc nhìn perspective (dùng cho Progressive Bias)."""
        if self.is_terminal:
            if self.winner == perspective:
                return 1.0
            if self.winner == -perspective:
                return 0.0
            return 0.5
        raw = self.pos.score if perspective == RED_P else -self.pos.score
        return 0.5 + 0.45 * math.tanh(raw / 1200.0)

    def __str__(self) -> str:
        return str(self.pos)


def material_eval(board: XiangqiBoard, me: int) -> float:
    """Hàm lượng giá cho MinimaxAgent / AlphaBetaAgent trên XiangqiBoard."""
    if board.is_terminal:
        if board.winner == me:
            return 1_000_000.0
        if board.winner == -me:
            return -1_000_000.0
        return 0.0
    s = board.pos.score
    return float(s if me == RED_P else -s)


class XiangqiEngineAgent:
    """Wrapper chuẩn giao diện get_move(board) cho AI chuyên biệt trong engine.py."""

    def __init__(self, max_depth: int = 4, time_limit: float = 2.0):
        self.ai = AI(max_depth=max_depth, time_limit=time_limit)
        self.nodes_visited = 0
        self.last_result = None

    def get_move(self, board: XiangqiBoard) -> tuple[int, int]:
        """Tìm và trả về nước đi tốt nhất bằng engine chuyên biệt kèm thống kê số nút."""
        res = self.ai.find_best_move(board.pos.copy())
        self.nodes_visited = res.nodes
        self.last_result = res
        return res.move


def random_agent(board: XiangqiBoard) -> tuple[int, int]:
    """Tác tử chọn ngẫu nhiên một nước hợp lệ trên bàn Cờ tướng."""
    return random.choice(board.get_legal_moves())


__all__ = [
    "RED_P",
    "BLACK_P",
    "MAX_PLIES_DEFAULT",
    "XiangqiBoard",
    "XiangqiEngineAgent",
    "material_eval",
    "random_agent",
    "move_to_str",
]
