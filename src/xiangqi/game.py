"""
game.py — Vòng lặp CLI cho Cờ tướng (Human vs AI, AI vs AI).
"""
from src.xiangqi.board import BLACK_P, MAX_PLIES_DEFAULT, RED_P, XiangqiBoard
from src.xiangqi.engine import move_to_str, str_to_move


def side_name(player: int) -> str:
    return "Đỏ" if player == RED_P else "Đen"


def human_xiangqi_move(board: XiangqiBoard, opponent_is_ai: bool = False) -> str | None:
    """Nhập nước đi từ bàn phím (vd: h2e2). Trả về 'quit' nếu thoát."""
    legal = board.get_legal_moves()
    while True:
        text = input(f"  [{side_name(board.current_player)}] Nước đi (vd h2e2, 'moves', 'undo', 'q'): ").strip().lower()
        if text in ("quit", "q", "exit"):
            return "quit"
        if text == "moves":
            print("  Hợp lệ:", " ".join(sorted(move_to_str(m) for m in legal)))
            continue
        if text == "undo":
            if board.undo_move():
                # Nếu đối thủ là AI thì lùi thêm 1 nước để quay lại lượt người chơi
                if opponent_is_ai and board.pos.stack:
                    board.undo_move()
                return "undo"
            print("  Không thể đi lại.")
            continue
        try:
            frm, to = str_to_move(text)
        except ValueError as e:
            print(f"  {e}")
            continue
        if board.make_move(frm, to):
            return None
        print("  Nước đi không hợp lệ, gõ 'moves' để xem danh sách.")


def play_xiangqi_game(
    ai_red=None,
    ai_black=None,
    max_plies: int = MAX_PLIES_DEFAULT,
    verbose: bool = True,
) -> int:
    """
    Chạy một ván Cờ tướng. Trả về RED_P (1), BLACK_P (-1), hoặc 0 (hòa).
    """
    board = XiangqiBoard(max_plies=max_plies)
    agents = {RED_P: ai_red, BLACK_P: ai_black}

    while not board.is_terminal:
        if verbose:
            print("\n" + str(board))
            if board.in_check:
                print("  >> CHIẾU TƯỚNG!")

        agent = agents[board.current_player]
        if agent is None:
            opp_is_ai = agents[-board.current_player] is not None
            action = human_xiangqi_move(board, opponent_is_ai=opp_is_ai)
            if action == "quit":
                print("  Đã thoát ván đấu.")
                return 0
            continue
        else:
            move = agent(board)
            board.make_move(*move)
            if verbose:
                p = side_name(-board.current_player)
                print(f"  [{p}] đánh: {move_to_str(move)}")

    if verbose:
        print("\n" + str(board))
        if board.winner == RED_P:
            print("\n=== ĐỎ THẮNG! ===")
        elif board.winner == BLACK_P:
            print("\n=== ĐEN THẮNG! ===")
        else:
            print("\n=== HÒA! ===")

    return board.winner if board.winner else 0
