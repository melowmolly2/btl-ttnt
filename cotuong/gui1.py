import queue
import sys
import threading
import tkinter as tk

from engine import AI, BLACK, RED, Position, move_to_str

HAN = {"K": "帥", "A": "仕", "B": "相", "N": "傌", "R": "俥", "C": "炮", "P": "兵",
       "k": "將", "a": "士", "b": "象", "n": "馬", "r": "車", "c": "砲", "p": "卒"}

LEVELS = {"Dễ": (2, 1.0), "Vừa": (4, 2.0), "Khó": (6, 6.0)}

if sys.platform == "win32":
    HAN_FONT = "Microsoft YaHei"
elif sys.platform == "darwin":
    HAN_FONT = "PingFang SC"
else:
    HAN_FONT = "Noto Sans CJK SC"

BG = "#1f232a"
PANEL = "#2a2f39"
TEXT = "#f2efe6"
MUTED = "#a9b0bd"
GOLD = "#e0a93b"
BLUE = "#3a6ea5"
LINE = "#5b3a1c"
RED_PIECE = "#c0392b"
BLACK_PIECE = "#16181d"

CANNON_POINTS = [(2, 1), (2, 7), (7, 1), (7, 7)]
PAWN_POINTS = [(3, c) for c in (0, 2, 4, 6, 8)] + [(6, c) for c in (0, 2, 4, 6, 8)]


class App:
    def __init__(self, root):
        self.root = root
        root.title("Cờ tướng - AI Alpha-Beta")
        root.configure(bg=BG)
        root.minsize(360, 520)

        self.level_var = tk.StringVar(value="Vừa")
        self.side_var = tk.IntVar(value=0)
        self.han_var = tk.BooleanVar(value=True)
        self.status = tk.StringVar()
        self.info_var = tk.StringVar()

        head = tk.Frame(root, bg=PANEL)
        head.pack(fill="x")
        tk.Label(head, textvariable=self.status, bg=PANEL, fg=TEXT,
                 font=("Arial", 12, "bold"), anchor="w").pack(fill="x", padx=12, pady=(8, 0))
        tk.Label(head, textvariable=self.info_var, bg=PANEL, fg=MUTED,
                 font=("Arial", 9), anchor="w").pack(fill="x", padx=12, pady=(0, 8))

        self.canvas = tk.Canvas(root, width=540, height=580, bg=BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        ctl = tk.Frame(root, bg=BG)
        ctl.pack(fill="x", padx=8, pady=(4, 8))
        row1 = tk.Frame(ctl, bg=BG)
        row1.pack(fill="x")
        row2 = tk.Frame(ctl, bg=BG)
        row2.pack(fill="x")

        style = dict(indicatoron=0, bg=PANEL, fg=TEXT, selectcolor=BLUE, activebackground=BLUE,
                     activeforeground=TEXT, relief="flat", bd=0, padx=10, pady=6,
                     font=("Arial", 10, "bold"))
        for name in LEVELS:
            tk.Radiobutton(row1, text=name, variable=self.level_var, value=name,
                           **style).pack(side="left", padx=2, pady=2, expand=True, fill="x")
        tk.Radiobutton(row1, text="Cầm Đỏ", variable=self.side_var, value=0,
                       command=self.on_side_change, **style).pack(
            side="left", padx=(12, 2), pady=2, expand=True, fill="x")
        tk.Radiobutton(row1, text="Cầm Đen", variable=self.side_var, value=1,
                       command=self.on_side_change, **style).pack(
            side="left", padx=2, pady=2, expand=True, fill="x")

        tk.Button(row2, text="Ván mới", command=self.new_game, bg=GOLD, fg=BG,
                  activebackground=GOLD, relief="flat", bd=0, padx=10, pady=6,
                  font=("Arial", 10, "bold")).pack(side="left", padx=2, pady=2, expand=True, fill="x")
        tk.Button(row2, text="Đi lại", command=self.undo, bg=PANEL, fg=TEXT,
                  activebackground=BLUE, relief="flat", bd=0, padx=10, pady=6,
                  font=("Arial", 10, "bold")).pack(side="left", padx=2, pady=2, expand=True, fill="x")
        tk.Checkbutton(row2, text="Chữ Hán", variable=self.han_var, command=self.redraw,
                       **style).pack(side="left", padx=2, pady=2, expand=True, fill="x")

        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Configure>", self.on_resize)

        self.results = queue.Queue()
        self.token = 0
        self.tick = 0
        self.banner = None
        self.layout(540, 580)
        self.new_game()
        root.after(100, self.poll)

    def layout(self, w, h):
        self.cw, self.ch = max(w, 120), max(h, 120)
        cell = min((self.cw - 16) / 9.2, (self.ch - 16) / 10.2, 84)
        self.cell = cell
        pad = cell * 0.6
        fw, fh = 8 * cell + 2 * pad, 9 * cell + 2 * pad
        self.fx0 = (self.cw - fw) / 2
        self.fy0 = (self.ch - fh) / 2
        self.gx, self.gy = self.fx0 + pad, self.fy0 + pad
        self.lw = max(1, int(cell / 34))
        self.pr = cell * 0.43

    def on_resize(self, ev):
        if (ev.width, ev.height) != (self.cw, self.ch):
            self.layout(ev.width, ev.height)
            self.redraw()

    def on_side_change(self):
        self.info_var.set("Bấm Ván mới để đổi bên")

    def new_game(self):
        self.token += 1
        self.pos = Position()
        self.human = RED if self.side_var.get() == 0 else BLACK
        self.flipped = self.human == BLACK
        self.ai = AI()
        self.selected, self.targets, self.last_move = None, [], None
        self.thinking, self.over, self.info, self.banner = False, False, "", None
        self.redraw()
        self.update_status()
        if self.pos.side != self.human:
            self.start_ai()

    def undo(self):
        if self.thinking:
            return
        undone = 0
        while self.pos.stack:
            self.pos.unmake()
            undone += 1
            if self.pos.side == self.human:
                break
        self.over, self.info, self.banner = False, "", None
        self.selected, self.targets = None, []
        self.last_move = self.pos.stack[-1][0] if self.pos.stack else None
        self.redraw()
        self.update_status()
        if undone and self.pos.side != self.human:
            self.start_ai()

    def update_status(self):
        if self.over:
            return
        if self.thinking:
            main = "Máy đang nghĩ" + "." * ((self.tick // 4) % 4)
        else:
            main = "Đến lượt bạn (%s)" % ("Đỏ" if self.human == RED else "Đen")
        if self.pos.in_check():
            main += "  —  CHIẾU!"
        self.status.set(main)
        self.info_var.set(self.info)

    def check_end(self):
        res = self.pos.result()
        if not res:
            return False
        self.over = True
        if res == "draw":
            self.status.set("Hòa")
            self.banner = ("HÒA", "Lặp thế cờ 3 lần")
        else:
            won = (res == "red") == (self.human == RED)
            self.status.set("Chiếu bí — bạn thắng!" if won else "Chiếu bí — máy thắng")
            self.banner = ("BẠN THẮNG!", "Bấm Ván mới để chơi tiếp") if won else (
                "MÁY THẮNG", "Bấm Ván mới để thử lại")
        self.info_var.set(self.info)
        self.redraw()
        return True

    def on_click(self, ev):
        if self.thinking or self.over or self.pos.side != self.human:
            return
        sq = self.from_xy(ev.x, ev.y)
        if sq is None:
            return
        piece = self.pos.board[sq]
        if self.selected is not None and sq in self.targets:
            move = (self.selected, sq)
            self.selected, self.targets = None, []
            self.apply(move)
            if not self.check_end():
                self.start_ai()
            return
        if piece != "." and piece.isupper() == (self.human == RED):
            self.selected = sq
            self.targets = [m[1] for m in self.pos.legal_moves() if m[0] == sq]
        else:
            self.selected, self.targets = None, []
        self.redraw()

    def apply(self, move):
        self.pos.make(move)
        self.last_move = move
        self.info = ""
        self.redraw()
        self.update_status()

    def start_ai(self):
        self.thinking = True
        self.update_status()
        self.ai.max_depth, self.ai.time_limit = LEVELS[self.level_var.get()]
        snapshot, ai, token = self.pos.copy(), self.ai, self.token

        def work():
            self.results.put((token, ai.find_best_move(snapshot)))

        threading.Thread(target=work, daemon=True).start()

    def poll(self):
        try:
            while True:
                token, res = self.results.get_nowait()
                if token != self.token:
                    continue
                self.thinking = False
                if res.move is None:
                    self.check_end()
                    continue
                self.apply(res.move)
                self.info = "Máy đi %s  ·  sâu %d  ·  %.1fs" % (
                    move_to_str(res.move), res.depth, res.seconds)
                if not self.check_end():
                    self.update_status()
        except queue.Empty:
            pass
        if self.thinking:
            self.tick += 1
            if self.tick % 4 == 0:
                self.update_status()
        self.root.after(100, self.poll)

    def to_xy(self, sq):
        r, c = divmod(sq, 9)
        if self.flipped:
            r, c = 9 - r, 8 - c
        return self.gx + c * self.cell, self.gy + r * self.cell

    def from_xy(self, x, y):
        c, r = round((x - self.gx) / self.cell), round((y - self.gy) / self.cell)
        if not (0 <= r < 10 and 0 <= c < 9):
            return None
        if self.flipped:
            r, c = 9 - r, 8 - c
        return r * 9 + c

    def draw_mark(self, r, c):
        cv, cell = self.canvas, self.cell
        x, y = self.gx + c * cell, self.gy + r * cell
        g, ln = cell * 0.09, cell * 0.17
        for sx in (-1, 1):
            if (c == 0 and sx == -1) or (c == 8 and sx == 1):
                continue
            for sy in (-1, 1):
                cv.create_line(x + sx * g, y + sy * (g + ln), x + sx * g, y + sy * g,
                               x + sx * (g + ln), y + sy * g, fill=LINE, width=self.lw)

    def redraw(self):
        cv = self.canvas
        cv.delete("all")
        cell, gx, gy, lw, pr = self.cell, self.gx, self.gy, self.lw, self.pr
        pad = cell * 0.6
        fx0, fy0 = self.fx0, self.fy0
        fx1, fy1 = fx0 + 8 * cell + 2 * pad, fy0 + 9 * cell + 2 * pad
        ins = cell * 0.12

        cv.create_rectangle(fx0, fy0, fx1, fy1, fill="#b07a42", outline="#4a2f14", width=3)
        cv.create_rectangle(fx0 + ins, fy0 + ins, fx1 - ins, fy1 - ins, fill="#efd7a5",
                            outline="#4a2f14", width=1)
        cv.create_rectangle(gx, gy + 4 * cell, gx + 8 * cell, gy + 5 * cell, fill="#e6cb92",
                            outline="")

        for r in range(10):
            cv.create_line(gx, gy + r * cell, gx + 8 * cell, gy + r * cell, fill=LINE, width=lw)
        for c in range(9):
            x = gx + c * cell
            if c in (0, 8):
                cv.create_line(x, gy, x, gy + 9 * cell, fill=LINE, width=lw)
            else:
                cv.create_line(x, gy, x, gy + 4 * cell, fill=LINE, width=lw)
                cv.create_line(x, gy + 5 * cell, x, gy + 9 * cell, fill=LINE, width=lw)
        cv.create_rectangle(gx, gy, gx + 8 * cell, gy + 9 * cell, outline=LINE, width=lw * 2)
        for top in (0, 7):
            cv.create_line(gx + 3 * cell, gy + top * cell, gx + 5 * cell, gy + (top + 2) * cell,
                           fill=LINE, width=lw)
            cv.create_line(gx + 5 * cell, gy + top * cell, gx + 3 * cell, gy + (top + 2) * cell,
                           fill=LINE, width=lw)
        for r, c in CANNON_POINTS + PAWN_POINTS:
            self.draw_mark(r, c)

        rf = ("Arial", -int(cell * 0.34), "bold")
        cv.create_text(gx + 2 * cell, gy + 4.5 * cell, text="SỞ  HÀ", fill="#8a6a3b", font=rf)
        cv.create_text(gx + 6 * cell, gy + 4.5 * cell, text="HÁN  GIỚI", fill="#8a6a3b", font=rf)

        if self.last_move:
            x, y = self.to_xy(self.last_move[0])
            rr = cell * 0.2
            cv.create_oval(x - rr, y - rr, x + rr, y + rr, outline=GOLD, width=lw * 2)
            x, y = self.to_xy(self.last_move[1])
            rr = pr + cell * 0.09
            cv.create_oval(x - rr, y - rr, x + rr, y + rr, fill=GOLD, outline="")
        if self.pos.in_check():
            x, y = self.to_xy(self.pos.king[self.pos.side])
            rr = pr + cell * 0.11
            cv.create_oval(x - rr, y - rr, x + rr, y + rr, fill="#e74c3c", outline="")
        if self.selected is not None:
            x, y = self.to_xy(self.selected)
            rr = pr + cell * 0.11
            cv.create_oval(x - rr, y - rr, x + rr, y + rr, fill="#2e86de", outline="")

        off = cell * 0.035
        ir = pr * 0.84
        for sq, p in enumerate(self.pos.board):
            if p == ".":
                continue
            x, y = self.to_xy(sq)
            color = RED_PIECE if p.isupper() else BLACK_PIECE
            cv.create_oval(x - pr + off, y - pr + off * 1.6, x + pr + off, y + pr + off * 1.6,
                           fill="#8d6a3a", outline="")
            cv.create_oval(x - pr, y - pr, x + pr, y + pr, fill="#e0bb7c", outline="#5a3a1b",
                           width=lw)
            cv.create_oval(x - ir, y - ir, x + ir, y + ir, fill="#faefd0", outline=color,
                           width=max(2, lw))
            if self.han_var.get():
                cv.create_text(x, y, text=HAN[p], fill=color,
                               font=(HAN_FONT, -int(cell * 0.5), "bold"))
            else:
                cv.create_text(x, y, text=p.upper(), fill=color,
                               font=("Arial", -int(cell * 0.46), "bold"))

        for sq in self.targets:
            x, y = self.to_xy(sq)
            if self.pos.board[sq] == ".":
                rr = cell * 0.14
                cv.create_oval(x - rr, y - rr, x + rr, y + rr, fill="#2ecc71", outline="#1b7a43",
                               width=lw)
            else:
                rr = pr + cell * 0.07
                cv.create_oval(x - rr, y - rr, x + rr, y + rr, outline="#e74c3c", width=lw * 3)

        if self.banner:
            title, sub = self.banner
            cx, cy = self.cw / 2, self.ch / 2
            bw, bh = cell * 5.4, cell * 2.1
            cv.create_rectangle(cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2, fill=BG,
                                outline=GOLD, width=3)
            cv.create_text(cx, cy - cell * 0.3, text=title, fill=GOLD,
                           font=("Arial", -int(cell * 0.6), "bold"))
            cv.create_text(cx, cy + cell * 0.5, text=sub, fill=TEXT,
                           font=("Arial", -int(cell * 0.27)))


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
