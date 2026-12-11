"""
ui.py — Giao diện Tkinter hợp nhất cho Tic-Tac-Toe AI & Cờ Tướng AI.
Chạy: python ui.py
"""
import math
import os
import sys
import threading
import time
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

sys.path.insert(0, os.path.dirname(__file__))

LOGS_DIR = os.path.join(os.path.dirname(__file__), "logs")

from src.game.board import Board, O, X
from src.mcts.mcts import MCTSAgent
from src.mcts.node import UCT_VARIANTS
from src.mcts.rollout import heuristic_rollout, random_rollout
from src.minimax.alpha_beta import AlphaBetaAgent
from src.minimax.minimax import MinimaxAgent
from src.utils.evaluate import evaluate
from src.xiangqi.board import (
    BLACK_P,
    RED_P,
    XiangqiBoard,
    XiangqiEngineAgent,
    material_eval,
)
from src.xiangqi.engine import move_to_str
from src.xiangqi.rollout import xiangqi_heuristic_rollout, xiangqi_random_rollout

# ── Màu sắc chung ────────────────────────────────────────────────────────────
BG         = "#1e1e2e"
BOARD_BG   = "#313244"
LINE_COLOR = "#585b70"
X_COLOR    = "#f38ba8"
O_COLOR    = "#89b4fa"
LAST_MOVE  = "#a6e3a1"
TEXT_COLOR = "#cdd6f4"
BTN_BG     = "#45475a"
BTN_ACTIVE = "#585b70"
WIN_COLOR  = "#f9e2af"
PANEL_BG   = "#181825"
STATS_BG   = "#11111b"
DIM_COLOR  = "#6c7086"

CELL   = 40
MARGIN = 28

# ── Hằng số Cờ tướng ─────────────────────────────────────────────────────────
HAN = {
    "K": "帥", "A": "仕", "B": "相", "N": "傌", "R": "俥", "C": "炮", "P": "兵",
    "k": "將", "a": "士", "b": "象", "n": "馬", "r": "車", "c": "砲", "p": "卒",
}
ENGINE_LEVELS = {
    "Dễ":  (2, 1.0),
    "Vừa": (4, 2.0),
    "Khó": (6, 6.0),
}
HAN_FONT = (
    "Microsoft YaHei" if sys.platform == "win32"
    else "PingFang SC" if sys.platform == "darwin"
    else "Noto Sans CJK SC"
)
XQ_GOLD        = "#e0a93b"
XQ_LINE        = "#5b3a1c"
XQ_RED_PIECE   = "#c0392b"
XQ_BLACK_PIECE = "#16181d"
CANNON_POINTS  = [(2, 1), (2, 7), (7, 1), (7, 7)]
PAWN_POINTS    = [(3, c) for c in (0, 2, 4, 6, 8)] + [(6, c) for c in (0, 2, 4, 6, 8)]


# ── Wrapper agent — trả về move + stats ──────────────────────────────────────

class AgentWrapper:
    """
    Bọc agent gốc, sau mỗi lần get_move lưu stats để UI hiển thị.
    kind: "minimax" | "alphabeta" | "mcts" | "xiangqi_engine"
    """
    def __init__(self, agent, kind: str, format_move=str):
        self.agent = agent
        self.kind = kind
        self.format_move = format_move
        self.stats = {}

    def get_move(self, board):
        move = self.agent.get_move(board)
        if self.kind in ("minimax", "alphabeta"):
            self.stats = {
                "nodes": self.agent.nodes_visited,
                "move": self.format_move(move),
                "raw_move": move,
            }
        elif self.kind == "xiangqi_engine":
            res = self.agent.last_result
            self.stats = {
                "nodes": self.agent.nodes_visited,
                "depth": res.depth if res else 0,
                "score": res.score if res else 0,
                "seconds": res.seconds if res else 0.0,
                "move": self.format_move(move),
                "raw_move": move,
            }
        else:  # mcts
            top = []
            for r in self.agent.last_root_stats[:3]:
                top.append({
                    "move": self.format_move(r["move"]),
                    "N": r["N"],
                    "W/N": r["W/N"],
                })
            self.stats = {
                "top": top,
                "move": self.format_move(move),
                "raw_move": move,
            }
        return move


# ── Setup screen ──────────────────────────────────────────────────────────────

class SetupScreen(tk.Toplevel):
    def __init__(self, master, on_start):
        super().__init__(master)
        self.title("Cài đặt ván đấu")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.on_start = on_start
        self.grab_set()

        pad = {"padx": 10, "pady": 6}

        # Chọn chế độ trò chơi
        mf = tk.LabelFrame(
            self, text="Chế độ trò chơi", bg=BG, fg=WIN_COLOR,
            font=("Consolas", 10, "bold"),
        )
        mf.grid(row=0, column=0, columnspan=2, sticky="ew", **pad)
        self.mode_var = tk.StringVar(value="ttt")
        for val, text in [("ttt", "Cờ Caro / Tic-Tac-Toe"), ("xiangqi", "Cờ Tướng (Xiangqi)")]:
            tk.Radiobutton(
                mf, text=text, variable=self.mode_var, value=val,
                bg=BG, fg=TEXT_COLOR, selectcolor=BOARD_BG, activebackground=BG,
                font=("Consolas", 10, "bold"), command=self._on_mode_change,
            ).pack(side="left", padx=14, pady=6)

        # Khung cấu hình bàn cờ (thay đổi theo chế độ)
        self.board_frame = tk.LabelFrame(
            self, text="Bàn cờ", bg=BG, fg=TEXT_COLOR,
            font=("Consolas", 10, "bold"),
        )
        self.board_frame.grid(row=1, column=0, columnspan=2, sticky="ew", **pad)

        # Tic-Tac-Toe options
        self.ttt_board_box = tk.Frame(self.board_frame, bg=BG)
        tk.Label(self.ttt_board_box, text="Kích thước (n×n):", bg=BG, fg=TEXT_COLOR).grid(row=0, column=0, sticky="w", **pad)
        self.size_var = tk.IntVar(value=15)
        tk.Spinbox(
            self.ttt_board_box, from_=3, to=19, textvariable=self.size_var,
            width=5, bg=BTN_BG, fg=TEXT_COLOR, buttonbackground=BTN_BG,
        ).grid(row=0, column=1, sticky="w", **pad)
        tk.Label(self.ttt_board_box, text="Số quân thẳng hàng:", bg=BG, fg=TEXT_COLOR).grid(row=1, column=0, sticky="w", **pad)
        self.win_var = tk.IntVar(value=5)
        tk.Spinbox(
            self.ttt_board_box, from_=3, to=9, textvariable=self.win_var,
            width=5, bg=BTN_BG, fg=TEXT_COLOR, buttonbackground=BTN_BG,
        ).grid(row=1, column=1, sticky="w", **pad)

        # Xiangqi options
        self.xq_board_box = tk.Frame(self.board_frame, bg=BG)
        tk.Label(self.xq_board_box, text="Giới hạn số nước (hòa):", bg=BG, fg=TEXT_COLOR).grid(row=0, column=0, sticky="w", **pad)
        self.max_plies_var = tk.IntVar(value=200)
        tk.Spinbox(
            self.xq_board_box, from_=40, to=400, increment=20, textvariable=self.max_plies_var,
            width=6, bg=BTN_BG, fg=TEXT_COLOR, buttonbackground=BTN_BG,
        ).grid(row=0, column=1, sticky="w", **pad)
        self.han_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            self.xq_board_box, text="Hiển thị chữ Hán (tắt để hiện K/A/B/N/R/C/P)",
            variable=self.han_var, bg=BG, fg=TEXT_COLOR, selectcolor=BOARD_BG,
            activebackground=BG,
        ).grid(row=1, column=0, columnspan=2, sticky="w", **pad)

        # Hai panel người chơi
        self.player_frames = {}
        for col, (label, attr, color) in enumerate([
            ("Người chơi X (đi trước)", "x", X_COLOR),
            ("Người chơi O (đi sau)",   "o", O_COLOR),
        ]):
            frame = tk.LabelFrame(
                self, text=label, bg=BG, fg=color,
                font=("Consolas", 10, "bold"),
            )
            frame.grid(row=2, column=col, sticky="nsew", **pad)
            self.player_frames[attr] = frame
            self._build_player_panel(frame, attr)

        tk.Button(
            self, text="▶  Bắt đầu", command=self._start,
            bg="#a6e3a1", fg="#1e1e2e", font=("Consolas", 11, "bold"),
            relief="flat", cursor="hand2", activebackground="#94e2d5",
        ).grid(row=3, column=0, columnspan=2, pady=14, ipadx=20, ipady=6)

        self._on_mode_change()

    def _build_player_panel(self, frame, attr):
        pad = {"padx": 8, "pady": 3}
        type_var = tk.StringVar(value="Human")
        setattr(self, f"{attr}_type", type_var)

        radio_box = tk.Frame(frame, bg=BG)
        radio_box.pack(fill="x")
        setattr(self, f"{attr}_radios", radio_box)

        sub = tk.Frame(frame, bg=BG)
        sub.pack(fill="x", **pad)
        setattr(self, f"{attr}_sub", sub)

        # 0: Engine AI level (Xiangqi only)
        ef = tk.Frame(sub, bg=BG)
        tk.Label(ef, text="Mức độ:", bg=BG, fg=TEXT_COLOR, width=10, anchor="w").pack(side="left")
        lv = tk.StringVar(value="Vừa")
        setattr(self, f"{attr}_level", lv)
        ttk.Combobox(ef, textvariable=lv, values=list(ENGINE_LEVELS.keys()),
                     state="readonly", width=10).pack(side="left")

        # 1: depth
        df = tk.Frame(sub, bg=BG)
        tk.Label(df, text="Depth:", bg=BG, fg=TEXT_COLOR, width=14, anchor="w").pack(side="left")
        dv = tk.IntVar(value=3)
        setattr(self, f"{attr}_depth", dv)
        tk.Spinbox(df, from_=1, to=6, textvariable=dv,
                   width=4, bg=BTN_BG, fg=TEXT_COLOR, buttonbackground=BTN_BG).pack(side="left")

        # 2: iterations
        itf = tk.Frame(sub, bg=BG)
        tk.Label(itf, text="Iterations:", bg=BG, fg=TEXT_COLOR, width=14, anchor="w").pack(side="left")
        iv = tk.IntVar(value=1000)
        setattr(self, f"{attr}_iters", iv)
        tk.Spinbox(itf, from_=20, to=10000, increment=50, textvariable=iv,
                   width=6, bg=BTN_BG, fg=TEXT_COLOR, buttonbackground=BTN_BG).pack(side="left")

        # 3: c
        cf = tk.Frame(sub, bg=BG)
        tk.Label(cf, text="C:", bg=BG, fg=TEXT_COLOR, width=14, anchor="w").pack(side="left")
        cv = tk.DoubleVar(value=1.414)
        setattr(self, f"{attr}_c", cv)
        tk.Entry(cf, textvariable=cv, width=6,
                 bg=BTN_BG, fg=TEXT_COLOR, insertbackground=TEXT_COLOR).pack(side="left")

        # 4: heuristic
        hf = tk.Frame(sub, bg=BG)
        hv = tk.BooleanVar(value=True)
        setattr(self, f"{attr}_heur", hv)
        tk.Checkbutton(hf, text="Heuristic rollout", variable=hv,
                       bg=BG, fg=TEXT_COLOR, selectcolor=BOARD_BG,
                       activebackground=BG).pack(anchor="w")

        # 5: uct variant
        vf = tk.Frame(sub, bg=BG)
        tk.Label(vf, text="UCT:", bg=BG, fg=TEXT_COLOR, width=6, anchor="w").pack(side="left")
        vv = tk.StringVar(value="standard")
        setattr(self, f"{attr}_variant", vv)
        ttk.Combobox(vf, textvariable=vv, values=list(UCT_VARIANTS),
                     state="readonly", width=15).pack(side="left")

    def _on_mode_change(self):
        mode = self.mode_var.get()
        self.ttt_board_box.pack_forget()
        self.xq_board_box.pack_forget()

        if mode == "ttt":
            self.ttt_board_box.pack(fill="x")
            self.player_frames["x"].configure(text="Người chơi X (đi trước)")
            self.player_frames["o"].configure(text="Người chơi O (đi sau)")
            options = ["Human", "Minimax", "Alpha-Beta", "MCTS"]
            defaults = {"x": ("Human", 3, 1000), "o": ("Human", 3, 1000)}
        else:
            self.xq_board_box.pack(fill="x")
            self.player_frames["x"].configure(text="Quân Đỏ (đi trước)")
            self.player_frames["o"].configure(text="Quân Đen (đi sau)")
            options = ["Human", "Engine AI", "Minimax", "Alpha-Beta", "MCTS"]
            defaults = {"x": ("Human", 2, 200), "o": ("Engine AI", 2, 200)}

        for attr in ("x", "o"):
            radio_box = getattr(self, f"{attr}_radios")
            for w in radio_box.winfo_children():
                w.destroy()
            type_var = getattr(self, f"{attr}_type")
            default_type, default_depth, default_iters = defaults[attr]
            type_var.set(default_type)
            getattr(self, f"{attr}_depth").set(default_depth)
            getattr(self, f"{attr}_iters").set(default_iters)
            for t in options:
                tk.Radiobutton(
                    radio_box, text=t, variable=type_var, value=t,
                    bg=BG, fg=TEXT_COLOR, selectcolor=BOARD_BG, activebackground=BG,
                    command=lambda a=attr: self._refresh(a),
                ).pack(anchor="w", padx=8, pady=3)
            self._refresh(attr)

    def _refresh(self, attr):
        t = getattr(self, f"{attr}_type").get()
        sub = getattr(self, f"{attr}_sub")
        children = sub.winfo_children()  # [engine_f, depth_f, iters_f, c_f, heur_f, variant_f]
        for w in children:
            w.pack_forget()
        if t == "Engine AI":
            children[0].pack(fill="x")
        elif t in ("Minimax", "Alpha-Beta"):
            children[1].pack(fill="x")
        elif t == "MCTS":
            for w in children[2:]:
                w.pack(fill="x")

    def _build_agent(self, attr, mode: str):
        t = getattr(self, f"{attr}_type").get()
        is_xq = (mode == "xiangqi")
        fmt = move_to_str if is_xq else str

        if t == "Human":
            return None, "Human"
        if t == "Engine AI":
            lvl = getattr(self, f"{attr}_level").get()
            depth, tlim = ENGINE_LEVELS[lvl]
            ag = XiangqiEngineAgent(max_depth=depth, time_limit=tlim)
            return AgentWrapper(ag, "xiangqi_engine", format_move=fmt), f"Engine AI({lvl})"
        if t in ("Minimax", "Alpha-Beta"):
            d = getattr(self, f"{attr}_depth").get()
            if d < 1:
                raise ValueError("Độ sâu (Depth) phải là số nguyên dương (>= 1).")
            eval_fn = material_eval if is_xq else evaluate
            ag = (MinimaxAgent if t == "Minimax" else AlphaBetaAgent)(
                max_depth=d, eval_fn=eval_fn)
            kind = "minimax" if t == "Minimax" else "alphabeta"
            return AgentWrapper(ag, kind, format_move=fmt), f"{t}(d={d})"

        # MCTS
        iters = getattr(self, f"{attr}_iters").get()
        c = getattr(self, f"{attr}_c").get()
        if iters < 1:
            raise ValueError("Số vòng lặp (Iterations) phải là số nguyên dương (>= 1).")
        if not math.isfinite(c) or c < 0:
            raise ValueError("Hằng số khám phá C phải là số thực không âm (>= 0).")
        heur = getattr(self, f"{attr}_heur").get()
        variant = getattr(self, f"{attr}_variant").get()
        if is_xq:
            rollout = xiangqi_heuristic_rollout if heur else xiangqi_random_rollout
        else:
            rollout = heuristic_rollout if heur else random_rollout
        ag = MCTSAgent(iterations=iters, c=c, rollout_fn=rollout, uct_variant=variant)
        rname = "heur" if heur else "rand"
        vtag = f",{variant}" if variant != "standard" else ""
        label = f"MCTS(i={iters},c={c:.2f},{rname}{vtag})"
        return AgentWrapper(ag, "mcts", format_move=fmt), label

    def _start(self):
        mode = self.mode_var.get()
        try:
            if mode == "ttt":
                size = self.size_var.get()
                win_len = self.win_var.get()
                if size < 3 or win_len < 3:
                    raise ValueError("Kích thước bàn và số quân thẳng hàng phải >= 3.")
                if win_len > size:
                    raise ValueError("Số quân thẳng hàng không được lớn hơn kích thước bàn!")
                ax, nx = self._build_agent("x", mode)
                ao, no = self._build_agent("o", mode)
                self.destroy()
                self.on_start(mode, ax, ao, nx, no, {"size": size, "win_len": win_len})
            else:
                max_plies = self.max_plies_var.get()
                if max_plies < 2:
                    raise ValueError("Giới hạn số nước (hòa) phải >= 2.")
                use_han = self.han_var.get()
                ar, nr = self._build_agent("x", mode)
                ab, nb = self._build_agent("o", mode)
                self.destroy()
                self.on_start(mode, ar, ab, nr, nb, {"max_plies": max_plies, "use_han": use_han})
        except (tk.TclError, ValueError) as exc:
            msg = str(exc) if isinstance(exc, ValueError) else "Vui lòng nhập giá trị số hợp lệ cho các tham số."
            messagebox.showerror("Lỗi nhập liệu", msg, parent=self)


# ── Tic-Tac-Toe Game screen ───────────────────────────────────────────────────

class GameScreen:
    def __init__(self, root, ai_x, ai_o, name_x, name_o, board_size, win_len):
        self.root        = root
        self.ai_x        = ai_x
        self.ai_o        = ai_o
        self.name_x      = name_x
        self.name_o      = name_o
        self.board_size  = board_size
        self.win_len     = win_len
        screen_h = self.root.winfo_screenheight() or 800
        self.cell = min(CELL, max(24, int((screen_h - 180) // max(1, self.board_size))))
        self.board       = Board(board_size, win_len)
        self.last_move   = None
        self.game_over   = False
        self.ai_thinking = False
        self._game_id    = 0

        self._build_ui()
        self._init_log()
        self._draw_board()
        self._update_status()
        self._clear_stats()
        self._maybe_ai_move()

    def _init_log(self):
        os.makedirs(LOGS_DIR, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_path = os.path.join(LOGS_DIR, f"game_{ts}_{self._game_id}.log")
        self._write_log(
            f"=== VÁN MỚI ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}) ===\n"
            f"Bàn cờ : {self.board_size}x{self.board_size} (win_len={self.win_len})\n"
            f"X      : {self.name_x}\n"
            f"O      : {self.name_o}\n"
            f"{'-'*50}"
        )

    def _write_log(self, text: str):
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(text + "\n")

    def _log_move(self, player: int, move: tuple[int, int], elapsed_ms: float | None = None, wrapper=None):
        step = len(self.board.move_history)
        sym = "X" if player == X else "O"
        if wrapper is None:
            self._write_log(f"#{step:>3} [{sym}] Human -> {move}")
            return
        s = wrapper.stats
        t_str = f"{elapsed_ms:.1f} ms" if elapsed_ms is not None else ""
        if wrapper.kind in ("minimax", "alphabeta"):
            detail = f"nodes={s.get('nodes', 0):,}"
        else:
            top_str = ", ".join(
                f"{r['move']}(N={r['N']},W/N={r['W/N']:.3f})"
                for r in s.get("top", [])
            )
            detail = f"top=[{top_str}]"
        self._write_log(f"#{step:>3} [{sym}] {move} | {t_str} | {detail}")

    def _log_result_if_over(self):
        if not self.board.is_terminal:
            return
        if self.board.winner == X:
            res = f"X THẮNG ({self.name_x})"
        elif self.board.winner == O:
            res = f"O THẮNG ({self.name_o})"
        else:
            res = "HÒA"
        self._write_log(f"{'-'*50}\nKẾT QUẢ: {res} | Tổng số nước: {len(self.board.move_history)}")

    def _build_ui(self):
        self.root.configure(bg=BG)
        self.root.title("Tic-Tac-Toe AI")

        panel = tk.Frame(self.root, bg=PANEL_BG, width=210)
        panel.pack(side="left", fill="y", padx=(10, 0), pady=10)
        panel.pack_propagate(False)

        tk.Label(panel, text="TIC-TAC-TOE", bg=PANEL_BG, fg=TEXT_COLOR,
                 font=("Consolas", 13, "bold")).pack(pady=(16, 2))
        tk.Label(panel, text="AI Project", bg=PANEL_BG, fg=DIM_COLOR,
                 font=("Consolas", 9)).pack()

        ttk.Separator(panel, orient="horizontal").pack(fill="x", pady=10, padx=10)

        tk.Label(panel, text="X (đi trước)", bg=PANEL_BG, fg=X_COLOR,
                 font=("Consolas", 10, "bold")).pack(anchor="w", padx=14)
        tk.Label(panel, text=self.name_x, bg=PANEL_BG, fg=TEXT_COLOR,
                 font=("Consolas", 8), wraplength=185, justify="left"
                 ).pack(anchor="w", padx=14, pady=(0, 6))

        tk.Label(panel, text="O (đi sau)", bg=PANEL_BG, fg=O_COLOR,
                 font=("Consolas", 10, "bold")).pack(anchor="w", padx=14)
        tk.Label(panel, text=self.name_o, bg=PANEL_BG, fg=TEXT_COLOR,
                 font=("Consolas", 8), wraplength=185, justify="left"
                 ).pack(anchor="w", padx=14, pady=(0, 6))

        ttk.Separator(panel, orient="horizontal").pack(fill="x", pady=10, padx=10)

        self.status_var = tk.StringVar()
        tk.Label(panel, textvariable=self.status_var, bg=PANEL_BG, fg=WIN_COLOR,
                 font=("Consolas", 10, "bold"), wraplength=185, justify="center"
                 ).pack(pady=2)

        self.turn_var = tk.StringVar()
        tk.Label(panel, textvariable=self.turn_var, bg=PANEL_BG, fg=TEXT_COLOR,
                 font=("Consolas", 9), wraplength=185, justify="center"
                 ).pack(pady=2)

        self.last_var = tk.StringVar()
        tk.Label(panel, textvariable=self.last_var, bg=PANEL_BG, fg=LAST_MOVE,
                 font=("Consolas", 9), wraplength=185
                 ).pack(pady=2)

        ttk.Separator(panel, orient="horizontal").pack(fill="x", pady=10, padx=10)

        self.stats_vars = {}
        for player, title, color in [(X, "X Stats", X_COLOR), (O, "O Stats", O_COLOR)]:
            tk.Label(panel, text=title, bg=PANEL_BG, fg=color,
                     font=("Consolas", 9, "bold")).pack(anchor="w", padx=14)
            box = tk.Frame(panel, bg=STATS_BG, bd=0)
            box.pack(fill="x", padx=10, pady=(2, 6))
            var = tk.StringVar(value="—")
            self.stats_vars[player] = var
            tk.Label(box, textvariable=var, bg=STATS_BG, fg=TEXT_COLOR,
                     font=("Consolas", 8), wraplength=185, justify="left",
                     anchor="nw", padx=6, pady=5
                     ).pack(fill="x")

        ttk.Separator(panel, orient="horizontal").pack(fill="x", pady=10, padx=10)

        bcfg = dict(bg=BTN_BG, fg=TEXT_COLOR, relief="flat", font=("Consolas", 10),
                    cursor="hand2", activebackground=BTN_ACTIVE, activeforeground=TEXT_COLOR)
        tk.Button(panel, text="↺  Ván mới",  command=self._new_game,  **bcfg).pack(fill="x", padx=14, pady=3, ipady=4)
        tk.Button(panel, text="⚙  Cài đặt", command=self._open_setup, **bcfg).pack(fill="x", padx=14, pady=3, ipady=4)
        tk.Button(panel, text="✕  Thoát",   command=self.root.quit,   **bcfg).pack(fill="x", padx=14, pady=3, ipady=4)

        cs = self.board_size * self.cell + 2 * MARGIN
        self.canvas = tk.Canvas(self.root, width=cs, height=cs,
                                bg=BOARD_BG, highlightthickness=0)
        self.canvas.pack(side="left", padx=10, pady=10)
        self.canvas.bind("<Button-1>", self._on_click)

    def _draw_board(self):
        self.canvas.delete("all")
        n = self.board_size
        cell = self.cell
        size = n * cell + 2 * MARGIN

        for i in range(n + 1):
            x = MARGIN + i * cell
            y = MARGIN + i * cell
            self.canvas.create_line(MARGIN, y, size - MARGIN, y, fill=LINE_COLOR)
            self.canvas.create_line(x, MARGIN, x, size - MARGIN, fill=LINE_COLOR)

        coord_color = "#a6adc8"
        for i in range(n):
            cx = MARGIN + i * cell + cell / 2
            cy = MARGIN + i * cell + cell / 2
            self.canvas.create_text(cx, MARGIN / 2, text=str(i), fill=coord_color, font=("Consolas", 9))
            self.canvas.create_text(MARGIN / 2, cy, text=str(i), fill=coord_color, font=("Consolas", 9))

        if self.last_move:
            r, c = self.last_move
            x0 = MARGIN + c * cell
            y0 = MARGIN + r * cell
            self.canvas.create_rectangle(x0, y0, x0 + cell, y0 + cell,
                                         fill=LAST_MOVE, outline="", stipple="gray25")

        fs = max(8, cell // 2 - 2)
        for r in range(n):
            for c in range(n):
                val = self.board.board[r, c]
                if val == 0:
                    continue
                cx = MARGIN + c * cell + cell / 2
                cy = MARGIN + r * cell + cell / 2
                color = X_COLOR if val == X else O_COLOR
                self.canvas.create_text(cx, cy, text="X" if val == X else "O",
                                        fill=color, font=("Consolas", fs, "bold"))

    def _update_status(self):
        if self.board.is_terminal:
            self.game_over = True
            if self.board.winner == X:
                self.status_var.set("🏆 X THẮNG!")
            elif self.board.winner == O:
                self.status_var.set("🏆 O THẮNG!")
            else:
                self.status_var.set("🤝 HÒA!")
            self.turn_var.set("")
            self.last_var.set(f"Nước cuối: {self.last_move}" if self.last_move else "")
        else:
            self.status_var.set("")
            p = "X" if self.board.current_player == X else "O"
            name = self.name_x if self.board.current_player == X else self.name_o
            self.turn_var.set(f"Lượt: {p} ({name})")
            self.last_var.set(f"Nước trước: {self.last_move}" if self.last_move else "")

    def _clear_stats(self, player=None):
        if player is None:
            for var in self.stats_vars.values():
                var.set("—")
        else:
            self.stats_vars[player].set("—")

    def _show_stats(self, player: int, wrapper: AgentWrapper):
        s = wrapper.stats
        if not s:
            self._clear_stats(player)
            return
        if wrapper.kind in ("minimax", "alphabeta"):
            txt = f"Nước chọn : {s.get('move')}\nNút duyệt : {s.get('nodes', 0):,}"
        else:
            lines = [f"Nước chọn : {s.get('move')}", f"{'Move':<10} {'N':>5}  {'W/N':>6}"]
            for row in s.get("top", []):
                lines.append(f"{str(row['move']):<10} {row['N']:>5}  {row['W/N']:>6.3f}")
            txt = "\n".join(lines)
        self.stats_vars[player].set(txt)

    def _on_click(self, event):
        if self.game_over or self.ai_thinking:
            return
        player = self.board.current_player
        agent = self.ai_x if player == X else self.ai_o
        if agent is not None:
            return
        c = (event.x - MARGIN) // self.cell
        r = (event.y - MARGIN) // self.cell
        if 0 <= r < self.board_size and 0 <= c < self.board_size:
            if self.board.make_move(r, c):
                self.last_move = (r, c)
                self.stats_vars[player].set(f"Human: {(r, c)}")
                self._log_move(player, (r, c))
                self._log_result_if_over()
                self._draw_board()
                self._update_status()
                if not self.game_over:
                    self._maybe_ai_move()

    def _maybe_ai_move(self):
        if self.game_over:
            return
        player = self.board.current_player
        wrapper = self.ai_x if player == X else self.ai_o
        if wrapper is None:
            return
        self.ai_thinking = True
        p = "X" if player == X else "O"
        self.turn_var.set(f"⏳ {p} đang suy nghĩ...")
        gid = self._game_id
        board_snap = self.board.clone()

        def run():
            t0 = time.perf_counter()
            move = wrapper.get_move(board_snap)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            self.root.after(0, lambda: self._apply_ai_move(player, move, wrapper, gid, elapsed_ms))

        threading.Thread(target=run, daemon=True).start()

    def _apply_ai_move(self, player, move, wrapper, gid, elapsed_ms):
        if gid != self._game_id or self.game_over:
            return
        self.board.make_move(*move)
        self.last_move = move
        self.ai_thinking = False
        self._log_move(player, move, elapsed_ms, wrapper)
        self._log_result_if_over()
        self._draw_board()
        self._update_status()
        self._show_stats(player, wrapper)
        if not self.game_over:
            self._maybe_ai_move()

    def _new_game(self):
        self._game_id += 1
        self.board = Board(self.board_size, self.win_len)
        self.last_move = None
        self.game_over = False
        self.ai_thinking = False
        self.status_var.set("")
        self._init_log()
        self._draw_board()
        self._update_status()
        self._clear_stats()
        self._maybe_ai_move()

    def _open_setup(self):
        self._game_id += 1
        for w in self.root.winfo_children():
            w.destroy()
        _show_setup(self.root)


# ── Xiangqi Game screen ───────────────────────────────────────────────────────

class XiangqiGameScreen:
    def __init__(self, root, ai_red, ai_black, name_red, name_black, max_plies=200, use_han=True):
        self.root        = root
        self.ai_red      = ai_red
        self.ai_black    = ai_black
        self.name_red    = name_red
        self.name_black  = name_black
        self.max_plies   = max_plies
        self.han_var     = tk.BooleanVar(value=use_han)

        self.board       = XiangqiBoard(max_plies=max_plies)
        self.flipped     = (ai_red is not None and ai_black is None)
        self.selected    = None
        self.targets     = []
        self.last_move   = None
        self.game_over   = False
        self.ai_thinking = False
        self._game_id    = 0

        self.cw, self.ch = 540, 600
        self._layout(self.cw, self.ch)
        self._build_ui()
        self._init_log()
        self._redraw()
        self._update_status()
        self._clear_stats()
        self._maybe_ai_move()

    # ── Log ───────────────────────────────────────────────────────────────────

    def _init_log(self):
        os.makedirs(LOGS_DIR, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_path = os.path.join(LOGS_DIR, f"xiangqi_{ts}_{self._game_id}.log")
        self._write_log(
            f"=== VÁN CỜ TƯỚNG MỚI ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}) ===\n"
            f"Max plies : {self.max_plies}\n"
            f"Đỏ (trước): {self.name_red}\n"
            f"Đen (sau) : {self.name_black}\n"
            f"{'-'*50}"
        )

    def _write_log(self, text: str):
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(text + "\n")

    def _log_move(self, player: int, move: tuple[int, int], elapsed_ms: float | None = None, wrapper=None):
        step = self.board.plies
        sym = "Đỏ" if player == RED_P else "Đen"
        mstr = move_to_str(move)
        if wrapper is None:
            self._write_log(f"#{step:>3} [{sym}] Human -> {mstr}")
            return
        s = wrapper.stats
        t_str = f"{elapsed_ms:.1f} ms" if elapsed_ms is not None else ""
        if wrapper.kind in ("minimax", "alphabeta"):
            detail = f"nodes={s.get('nodes', 0):,}"
        elif wrapper.kind == "xiangqi_engine":
            detail = f"depth={s.get('depth', 0)}, score={s.get('score', 0)}, nodes={s.get('nodes', 0):,}"
        else:
            top_str = ", ".join(
                f"{r['move']}(N={r['N']},W/N={r['W/N']:.3f})"
                for r in s.get("top", [])
            )
            detail = f"top=[{top_str}]"
        self._write_log(f"#{step:>3} [{sym}] {mstr} | {t_str} | {detail}")

    def _log_result_if_over(self):
        if not self.board.is_terminal:
            return
        if self.board.winner == RED_P:
            res = f"ĐỎ THẮNG ({self.name_red})"
        elif self.board.winner == BLACK_P:
            res = f"ĐEN THẮNG ({self.name_black})"
        else:
            res = "HÒA"
        self._write_log(f"{'-'*50}\nKẾT QUẢ: {res} | Tổng số nước: {self.board.plies}")

    # ── UI & Layout ──────────────────────────────────────────────────────────

    def _layout(self, w, h):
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

    def _build_ui(self):
        self.root.configure(bg=BG)
        self.root.title("Cờ Tướng AI (Xiangqi)")

        panel = tk.Frame(self.root, bg=PANEL_BG, width=220)
        panel.pack(side="left", fill="y", padx=(10, 0), pady=10)
        panel.pack_propagate(False)

        tk.Label(panel, text="CỜ TƯỚNG AI", bg=PANEL_BG, fg=XQ_GOLD,
                 font=("Consolas", 13, "bold")).pack(pady=(14, 2))
        tk.Label(panel, text="Xiangqi Module", bg=PANEL_BG, fg=DIM_COLOR,
                 font=("Consolas", 9)).pack()

        ttk.Separator(panel, orient="horizontal").pack(fill="x", pady=8, padx=10)

        tk.Label(panel, text="Đỏ (đi trước)", bg=PANEL_BG, fg=X_COLOR,
                 font=("Consolas", 10, "bold")).pack(anchor="w", padx=14)
        tk.Label(panel, text=self.name_red, bg=PANEL_BG, fg=TEXT_COLOR,
                 font=("Consolas", 8), wraplength=192, justify="left"
                 ).pack(anchor="w", padx=14, pady=(0, 5))

        tk.Label(panel, text="Đen (đi sau)", bg=PANEL_BG, fg=O_COLOR,
                 font=("Consolas", 10, "bold")).pack(anchor="w", padx=14)
        tk.Label(panel, text=self.name_black, bg=PANEL_BG, fg=TEXT_COLOR,
                 font=("Consolas", 8), wraplength=192, justify="left"
                 ).pack(anchor="w", padx=14, pady=(0, 5))

        ttk.Separator(panel, orient="horizontal").pack(fill="x", pady=8, padx=10)

        self.status_var = tk.StringVar()
        tk.Label(panel, textvariable=self.status_var, bg=PANEL_BG, fg=WIN_COLOR,
                 font=("Consolas", 10, "bold"), wraplength=192, justify="center"
                 ).pack(pady=2)

        self.turn_var = tk.StringVar()
        tk.Label(panel, textvariable=self.turn_var, bg=PANEL_BG, fg=TEXT_COLOR,
                 font=("Consolas", 9), wraplength=192, justify="center"
                 ).pack(pady=2)

        self.last_var = tk.StringVar()
        tk.Label(panel, textvariable=self.last_var, bg=PANEL_BG, fg=LAST_MOVE,
                 font=("Consolas", 9), wraplength=192
                 ).pack(pady=2)

        ttk.Separator(panel, orient="horizontal").pack(fill="x", pady=8, padx=10)

        self.stats_vars = {}
        for player, title, color in [(RED_P, "Đỏ Stats", X_COLOR), (BLACK_P, "Đen Stats", O_COLOR)]:
            tk.Label(panel, text=title, bg=PANEL_BG, fg=color,
                     font=("Consolas", 9, "bold")).pack(anchor="w", padx=14)
            box = tk.Frame(panel, bg=STATS_BG, bd=0)
            box.pack(fill="x", padx=10, pady=(2, 5))
            var = tk.StringVar(value="—")
            self.stats_vars[player] = var
            tk.Label(box, textvariable=var, bg=STATS_BG, fg=TEXT_COLOR,
                     font=("Consolas", 8), wraplength=192, justify="left",
                     anchor="nw", padx=6, pady=4
                     ).pack(fill="x")

        ttk.Separator(panel, orient="horizontal").pack(fill="x", pady=8, padx=10)

        bcfg = dict(bg=BTN_BG, fg=TEXT_COLOR, relief="flat", font=("Consolas", 9),
                    cursor="hand2", activebackground=BTN_ACTIVE, activeforeground=TEXT_COLOR)
        tk.Button(panel, text="↺  Ván mới",  command=self._new_game,  **bcfg).pack(fill="x", padx=14, pady=2, ipady=3)
        tk.Button(panel, text="↶  Đi lại",   command=self._undo,      **bcfg).pack(fill="x", padx=14, pady=2, ipady=3)
        tk.Checkbutton(
            panel, text="Chữ Hán", variable=self.han_var, command=self._redraw,
            bg=BTN_BG, fg=TEXT_COLOR, selectcolor=BOARD_BG, activebackground=BTN_ACTIVE,
            activeforeground=TEXT_COLOR, indicatoron=0, relief="flat",
            font=("Consolas", 9), cursor="hand2",
        ).pack(fill="x", padx=14, pady=2, ipady=3)
        tk.Button(panel, text="⚙  Cài đặt", command=self._open_setup, **bcfg).pack(fill="x", padx=14, pady=2, ipady=3)
        tk.Button(panel, text="✕  Thoát",   command=self.root.quit,   **bcfg).pack(fill="x", padx=14, pady=2, ipady=3)

        self.canvas = tk.Canvas(self.root, width=self.cw, height=self.ch,
                                bg=BG, highlightthickness=0)
        self.canvas.pack(side="left", padx=10, pady=10)
        self.canvas.bind("<Button-1>", self._on_click)

    # ── Coordinate helpers & Drawing ─────────────────────────────────────────

    def _to_xy(self, sq: int):
        r, c = divmod(sq, 9)
        if self.flipped:
            r, c = 9 - r, 8 - c
        return self.gx + c * self.cell, self.gy + r * self.cell

    def _from_xy(self, x: float, y: float):
        c, r = round((x - self.gx) / self.cell), round((y - self.gy) / self.cell)
        if not (0 <= r < 10 and 0 <= c < 9):
            return None
        if self.flipped:
            r, c = 9 - r, 8 - c
        return r * 9 + c

    def _draw_mark(self, r: int, c: int):
        cv, cell = self.canvas, self.cell
        x, y = self.gx + c * cell, self.gy + r * cell
        g, ln = cell * 0.09, cell * 0.17
        for sx in (-1, 1):
            if (c == 0 and sx == -1) or (c == 8 and sx == 1):
                continue
            for sy in (-1, 1):
                cv.create_line(
                    x + sx * g, y + sy * (g + ln), x + sx * g, y + sy * g,
                    x + sx * (g + ln), y + sy * g, fill=XQ_LINE, width=self.lw,
                )

    def _redraw(self):
        cv = self.canvas
        cv.delete("all")
        cell, gx, gy, lw, pr = self.cell, self.gx, self.gy, self.lw, self.pr
        pad = cell * 0.6
        fx0, fy0 = self.fx0, self.fy0
        fx1, fy1 = fx0 + 8 * cell + 2 * pad, fy0 + 9 * cell + 2 * pad
        ins = cell * 0.12

        cv.create_rectangle(fx0, fy0, fx1, fy1, fill="#b07a42", outline="#4a2f14", width=3)
        cv.create_rectangle(fx0 + ins, fy0 + ins, fx1 - ins, fy1 - ins,
                            fill="#efd7a5", outline="#4a2f14", width=1)
        cv.create_rectangle(gx, gy + 4 * cell, gx + 8 * cell, gy + 5 * cell,
                            fill="#e6cb92", outline="")

        for r in range(10):
            cv.create_line(gx, gy + r * cell, gx + 8 * cell, gy + r * cell, fill=XQ_LINE, width=lw)
        for c in range(9):
            x = gx + c * cell
            if c in (0, 8):
                cv.create_line(x, gy, x, gy + 9 * cell, fill=XQ_LINE, width=lw)
            else:
                cv.create_line(x, gy, x, gy + 4 * cell, fill=XQ_LINE, width=lw)
                cv.create_line(x, gy + 5 * cell, x, gy + 9 * cell, fill=XQ_LINE, width=lw)
        cv.create_rectangle(gx, gy, gx + 8 * cell, gy + 9 * cell, outline=XQ_LINE, width=lw * 2)

        for top in (0, 7):
            cv.create_line(gx + 3 * cell, gy + top * cell, gx + 5 * cell, gy + (top + 2) * cell,
                           fill=XQ_LINE, width=lw)
            cv.create_line(gx + 5 * cell, gy + top * cell, gx + 3 * cell, gy + (top + 2) * cell,
                           fill=XQ_LINE, width=lw)
        for r, c in CANNON_POINTS + PAWN_POINTS:
            self._draw_mark(r, c)

        rf = ("Arial", -int(cell * 0.34), "bold")
        cv.create_text(gx + 2 * cell, gy + 4.5 * cell, text="SỞ  HÀ", fill="#8a6a3b", font=rf)
        cv.create_text(gx + 6 * cell, gy + 4.5 * cell, text="HÁN  GIỚI", fill="#8a6a3b", font=rf)

        if self.last_move:
            x, y = self._to_xy(self.last_move[0])
            rr = cell * 0.2
            cv.create_oval(x - rr, y - rr, x + rr, y + rr, outline=XQ_GOLD, width=lw * 2)
            x, y = self._to_xy(self.last_move[1])
            rr = pr + cell * 0.09
            cv.create_oval(x - rr, y - rr, x + rr, y + rr, fill=XQ_GOLD, outline="")

        if self.board.in_check:
            x, y = self._to_xy(self.board.pos.king[self.board.pos.side])
            rr = pr + cell * 0.11
            cv.create_oval(x - rr, y - rr, x + rr, y + rr, fill="#e74c3c", outline="")

        if self.selected is not None:
            x, y = self._to_xy(self.selected)
            rr = pr + cell * 0.11
            cv.create_oval(x - rr, y - rr, x + rr, y + rr, fill="#2e86de", outline="")

        off = cell * 0.035
        ir = pr * 0.84
        for sq, p in enumerate(self.board.pos.board):
            if p == ".":
                continue
            x, y = self._to_xy(sq)
            color = XQ_RED_PIECE if p.isupper() else XQ_BLACK_PIECE
            cv.create_oval(x - pr + off, y - pr + off * 1.6, x + pr + off, y + pr + off * 1.6,
                           fill="#8d6a3a", outline="")
            cv.create_oval(x - pr, y - pr, x + pr, y + pr,
                           fill="#e0bb7c", outline="#5a3a1b", width=lw)
            cv.create_oval(x - ir, y - ir, x + ir, y + ir,
                           fill="#faefd0", outline=color, width=max(2, lw))
            if self.han_var.get():
                cv.create_text(x, y, text=HAN[p], fill=color,
                               font=(HAN_FONT, -int(cell * 0.5), "bold"))
            else:
                cv.create_text(x, y, text=p.upper(), fill=color,
                               font=("Arial", -int(cell * 0.46), "bold"))

        for sq in self.targets:
            x, y = self._to_xy(sq)
            if self.board.pos.board[sq] == ".":
                rr = cell * 0.14
                cv.create_oval(x - rr, y - rr, x + rr, y + rr,
                               fill="#2ecc71", outline="#1b7a43", width=lw)
            else:
                rr = pr + cell * 0.07
                cv.create_oval(x - rr, y - rr, x + rr, y + rr,
                               outline="#e74c3c", width=lw * 3)

    # ── Status & Stats ───────────────────────────────────────────────────────

    def _update_status(self):
        if self.board.is_terminal:
            self.game_over = True
            if self.board.winner == RED_P:
                self.status_var.set("🏆 ĐỎ THẮNG!")
            elif self.board.winner == BLACK_P:
                self.status_var.set("🏆 ĐEN THẮNG!")
            else:
                self.status_var.set("🤝 HÒA!")
            self.turn_var.set(f"Tổng số nước: {self.board.plies}")
            self.last_var.set(f"Nước cuối: {move_to_str(self.last_move)}" if self.last_move else "")
        else:
            if self.board.in_check:
                self.status_var.set("🔥 CHIẾU TƯỚNG!")
            else:
                self.status_var.set("")
            p = "Đỏ" if self.board.current_player == RED_P else "Đen"
            name = self.name_red if self.board.current_player == RED_P else self.name_black
            self.turn_var.set(f"Lượt: {p} ({name}) · #{self.board.plies + 1}")
            self.last_var.set(f"Nước trước: {move_to_str(self.last_move)}" if self.last_move else "")

    def _clear_stats(self, player=None):
        if player is None:
            for var in self.stats_vars.values():
                var.set("—")
        else:
            self.stats_vars[player].set("—")

    def _show_stats(self, player: int, wrapper: AgentWrapper):
        s = wrapper.stats
        if not s:
            self._clear_stats(player)
            return
        if wrapper.kind in ("minimax", "alphabeta"):
            txt = f"Nước chọn : {s.get('move')}\nNút duyệt : {s.get('nodes', 0):,}"
        elif wrapper.kind == "xiangqi_engine":
            txt = (
                f"Nước chọn : {s.get('move')}\n"
                f"Sâu {s.get('depth', 0)} · {s.get('seconds', 0.0):.2f}s\n"
                f"Điểm : {s.get('score', 0):+} · {s.get('nodes', 0):,}n"
            )
        else:
            lines = [f"Nước chọn : {s.get('move')}", f"{'Move':<7} {'N':>5}  {'W/N':>6}"]
            for row in s.get("top", []):
                lines.append(f"{str(row['move']):<7} {row['N']:>5}  {row['W/N']:>6.3f}")
            txt = "\n".join(lines)
        self.stats_vars[player].set(txt)

    # ── Click & AI ───────────────────────────────────────────────────────────

    def _on_click(self, ev):
        if self.game_over or self.ai_thinking:
            return
        player = self.board.current_player
        agent = self.ai_red if player == RED_P else self.ai_black
        if agent is not None:
            return

        sq = self._from_xy(ev.x, ev.y)
        if sq is None:
            return
        piece = self.board.pos.board[sq]

        if self.selected is not None and sq in self.targets:
            move = (self.selected, sq)
            self.selected, self.targets = None, []
            if self.board.make_move(*move):
                self.last_move = move
                self.stats_vars[player].set(f"Human: {move_to_str(move)}")
                self._log_move(player, move)
                self._log_result_if_over()
                self._redraw()
                self._update_status()
                if not self.game_over:
                    self._maybe_ai_move()
            return

        is_mine = (piece != ".") and (piece.isupper() == (player == RED_P))
        if is_mine:
            self.selected = sq
            self.targets = [m[1] for m in self.board.get_legal_moves() if m[0] == sq]
        else:
            self.selected, self.targets = None, []
        self._redraw()

    def _maybe_ai_move(self):
        if self.game_over:
            return
        player = self.board.current_player
        wrapper = self.ai_red if player == RED_P else self.ai_black
        if wrapper is None:
            return
        self.ai_thinking = True
        p = "Đỏ" if player == RED_P else "Đen"
        self.turn_var.set(f"⏳ {p} đang suy nghĩ...")
        gid = self._game_id
        board_snap = self.board.clone()

        def run():
            t0 = time.perf_counter()
            move = wrapper.get_move(board_snap)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            self.root.after(0, lambda: self._apply_ai_move(player, move, wrapper, gid, elapsed_ms))

        threading.Thread(target=run, daemon=True).start()

    def _apply_ai_move(self, player, move, wrapper, gid, elapsed_ms):
        if gid != self._game_id or self.game_over:
            return
        self.board.make_move(*move)
        self.last_move = move
        self.selected, self.targets = None, []
        self.ai_thinking = False
        self._log_move(player, move, elapsed_ms, wrapper)
        self._log_result_if_over()
        self._redraw()
        self._update_status()
        self._show_stats(player, wrapper)
        if not self.game_over:
            self._maybe_ai_move()

    # ── Điều hướng ───────────────────────────────────────────────────────────

    def _undo(self):
        if self.ai_thinking:
            return
        # Chỉ cho undo về lượt Human (nếu có Human) hoặc lùi 1 nước (nếu Human vs Human)
        if self.ai_red is not None and self.ai_black is not None:
            return
        undone = 0
        while self.board.pos.stack:
            self.board.undo_move()
            undone += 1
            cur_ai = self.ai_red if self.board.current_player == RED_P else self.ai_black
            if cur_ai is None:
                break
        if undone:
            self.game_over = False
            self.selected, self.targets = None, []
            self.last_move = self.board.move_history[-1] if self.board.move_history else None
            self._redraw()
            self._update_status()
            cur_ai = self.ai_red if self.board.current_player == RED_P else self.ai_black
            if cur_ai is not None:
                self._maybe_ai_move()

    def _new_game(self):
        self._game_id += 1
        self.board = XiangqiBoard(max_plies=self.max_plies)
        self.selected, self.targets = None, []
        self.last_move = None
        self.game_over = False
        self.ai_thinking = False
        self.status_var.set("")
        self._init_log()
        self._redraw()
        self._update_status()
        self._clear_stats()
        self._maybe_ai_move()

    def _open_setup(self):
        self._game_id += 1
        for w in self.root.winfo_children():
            w.destroy()
        _show_setup(self.root)


# ── Entry point ───────────────────────────────────────────────────────────────

def _show_setup(root):
    def on_start(mode, ax, ao, nx, no, cfg):
        for w in root.winfo_children():
            w.destroy()
        if mode == "ttt":
            GameScreen(root, ax, ao, nx, no, cfg["size"], cfg["win_len"])
        else:
            XiangqiGameScreen(root, ax, ao, nx, no, cfg["max_plies"], cfg["use_han"])

    root.withdraw()
    setup = SetupScreen(root, on_start=lambda *a: [root.deiconify(), on_start(*a)])
    setup.protocol("WM_DELETE_WINDOW", root.quit)


def main():
    root = tk.Tk()
    root.configure(bg=BG)
    root.resizable(False, False)
    _show_setup(root)
    root.mainloop()


if __name__ == "__main__":
    main()
