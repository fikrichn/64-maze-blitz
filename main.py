"""64-Maze Blitz: exact shortest path in grid mazes, fast.

Two exact bidirectional breadth-first searches, picked per maze by how
open the grid is:

* Open grids become one big integer bitboard (one bit per cell, rows
  joined by a wall bit so left/right shifts never wrap into the next
  row).  A BFS layer is a handful of whole-grid shifts and ANDs run in
  C, alternating one layer from each end, so a walled-off pocket is
  exhausted from its own side instead of flooding the open grid.
* Corridor mazes (serpentine, perfect, spiral: under 55% open cells)
  have frontiers of a cell or two, where whole-grid shifts waste their
  width.  Those run a flat cell BFS over the padded grid bytes,
  expanding the smaller frontier, which walks each corridor cell once.
"""

import os
import sys

# '.' -> 1 (open), '#' -> 0 (wall), 'S' -> 1, 'E' -> 1, as ASCII bits.
_TABLE = bytes.maketrans(b".#SE", b"1011")
_WALL = 35  # ord('#')


def _cell_bfs(grid, width, start, goal):
    """Bidirectional BFS over flat padded grid bytes; exact distance."""
    # Wall rows above and below, so neighbours never leave the buffer
    # (the join already left a wall column between rows).
    g = b"#" * width + grid + b"#" * width
    start += width
    goal += width
    size = len(g)
    dist_a = [-1] * size
    dist_b = [-1] * size
    dist_a[start] = 0
    dist_b[goal] = 0
    front_a = [start]
    front_b = [goal]
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            nxt = []
            append = nxt.append
            best = -1
            for x in front_a:
                d = dist_a[x] + 1
                for y in (x - 1, x + 1, x - width, x + width):
                    if g[y] != _WALL and dist_a[y] < 0:
                        other = dist_b[y]
                        if other >= 0:
                            cand = d + other
                            if best < 0 or cand < best:
                                best = cand
                        else:
                            dist_a[y] = d
                            append(y)
            if best >= 0:
                return best
            front_a = nxt
        else:
            nxt = []
            append = nxt.append
            best = -1
            for x in front_b:
                d = dist_b[x] + 1
                for y in (x - 1, x + 1, x - width, x + width):
                    if g[y] != _WALL and dist_b[y] < 0:
                        other = dist_a[y]
                        if other >= 0:
                            cand = d + other
                            if best < 0 or cand < best:
                                best = cand
                        else:
                            dist_b[y] = d
                            append(y)
            if best >= 0:
                return best
            front_b = nxt
    return -1


def solve(data):
    tok = data.split()
    if not tok:
        return b""
    t = int(tok[0])
    out = []
    i = 1
    for _ in range(t):
        r = int(tok[i])
        c = int(tok[i + 1])
        i += 2
        rows = tok[i:i + r]
        i += r
        grid = b"#".join(rows)
        width = c + 1
        total = len(grid)
        open_cells = int(grid.translate(_TABLE), 2)
        s_idx = grid.find(b"S")
        e_idx = grid.find(b"E")

        if total > 2000 and open_cells.bit_count() * 20 < r * c * 11:
            out.append(str(_cell_bfs(grid, width, s_idx, e_idx)))
            continue

        start = 1 << (total - 1 - s_idx)
        goal = 1 << (total - 1 - e_idx)
        # free_x = open cells not yet visited from side x; front_x is the
        # current BFS layer of side x, dist_x its distance from its end.
        # Layers alternate, so the first layer that lands on the other
        # side's frontier closes a shortest path.
        free_a = open_cells ^ start
        free_b = open_cells ^ goal
        front_a = start
        front_b = goal
        dist_a = 0
        dist_b = 0
        answer = -1
        while front_a and front_b:
            nxt = ((front_a << 1) | (front_a >> 1)
                   | (front_a << width) | (front_a >> width)) & free_a
            dist_a += 1
            if nxt & front_b:
                answer = dist_a + dist_b
                break
            free_a ^= nxt
            front_a = nxt
            if not front_a:
                break
            nxt = ((front_b << 1) | (front_b >> 1)
                   | (front_b << width) | (front_b >> width)) & free_b
            dist_b += 1
            if nxt & front_a:
                answer = dist_a + dist_b
                break
            free_b ^= nxt
            front_b = nxt
        out.append(str(answer))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        result = solve(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "wb") as fh:
            fh.write(result)
    else:
        # No harness mount (the listing's free-sample check): stdin/stdout.
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
