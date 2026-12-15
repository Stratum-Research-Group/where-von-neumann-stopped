/* k5census_exact.c -- Exhaustive uncapped census of all 3,200,000 5-colour turmite rules
 * on the 3x3 torus (protocol of k5census.c, with direct-indexed 70,312,500-state cycle
 * table per thread so censored = 0 and hash-table saturation is impossible).
 *
 * State space on 3x3 torus:
 *   9 cells in {0..4} -> 5^9 = 1,953,125 board states
 *   9 positions x 4 headings = 36 ant states
 *   Total states = 36 * 1,953,125 = 70,312,500.
 *
 * Also supports --cap C (if C <= 0, uncapped = 70,312,501 so every rule terminates at its
 * exact first state repeat, yielding both exact transient onset t and exact cycle period).
 *
 * Build: gcc -O3 -fopenmp -o k5census_exact k5census_exact.c
 * Run:   ./k5census_exact [--cap 0] [--threads 12]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>

#define TOTAL_RULES 3200000u
#define BOARD_SPACE 1953125u
#define STATE_SPACE (36u * BOARD_SPACE) /* 70,312,500 */

static const uint32_t POW5[9] = {
    1u, 5u, 25u, 125u, 625u, 3125u, 15625u, 78125u, 390625u
};

/* Precomputed torus step table: NEXT_POS[pos][dir] for 3x3 torus, dir: 0=E,1=S,2=W,3=N */
static int NEXT_POS[9][4];

static void init_tables(void) {
    static const int dxs[4] = {1, 0, -1, 0};
    static const int dys[4] = {0, 1, 0, -1};
    for (int y = 0; y < 3; y++) {
        for (int x = 0; x < 3; x++) {
            int p = y * 3 + x;
            for (int d = 0; d < 4; d++) {
                int nx = (x + dxs[d] + 3) % 3;
                int ny = (y + dys[d] + 3) % 3;
                NEXT_POS[p][d] = ny * 3 + nx;
            }
        }
    }
}

static inline void decode_rule(uint32_t r, int *turn, int *wr) {
    uint32_t t = r % 1024u;
    uint32_t w = r / 1024u;
    for (int c = 0; c < 5; c++) {
        turn[c] = (int)(t % 4u); t /= 4u;
        wr[c]   = (int)(w % 5u); w /= 5u;
    }
}

typedef struct {
    long long onset;
    long long period;
    uint32_t rule;
} TopEntry;

static void insert_top(TopEntry *top, int kmax, long long val, long long aux, uint32_t rule) {
    for (int q = 0; q < kmax; q++) {
        if (val > top[q].onset || (val == top[q].onset && rule < top[q].rule)) {
            for (int z = kmax - 1; z > q; z--) top[z] = top[z - 1];
            top[q].onset = val;
            top[q].period = aux;
            top[q].rule = rule;
            break;
        }
    }
}

int main(int argc, char **argv) {
    long long cap = 0; /* 0 = uncapped (exact state repeat) */
    int nthreads = 6;  /* 6 threads x 281 MB = 1.68 GB RAM, fast and cache-friendly */
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--cap")) cap = atoll(argv[++i]);
        else if (!strcmp(argv[i], "--threads")) nthreads = atoi(argv[++i]);
        else { fprintf(stderr, "bad arg %s\n", argv[i]); return 2; }
    }
    long long eff_cap = (cap > 0) ? cap : (long long)(STATE_SPACE + 1u);
    init_tables();

    static const long long thr[9] = {
        1000, 10000, 50000, 100000, 150000, 200000, 500000, 1000000, 5000000
    };

    long long g_censored = 0;
    double g_sum_onset = 0.0;
    double g_sum_period = 0.0;
    long long g_hist_onset[28]; memset(g_hist_onset, 0, sizeof g_hist_onset);
    long long g_hist_period[28]; memset(g_hist_period, 0, sizeof g_hist_period);
    long long g_over[9]; memset(g_over, 0, sizeof g_over);
    TopEntry g_top_onset[10];
    TopEntry g_top_period[10];
    TopEntry g_top_total[10];
    for (int i = 0; i < 10; i++) {
        g_top_onset[i] = (TopEntry){-1, 0, 0};
        g_top_period[i] = (TopEntry){-1, 0, 0};
        g_top_total[i] = (TopEntry){-1, 0, 0};
    }

    omp_set_num_threads(nthreads);
    double t0 = omp_get_wtime();

    #pragma omp parallel
    {
        /* Allocate per-thread direct-indexed stamp table:
         * Use uint32_t seen_gen[STATE_SPACE] so checking repeat is O(1) with 0 collisions!
         * Once a repeat state S_rep is found at step T, re-run from start until S_rep is hit at t0:
         * then transient onset = t0, cycle period = T - t0, total first-repeat step = T!
         * Wait: let's check what k5census.c calls `onset`!
         * Look at k5census.c lines 65-71:
         *   for (t = 0; t < cap; t++) {
         *     if (seenstep[h] == gen && seen[h] == key) break; // state repeated: t = onset!
         *     seenstep[h] = gen; seen[h] = key;
         *     step();
         *   }
         * IMPORTANT! In k5census.c, `t` at break is the FIRST REPEAT STEP `T = transient + period`
         * (because it breaks when `key` was seen at ANY earlier step `t0 < t`, so `t` is the total
         * distinct states visited before the first repeat, i.e. rho = t0 + period!).
         * By re-walking to `key`, we measure ALL THREE EXACTLY:
         *   1. `first_repeat` (= k5census.c's `t`, compatible 1-for-1 with k5census.c!)
         *   2. `transient` (`t0`, steps strictly before entering the cycle)
         *   3. `period` (`T - t0`, exact cycle length)
         */
        uint32_t *seen_gen = (uint32_t *)calloc(STATE_SPACE, sizeof(uint32_t));
        if (!seen_gen) {
            fprintf(stderr, "thread alloc failed\n");
            exit(3);
        }
        uint32_t gen = 0;

        long long l_cens = 0;
        double l_sum_rep = 0.0, l_sum_per = 0.0;
        long long l_hist_rep[28]; memset(l_hist_rep, 0, sizeof l_hist_rep);
        long long l_hist_per[28]; memset(l_hist_per, 0, sizeof l_hist_per);
        long long l_over[9]; memset(l_over, 0, sizeof l_over);
        TopEntry l_top_rep[10], l_top_trans[10], l_top_per[10];
        for (int i = 0; i < 10; i++) {
            l_top_rep[i] = (TopEntry){-1, 0, 0};
            l_top_trans[i] = (TopEntry){-1, 0, 0};
            l_top_per[i] = (TopEntry){-1, 0, 0};
        }

        #pragma omp for schedule(dynamic, 4096)
        for (uint32_t r = 0; r < TOTAL_RULES; r++) {
            int turn[5], wr[5];
            decode_rule(r, turn, wr);

            gen++;
            if (gen == 0) {
                memset(seen_gen, 0, STATE_SPACE * sizeof(uint32_t));
                gen = 1;
            }

            uint8_t board[9] = {0,0,0,0,0,0,0,0,0};
            uint32_t bcode = 0;
            int pos = 4; /* (1,1) centre */
            int d = 0;   /* 0=E */

            long long t = 0;
            uint32_t rep_idx = 0;
            int cens = 0;
            for (t = 0; t < eff_cap; t++) {
                uint32_t idx = bcode * 36u + (uint32_t)(pos * 4 + d);
                if (seen_gen[idx] == gen) {
                    rep_idx = idx;
                    break;
                }
                seen_gen[idx] = gen;

                int c = board[pos];
                int tn = turn[c];
                if (tn == 0) d = (d + 1) & 3;
                else if (tn == 1) d = (d + 3) & 3;
                else if (tn == 2) d = (d + 2) & 3;

                int nc = wr[c];
                if (nc != c) {
                    bcode += (uint32_t)(nc - c) * POW5[pos];
                    board[pos] = (uint8_t)nc;
                }
                pos = NEXT_POS[pos][d];
            }

            long long trans = t, period = 0;
            if (t >= eff_cap) {
                cens = 1;
                l_cens++;
            } else if (cap == 0) {
                /* Compute exact transient t0 and period = t - t0 by walking from 0 to rep_idx */
                uint8_t b2[9] = {0,0,0,0,0,0,0,0,0};
                uint32_t bc2 = 0;
                int p2 = 4, d2 = 0;
                long long t0_step = 0;
                for (t0_step = 0; t0_step < t; t0_step++) {
                    uint32_t idx2 = bc2 * 36u + (uint32_t)(p2 * 4 + d2);
                    if (idx2 == rep_idx) break;
                    int c = b2[p2];
                    int tn = turn[c];
                    if (tn == 0) d2 = (d2 + 1) & 3;
                    else if (tn == 1) d2 = (d2 + 3) & 3;
                    else if (tn == 2) d2 = (d2 + 2) & 3;
                    int nc = wr[c];
                    if (nc != c) {
                        bc2 += (uint32_t)(nc - c) * POW5[p2];
                        b2[p2] = (uint8_t)nc;
                    }
                    p2 = NEXT_POS[p2][d2];
                }
                trans = t0_step;
                period = t - t0_step;
            }

            l_sum_rep += (double)t;
            l_sum_per += (double)period;

            int b = 0; long long tt = t; while (tt > 1) { tt >>= 1; b++; }
            if (b > 27) b = 27;
            l_hist_rep[b]++;

            int bp = 0; long long pp = period; while (pp > 1) { pp >>= 1; bp++; }
            if (bp > 27) bp = 27;
            l_hist_per[bp]++;

            for (int q = 0; q < 9; q++) if (t >= thr[q]) l_over[q]++;

            insert_top(l_top_rep, 10, t, trans, r);
            if (cap == 0) {
                insert_top(l_top_trans, 10, trans, period, r);
                insert_top(l_top_per, 10, period, trans, r);
            }
        }

        #pragma omp critical
        {
            g_censored += l_cens;
            g_sum_onset += l_sum_rep;
            g_sum_period += l_sum_per;
            for (int i = 0; i < 28; i++) {
                g_hist_onset[i] += l_hist_rep[i];
                g_hist_period[i] += l_hist_per[i];
            }
            for (int q = 0; q < 9; q++) g_over[q] += l_over[q];
            for (int q = 0; q < 10; q++) {
                if (l_top_rep[q].onset >= 0)
                    insert_top(g_top_total, 10, l_top_rep[q].onset, l_top_rep[q].period, l_top_rep[q].rule);
                if (cap == 0 && l_top_trans[q].onset >= 0)
                    insert_top(g_top_onset, 10, l_top_trans[q].onset, l_top_trans[q].period, l_top_trans[q].rule);
                if (cap == 0 && l_top_per[q].onset >= 0)
                    insert_top(g_top_period, 10, l_top_per[q].onset, l_top_per[q].period, l_top_per[q].rule);
            }
        }
        free(seen_gen);
    }

    double elapsed = omp_get_wtime() - t0;
    fprintf(stderr, "Completed %u rules (cap=%lld, threads=%d) in %.2f s\n",
            TOTAL_RULES, cap, nthreads, elapsed);

    printf("{\n");
    printf("  \"count\": %u,\n", TOTAL_RULES);
    printf("  \"cap\": %lld,\n", cap);
    printf("  \"size\": 3,\n");
    printf("  \"state_space_ceiling\": %u,\n", STATE_SPACE);
    printf("  \"censored\": %lld,\n", g_censored);
    printf("  \"max_first_repeat\": %lld,\n", g_top_total[0].onset);
    printf("  \"argmax_first_repeat_rule\": %u,\n", g_top_total[0].rule);
    if (cap == 0) {
        printf("  \"argmax_first_repeat_transient\": %lld,\n", g_top_total[0].period);
        printf("  \"argmax_first_repeat_period\": %lld,\n", g_top_total[0].onset - g_top_total[0].period);
        printf("  \"max_transient\": %lld,\n", g_top_onset[0].onset);
        printf("  \"argmax_transient_rule\": %u,\n", g_top_onset[0].rule);
        printf("  \"argmax_transient_period\": %lld,\n", g_top_onset[0].period);
        printf("  \"max_period\": %lld,\n", g_top_period[0].onset);
        printf("  \"argmax_period_rule\": %u,\n", g_top_period[0].rule);
        printf("  \"argmax_period_transient\": %lld,\n", g_top_period[0].period);
    }
    printf("  \"mean_first_repeat\": %.2f,\n", g_sum_onset / TOTAL_RULES);
    if (cap == 0) {
        printf("  \"mean_period\": %.2f,\n", g_sum_period / TOTAL_RULES);
        printf("  \"mean_transient\": %.2f,\n", (g_sum_onset - g_sum_period) / TOTAL_RULES);
    }
    printf("  \"thr\": [1000,10000,50000,100000,150000,200000,500000,1000000,5000000],\n");
    printf("  \"over\": [");
    for (int q = 0; q < 9; q++) printf("%s%lld", q ? "," : "", g_over[q]);
    printf("],\n  \"hist_log2_first_repeat\": [");
    for (int i = 0; i < 28; i++) printf("%s%lld", i ? "," : "", g_hist_onset[i]);
    printf("],\n  \"top_first_repeat\": [");
    for (int q = 0; q < 10; q++) printf("%s[%lld,%u,%lld]", q ? "," : "", g_top_total[q].onset, g_top_total[q].rule, g_top_total[q].period);
    if (cap == 0) {
        printf("],\n  \"top_transient\": [");
        for (int q = 0; q < 10; q++) printf("%s[%lld,%u,%lld]", q ? "," : "", g_top_onset[q].onset, g_top_onset[q].rule, g_top_onset[q].period);
        printf("],\n  \"top_period\": [");
        for (int q = 0; q < 10; q++) printf("%s[%lld,%u,%lld]", q ? "," : "", g_top_period[q].onset, g_top_period[q].rule, g_top_period[q].period);
    }
    printf("],\n  \"elapsed_sec\": %.2f\n}\n", elapsed);
    return 0;
}
