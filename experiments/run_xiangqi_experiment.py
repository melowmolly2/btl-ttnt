"""
run_xiangqi_experiment.py
Thực nghiệm Cờ tướng (bonus):
  1) Số nút duyệt: Minimax vs Alpha-Beta (src/) vs Engine AI (Move Ordering + TT) ở khai cuộc.
  2) MCTS (c ∈ {0.5, 1.0, 1.4, 2.0}, iterations ∈ {50, 100, 200}) với Heuristic Rollout vs Random.
  3) So sánh Rollout & Cải tiến (Random Rollout vs Heuristic Rollout vs Heuristic + Progressive Bias).
  4) Đối đầu trực tiếp: MCTS (Heuristic + PB, 100 iters) vs MCTS (Random, 100 iters),
     MCTS (Heuristic + PB, 100 iters) vs Alpha-Beta (d=2), và Engine AI (d=3) vs Alpha-Beta (d=2).

Mỗi cấu hình đổi lượt đi trước luân phiên (Đỏ ở ván chẵn, Đen ở ván lẻ).
Chạy song song bằng ProcessPoolExecutor.
"""
import json
import math
import os
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, ROOT)

from src.mcts.mcts import MCTSAgent
from src.minimax.alpha_beta import AlphaBetaAgent
from src.minimax.minimax import MinimaxAgent
from src.utils.visualize import plot_nodes_comparison, plot_xiangqi_mcts_summary
from src.xiangqi.board import (
    RED_P,
    XiangqiBoard,
    XiangqiEngineAgent,
    material_eval,
    random_agent,
)
from src.xiangqi.rollout import xiangqi_heuristic_rollout, xiangqi_random_rollout

MAX_PLIES = 200
RESULTS_DIR = os.path.join(HERE, "results")


def _save_json(out: dict, quick: bool):
    if quick:
        return
    json_path = os.path.join(RESULTS_DIR, "xiangqi_experiments.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)


def count_nodes(depths=(1, 2, 3)):
    out = {"minimax": {}, "alpha_beta": {}, "engine_ai": {}}
    for d in depths:
        mm = MinimaxAgent(max_depth=d, eval_fn=material_eval)
        ab = AlphaBetaAgent(max_depth=d, eval_fn=material_eval)
        eng = XiangqiEngineAgent(max_depth=d, time_limit=30.0)
        mm.get_move(XiangqiBoard())
        ab.get_move(XiangqiBoard())
        eng.get_move(XiangqiBoard())
        out["minimax"][d] = mm.nodes_visited
        out["alpha_beta"][d] = ab.nodes_visited
        out["engine_ai"][d] = eng.nodes_visited
        red_ab = (1 - ab.nodes_visited / mm.nodes_visited) * 100
        red_eng = (1 - eng.nodes_visited / mm.nodes_visited) * 100
        print(
            f"  depth {d}: Minimax={mm.nodes_visited:>6} | "
            f"Alpha-Beta={ab.nodes_visited:>6} (-{red_ab:4.1f}%) | "
            f"Engine AI={eng.nodes_visited:>5} (-{red_eng:4.1f}%)",
            flush=True,
        )
    return out


def _build_agent(spec: dict):
    kind = spec["kind"]
    if kind == "random":
        return random_agent
    if kind == "ab":
        ag = AlphaBetaAgent(max_depth=spec["depth"], eval_fn=material_eval)
        return lambda b: ag.get_move(b)
    if kind == "engine":
        ag = XiangqiEngineAgent(max_depth=spec["depth"], time_limit=spec.get("time_limit", 5.0))
        return lambda b: ag.get_move(b)
    if kind == "mcts":
        rollout = (
            xiangqi_heuristic_rollout
            if spec.get("rollout", "heuristic") == "heuristic"
            else xiangqi_random_rollout
        )
        ag = MCTSAgent(
            iterations=spec["iters"],
            c=spec["c"],
            rollout_fn=rollout,
            uct_variant=spec.get("variant", "standard"),
        )
        return lambda b: ag.get_move(b)
    raise ValueError(f"Unknown agent spec: {spec}")


def _play_pair_game(args):
    idx, spec_a, spec_b, max_plies, seed = args
    random.seed(seed)
    agent_a = _build_agent(spec_a)
    agent_b = _build_agent(spec_b)
    board = XiangqiBoard(max_plies=max_plies)
    a_side = RED_P if idx % 2 == 0 else -RED_P
    times_a = []
    while not board.is_terminal:
        if board.current_player == a_side:
            t0 = time.perf_counter()
            mv = agent_a(board)
            times_a.append((time.perf_counter() - t0) * 1000.0)
        else:
            mv = agent_b(board)
        board.make_move(*mv)

    if board.winner == a_side:
        out = 1
    elif board.is_draw:
        out = 0
    else:
        out = -1
    avg_ms = sum(times_a) / len(times_a) if times_a else 0.0
    return out, avg_ms, board.plies


def run_match(executor, spec_a: dict, spec_b: dict, n_games: int, max_plies: int = MAX_PLIES, base_seed: int = 101):
    tasks = [(i, spec_a, spec_b, max_plies, base_seed + i) for i in range(n_games)]
    res = list(executor.map(_play_pair_game, tasks))
    w = sum(1 for o, _, _ in res if o == 1)
    d = sum(1 for o, _, _ in res if o == 0)
    l = sum(1 for o, _, _ in res if o == -1)
    return {
        "wins": w,
        "draws": d,
        "losses": l,
        "games": n_games,
        "winrate": round(w / n_games * 100.0, 1),
        "non_loss_rate": round((w + d) / n_games * 100.0, 1),
        "avg_move_ms": round(sum(t for _, t, _ in res) / n_games, 1),
        "avg_plies": round(sum(p for _, _, p in res) / n_games, 1),
    }


def run(quick: bool = False, reuse_ablation: bool = False):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    workers = min(10, max(1, (os.cpu_count() or 4) - 2))
    n_c = 6 if quick else 50
    n_ab = 6 if quick else 50
    n_h2h = 6 if quick else 50

    json_path = os.path.join(RESULTS_DIR, "xiangqi_experiments.json")
    existing = {}
    if reuse_ablation and not quick and os.path.exists(json_path):
        with open(json_path, "r", encoding="utf-8") as f:
            existing = json.load(f)

    if reuse_ablation and "nodes" in existing:
        print("=== 1) Tái sử dụng kết quả số nút duyệt đã có ===", flush=True)
        nodes = existing["nodes"]
    else:
        print("=== 1) Số nút duyệt: Minimax vs Alpha-Beta vs Engine AI (khai cuộc Cờ tướng) ===", flush=True)
        nodes = count_nodes()

    c_values = [1.0] if quick else [0.5, 1.0, 1.4, 2.0]
    iter_list = [50, 100] if quick else [50, 100, 200]

    out = {
        "nodes": nodes,
        "mcts_c_vs_iters": {},
        "rollout_ablation": existing.get("rollout_ablation", {}) if reuse_ablation else {},
        "head_to_head": {},
    }
    _save_json(out, quick)

    with ProcessPoolExecutor(max_workers=workers) as ex:
        print(f"\n=== 2) MCTS (Heuristic Rollout) vs Random ({n_c} ván/cấu hình) ===", flush=True)
        c_plot_data = {}
        for c in c_values:
            c_key = str(c)
            out["mcts_c_vs_iters"][c_key] = {}
            c_plot_data[c] = {}
            for iters in iter_list:
                r = run_match(
                    ex,
                    {"kind": "mcts", "iters": iters, "c": c, "rollout": "heuristic", "variant": "standard"},
                    {"kind": "random"},
                    n_c,
                )
                out["mcts_c_vs_iters"][c_key][str(iters)] = r
                c_plot_data[c][iters] = r["winrate"]
                print(
                    f"  c={c:<4} iters={iters:<4}: W={r['wins']:>2} D={r['draws']:>2} L={r['losses']:>2} "
                    f"| Win={r['winrate']:>5.1f}% | {r['avg_move_ms']} ms/nước | {r['avg_plies']} plies",
                    flush=True,
                )
        _save_json(out, quick)

        if reuse_ablation and len(out["rollout_ablation"]) == 3 and all(v.get("games") == n_ab for v in out["rollout_ablation"].values()):
            print(f"\n=== 3) Tái sử dụng kết quả Rollout & Progressive Bias ({n_ab} ván) ===", flush=True)
            ablation_plot = {k: out["rollout_ablation"][k]["winrate"] for k in ("random", "heuristic", "heuristic_pb")}
        else:
            print(f"\n=== 3) So sánh Rollout & Progressive Bias (iters=100, c=1.414, vs Random, {n_ab} ván) ===", flush=True)
            ablation_specs = [
                ("random",       {"kind": "mcts", "iters": 100, "c": math.sqrt(2), "rollout": "random",    "variant": "standard"}),
                ("heuristic",    {"kind": "mcts", "iters": 100, "c": math.sqrt(2), "rollout": "heuristic", "variant": "standard"}),
                ("heuristic_pb", {"kind": "mcts", "iters": 100, "c": math.sqrt(2), "rollout": "heuristic", "variant": "progressive_bias"}),
            ]
            ablation_plot = {}
            for label, spec in ablation_specs:
                r = run_match(ex, spec, {"kind": "random"}, n_ab)
                out["rollout_ablation"][label] = r
                ablation_plot[label] = r["winrate"]
                print(
                    f"  {label:<14}: W={r['wins']:>2} D={r['draws']:>2} L={r['losses']:>2} "
                    f"| Win={r['winrate']:>5.1f}% | {r['avg_move_ms']} ms/nước | {r['avg_plies']} plies",
                    flush=True,
                )
            _save_json(out, quick)

        print(f"\n=== 4) Đối đầu trực tiếp ({n_h2h} ván/cặp) ===", flush=True)
        h2h_pairs = [
            (
                "mcts_heur_pb_100_vs_mcts_rand_100",
                {"kind": "mcts", "iters": 100, "c": 1.0, "rollout": "heuristic", "variant": "progressive_bias"},
                {"kind": "mcts", "iters": 100, "c": 1.0, "rollout": "random", "variant": "standard"},
            ),
            (
                "mcts_pb_100_vs_ab_d2",
                {"kind": "mcts", "iters": 100, "c": 1.0, "rollout": "heuristic", "variant": "progressive_bias"},
                {"kind": "ab", "depth": 2},
            ),
            (
                "engine_d3_vs_ab_d2",
                {"kind": "engine", "depth": 3, "time_limit": 5.0},
                {"kind": "ab", "depth": 2},
            ),
        ]
        for label, sa, sb in h2h_pairs:
            r = run_match(ex, sa, sb, n_h2h)
            out["head_to_head"][label] = r
            print(
                f"  {label:<32}: W={r['wins']:>2} D={r['draws']:>2} L={r['losses']:>2} "
                f"| Win={r['winrate']:>5.1f}% | {r['avg_move_ms']} ms/nước | {r['avg_plies']} plies",
                flush=True,
            )
        _save_json(out, quick)

    if not quick:
        json_path = os.path.join(RESULTS_DIR, "xiangqi_experiments.json")
        print(f"\nĐã lưu JSON: {json_path}", flush=True)

        plot_nodes_comparison(
            nodes["minimax"],
            nodes["alpha_beta"],
            save=True,
            filename="nodes_minimax_vs_ab_xiangqi.png",
            title_suffix="Xiangqi Opening",
        )
        plot_xiangqi_mcts_summary(
            c_plot_data,
            ablation_plot,
            save=True,
            filename="xiangqi_mcts_comparison.png",
        )


if __name__ == "__main__":
    run(quick="--quick" in sys.argv, reuse_ablation="--reuse-ablation" in sys.argv)
