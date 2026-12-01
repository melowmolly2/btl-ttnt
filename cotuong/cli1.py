import argparse

from engine import AI, BLACK, RED, Position, move_to_str, str_to_move


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--depth", type=int, default=4, help="độ sâu tối đa của AI")
    ap.add_argument("--time", type=float, default=3.0, help="giới hạn thời gian mỗi nước (giây)")
    ap.add_argument("--black", action="store_true", help="bạn cầm quân Đen (đi sau)")
    args = ap.parse_args()

    human = BLACK if args.black else RED
    pos, ai = Position(), AI(args.depth, args.time)

    while True:
        print("\n" + str(pos))
        res = pos.result()
        if res:
            print({"red": "Đỏ thắng!", "black": "Đen thắng!", "draw": "Hòa (lặp thế cờ)."}[res])
            return
        if pos.in_check():
            print(">> CHIẾU TƯỚNG!")

        if pos.side == human:
            legal = pos.legal_moves()
            while True:
                text = input("Nước của bạn (vd h2e2): ").strip().lower()
                if text in ("quit", "q", "exit"):
                    return
                if text == "moves":
                    print(" ".join(sorted(move_to_str(m) for m in legal)))
                    continue
                try:
                    move = str_to_move(text)
                except ValueError as e:
                    print(e)
                    continue
                if move not in legal:
                    print("Nước đi không hợp lệ, gõ 'moves' để xem danh sách.")
                    continue
                break
        else:
            print("Máy đang nghĩ...")
            r = ai.find_best_move(pos.copy())
            move = r.move
            print("Máy đi %s  (điểm %+d, sâu %d, %d nodes, %.2fs)"
                  % (move_to_str(move), r.score, r.depth, r.nodes, r.seconds))
        pos.make(move)


if __name__ == "__main__":
    main()
