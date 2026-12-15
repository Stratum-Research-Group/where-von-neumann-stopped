/* search_sideways_copy.c -- Walk enumeration for a sideways Copy gate (Item 4, Chapter 11).
 *
 * Adapted directly from tests/vn29-constructor/12-e0-theorem-periods-copy-pairbank/repro/
 * search_two_write_copy.c per 04-sideways-tape-gate.txt lines 38-47:
 *   "tests/vn29-constructor/12-e0-theorem-periods-copy-pairbank/repro/search_two_write_copy.c
 *    with the second register constrained to the first register's row."
 *
 * Evaluates all self-avoiding walks up to maxlen=60 (budget=5,000,000) in a 24 x 48 box
 * from entry (0,5) East with input pair [(8,0),(9,0)] (chaining offset -3, odd):
 *
 *   1. Bounded-box simulation (matching gatekit/gate.py's box exit x<0, x>=W, y<0, y>=H):
 *      - sideways_box_v01: writes at least one boundary same-row pair [(x_out, 0),(x_out+1, 0)]
 *        (x_out > 9) on input (0,0)->(0,0) and (1,1)->(1,1);
 *      - sideways_box_same_exit_pose: same, with identical exit (x, y, heading) on v=0 and v=1;
 *      - sideways_box_right_edge_east: same, exiting the right boundary (x = W, heading East)
 *        so the gate advances horizontally in +x to chain into the next sideways stage;
 *      - sideways_box_all4_leftbit: copies left bit across all 4 pairs (00,01,10,11).
 *   2. Unbounded open-plane simulation (matching antlib.py, no artificial y < 0 clipping):
 *      - sideways_open_right_edge_east: ant reaches right edge x = W at identical (W, y_exit, E)
 *        on v=0 and v=1 without colliding with a neighbour shifted by +(x_out - 8, 0), and
 *        writes [(x_out, 0), (x_out + 1, 0)] = (v, v).
 *
 * Build: gcc -O3 -o search_sideways_copy search_sideways_copy.c
 * Run:   ./search_sideways_copy [maxlen=60] [budget=5000000]
 */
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

static int ENTRY_X = 0, ENTRY_Y = 5, ENTRY_H = 1; /* East; offset (0-8)+(5-0) = -3, odd */
static int IN0_X = 8, IN0_Y = 0;                  /* [(8,0), (9,0)] on top boundary row 0 */

static uint64_t walks_enumerated = 0;
static uint64_t walks_visited_in = 0;
static uint64_t sideways_box_v01 = 0;
static uint64_t sideways_box_same_exit_pose = 0;
static uint64_t sideways_box_right_edge_east = 0;
static uint64_t sideways_box_all4_leftbit = 0;
static uint64_t sideways_open_right_edge_east = 0;
static uint64_t sideways_open_tileable_no_overlap = 0;

#define GW 96
#define GH 128
#define OX 32
#define OY 32

static int sim_box(const uint8_t *body_grid, int b0, int b1, uint8_t *out_grid,
                   int *ex_x, int *ex_y, int *ex_h) {
    memset(out_grid, 0, GW * GH);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++)
            if (body_grid[y * W + x]) out_grid[(y + OY) * GW + (x + OX)] = 1;
    out_grid[(IN0_Y + OY) * GW + (IN0_X + OX)] = (uint8_t)b0;
    out_grid[(IN0_Y + OY) * GW + (IN0_X + 1 + OX)] = (uint8_t)b1;

    int x = ENTRY_X + OX, y = ENTRY_Y + OY, h = ENTRY_H;
    for (int step = 0; step < 600; step++) {
        int idx = y * GW + x;
        uint8_t s = out_grid[idx];
        h = s ? RIGHT_TURN[h] : LEFT_TURN[h];
        out_grid[idx] = !s;
        x += DX[h]; y += DY[h];
        if (x < OX || x >= OX + W || y < OY || y >= OY + H) {
            *ex_x = x - OX; *ex_y = y - OY; *ex_h = h;
            return 1;
        }
    }
    return 0;
}

static int sim_open_right(const uint8_t *body_grid, int b0, int b1, uint8_t *out_grid, int *ex_y, int *max_lx) {
    memset(out_grid, 0, GW * GH);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++)
            if (body_grid[y * W + x]) out_grid[(y + OY) * GW + (x + OX)] = 1;
    out_grid[(IN0_Y + OY) * GW + (IN0_X + OX)] = (uint8_t)b0;
    out_grid[(IN0_Y + OY) * GW + (IN0_X + 1 + OX)] = (uint8_t)b1;

    int x = ENTRY_X + OX, y = ENTRY_Y + OY, h = ENTRY_H;
    *max_lx = 0;
    for (int step = 0; step < 600; step++) {
        if (x < 2 || x >= GW - 2 || y < 2 || y >= GH - 2) return 0;
        if (x - OX > *max_lx) *max_lx = x - OX;
        int idx = y * GW + x;
        uint8_t s = out_grid[idx];
        h = s ? RIGHT_TURN[h] : LEFT_TURN[h];
        out_grid[idx] = !s;
        x += DX[h]; y += DY[h];
        if (x == OX + W && h == 1) {
            *ex_y = y - OY;
            return 1;
        }
    }
    return 0;
}

static void check_candidate(const uint8_t *body_grid) {
    /* 1. Box-exit check */
    uint8_t g00[GW * GH], g11[GW * GH];
    int x0 = 0, y0 = 0, h0 = 0, x1 = 0, y1 = 0, h1 = 0;
    if (sim_box(body_grid, 0, 0, g00, &x0, &y0, &h0) &&
        sim_box(body_grid, 1, 1, g11, &x1, &y1, &h1)) {
        int cand_x[W], ncand = 0;
        int y = IN0_Y;
        for (int x = IN0_X + 2; x < W - 1; x++) {
            if (body_grid[y * W + x] || body_grid[y * W + x + 1]) continue;
            int idx0 = (y + OY) * GW + (x + OX);
            if (g00[idx0] == 0 && g00[idx0 + 1] == 0 && g11[idx0] == 1 && g11[idx0 + 1] == 1) {
                cand_x[ncand++] = x;
            }
        }
        if (ncand > 0) {
            sideways_box_v01++;
            if (x0 == x1 && y0 == y1 && h0 == h1) {
                sideways_box_same_exit_pose++;
                if (x0 == W && h0 == 1) sideways_box_right_edge_east++;
            }
            uint8_t g01[GW * GH], g10[GW * GH];
            int xa, ya, ha, xb, yb, hb;
            if (sim_box(body_grid, 0, 1, g01, &xa, &ya, &ha) &&
                sim_box(body_grid, 1, 0, g10, &xb, &yb, &hb)) {
                for (int i = 0; i < ncand; i++) {
                    int idx0 = (y + OY) * GW + (cand_x[i] + OX);
                    if (g01[idx0] == 0 && g01[idx0 + 1] == 0 && g10[idx0] == 1 && g10[idx0 + 1] == 1) {
                        sideways_box_all4_leftbit++;
                        break;
                    }
                }
            }
        }
    }

    /* 2. Unbounded open-plane right-edge East exit check */
    int oy0 = 0, oy1 = 0, mx0 = 0, mx1 = 0;
    if (sim_open_right(body_grid, 0, 0, g00, &oy0, &mx0) &&
        sim_open_right(body_grid, 1, 1, g11, &oy1, &mx1) && oy0 == oy1) {
        int y = IN0_Y;
        int hit_re = 0, hit_tile = 0;
        int max_body_x = 0;
        for (int by = 0; by < H; by++)
            for (int bx = 0; bx < W; bx++)
                if (body_grid[by * W + bx] && bx > max_body_x) max_body_x = bx;
        for (int x = IN0_X + 2; x < W - 1; x++) {
            if (body_grid[y * W + x] || body_grid[y * W + x + 1]) continue;
            int idx0 = (y + OY) * GW + (x + OX);
            if (g00[idx0] == 0 && g00[idx0 + 1] == 0 && g11[idx0] == 1 && g11[idx0 + 1] == 1) {
                hit_re = 1;
                int shift = x - IN0_X;
                /* Non-overlapping sideways port requirement: body must fit in x < shift */
                if (max_body_x < shift) hit_tile = 1;
            }
        }
        if (hit_re) sideways_open_right_edge_east++;
        if (hit_tile) sideways_open_tileable_no_overlap++;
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

    printf("{\n");
    printf("  \"box\": [%d, %d],\n", W, H);
    printf("  \"entry\": [%d, %d],\n", ENTRY_X, ENTRY_Y);
    printf("  \"entry_heading\": \"E\",\n");
    printf("  \"input_pair\": [[%d, %d], [%d, %d]],\n", IN0_X, IN0_Y, IN0_X + 1, IN0_Y);
    printf("  \"chaining_offset\": %d,\n", (ENTRY_X - IN0_X) + (ENTRY_Y - IN0_Y));
    printf("  \"row_constraint\": \"output pair [(x_out, 0), (x_out+1, 0)] on input register row y=0 with x_out > 9\",\n");
    printf("  \"maxlen\": %d,\n", MAXLEN);
    printf("  \"walk_budget\": %llu,\n", (unsigned long long)BUDGET);
    printf("  \"walks_enumerated\": %llu,\n", (unsigned long long)walks_enumerated);
    printf("  \"walks_visited_input_pair\": %llu,\n", (unsigned long long)walks_visited_in);
    printf("  \"sideways_box_v01\": %llu,\n", (unsigned long long)sideways_box_v01);
    printf("  \"sideways_box_same_exit_pose\": %llu,\n", (unsigned long long)sideways_box_same_exit_pose);
    printf("  \"sideways_box_right_edge_east\": %llu,\n", (unsigned long long)sideways_box_right_edge_east);
    printf("  \"sideways_box_all4_leftbit\": %llu,\n", (unsigned long long)sideways_box_all4_leftbit);
    printf("  \"sideways_open_right_edge_east\": %llu,\n", (unsigned long long)sideways_open_right_edge_east);
    printf("  \"sideways_open_tileable_no_overlap\": %llu\n", (unsigned long long)sideways_open_tileable_no_overlap);
    printf("}\n");
    return 0;
}
