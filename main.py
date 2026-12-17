import os
import re

# Open cell '.' -> 0, everything else (wall, newline, S, E) -> 1.
TAB0 = bytes(0 if c == 46 else 1 for c in range(256))
# Open cells ('.', 'S', 'E') -> '1', everything else -> '0', for int(..., 2).
TAB01 = bytes(49 if c in b'.SE' else 48 for c in range(256))
NZ = re.compile(rb'[^\x00]')   # first non-open byte
NW = re.compile(rb'[^\x01]')   # first non-wall byte


def bitset_capped(m, w, s, e, cap, d0):
    """Level-by-level dilation of a frontier held in a Python int (1 bit per
    cell). Returns the distance, -1, or None if the cap is exceeded or the
    frontier stays corridor-thin (then the caller falls back to BFS+jump)."""
    n = len(m)
    avail = int(m.translate(TAB01), 2)
    f = 1 << (n - 1 - s)
    ebit = 1 << (n - 1 - e)
    avail ^= f
    d = 0
    while f:
        d += 1
        if d > cap:
            return None
        f = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & avail
        if f & ebit:
            return d
        avail ^= f
        # A corridor-thin frontier well before the Manhattan distance means
        # a long winding path: dilation would crawl level by level over the
        # whole grid, so hand over to BFS+jump. (Near E the frontier of an
        # open grid also shrinks, but by then d has passed d0.)
        if d & 31 == 0 and 64 < d < d0 - 96 and f.bit_count() < 24:
            return None
    return -1


def try_jump(g, fa, w, other):
    """If the frontier is a short staircase segment facing a straight
    corridor, return (k, move): the frontier may advance k cells at once.
    The corridor cells are exactly the next k BFS levels: ahead cells are
    open, side rows/cols are all wall, and no branch leaves the frontier
    except into the corridor. Otherwise return (0, 0)."""
    cand = None
    for p in fa:
        dirs = set()
        for d in (-1, 1, -w, w):
            v = g[p + d]
            if v == 0:
                dirs.add(d)
            elif v == other:
                return 0, 0
        cand = dirs if cand is None else cand & dirs
        if not cand:
            return 0, 0
    for move in cand:
        k = _validate(g, fa, w, other, move)
        if k >= 6:
            return k, move
    return 0, 0


def _validate(g, fa, w, other, move):
    horiz = move in (-1, 1)
    cells = []
    for p in fa:
        r, c = divmod(p, w)
        cells.append((r, c, p))
    if horiz:
        cells.sort()
        for i in range(1, len(cells)):
            if cells[i][0] != cells[i - 1][0] + 1:
                return 0
            dc = cells[i][1] - cells[i - 1][1]
            if dc not in (-1, 0, 1):
                return 0
            # An open neighbour above/below a frontier cell must not lie
            # behind the neighbouring row's frontier (it would be a level
            # da+1 cell outside the corridor).
            if move == 1:
                if dc == -1 and g[cells[i][2] - w] == 0:
                    return 0
                if dc == 1 and g[cells[i - 1][2] + w] == 0:
                    return 0
            else:
                if dc == 1 and g[cells[i][2] - w] == 0:
                    return 0
                if dc == -1 and g[cells[i - 1][2] + w] == 0:
                    return 0
    else:
        cells.sort(key=lambda t: t[1])
        for i in range(1, len(cells)):
            if cells[i][1] != cells[i - 1][1] + 1:
                return 0
            dr = cells[i][0] - cells[i - 1][0]
            if dr not in (-1, 0, 1):
                return 0
            if move == w:
                if dr == -1 and g[cells[i][2] - 1] == 0:
                    return 0
                if dr == 1 and g[cells[i - 1][2] + 1] == 0:
                    return 0
            else:
                if dr == 1 and g[cells[i][2] - 1] == 0:
                    return 0
                if dr == -1 and g[cells[i - 1][2] + 1] == 0:
                    return 0
    behind = -move
    for r, c, p in cells:
        v = g[p + behind]
        if v == 0 or v == other:
            return 0
    if horiz:
        ends = ((-w, cells[0]), (w, cells[-1]))
    else:
        ends = ((-1, cells[0]), (1, cells[-1]))
    for d, (r, c, p) in ends:
        v = g[p + d]
        if v == 0 or v == other:
            return 0
    k = 512
    for r, c, p in cells:
        if move == 1:
            line = bytes(g[p + 1:p + 1 + k])
        elif move == -1:
            line = bytes(g[max(0, p - k):p])[::-1]
        elif move == w:
            line = bytes(g[p + w:p + w + k * w:w])
        else:
            st = p - k * w
            line = bytes(g[st if st >= 0 else c:p:w])[::-1]
        mm = NZ.search(line)
        k = min(k, mm.start() if mm else len(line))
        if k < 6:
            return 0
    if horiz:
        for (r, c, p), sr in ((cells[0], cells[0][0] - 1),
                              (cells[-1], cells[-1][0] + 1)):
            base = sr * w + c
            if move == 1:
                line = bytes(g[base:base + k + 1])
            else:
                line = bytes(g[base - k:base + 1])[::-1]
            mm = NW.search(line)
            if mm:
                k = min(k, mm.start() - 1)
            if k < 6:
                return 0
    else:
        for (r, c, p), sc in ((cells[0], cells[0][1] - 1),
                              (cells[-1], cells[-1][1] + 1)):
            base = r * w + sc
            if move == w:
                line = bytes(g[base:base + (k + 1) * w:w])
            else:
                st = base - k * w
                while st < 0:
                    st += w
                line = bytes(g[st:base + w:w])[::-1]
            mm = NW.search(line)
            if mm:
                k = min(k, mm.start() - 1)
            if k < 6:
                return 0
    return k


def apply_jump(g, fa, w, own, k, move):
    mark = bytes([own]) * k
    for p in fa:
        if move == 1:
            g[p + 1:p + 1 + k] = mark
        elif move == -1:
            g[p - k:p] = mark
        elif move == w:
            g[p + w:p + w + k * w:w] = mark
        else:
            g[p - k * w:p:w] = mark
    return [p + k * move for p in fa]


def bibfs(m, w, s, e):
    """Bidirectional BFS, level by level from the smaller frontier, over a
    wall-padded byte grid (0 open, 1 wall, 2/3 visited by each side), with
    straight-corridor jumps when a frontier is a short staircase."""
    pad = b'\x01' * w
    g = bytearray(pad)
    g += m.translate(TAB0)
    g += pad
    s += w
    e += w
    g[s] = 2
    g[e] = 3
    fa = [s]
    fb = [e]
    da = db = 0
    cool_a = cool_b = 0
    next_a = next_b = 16
    while fa and fb:
        if len(fa) <= len(fb):
            if len(fa) <= 8 and cool_a == 0:
                k, move = try_jump(g, fa, w, 3)
                if k:
                    fa = apply_jump(g, fa, w, 2, k, move)
                    da += k
                    next_a = 16
                    continue
                cool_a = next_a
                next_a = min(256, next_a * 2)
            elif cool_a:
                cool_a -= 1
            da += 1
            nf = []
            ap = nf.append
            for p in fa:
                n = p - 1
                v = g[n]
                if not v:
                    g[n] = 2
                    ap(n)
                elif v == 3:
                    return da + db
                n = p + 1
                v = g[n]
                if not v:
                    g[n] = 2
                    ap(n)
                elif v == 3:
                    return da + db
                n = p - w
                v = g[n]
                if not v:
                    g[n] = 2
                    ap(n)
                elif v == 3:
                    return da + db
                n = p + w
                v = g[n]
                if not v:
                    g[n] = 2
                    ap(n)
                elif v == 3:
                    return da + db
            fa = nf
        else:
            if len(fb) <= 8 and cool_b == 0:
                k, move = try_jump(g, fb, w, 2)
                if k:
                    fb = apply_jump(g, fb, w, 3, k, move)
                    db += k
                    next_b = 16
                    continue
                cool_b = next_b
                next_b = min(256, next_b * 2)
            elif cool_b:
                cool_b -= 1
            db += 1
            nf = []
            ap = nf.append
            for p in fb:
                n = p - 1
                v = g[n]
                if not v:
                    g[n] = 3
                    ap(n)
                elif v == 2:
                    return da + db
                n = p + 1
                v = g[n]
                if not v:
                    g[n] = 3
                    ap(n)
                elif v == 2:
                    return da + db
                n = p - w
                v = g[n]
                if not v:
                    g[n] = 3
                    ap(n)
                elif v == 2:
                    return da + db
                n = p + w
                v = g[n]
                if not v:
                    g[n] = 3
                    ap(n)
                elif v == 2:
                    return da + db
            fb = nf
    return -1


def solve(m):
    if m[-1:] != b'\n':
        m += b'\n'
    w = m.find(b'\n') + 1
    if w == 0:
        w = len(m) + 1
        m += b'\n'
    s = m.find(b'S')
    e = m.find(b'E')
    sr, sc = divmod(s, w)
    er, ec = divmod(e, w)
    d0 = abs(sr - er) + abs(sc - ec)
    walls = m.count(35)
    if walls == 0:
        return d0
    if d0 == 1:
        return 1
    wf = walls / len(m)
    if wf <= 0.40:
        cap = int(min(1.35 * d0 + 20, 1500 * (1 - wf)))
        if cap >= d0:
            r = bitset_capped(m, w, s, e, cap, d0)
            if r is not None:
                return r
    return bibfs(m, w, s, e)


def main():
    if os.path.isdir('/input'):
        name = [f for f in os.listdir('/input') if f.endswith('.in')][0]
        with open('/input/' + name, 'rb') as fh:
            data = fh.read()
        out_path = '/output/' + name[:-3] + '.out'
    else:
        import sys
        data = sys.stdin.buffer.read()
        out_path = None
    mazes = data.split(b'\n\n')
    if mazes and mazes[-1] == b'':
        mazes.pop()
    answers = '\n'.join(str(solve(m)) for m in mazes) + '\n'
    if out_path is None:
        import sys
        sys.stdout.write(answers)
    else:
        os.makedirs('/output', exist_ok=True)
        with open(out_path, 'w') as fh:
            fh.write(answers)


if __name__ == '__main__':
    main()
