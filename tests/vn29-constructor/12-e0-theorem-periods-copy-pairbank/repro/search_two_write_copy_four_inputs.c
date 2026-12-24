#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

/*
 * Item 3 / chapter 14: the two-write Copy search over all four input pairs.
 *
 * search_two_write_copy.c simulates two inputs only, (0,0) and (1,1), so the copy test the
 * chapter states for mixed pairs, "the left bit carried to both cells", is never exercised by it.
 * This file runs the same bounded search, over the same box, entry, input pair, maxlen and
 * budget, and simulates all four input pairs: (0,0), (0,1), (1,0) and (1,1).
 *
 * It first reproduces the two numbers the committed program prints, and refuses to go on if it
 * cannot:
 *
 *   wrote_two_pairs_sep22_any_exit:        8,050
 *   wrote_two_pairs_sep22_right_edge_east:     0
 *
 * Then it counts the walks that write two clean 2-cell Copy pairs under the copy test the
 * chapter states, for all four inputs at once: one pair position that reads (0,0) under (0,0)
 * and (0,1), and (1,1) under (1,0) and (1,1) - the left bit carried to both cells - with the
 * two pairs at least 22 apart. Both exit criteria are counted: any wall crossed, and the right
 * edge heading East at one row for all four inputs.
 *
 * Nothing here is adjusted to fit the committed numbers. If they do not reproduce, that
 * disagreement is the finding and the program says so and exits non-zero.
 */

#define W 24
#define H 48
#define NCELLS (W * H)

static const int DX[4] = {0, 1, 0, -1};
static const int DY[4] = {-1, 0, 1, 0};
static const int RIGHT_TURN[4] = {1, 2, 3, 0};
static const int LEFT_TURN[4]  = {3, 0, 1, 2};

static int ENTRY_X = 0, ENTRY_Y = 5, ENTRY_H = 1; /* East, Copy's entry (0,5) E */
static int IN0_X = 8, IN0_Y = 0;                  /* [(8,0), (9,0)], Copy's input pair */

static uint64_t walks_enumerated = 0;
static uint64_t walks_visited_in = 0;
/* the committed program's two numbers, reproduced here first */
static uint64_t legacy_any_exit = 0;
static uint64_t legacy_right_edge_east = 0;
/* this program's counts: two clean pairs under the four-input left-bit test */
static uint64_t four_any_exit = 0;
static uint64_t four_right_edge_east = 0;
/* per-input diagnostics: two clean pairs for that input alone, any exit */
static uint64_t per_input[4] = {0, 0, 0, 0};
/* how often the four simulations differ from each other at all, so the per-input counts can be
   read: 00 and 01 agree on every candidate only if the ant never reads the second input cell */
static uint64_t diff_00_01 = 0, diff_00_10 = 0, diff_00_11 = 0;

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

/* A pair of horizontally adjacent cells the walk does not use, away from the input row. */
static int pair_is_free(const uint8_t *body_grid, int x, int y) {
    if (y == IN0_Y && (x == IN0_X || x == IN0_X - 1 || x == IN0_X + 1)) return 0;
    return !body_grid[y * W + x] && !body_grid[y * W + x + 1];
}

/* two candidate pairs at least 22 apart, Chebyshev, over the ends of each pair */
static int two_pairs_apart(const int *px, const int *py, int np) {
    for (int i = 0; i < np; i++) {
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
            if (min_d >= 22) return 1;
        }
    }
    return 0;
}

static void check_candidate(const uint8_t *body_grid) {
    static uint8_t g[4][GW * GH];
    int ex[4][3];
    /* input order: 00, 01, 10, 11 */
    static const int B0[4] = {0, 0, 1, 1};
    static const int B1[4] = {0, 1, 0, 1};

    for (int k = 0; k < 4; k++) {
        if (!sim_copy(body_grid, B0[k], B1[k], g[k], &ex[k][0], &ex[k][1], &ex[k][2])) return;
    }

    if (memcmp(g[0], g[1], GW * GH)) diff_00_01++;
    if (memcmp(g[0], g[2], GW * GH)) diff_00_10++;
    if (memcmp(g[0], g[3], GW * GH)) diff_00_11++;

    /* the committed program's test: pairs reading (0,0) under 00 and (1,1) under 11 */
    {
        int px[NCELLS], py[NCELLS], np = 0;
        for (int y = 0; y < H; y++) {
            for (int x = 0; x < W - 1; x++) {
                if (!pair_is_free(body_grid, x, y)) continue;
                int i0 = (y + OY) * GW + (x + OX);
                if (g[0][i0] == 0 && g[0][i0 + 1] == 0 &&
                    g[3][i0] == 1 && g[3][i0 + 1] == 1) {
                    px[np] = x; py[np] = y; np++;
                }
            }
        }
        if (two_pairs_apart(px, py, np)) {
            legacy_any_exit++;
            if (ex[0][0] == W && ex[0][2] == 1 && ex[3][0] == W && ex[3][2] == 1 &&
                ex[0][1] == ex[3][1]) {
                legacy_right_edge_east++;
            }
        }
    }

    /* per input: two clean pairs for that input alone, (v,v) for input (v,w) */
    for (int k = 0; k < 4; k++) {
        int px[NCELLS], py[NCELLS], np = 0;
        for (int y = 0; y < H; y++) {
            for (int x = 0; x < W - 1; x++) {
                if (!pair_is_free(body_grid, x, y)) continue;
                int i0 = (y + OY) * GW + (x + OX);
                if (g[k][i0] == B0[k] && g[k][i0 + 1] == B0[k]) {
                    px[np] = x; py[np] = y; np++;
                }
            }
        }
        if (two_pairs_apart(px, py, np)) per_input[k]++;
    }

    /* the chapter's copy test over all four inputs: the left bit carried to both cells */
    {
        int px[NCELLS], py[NCELLS], np = 0;
        for (int y = 0; y < H; y++) {
            for (int x = 0; x < W - 1; x++) {
                if (!pair_is_free(body_grid, x, y)) continue;
                int i0 = (y + OY) * GW + (x + OX);
                int ok = 1;
                for (int k = 0; k < 4; k++) {
                    int v = B0[k];                    /* the left bit of the input pair */
                    if (g[k][i0] != v || g[k][i0 + 1] != v) { ok = 0; break; }
                }
                if (ok) { px[np] = x; py[np] = y; np++; }
            }
        }
        if (two_pairs_apart(px, py, np)) {
            four_any_exit++;
            int same_row = 1;
            for (int k = 1; k < 4; k++) {
                if (!(ex[k][0] == W && ex[k][2] == 1 && ex[k][1] == ex[0][1])) same_row = 0;
            }
            if (same_row && ex[0][0] == W && ex[0][2] == 1) four_right_edge_east++;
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
    printf("\nreproduction of search_two_write_copy.c, inputs (0,0) and (1,1) only:\n");
    printf("wrote_two_pairs_sep22_any_exit: %llu\n", (unsigned long long)legacy_any_exit);
    printf("wrote_two_pairs_sep22_right_edge_east: %llu\n", (unsigned long long)legacy_right_edge_east);
    printf("\nall four input pairs, the left bit carried to both cells of each pair:\n");
    printf("wrote_two_pairs_sep22_any_exit_four_inputs: %llu\n", (unsigned long long)four_any_exit);
    printf("wrote_two_pairs_sep22_right_edge_east_four_inputs: %llu\n",
           (unsigned long long)four_right_edge_east);
    printf("\nper input, two clean pairs for that input alone, any exit:\n");
    printf("  input (0,0): %llu\n", (unsigned long long)per_input[0]);
    printf("  input (0,1): %llu\n", (unsigned long long)per_input[1]);
    printf("  input (1,0): %llu\n", (unsigned long long)per_input[2]);
    printf("  input (1,1): %llu\n", (unsigned long long)per_input[3]);
    printf("\nhow often the four simulations differ at all:\n");
    printf("  (0,0) vs (0,1): %llu\n", (unsigned long long)diff_00_01);
    printf("  (0,0) vs (1,0): %llu\n", (unsigned long long)diff_00_10);
    printf("  (0,0) vs (1,1): %llu\n", (unsigned long long)diff_00_11);
    printf("\nexit: right edge x=%d heading East, one row for all four inputs\n", W);

    if (legacy_any_exit != 8050 || legacy_right_edge_east != 0) {
        printf("\nDISCREPANCY: the committed program's numbers did not reproduce (%llu and %llu, "
               "expected 8050 and 0). The numbers above are not to be used.\n",
               (unsigned long long)legacy_any_exit, (unsigned long long)legacy_right_edge_east);
        return 2;
    }
    printf("\nreproduced the committed program: 8050 on any exit, 0 on the right edge east.\n");
    return 0;
}
