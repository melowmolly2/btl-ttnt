import random
import time
from collections import namedtuple

ROWS, COLS = 10, 9
RED, BLACK = 0, 1
START_FEN = "rnbakabnr/9/1c5c1/p1p1p1p1p/9/9/P1P1P1P1P/1C5C1/9/RNBAKABNR w"

INF = 10 ** 9
MATE = 100000
MATE_BOUND = MATE - 200
MAX_PLY = 96

MATERIAL = {"K": 0, "A": 200, "B": 200, "N": 400, "R": 900, "C": 450, "P": 100}


def _bonus(t, r, c):
    center = 4 - abs(c - 4)
    adv = 9 - r
    if t == "P":
        if r <= 4:
            return 80 + center * 5 + (4 - r) * 3
        return center
    if t == "N":
        return center * 7 + adv * 2 - (10 if c in (0, 8) else 0)
    if t == "R":
        return center * 2 + adv * 2
    if t == "C":
        return center * 6 + adv
    return 0


VAL = {}
for _p in "KABNRCPkabnrcp":
    _t, _red = _p.upper(), _p.isupper()
    _tab = []
    for _s in range(90):
        _r, _c = divmod(_s, 9)
        _v = MATERIAL[_t] + _bonus(_t, _r if _red else 9 - _r, _c)
        _tab.append(_v if _red else -_v)
    VAL[_p] = _tab

_rng = random.Random(2024)
ZOBRIST = {p: [_rng.getrandbits(64) for _ in range(90)] for p in "KABNRCPkabnrcp"}
ZOBRIST_SIDE = _rng.getrandbits(64)


def _on(r, c):
    return 0 <= r < ROWS and 0 <= c < COLS


def _palace(r, c, red):
    return 3 <= c <= 5 and ((7 <= r <= 9) if red else (0 <= r <= 2))


KING_MOVES = [[[] for _ in range(90)] for _ in range(2)]
ADVISOR_MOVES = [[[] for _ in range(90)] for _ in range(2)]
ELEPHANT_MOVES = [[[] for _ in range(90)] for _ in range(2)]
PAWN_MOVES = [[[] for _ in range(90)] for _ in range(2)]
PAWN_ATTACK = [[[] for _ in range(90)] for _ in range(2)]
HORSE_MOVES = [[] for _ in range(90)]
HORSE_ATTACK = [[] for _ in range(90)]
RAYS = [[] for _ in range(90)]

_ORTHO = ((-1, 0), (1, 0), (0, -1), (0, 1))
_DIAG = ((-1, -1), (-1, 1), (1, -1), (1, 1))
_HORSE = ((-2, -1, -1, 0), (-2, 1, -1, 0), (2, -1, 1, 0), (2, 1, 1, 0),
          (-1, -2, 0, -1), (1, -2, 0, -1), (-1, 2, 0, 1), (1, 2, 0, 1))

for _r in range(ROWS):
    for _c in range(COLS):
        _s = _r * 9 + _c
        for _side in (RED, BLACK):
            _red = _side == RED
            for dr, dc in _ORTHO:
                if _palace(_r + dr, _c + dc, _red):
                    KING_MOVES[_side][_s].append((_r + dr) * 9 + _c + dc)
            for dr, dc in _DIAG:
                if _palace(_r + dr, _c + dc, _red):
                    ADVISOR_MOVES[_side][_s].append((_r + dr) * 9 + _c + dc)
                nr, nc = _r + 2 * dr, _c + 2 * dc
                if _on(nr, nc) and ((nr >= 5) if _red else (nr <= 4)):
                    ELEPHANT_MOVES[_side][_s].append((nr * 9 + nc, (_r + dr) * 9 + _c + dc))
            fwd = -1 if _red else 1
            if _on(_r + fwd, _c):
                PAWN_MOVES[_side][_s].append((_r + fwd) * 9 + _c)
            crossed = (_r <= 4) if _red else (_r >= 5)
            if crossed:
                for dc in (-1, 1):
                    if _on(_r, _c + dc):
                        PAWN_MOVES[_side][_s].append(_r * 9 + _c + dc)
        if _on(_r - 1, _c):
            PAWN_ATTACK[RED][_s].append((_r - 1) * 9 + _c)
        if _r >= 5:
            for dc in (-1, 1):
                if _on(_r, _c + dc):
                    PAWN_ATTACK[RED][_s].append(_r * 9 + _c + dc)
        if _on(_r + 1, _c):
            PAWN_ATTACK[BLACK][_s].append((_r + 1) * 9 + _c)
        if _r <= 4:
            for dc in (-1, 1):
                if _on(_r, _c + dc):
                    PAWN_ATTACK[BLACK][_s].append(_r * 9 + _c + dc)
        for dr, dc, lr, lc in _HORSE:
            if _on(_r + dr, _c + dc):
                HORSE_MOVES[_s].append(((_r + dr) * 9 + _c + dc, (_r + lr) * 9 + _c + lc))
            hr, hc = _r - dr, _c - dc
            if _on(hr, hc):
                HORSE_ATTACK[_s].append((hr * 9 + hc, (hr + lr) * 9 + hc + lc))
        for dr, dc in _ORTHO:
            ray, nr, nc = [], _r + dr, _c + dc
            while _on(nr, nc):
                ray.append(nr * 9 + nc)
                nr, nc = nr + dr, nc + dc
            RAYS[_s].append(ray)

_STEP_TABLE = {"K": KING_MOVES, "A": ADVISOR_MOVES, "P": PAWN_MOVES}


def move_to_str(move):
    (r1, c1), (r2, c2) = divmod(move[0], 9), divmod(move[1], 9)
    return "%s%d%s%d" % ("abcdefghi"[c1], 9 - r1, "abcdefghi"[c2], 9 - r2)


def str_to_move(text):
    t = text.strip().lower()
    if len(t) != 4 or t[0] not in "abcdefghi" or t[2] not in "abcdefghi" \
            or not t[1].isdigit() or not t[3].isdigit():
        raise ValueError("Nước đi phải có dạng như h2e2")
    c1, r1, c2, r2 = "abcdefghi".index(t[0]), 9 - int(t[1]), "abcdefghi".index(t[2]), 9 - int(t[3])
    return (r1 * 9 + c1, r2 * 9 + c2)


class Position:
    def __init__(self, fen=START_FEN):
        parts = fen.split()
        self.board = []
        for row in parts[0].split("/"):
            for ch in row:
                if ch.isdigit():
                    self.board += ["."] * int(ch)
                else:
                    self.board.append(ch)
        assert len(self.board) == 90, "FEN không hợp lệ"
        self.side = BLACK if len(parts) > 1 and parts[1] == "b" else RED
        self.king = [-1, -1]
        self.score = 0
        self.hash = ZOBRIST_SIDE if self.side == BLACK else 0
        for s, p in enumerate(self.board):
            if p == ".":
                continue
            if p == "K":
                self.king[RED] = s
            elif p == "k":
                self.king[BLACK] = s
            self.score += VAL[p][s]
            self.hash ^= ZOBRIST[p][s]
        self.stack = []
        self.rep = {self.hash: 1}

    def copy(self):
        p = Position.__new__(Position)
        p.board = self.board[:]
        p.side = self.side
        p.king = self.king[:]
        p.score = self.score
        p.hash = self.hash
        p.stack = []
        p.rep = dict(self.rep)
        return p

    def to_fen(self):
        rows = []
        for r in range(ROWS):
            row, empty = "", 0
            for c in range(COLS):
                p = self.board[r * 9 + c]
                if p == ".":
                    empty += 1
                else:
                    row += (str(empty) if empty else "") + p
                    empty = 0
            rows.append(row + (str(empty) if empty else ""))
        return "/".join(rows) + (" w" if self.side == RED else " b")

    def __str__(self):
        lines = ["    a b c d e f g h i"]
        for r in range(ROWS):
            lines.append(" %d  %s" % (9 - r, " ".join(self.board[r * 9:r * 9 + 9])))
            if r == 4:
                lines.append("    ~ ~ ~ ~ sông ~ ~ ~ ~")
        lines.append("    a b c d e f g h i")
        return "\n".join(lines)

    def make(self, move):
        frm, to = move
        board = self.board
        p, cap = board[frm], board[to]
        self.stack.append((move, cap, self.hash, self.score))
        h = self.hash ^ ZOBRIST[p][frm] ^ ZOBRIST[p][to] ^ ZOBRIST_SIDE
        sc = self.score - VAL[p][frm] + VAL[p][to]
        if cap != ".":
            h ^= ZOBRIST[cap][to]
            sc -= VAL[cap][to]
        board[to], board[frm] = p, "."
        if p == "K":
            self.king[RED] = to
        elif p == "k":
            self.king[BLACK] = to
        self.hash, self.score = h, sc
        self.side ^= 1
        self.rep[h] = self.rep.get(h, 0) + 1
        return cap

    def unmake(self):
        move, cap, h, sc = self.stack.pop()
        frm, to = move
        board = self.board
        p = board[to]
        board[frm], board[to] = p, cap
        if p == "K":
            self.king[RED] = frm
        elif p == "k":
            self.king[BLACK] = frm
        n = self.rep[self.hash] - 1
        if n:
            self.rep[self.hash] = n
        else:
            del self.rep[self.hash]
        self.hash, self.score = h, sc
        self.side ^= 1

    def gen_moves(self, captures_only=False):
        board, side = self.board, self.side
        red = side == RED
        moves = []
        add = moves.append
        for s in range(90):
            p = board[s]
            if p == "." or p.isupper() != red:
                continue
            t = p.upper()
            if t == "R":
                for ray in RAYS[s]:
                    for to in ray:
                        q = board[to]
                        if q == ".":
                            if not captures_only:
                                add((s, to))
                        else:
                            if q.isupper() != red:
                                add((s, to))
                            break
            elif t == "C":
                for ray in RAYS[s]:
                    jumped = False
                    for to in ray:
                        q = board[to]
                        if not jumped:
                            if q == ".":
                                if not captures_only:
                                    add((s, to))
                            else:
                                jumped = True
                        elif q != ".":
                            if q.isupper() != red:
                                add((s, to))
                            break
            elif t == "N":
                for to, leg in HORSE_MOVES[s]:
                    if board[leg] != ".":
                        continue
                    q = board[to]
                    if q == ".":
                        if not captures_only:
                            add((s, to))
                    elif q.isupper() != red:
                        add((s, to))
            elif t == "B":
                for to, eye in ELEPHANT_MOVES[side][s]:
                    if board[eye] != ".":
                        continue
                    q = board[to]
                    if q == ".":
                        if not captures_only:
                            add((s, to))
                    elif q.isupper() != red:
                        add((s, to))
            else:
                for to in _STEP_TABLE[t][side][s]:
                    q = board[to]
                    if q == ".":
                        if not captures_only:
                            add((s, to))
                    elif q.isupper() != red:
                        add((s, to))
        return moves

    def king_attacked(self, side):
        board = self.board
        k = self.king[side]
        if side == RED:
            eR, eC, eN, eP, eK = "r", "c", "n", "p", "k"
        else:
            eR, eC, eN, eP, eK = "R", "C", "N", "P", "K"
        for ray in RAYS[k]:
            screen = False
            for s in ray:
                q = board[s]
                if q == ".":
                    continue
                if not screen:
                    if q == eR or q == eK:
                        return True
                    screen = True
                else:
                    if q == eC:
                        return True
                    break
        for h, leg in HORSE_ATTACK[k]:
            if board[h] == eN and board[leg] == ".":
                return True
        for s in PAWN_ATTACK[side][k]:
            if board[s] == eP:
                return True
        return False

    def legal_moves(self):
        side, res = self.side, []
        for m in self.gen_moves():
            self.make(m)
            if not self.king_attacked(side):
                res.append(m)
            self.unmake()
        return res

    def in_check(self):
        return self.king_attacked(self.side)

    def result(self):
        if not self.legal_moves():
            return "black" if self.side == RED else "red"
        if self.rep.get(self.hash, 0) >= 3:
            return "draw"
        return None

    def evaluate(self):
        return (self.score if self.side == RED else -self.score) + 8


EXACT, LOWER, UPPER = 0, 1, 2
MVV = {"P": 10, "A": 20, "B": 20, "N": 40, "C": 45, "R": 90, "K": 1000}
ATT = {"P": 1, "A": 2, "B": 2, "N": 4, "C": 4, "R": 9, "K": 10}

SearchResult = namedtuple("SearchResult", "move score depth nodes seconds")


class AI:
    def __init__(self, max_depth=4, time_limit=3.0):
        self.max_depth = max_depth
        self.time_limit = time_limit
        self.tt = {}
        self._reset()

    def _reset(self):
        self.killers = [[None, None] for _ in range(MAX_PLY + 2)]
        self.history = {}
        self.nodes = 0
        self.stopped = False
        self.deadline = 0.0

    def _order(self, board, moves, tt_move, ply):
        killers, history = self.killers[ply], self.history

        def key(m):
            if m == tt_move:
                return 10 ** 7
            cap = board[m[1]]
            if cap != ".":
                return 10 ** 6 + MVV[cap.upper()] * 16 - ATT[board[m[0]].upper()]
            if m == killers[0] or m == killers[1]:
                return 9 * 10 ** 5
            return history.get(m, 0)

        moves.sort(key=key, reverse=True)

    def _check_time(self):
        if (self.nodes & 1023) == 0 and time.time() >= self.deadline:
            self.stopped = True

    def _quiesce(self, pos, alpha, beta, ply):
        self.nodes += 1
        self._check_time()
        if self.stopped:
            return 0
        stand = pos.evaluate()
        if ply >= MAX_PLY or stand >= beta:
            return stand
        if stand > alpha:
            alpha = stand
        side, board = pos.side, pos.board
        moves = pos.gen_moves(captures_only=True)
        moves.sort(key=lambda m: MVV[board[m[1]].upper()] * 16 - ATT[board[m[0]].upper()], reverse=True)
        for m in moves:
            pos.make(m)
            if pos.king_attacked(side):
                pos.unmake()
                continue
            score = -self._quiesce(pos, -beta, -alpha, ply + 1)
            pos.unmake()
            if self.stopped:
                return 0
            if score >= beta:
                return score
            if score > alpha:
                alpha = score
        return alpha

    def _search(self, pos, depth, alpha, beta, ply):
        self.nodes += 1
        self._check_time()
        if self.stopped:
            return 0
        if pos.rep.get(pos.hash, 0) >= 2:
            return 0

        side = pos.side
        if ply < 30 and pos.king_attacked(side):
            depth += 1
        if depth <= 0:
            return self._quiesce(pos, alpha, beta, ply)

        alpha0 = alpha
        tt_move = None
        entry = self.tt.get(pos.hash)
        if entry:
            e_depth, e_flag, e_score, tt_move = entry
            if e_depth >= depth:
                if e_score >= MATE_BOUND:
                    e_score -= ply
                elif e_score <= -MATE_BOUND:
                    e_score += ply
                if e_flag == EXACT:
                    return e_score
                if e_flag == LOWER and e_score >= beta:
                    return e_score
                if e_flag == UPPER and e_score <= alpha:
                    return e_score

        moves = pos.gen_moves()
        board = pos.board
        self._order(board, moves, tt_move, ply)

        best, best_move, legal = -INF, None, 0
        for m in moves:
            cap = pos.make(m)
            if pos.king_attacked(side):
                pos.unmake()
                continue
            legal += 1
            score = -self._search(pos, depth - 1, -beta, -alpha, ply + 1)
            pos.unmake()
            if self.stopped:
                return 0
            if score > best:
                best, best_move = score, m
                if score > alpha:
                    alpha = score
                    if alpha >= beta:
                        if cap == ".":
                            k = self.killers[ply]
                            if k[0] != m:
                                k[1], k[0] = k[0], m
                            self.history[m] = self.history.get(m, 0) + depth * depth
                        break

        if legal == 0:
            return -MATE + ply

        flag = UPPER if best <= alpha0 else (LOWER if best >= beta else EXACT)
        stored = best
        if stored >= MATE_BOUND:
            stored += ply
        elif stored <= -MATE_BOUND:
            stored -= ply
        if len(self.tt) > 400000:
            self.tt.clear()
        self.tt[pos.hash] = (depth, flag, stored, best_move)
        return best

    def find_best_move(self, pos):
        start = time.time()
        self._reset()
        self.deadline = start + self.time_limit
        root_moves = pos.legal_moves()
        if not root_moves:
            return SearchResult(None, -MATE, 0, 0, 0.0)
        random.shuffle(root_moves)
        best_move, best_score, done_depth = root_moves[0], 0, 0

        for depth in range(1, self.max_depth + 1):
            alpha = -INF
            it_best, it_score = None, -INF
            self._order(pos.board, root_moves, best_move, 0)
            for m in root_moves:
                pos.make(m)
                score = -self._search(pos, depth - 1, -INF, -alpha, 1)
                pos.unmake()
                if self.stopped:
                    break
                if score > it_score:
                    it_best, it_score = m, score
                    if score > alpha:
                        alpha = score
            if it_best is not None:
                best_move, best_score = it_best, it_score
                if not self.stopped:
                    done_depth = depth
            if self.stopped or abs(best_score) >= MATE_BOUND:
                break
        return SearchResult(best_move, best_score, done_depth, self.nodes, time.time() - start)


def perft(pos, depth):
    if depth == 0:
        return 1
    side, n = pos.side, 0
    for m in pos.gen_moves():
        pos.make(m)
        if not pos.king_attacked(side):
            n += perft(pos, depth - 1)
        pos.unmake()
    return n
