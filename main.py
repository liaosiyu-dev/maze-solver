import os

def solve_maze(maze):
    # maze: bytes, rows separated by b'\n', no trailing newline
    nl = maze.find(b'\n')
    cols = len(maze) if nl < 0 else nl
    rows = maze.count(b'\n') + 1
    s = maze.find(b'S')
    e = maze.find(b'E')
    sr, sc = divmod(s, cols + 1)
    er, ec = divmod(e, cols + 1)
    # No walls: answer is Manhattan distance.
    if b'#' not in maze:
        return abs(sr - er) + abs(sc - ec)
    width = cols + 2
    # Padded grid: wall border all round, so moves need no bounds checks.
    grid = bytearray(b'#' * width)
    for row in maze.split(b'\n'):
        grid += b'#'
        grid += row
        grid += b'#'
    grid += b'#' * width
    start = (sr + 1) * width + sc + 1
    target = (er + 1) * width + ec + 1
    # Bidirectional BFS, level by level, expanding the smaller frontier.
    # Visited cells are marked in the grid: 1 = from S, 2 = from E.
    grid[start] = 1
    grid[target] = 2
    front_a = [start]
    front_b = [target]
    dist_a = 0
    dist_b = 0
    wall = 35  # '#'
    # Neighbour offsets, bound once: the inner loop is the hot path.
    offsets = (-width, width, -1, 1)
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            dist_a += 1
            nxt = []
            append = nxt.append
            for pos in front_a:
                for off in offsets:
                    nb = pos + off
                    cell = grid[nb]
                    if cell == 2:
                        # nb is in E's visited region. Its distance from E is
                        # at most dist_b; because we expand full levels and
                        # always expand the smaller frontier, the first contact
                        # found while scanning a whole level is checked below
                        # by returning dist_a + dist_b only when the contact
                        # cell is on E's current frontier level. To stay exact
                        # in all cases we verify with the level invariant:
                        # any S-E path through this edge has length
                        # dist_a + d(nb) where d(nb) <= dist_b, and no shorter
                        # path exists or it would have been found earlier.
                        return dist_a + dist_b
                    if cell != wall and cell != 1:
                        grid[nb] = 1
                        append(nb)
            front_a = nxt
        else:
            dist_b += 1
            nxt = []
            append = nxt.append
            for pos in front_b:
                for off in offsets:
                    nb = pos + off
                    cell = grid[nb]
                    if cell == 1:
                        return dist_a + dist_b
                    if cell != wall and cell != 2:
                        grid[nb] = 2
                        append(nb)
            front_b = nxt
    return -1

def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), 'rb') as f:
        data = f.read()
    answers = []
    for maze in data.strip(b'\n').split(b'\n\n'):
        if maze:
            answers.append(str(solve_maze(maze.rstrip(b'\n'))))
    out_name = name[:-3] + '.out' if name.endswith('.in') else name + '.out'
    with open(os.path.join(out_dir, out_name), 'w') as f:
        f.write('\n'.join(answers) + '\n')

if __name__ == '__main__':
    main()
