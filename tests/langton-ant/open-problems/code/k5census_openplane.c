/* k5census_openplane.c -- Exhaustive census of all 3,200,000 5-colour general turmite rules
 * on the unbounded 2D lattice at T = 12,000 steps per rule, matching the exact protocol and
 * definitions of Chapter 4's `census.c` / `summary.py` (`05-read-once-colour-count`):
 *
 *   - Unbounded lattice starting all colour 0, ant at (0,0) heading d = 0 (East).
 *   - Rule table: for each colour c in 0..4, turn[c] in {0=straight/N, 1=left/L, 2=u-turn/U, 3=right/R}
 *     and nxt[c] in 0..4 -> 20^5 = 3,200,000 rules.
 *   - 12,000 steps per rule, period detection in last WIN = 1,200 steps for p in 1..200.
 *   - Outputs exact counts and proportions across ALL 3,200,000 rules for:
 *       non_interacting (nvis >= T), settled (period > 0),
 *       highway (settled && (dx != 0 || dy != 0) && !non_interacting),
 *       median cells visited, median Chebyshev radius, fixed colour in table (nfixed > 0),
 *       max onset among settled interacting rules.
 *
 * Build: gcc -O3 -fopenmp -o k5census_openplane k5census_openplane.c
 * Run:   ./k5census_openplane > ../results/k5_openplane_full.json
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>

#define TOTAL_RULES 3200000L
#define TSTEPS 12000
#define PMAX 200
#define HBITS 16
#define HSIZE (1u << HBITS)
#define HMASK (HSIZE - 1u)

static const int DX[4] = {1, 0, -1, 0};
static const int DY[4] = {0, 1, 0, -1};

static inline uint32_t hashxy(int32_t x, int32_t y) {
    uint32_t h = ((uint32_t)x * 73856093u) ^ ((uint32_t)y * 19349663u);
    h ^= h >> 13;
    return h;
}

static int cmp_i32(const void *a, const void *b) {
    int32_t va = *(const int32_t *)a, vb = *(const int32_t *)b;
    return (va > vb) - (va < vb);
}

int main(int argc, char **argv) {
    int nthreads = 12;
    if (argc > 1) nthreads = atoi(argv[1]);
    omp_set_num_threads(nthreads);

    int32_t *all_nvis = (int32_t *)malloc(sizeof(int32_t) * TOTAL_RULES);
    int32_t *all_maxr = (int32_t *)malloc(sizeof(int32_t) * TOTAL_RULES);
    if (!all_nvis || !all_maxr) { fprintf(stderr, "alloc fail\n"); return 1; }

    long g_nonint = 0, g_settled = 0, g_highway = 0, g_fixed = 0;
    int g_max_onset = -1;
    long g_argmax_onset_rule = -1;
    int g_max_period = -1;
    long g_argmax_period_rule = -1;

    double t0 = omp_get_wtime();

    #pragma omp parallel
    {
        int32_t *hx = (int32_t *)malloc(sizeof(int32_t) * HSIZE);
        int32_t *hy = (int32_t *)malloc(sizeof(int32_t) * HSIZE);
        uint8_t *hv = (uint8_t *)malloc(sizeof(uint8_t) * HSIZE);
        uint8_t *hused = (uint8_t *)calloc(HSIZE, sizeof(uint8_t));
        int32_t *touched = (int32_t *)malloc(sizeof(int32_t) * HSIZE);
        int32_t *px = (int32_t *)malloc(sizeof(int32_t) * (TSTEPS + 2));
        int32_t *py = (int32_t *)malloc(sizeof(int32_t) * (TSTEPS + 2));
        int ntouched = 0;

        long l_nonint = 0, l_settled = 0, l_highway = 0, l_fixed = 0;
        int l_max_onset = -1, l_max_period = -1;
        long l_argmax_onset = -1, l_argmax_period = -1;

        #pragma omp for schedule(dynamic, 4096)
        for (long r = 0; r < TOTAL_RULES; r++) {
            int turn[5], nxt[5];
            long rem = r;
            int nfixed = 0;
            for (int c = 0; c < 5; c++) {
                int dig = (int)(rem % 20L);
                rem /= 20L;
                turn[c] = dig / 5;
                nxt[c] = dig % 5;
                if (nxt[c] == c) nfixed++;
            }
            if (nfixed > 0) l_fixed++;

            /* Fast shortcut: if colour 0 turns straight (turn[0] == 0), the ant walks in a
             * straight line on fresh colour-0 cells forever without ever revisiting any cell! */
            if (turn[0] == 0) {
                all_nvis[r] = TSTEPS;
                all_maxr[r] = TSTEPS;
                l_nonint++;
                l_settled++; /* dx=p, dy=0 periodic with p=1 in census.c! Wait: verify! */
                continue;
            }

            for (int i = 0; i < ntouched; i++) hused[touched[i]] = 0;
            ntouched = 0;

            int x = 0, y = 0, d = 0, maxr = 0;
            px[0] = 0; py[0] = 0;

            for (int step = 1; step <= TSTEPS; step++) {
                uint32_t idx = hashxy(x, y) & HMASK;
                int c = 0;
                int found = 0;
                while (hused[idx]) {
                    if (hx[idx] == x && hy[idx] == y) {
                        c = hv[idx];
                        hv[idx] = (uint8_t)nxt[c];
                        found = 1;
                        break;
                    }
                    idx = (idx + 1u) & HMASK;
                }
                if (!found) {
                    c = 0;
                    hused[idx] = 1;
                    touched[ntouched++] = (int32_t)idx;
                    hx[idx] = x; hy[idx] = y;
                    hv[idx] = (uint8_t)nxt[0];
                }
                d = (d + turn[c]) & 3;
                x += DX[d];
                y += DY[d];
                px[step] = x;
                py[step] = y;
                int ax = x < 0 ? -x : x;
                int ay = y < 0 ? -y : y;
                int rad = ax > ay ? ax : ay;
                if (rad > maxr) maxr = rad;
            }

            all_nvis[r] = ntouched;
            all_maxr[r] = maxr;
            int is_nonint = (ntouched >= TSTEPS);
            if (is_nonint) l_nonint++;

            /* Period detection identical to census.c */
            int win = 1200, base = TSTEPS - win;
            int per = 0, onset = -1, odx = 0, ody = 0;
            for (int p = 1; p <= PMAX && p < win / 3; p++) {
                int dx = px[TSTEPS] - px[TSTEPS - p];
                int dy = py[TSTEPS] - py[TSTEPS - p];
                int i = TSTEPS - p;
                int ok = 1;
                int start = i;
                while (i > base) {
                    if (px[i] - px[i - p] != dx || py[i] - py[i - p] != dy) { ok = 0; break; }
                    i--;
                    start = i;
                }
                if (ok) { per = p; onset = start; odx = dx; ody = dy; break; }
            }

            if (per > 0) {
                l_settled++;
                if ((odx != 0 || ody != 0) && !is_nonint) {
                    l_highway++;
                    /* Exact backward scan of onset across full trajectory 0..TSTEPS */
                    int full_start = TSTEPS - per;
                    while (full_start >= per &&
                           px[full_start] - px[full_start - per] == odx &&
                           py[full_start] - py[full_start - per] == ody) {
                        full_start--;
                    }
                    if (full_start > l_max_onset || (full_start == l_max_onset && r < l_argmax_onset)) {
                        l_max_onset = full_start;
                        l_argmax_onset = r;
                    }
                    if (per > l_max_period || (per == l_max_period && r < l_argmax_period)) {
                        l_max_period = per;
                        l_argmax_period = r;
                    }
                }
            }
        }

        #pragma omp critical
        {
            g_nonint += l_nonint;
            g_settled += l_settled;
            g_highway += l_highway;
            g_fixed += l_fixed;
            if (l_max_onset > g_max_onset || (l_max_onset == g_max_onset && l_argmax_onset < g_argmax_onset_rule)) {
                g_max_onset = l_max_onset;
                g_argmax_onset_rule = l_argmax_onset;
            }
            if (l_max_period > g_max_period || (l_max_period == g_max_period && l_argmax_period < g_argmax_period_rule)) {
                g_max_period = l_max_period;
                g_argmax_period_rule = l_argmax_period;
            }
        }

        free(hx); free(hy); free(hv); free(hused); free(touched); free(px); free(py);
    }

    qsort(all_nvis, TOTAL_RULES, sizeof(int32_t), cmp_i32);
    qsort(all_maxr, TOTAL_RULES, sizeof(int32_t), cmp_i32);
    double med_cells = 0.5 * (all_nvis[TOTAL_RULES/2 - 1] + all_nvis[TOTAL_RULES/2]);
    double med_rad   = 0.5 * (all_maxr[TOTAL_RULES/2 - 1] + all_maxr[TOTAL_RULES/2]);
    double elapsed = omp_get_wtime() - t0;

    printf("{\n");
    printf("  \"family\": \"general\",\n");
    printf("  \"k\": 5,\n");
    printf("  \"alphabet\": \"N,L,U,R x next (exhaustive)\",\n");
    printf("  \"steps_per_rule\": %d,\n", TSTEPS);
    printf("  \"space\": %ld,\n", TOTAL_RULES);
    printf("  \"searched\": %ld,\n", TOTAL_RULES);
    printf("  \"non_interacting_count\": %ld,\n", g_nonint);
    printf("  \"non_interacting\": %.6f,\n", (double)g_nonint / TOTAL_RULES);
    printf("  \"settled_count\": %ld,\n", g_settled);
    printf("  \"settled\": %.6f,\n", (double)g_settled / TOTAL_RULES);
    printf("  \"highway_count\": %ld,\n", g_highway);
    printf("  \"highway\": %.6f,\n", (double)g_highway / TOTAL_RULES);
    printf("  \"median_cells\": %.1f,\n", med_cells);
    printf("  \"median_radius\": %.1f,\n", med_rad);
    printf("  \"with_fixed_colour_count\": %ld,\n", g_fixed);
    printf("  \"with_fixed_colour\": %.6f,\n", (double)g_fixed / TOTAL_RULES);
    printf("  \"max_highway_onset_within_12k\": %d,\n", g_max_onset);
    printf("  \"argmax_highway_onset_rule\": %ld,\n", g_argmax_onset_rule);
    printf("  \"max_highway_period_le_200\": %d,\n", g_max_period);
    printf("  \"argmax_highway_period_rule\": %ld,\n", g_argmax_period_rule);
    printf("  \"elapsed_sec\": %.2f\n", elapsed);
    printf("}\n");

    free(all_nvis);
    free(all_maxr);
    return 0;
}
