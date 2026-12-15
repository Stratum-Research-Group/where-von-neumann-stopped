"""Langton's ant on a gate lattice. y is downward; heading 0=N,1=E,2=S,3=W."""
DX = [0,1,0,-1]; DY = [-1,0,1,0]

def run(body, entry, heading, cap=200000, exit_cell=None):
    grid = dict(body); x,y = entry; d = heading; seen_exit=None
    for t in range(1, cap+1):
        c = grid.get((x,y), 0)
        d = (d+3)%4 if c else (d+1)%4
        grid[(x,y)] = 1-c
        x += DX[d]; y += DY[d]
        if exit_cell is not None and (x,y)==exit_cell and seen_exit is None:
            seen_exit = t; break
    return dict(steps=t, pos=(x,y), heading=d, exit_steps=seen_exit, grid=grid)
