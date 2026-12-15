#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define W 24
#define H 48
#define NCELLS (W * H)
static const int DX[4] = {0, 1, 0, -1};
static const int DY[4] = {-1, 0, 1, 0};
static const int RIGHT_TURN[4] = {1, 2, 3, 0};
static const int LEFT_TURN[4]  = {3, 0, 1, 2};
static int ENTRY_X = 0, ENTRY_Y = 5, ENTRY_H = 1;
static int IN0_X = 8, IN0_Y = 0;

#define GW 64
#define GH 96
#define OX 16
#define OY 16

static int sim_copy(const uint8_t *body_grid, int b0, int b1, uint8_t *out_grid, int *ex_x, int *ex_y, int *ex_h, int *nsteps) {
    memset(out_grid, 0, GW * GH);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++)
            if (body_grid[y * W + x]) out_grid[(y + OY) * GW + (x + OX)] = 1;
    out_grid[(IN0_Y + OY) * GW + (IN0_X + OX)] = b0;
    out_grid[(IN0_Y + OY) * GW + (IN0_X + 1 + OX)] = b1;
    int x = ENTRY_X + OX, y = ENTRY_Y + OY, h = ENTRY_H;
    for (int step = 0; step < 600; step++) {
        int idx = y * GW + x;
        uint8_t s = out_grid[idx];
        h = s ? RIGHT_TURN[h] : LEFT_TURN[h];
        out_grid[idx] = !s;
        x += DX[h]; y += DY[h];
        if (x < OX || x >= OX + W || y < OY || y >= OY + H) {
            *ex_x = x - OX; *ex_y = y - OY; *ex_h = h; *nsteps = step + 1;
            return 1;
        }
    }
    return 0;
}

static uint8_t visited[NCELLS], body[NCELLS];
static uint64_t walks = 0, same_exit_two_pairs = 0;
static int printed = 0;

static void check(int depth) {
    uint8_t g00[GW * GH], g11[GW * GH];
    int x0, y0, h0, st0, x1, y1, h1, st1;
    if (!sim_copy(body, 0, 0, g00, &x0, &y0, &h0, &st0)) return;
    if (!sim_copy(body, 1, 1, g11, &x1, &y1, &h1, &st1)) return;
    // Note: a valid gate in antlib/collared_and MUST exit at the SAME exit cell and heading on both v=0 and v=1!
    int same_ex = (x0 == x1 && y0 == y1 && h0 == h1);
    int px[NCELLS], py[NCELLS], np = 0;
    for (int y = 0; y < H; y++) {
        for (int x = 0; x < W - 1; x++) {
            if (y == IN0_Y && (x >= IN0_X - 1 && x <= IN0_X + 1)) continue;
            if (body[y * W + x] || body[y * W + x + 1]) continue;
            int idx0 = (y + OY) * GW + (x + OX);
            if (g00[idx0] == 0 && g00[idx0+1] == 0 && g11[idx0] == 1 && g11[idx0+1] == 1) {
                px[np] = x; py[np] = y; np++;
            }
        }
    }
    if (np < 2) return;
    for (int i = 0; i < np; i++) {
        for (int j = i + 1; j < np; j++) {
            int min_d = 9999;
            for (int d1 = 0; d1 <= 1; d1++)
                for (int d2 = 0; d2 <= 1; d2++) {
                    int ax = abs((px[i]+d1)-(px[j]+d2)), ay = abs(py[i]-py[j]);
                    int d = ax > ay ? ax : ay;
                    if (d < min_d) min_d = d;
                }
            if (min_d >= 22) {
                if (same_ex) {
                    same_exit_two_pairs++;
                    if (!printed) {
                        printed = 1;
                        printf("SAME-EXIT HIT at walk %llu (len %d): exit=(%d,%d) h=%d steps=(%d,%d) pairs=[(%d,%d),(%d,%d)] sep=%d\n",
                               (unsigned long long)walks, depth, x0, y0, h0, st0, st1, px[i], py[i], px[j], py[j], min_d);
                    }
                }
                return;
            }
        }
    }
}

static void dfs(int x, int y, int h, int depth, int hit) {
    if (walks >= 5000000) return;
    for (int turn = 0; turn < 2; turn++) {
        if (walks >= 5000000) return;
        int nh = turn ? RIGHT_TURN[h] : LEFT_TURN[h];
        int nx = x + DX[nh], ny = y + DY[nh];
        if (nx < 0 || nx >= W || ny < 0 || ny >= H) continue;
        if (visited[ny * W + nx]) continue;
        body[y * W + x] = turn ? 1 : 0;
        visited[ny * W + nx] = 1;
        int nhit = hit || (ny == IN0_Y && (nx == IN0_X || nx == IN0_X + 1));
        walks++;
        if (nhit) check(depth + 1);
        if (depth + 1 < 60 && walks < 5000000) dfs(nx, ny, nh, depth + 1, nhit);
        visited[ny * W + nx] = 0;
        body[y * W + x] = 0;
    }
}

int main(void) {
    visited[ENTRY_Y * W + ENTRY_X] = 1;
    dfs(ENTRY_X, ENTRY_Y, ENTRY_H, 0, 0);
    printf("walks=%llu, same_exit_two_pairs=%llu\n", (unsigned long long)walks, (unsigned long long)same_exit_two_pairs);
    return 0;
}
