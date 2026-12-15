"""Run the ant on a transcribed gate and report the truth table and step counts."""
DX=[0,1,0,-1]; DY=[-1,0,1,0]   # N E S W, y downward

def simulate(body, register_cells, bits, entry, heading, body_colour=1, cap=100000):
    """body: set of cells that are drawn filled. register_cells: ordered cells whose colour = bits."""
    grid={}
    for c in body: grid[c]=body_colour
    for c,b in zip(register_cells, bits): grid[c]=b
    x,y=entry; d=heading
    traj=[]
    for t in range(1,cap+1):
        c=grid.get((x,y),0)
        d=(d+3)%4 if c else (d+1)%4
        grid[(x,y)]=1-c
        traj.append((t,x,y,d))
        x+=DX[d]; y+=DY[d]
        if not any(0<=x<nx and 0<=y<ny for nx in (0,)): pass
    return traj,grid

def run(body, register_cells, bits, entry, heading, body_colour=1, cap=100000, exit_test=None):
    grid={}
    for c in body: grid[c]=body_colour
    for c,b in zip(register_cells, bits): grid[c]=b
    x,y=entry; d=heading
    for t in range(1,cap+1):
        c=grid.get((x,y),0)
        d=(d+3)%4 if c else (d+1)%4
        grid[(x,y)]=1-c
        x+=DX[d]; y+=DY[d]
        if exit_test and exit_test(x,y,d,t): return dict(steps=t,pos=(x,y),heading=d,grid=grid,exited=True)
    return dict(steps=cap,pos=(x,y),heading=d,grid=grid,exited=False)
