#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

/*
 * Bounded search for Item 3 (03_copy_fanout.txt):
 * Self-avoiding walks from entry in a 24 x 48 box (x in 0..23, y in 0..47)
 * up to maxlen / budget, tested on the real Langton ant across both input pair values
 * v in {0, 1} (and all 4 input pair bit patterns (b0, b1) in {0,1}^2 if treated as 2 inputs,
 * or duplicated input register pair [(ix, 0), (ix+1, 0)] holding (v, v)).
 *
 * Checks BOTH interpretations of "all four input pairs":
 *   Mode A (single duplicated 2-cell Copy register (v, v), plus auxiliary second pair or 4 states (a,b) in {0,1}^2 on [(in1_x,0),(in1_x+1,0)]):
 *   Wait: Copy has ONE input pair [(8,0),(9,0)] (holding (0,0) or (1,1), or 4 raw 2-cell states (0,0),(0,1),(1,0),(1,1)!).
 *   AND what if "all four input pairs" means all 4 combinations (a, b) of the two cells of the input pair, OR v in {0, 1}?
 *   Notice: if a body copies v in {0, 1} (i.e. input pair = (0,0) vs (1,1)) to TWO output pairs >= 22 apart,
 *   that is SUPERSET of copying all 4 states, so any solution for 4 states MUST first pass v in {0, 1}!
 *   Even stronger: let's count BOTH:
 *     - walks passing v in {0, 1} (input pair = (0,0) -> two output pairs (0,0) & (0,0); input pair = (1,1) -> two output pairs (1,1) & (1,1), >= 22 Chebyshev apart, ant exits box or reaches exit)!
 *     - walks passing all 4 2-bit states (b0, b1) in {0,1}^2!
 */

#define W 24
#define H 48
#define NCELLS (W * H)

// Directions: 0=N (0,-1), 1=E (1,0), 2=S (0,1), 3=W (-1,0) -- matching antlib.py!
static const int DX[4] = {0, 1, 0, -1};
static const int DY[4] = {-1, 0, 1, 0};
static const int RIGHT_TURN[4] = {1, 2, 3, 0};
static const int LEFT_TURN[4]  = {3, 0, 1, 2};

static int ENTRY_X = 0, ENTRY_Y = 5, ENTRY_H = 1; // E, matching Copy's entry (0,5) E
static int IN0_X = 8, IN0_Y = 0;                  // [(8,0), (9,0)], matching Copy's in1

static uint64_t walks_enumerated = 0;
static uint64_t walks_visited_in = 0;
static uint64_t walks_two_pairs_v01 = 0;
static uint64_t walks_two_pairs_copy01 = 0;  /* ITEM 4: 01 -> 00 on both, the drawn Copy table */
static uint64_t walks_two_pairs_4states = 0;

// Grid for simulation: expand slightly around 24x48 to detect clean exit
#define GW 64
#define GH 96
#define OX 16
#define OY 16

static int sim_copy(const uint8_t *body_grid, int b0, int b1, uint8_t *out_grid, int *exited_clean) {
    memset(out_grid, 0, GW * GH);
    for (int y = 0; y < H; y++) {
        for (int x = 0; x < W; x++) {
            if (body_grid[y * W + x]) {
                out_grid[(y + OY) * GW + (x + OX)] = 1;
            }
        }
    }
    // Set input pair [(IN0_X, IN0_Y), (IN0_X+1, IN0_Y)]
    out_grid[(IN0_Y + OY) * GW + (IN0_X + OX)] = b0;
    out_grid[(IN0_Y + OY) * GW + (IN0_X + 1 + OX)] = b1;

    int x = ENTRY_X + OX, y = ENTRY_Y + OY, h = ENTRY_H;
    *exited_clean = 0;
    for (int step = 0; step < 600; step++) {
        int idx = y * GW + x;
        uint8_t s = out_grid[idx];
        h = s ? RIGHT_TURN[h] : LEFT_TURN[h];
        out_grid[idx] = !s;
        x += DX[h];
        y += DY[h];
        // Once ant steps outside the 24x48 gate box, treat as gate exit!
        if (x < OX || x >= OX + W || y < OY || y >= OY + H) {
            *exited_clean = 1;
            return 1;
        }
    }
    return 0;
}

static void check_candidate(const uint8_t *body_grid) {
    uint8_t g00[GW * GH], g11[GW * GH];
    int ex00 = 0, ex11 = 0;
    if (!sim_copy(body_grid, 0, 0, g00, &ex00) || !ex00) return;
    if (!sim_copy(body_grid, 1, 1, g11, &ex11) || !ex11) return;

    // Find all horizontal 2-cell register pairs [(x,y),(x+1,y)] inside 24x48 (excluding input pair)
    // that are initially 0 (not in body_grid) and end as (0,0) for input (0,0) and (1,1) for input (1,1)!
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

    // Check if any two output pairs are at least 22 apart (Chebyshev distance between pairs >= 22)
    int found_sep = 0;
    for (int i = 0; i < np && !found_sep; i++) {
        for (int j = i + 1; j < np; j++) {
            // Closest Chebyshev distance between [(px[i],py[i]),(px[i]+1,py[i])] and [(px[j],py[j]),(px[j]+1,py[j])]
            int min_d = 9999;
            for (int dx1 = 0; dx1 <= 1; dx1++) {
                for (int dx2 = 0; dx2 <= 1; dx2++) {
                    int ax = abs((px[i] + dx1) - (px[j] + dx2));
                    int ay = abs(py[i] - py[j]);
                    int d = ax > ay ? ax : ay;
                    if (d < min_d) min_d = d;
                }
            }
            if (min_d >= 22) {
                found_sep = 1;
                break;
            }
        }
    }
    if (!found_sep) return;
    walks_two_pairs_v01++;

    /* ITEM 4 (18 Dec 2026): the drawn Copy does not reproduce all four 2-bit patterns.
       Its table is 00->00, 11->11, 01->00 (it reads the LEFT cell), 10 refused.
       So "is there a fan-out Copy" is not "does it copy all four states"; it is
       "does any walk put two output pairs >= 22 apart for 00, 11 and 01". */
    {
        int ex01 = 0;
        uint8_t g01b[GW * GH];
        if (sim_copy(body_grid, 0, 1, g01b, &ex01) && ex01) {
            int hit = 0;
            for (int i = 0; i < np && !hit; i++) {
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
                    if (min_d < 22) continue;
                    int i0 = (py[i] + OY) * GW + (px[i] + OX);
                    int j0 = (py[j] + OY) * GW + (px[j] + OX);
                    if (g01b[i0] == 0 && g01b[i0 + 1] == 0 &&
                        g01b[j0] == 0 && g01b[j0 + 1] == 0) { hit = 1; break; }
                }
            }
            if (hit) {
                walks_two_pairs_copy01++;
                if (walks_two_pairs_copy01 == 1) {
                    fprintf(stderr, "FIRST COPY-TABLE HIT body cells (x,y):");
                    for (int y = 0; y < H; y++)
                        for (int x = 0; x < W; x++)
                            if (body_grid[y * W + x]) fprintf(stderr, " (%d,%d)", x, y);
                    fprintf(stderr, "\n");
                }
            }
        }
    }

    // Also check all 4 2-bit states (0,1) and (1,0)
    uint8_t g01[GW * GH], g10[GW * GH];
    int ex01 = 0, ex10 = 0;
    if (!sim_copy(body_grid, 0, 1, g01, &ex01) || !ex01) return;
    if (!sim_copy(body_grid, 1, 0, g10, &ex10) || !ex10) return;

    int qx[NCELLS], qy[NCELLS], nq = 0;
    for (int i = 0; i < np; i++) {
        int idx0 = (py[i] + OY) * GW + (px[i] + OX);
        int idx1 = idx0 + 1;
        if (g01[idx0] == 0 && g01[idx1] == 1 && g10[idx0] == 1 && g10[idx1] == 0) {
            qx[nq] = px[i];
            qy[nq] = py[i];
            nq++;
        }
    }
    for (int i = 0; i < nq; i++) {
        for (int j = i + 1; j < nq; j++) {
            int min_d = 9999;
            for (int dx1 = 0; dx1 <= 1; dx1++) {
                for (int dx2 = 0; dx2 <= 1; dx2++) {
                    int ax = abs((qx[i] + dx1) - (qx[j] + dx2));
                    int ay = abs(qy[i] - qy[j]);
                    int d = ax > ay ? ax : ay;
                    if (d < min_d) min_d = d;
                }
            }
            if (min_d >= 22) {
                walks_two_pairs_4states++;
                return;
            }
        }
    }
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
    printf("wrote_two_pairs_sep22_v01: %llu\n", (unsigned long long)walks_two_pairs_v01);
    printf("wrote_two_pairs_sep22_all4: %llu\n", (unsigned long long)walks_two_pairs_4states);
    printf("wrote_two_pairs_sep22_copy_table_01_to_00: %llu\n", (unsigned long long)walks_two_pairs_copy01);
    return 0;
}
