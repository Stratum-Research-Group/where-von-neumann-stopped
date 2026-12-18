#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

/*
 * Bounded search for Item 3 / Item 4 (03_copy_fanout.txt, chapter 14 closure 3):
 * self-avoiding walks from entry in a 24 x 48 box (x in 0..23, y in 0..47), up to maxlen 60,
 * budget 5,000,000, tested on the real Langton ant.
 *
 * Criteria, corrected:
 *
 *   1. EXIT. The gate must leave through the right edge, x = W, heading East, at the same row
 *      for input (0,0) and input (1,1). That is the exit a chaining gate needs: the next stage
 *      is entered from the east side at a fixed row. The earlier version of this file accepted a
 *      crossing of any of the four walls as an exit, which is not a gate exit at all: a walk that
 *      leaves over the top or the left is a walk that has failed, and one that leaves over the
 *      bottom has not reached an output row.
 *
 *   2. COPY. The drawn Copy writes (v, v) for input pair (v, v): 00 gives 00, 11 gives 11, and
 *      the mixed pairs read the left cell, 10 giving 11 and 01 giving 00 (chapter 8). So the test
 *      is the left bit, carried to both cells of each output pair. The earlier version also
 *      required the gate to reproduce the two mixed 2-cell states as (0,1) and (1,0), a 2-bit
 *      identity that no Copy can satisfy: it writes (v, v), never (v, 1-v). That criterion was
 *      unsatisfiable by construction and its zero carried no information.
 *
 * What the two corrected criteria ask: two output pairs at least 22 apart, both reading (v, v)
 * for input (v, v), on a walk that exits the right edge east at one row for both inputs.
 */

#define W 24
#define H 48
#define NCELLS (W * H)

static const int DX[4] = {0, 1, 0, -1};
static const int DY[4] = {-1, 0, 1, 0};
static const int RIGHT_TURN[4] = {1, 2, 3, 0};
static const int LEFT_TURN[4]  = {3, 0, 1, 2};

static int ENTRY_X = 0, ENTRY_Y = 5, ENTRY_H = 1; /* East, matching Copy's entry (0,5) E */
static int IN0_X = 8, IN0_Y = 0;                  /* [(8,0), (9,0)], matching Copy's input pair */

static uint64_t walks_enumerated = 0;
static uint64_t walks_visited_in = 0;
static uint64_t walks_any_exit_v01 = 0;      /* old criterion: any wall crossed */
static uint64_t walks_right_edge_east = 0;   /* corrected exit only */
static uint64_t walks_two_pairs_v01 = 0;     /* corrected exit + two pairs >= 22 apart */

#define GW 64
#define GH 96
#define OX 16
#define OY 16

static int sim_copy(const uint8_t *body_grid, int b0, int b1, uint8_t *out_grid,
                    int *ex_x, int *ex_y, int *ex_h) {
    memset(out_grid, 0, GW * GH);
    for (int y = 0; y < H; y++) {
        for (int x = 0; x < W; x++) {
            if (body_grid[y * W + x]) {
                out_grid[(y + OY) * GW + (x + OX)] = 1;
            }
        }
    }
    out_grid[(IN0_Y + OY) * GW + (IN0_X + OX)] = b0;
    out_grid[(IN0_Y + OY) * GW + (IN0_X + 1 + OX)] = b1;

    int x = ENTRY_X + OX, y = ENTRY_Y + OY, h = ENTRY_H;
    for (int step = 0; step < 600; step++) {
        int idx = y * GW + x;
        uint8_t s = out_grid[idx];
        h = s ? RIGHT_TURN[h] : LEFT_TURN[h];
        out_grid[idx] = !s;
        x += DX[h];
        y += DY[h];
        if (x < OX || x >= OX + W || y < OY || y >= OY + H) {
            *ex_x = x - OX;
            *ex_y = y - OY;
            *ex_h = h;
            return 1;
        }
    }
    return 0;
}

static void check_candidate(const uint8_t *body_grid) {
    uint8_t g00[GW * GH], g11[GW * GH];
    int x0 = 0, y0 = 0, h0 = 0, x1 = 0, y1 = 0, h1 = 0;
    if (!sim_copy(body_grid, 0, 0, g00, &x0, &y0, &h0)) return;
    if (!sim_copy(body_grid, 1, 1, g11, &x1, &y1, &h1)) return;

    /* output pairs that read (0,0) for input 00 and (1,1) for input 11 */
    int px[NCELLS], py[NCELLS], np = 0;
    for (int y = 0; y < H; y++) {
        for (int x = 0; x < W - 1; x++) {
            if (y == IN0_Y && (x == IN0_X || x == IN0_X - 1 || x == IN0_X + 1)) continue;
            if (body_grid[y * W + x] || body_grid[y * W + x + 1]) continue;
            int idx0 = (y + OY) * GW + (x + OX);
            int idx1 = idx0 + 1;
            if (g00[idx0] == 0 && g00[idx1] == 0 && g11[idx0] == 1 && g11[idx1] == 1) {
                px[np] = x;
                py[np] = y;
                np++;
            }
        }
    }
    if (np < 2) return;

    int found_sep = 0;
    for (int i = 0; i < np && !found_sep; i++) {
        for (int j = i + 1; j < np; j++) {
            int min_d = 9999;
            for (int dx1 = 0; dx1 <= 1; dx1++) {
                for (int dx2 = 0; dx2 <= 1; dx2++) {
                    int ax = abs((px[i] + dx1) - (px[j] + dx2));
                    int ay = abs(py[i] - py[j]);
                    int d = ax > ay ? ax : ay;
                    if (d < min_d) min_d = d;
                }
            }
            if (min_d >= 22) { found_sep = 1; break; }
        }
    }
    if (!found_sep) return;
    walks_any_exit_v01++;

    /* corrected exit: right edge, heading East, same row for both inputs */
    if (!(x0 == W && h0 == 1 && x1 == W && h1 == 1 && y0 == y1)) return;
    walks_right_edge_east++;
    walks_two_pairs_v01++;
}

static uint8_t visited[NCELLS];
static uint8_t body[NCELLS];
static int MAXLEN = 60;
static uint64_t BUDGET = 5000000;

static void dfs(int x, int y, int h, int depth, int hit_in) {
    if (walks_enumerated >= BUDGET) return;
    for (int turn = 0; turn < 2; turn++) {
        if (walks_enumerated >= BUDGET) return;
        int nh = turn ? RIGHT_TURN[h] : LEFT_TURN[h];
        int nx = x + DX[nh];
        int ny = y + DY[nh];
        if (nx < 0 || nx >= W || ny < 0 || ny >= H) continue;
        int nidx = ny * W + nx;
        if (visited[nidx]) continue;

        body[y * W + x] = turn ? 1 : 0;
        visited[nidx] = 1;
        int nhit = hit_in || (ny == IN0_Y && (nx == IN0_X || nx == IN0_X + 1));

        walks_enumerated++;
        if (nhit) {
            walks_visited_in++;
            check_candidate(body);
        }
        if (depth + 1 < MAXLEN && walks_enumerated < BUDGET) {
            dfs(nx, ny, nh, depth + 1, nhit);
        }

        visited[nidx] = 0;
        body[y * W + x] = 0;
    }
}

int main(int argc, char **argv) {
    if (argc > 1) MAXLEN = atoi(argv[1]);
    if (argc > 2) BUDGET = strtoull(argv[2], NULL, 10);
    memset(visited, 0, sizeof(visited));
    memset(body, 0, sizeof(body));
    visited[ENTRY_Y * W + ENTRY_X] = 1;
    dfs(ENTRY_X, ENTRY_Y, ENTRY_H, 0, 0);
    printf("box: %d x %d, entry: (%d,%d) E, input pair: [(%d,%d),(%d,%d)], maxlen: %d, budget: %llu\n",
           W, H, ENTRY_X, ENTRY_Y, IN0_X, IN0_Y, IN0_X + 1, IN0_Y, MAXLEN, (unsigned long long)BUDGET);
    printf("walks_enumerated: %llu\n", (unsigned long long)walks_enumerated);
    printf("walks_visited_input_pair: %llu\n", (unsigned long long)walks_visited_in);
    printf("wrote_two_pairs_sep22_any_exit: %llu\n", (unsigned long long)walks_any_exit_v01);
    printf("wrote_two_pairs_sep22_right_edge_east: %llu\n", (unsigned long long)walks_two_pairs_v01);
    printf("exit: right edge x=%d heading East, same row for input (0,0) and (1,1)\n", W);
    return 0;
}
