/* antwave.c - Langton's ant highway-onset study, large-object end.
 *
 * RULE  white cell: turn right, flip to black, step forward.
 *       black cell: turn left,  flip to white, step forward.
 *   headings d=0..3 -> (0,1),(1,0),(0,-1),(-1,0);  white: d=(d+1)&3  black: d=(d-1)&3
 *   (identical to the pilot scripts sweep4.py / big.py / huge.py)
 *
 * HIGHWAY DETECTOR (spec: keep the last 7*104 positions; every 104 steps check
 * whether the most recent 104 repeat the previous 104 shifted by a constant
 * nonzero drift, for 6 consecutive period pairs; onset = the step where that
 * first holds).
 *
 * The per-pair test is exactly the pilot's: block A (steps s-P+1..s) and block B
 * (steps s+1..s+P) satisfy B[i] = A[i] + drift with drift != 0.  Requiring 6
 * consecutive such pairs needs 7 blocks = 7*104 = 728 stored positions.
 * Onset is reported as the first step of the SECOND block (i.e. the pilot's
 * convention: the start of the later block of the first consistent pair), which
 * is about one period (104 steps) after the road physically starts, and is the
 * same offset for every run, so it cannot affect a slope.
 *
 * BUILD   gcc -O2 -march=native -o antwave antwave.c -lm
 * USES
 *   ./antwave grid <k> <seed> <cap> [density]   finite random cloud, half-width k, ant at (0,0)
 *   ./antwave cells <file> <cap>                cloud read from file ("x y" per line) - validation
 *   ./antwave inf <density> <seed> <cap>        infinite cloud: blackness from hash(x,y), no storage
 *
 * One CSV line per run on stdout.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

#define P 104
#define NB 7
#define RING (NB * P)

static const int dxs[4] = {0, 1, 0, -1};
static const int dys[4] = {1, 0, -1, 0};

/* ---------------- rng ---------------- */
static inline uint64_t splitmix64(uint64_t *s) {
    uint64_t z = (*s += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}


/* deterministic 64-bit hash of a lattice point (plus stream seed) */
static inline uint32_t coord_hash(uint64_t seed, int64_t x, int64_t y) {
    uint64_t z = (uint64_t)x * 0x9E3779B97F4A7C15ULL
               ^ (uint64_t)y * 0xC2B2AE3D27D4EB4FULL
               ^ seed;
    z ^= z >> 33; z *= 0xFF51AFD7ED558CCDULL;
    z ^= z >> 33; z *= 0xC4CEB9FE1A85EC53ULL;
    z ^= z >> 33;
    return (uint32_t)(z >> 32);
}

/* ---------------- detector ---------------- */
typedef struct {
    int32_t px[RING], py[RING];
    long n;            /* positions recorded so far */
    long onset;        /* -1 until found */
    int32_t dx, dy;    /* highway drift per 104 steps */
    int found;
    long checks;
    int npairs, ring;
} Det;

static void det_reset(Det *D, int npairs) {
    D->n = 0; D->onset = -1; D->dx = D->dy = 0; D->found = 0; D->checks = 0;
    D->npairs = npairs; D->ring = (npairs + 1) * P;
}

static inline void det_push(Det *D, int32_t x, int32_t y) {
    long i = D->n % D->ring;
    D->px[i] = x; D->py[i] = y; D->n++;
    if (D->found) return;
    if ((D->n % P) != 0 || D->n < D->ring) return;
    D->checks++;
    int nb = D->npairs + 1;
    long base = D->n % D->ring;
    int off[NB];
    for (int j = 0; j < nb; j++) { long o = base + (long)j * P; if (o >= D->ring) o -= D->ring; off[j] = (int)o; }
    int32_t gdx = 0, gdy = 0;
    for (int j = 0; j < nb - 1; j++) {
        int a = off[j], b = off[j + 1];
        int32_t dx = D->px[b] - D->px[a];
        int32_t dy = D->py[b] - D->py[a];
        if (dx == 0 && dy == 0) return;
        if (j == 0) { gdx = dx; gdy = dy; }
        else if (dx != gdx || dy != gdy) return;
        for (int i = 1; i < P; i++) {
            int ia = a + i; if (ia >= D->ring) ia -= D->ring;
            int ib = b + i; if (ib >= D->ring) ib -= D->ring;
            if (D->px[ib] - D->px[ia] != dx || D->py[ib] - D->py[ia] != dy) return;
        }
    }
    D->found = 1; D->dx = gdx; D->dy = gdy;
    D->onset = D->n - (long)D->npairs * P;
}

/* ---------------- results ---------------- */
typedef struct {
    long onset, steps, black_at_onset, black_end;
    long maxdist, dist_at_onset;
    int censored, wall, escaped;
    int32_t hdx, hdy;
    long pilot_onset;
    long first_exit;
} Res;

/* ---------------- finite grid ---------------- */
static void sim_grid(uint8_t *g, int W, int H, int X0, int Y0, int k,
                     long cap, long black0, Res *R) {
    static Det D, P1;
    det_reset(&D, 6); det_reset(&P1, 1);
    int x = 0, y = 0, d = 0;
    long black = black0, maxdist = 0, first_exit = -1;
    int escaped = 0, wall = 0;
    long t;
    for (t = 0; t < cap; t++) {
        uint8_t *cell = g + (long)(y + Y0) * W + (x + X0);
        if (*cell) { d = (d + 3) & 3; *cell = 0; black--; }
        else       { d = (d + 1) & 3; *cell = 1; black++; }
        x += dxs[d]; y += dys[d];
        if (x + X0 < 0 || x + X0 >= W || y + Y0 < 0 || y + Y0 >= H) { wall = 1; t++; break; }
        {
            int ax = x < 0 ? -x : x, ay = y < 0 ? -y : y;
            int md = ax > ay ? ax : ay;
            if (md > maxdist) maxdist = md;
            if (ax > k || ay > k) { escaped = 1; if (first_exit < 0) first_exit = t + 1; }
        }
        det_push(&D, (int32_t)x, (int32_t)y);
        det_push(&P1, (int32_t)x, (int32_t)y);
        if (D.found) { t++; break; }
    }
    R->steps = t;
    R->onset = D.found ? D.onset : -1;
    R->censored = D.found ? 0 : 1;
    R->wall = wall;
    R->escaped = escaped;
    R->black_end = black;
    R->maxdist = maxdist;
    R->hdx = D.dx; R->hdy = D.dy;
    R->pilot_onset = P1.found ? P1.onset : -1;
    R->first_exit = first_exit;
    if (D.found) {
        R->black_at_onset = black;
        int ax = x < 0 ? -x : x, ay = y < 0 ? -y : y;
        R->dist_at_onset = ax > ay ? ax : ay;
    } else { R->black_at_onset = -1; R->dist_at_onset = -1; }
}

/* fill a finite 50% cloud, returns black count */
static long fill_cloud(uint8_t *g, int W, int X0, int Y0, int k, uint64_t seed, double dens) {
    uint64_t s = seed;
    long cnt = 0;
    uint32_t thr = (uint32_t)(dens * 4294967296.0);
    if (dens >= 1.0) thr = 0xFFFFFFFFu;
    for (int yy = -k; yy <= k; yy++) {
        uint8_t *row = g + (long)(yy + Y0) * W + X0 - k;
        for (int xx = -k; xx <= k; xx++) {
            uint64_t r = splitmix64(&s);
            int b = ((uint32_t)(r >> 32) < thr) ? 1 : 0;
            row[xx + k] = (uint8_t)b;
            cnt += b;
        }
    }
    return cnt;
}

/* ---------------- infinite hashed cloud ---------------- */
typedef struct Tile { int32_t tx, ty; uint8_t bits[512]; } Tile;   /* 64x64 cells, 1 bit each */

typedef struct { Tile **slot; size_t cap, count; } Htab;

static void htab_init(Htab *H, size_t cap) {
    H->cap = cap; H->count = 0;
    H->slot = (Tile **)calloc(cap, sizeof(Tile *));
}

static void htab_grow(Htab *H) {
    size_t oc = H->cap; Tile **os = H->slot;
    htab_init(H, oc * 2);
    for (size_t i = 0; i < oc; i++) {
        if (!os[i]) continue;
        uint64_t h = ((uint64_t)(uint32_t)os[i]->tx << 32) ^ (uint32_t)os[i]->ty;
        h = (h ^ (h >> 33)) * 0xFF51AFD7ED558CCDULL; h ^= h >> 33;
        size_t j = h & (H->cap - 1);
        while (H->slot[j]) j = (j + 1) & (H->cap - 1);
        H->slot[j] = os[i]; H->count++;
    }
    free(os);
}

static inline Tile *tile_get(Htab *H, int32_t tx, int32_t ty) {
    uint64_t h = ((uint64_t)(uint32_t)tx << 32) ^ (uint32_t)ty;
    h = (h ^ (h >> 33)) * 0xFF51AFD7ED558CCDULL; h ^= h >> 33;
    size_t i = h & (H->cap - 1);
    while (H->slot[i]) {
        if (H->slot[i]->tx == tx && H->slot[i]->ty == ty) return H->slot[i];
        i = (i + 1) & (H->cap - 1);
    }
    Tile *T = (Tile *)calloc(1, sizeof(Tile));
    T->tx = tx; T->ty = ty;
    H->slot[i] = T; H->count++;
    if (H->count * 10 > H->cap * 6) htab_grow(H);
    return T;
}

static void sim_inf(uint64_t seed, double dens, long cap, Res *R) {
    static Det D, P1;
    det_reset(&D, 6); det_reset(&P1, 1);
    Htab H; htab_init(&H, 1 << 12);
    uint32_t thr = (uint32_t)(dens * 4294967296.0);
    if (dens >= 1.0) thr = 0xFFFFFFFFu;
    int64_t x = 0, y = 0; int d = 0;
    long footprint = 0, maxdist = 0;
    Tile *T = NULL; int32_t ctx = 0x7fffffff, cty = 0x7fffffff;
    long t;
    for (t = 0; t < cap; t++) {
        int32_t tx = (int32_t)(x >> 6), ty = (int32_t)(y >> 6);
        if (tx != ctx || ty != cty) { ctx = tx; cty = ty; T = tile_get(&H, tx, ty); }
        uint32_t bi = (uint32_t)((((uint32_t)(y & 63)) << 6) | ((uint32_t)(x & 63)));
        uint8_t m = (uint8_t)(1u << (bi & 7));
        int flipped = (T->bits[bi >> 3] & m) != 0;
        int base = (coord_hash(seed, x, y) < thr);
        int blk = base ^ flipped;
        if (blk) d = (d + 3) & 3; else d = (d + 1) & 3;
        if (flipped) { T->bits[bi >> 3] &= (uint8_t)~m; footprint--; }
        else         { T->bits[bi >> 3] |= m;          footprint++; }
        x += dxs[d]; y += dys[d];
        {
            int64_t ax = x < 0 ? -x : x, ay = y < 0 ? -y : y;
            int64_t md = ax > ay ? ax : ay;
            if (md > maxdist) maxdist = (long)md;
        }
        det_push(&D, (int32_t)x, (int32_t)y);
        det_push(&P1, (int32_t)x, (int32_t)y);
        if (D.found) { t++; break; }
    }
    R->steps = t;
    R->onset = D.found ? D.onset : -1;
    R->censored = D.found ? 0 : 1;
    R->wall = 0; R->escaped = 0; R->first_exit = -1;
    R->black_end = footprint;
    R->black_at_onset = D.found ? footprint : -1;
    R->maxdist = maxdist;
    R->dist_at_onset = -1;
    R->hdx = D.dx; R->hdy = D.dy;
    R->pilot_onset = P1.found ? P1.onset : -1;
    /* free tiles */
    for (size_t i = 0; i < H.cap; i++) if (H.slot[i]) free(H.slot[i]);
    free(H.slot);
}

/* ---------------- main ---------------- */
static long read_cells(const char *path, int **ox, int **oy) {
    FILE *f = fopen(path, "r");
    if (!f) { perror("open"); exit(1); }
    long n = 0, cap = 1024;
    int *X = malloc(sizeof(int) * cap), *Y = malloc(sizeof(int) * cap);
    int a, b;
    while (fscanf(f, "%d %d", &a, &b) == 2) {
        if (n == cap) { cap *= 2; X = realloc(X, sizeof(int) * cap); Y = realloc(Y, sizeof(int) * cap); }
        X[n] = a; Y[n] = b; n++;
    }
    fclose(f);
    *ox = X; *oy = Y;
    return n;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: antwave grid|cells|inf ...\n"); return 2; }

    if (!strcmp(argv[1], "grid")) {
        if (argc < 5) { fprintf(stderr, "grid <k> <seed> <cap> [density]\n"); return 2; }
        int k = atoi(argv[2]);
        uint64_t seed = strtoull(argv[3], NULL, 10);
        long cap = atol(argv[4]);
        double dens = (argc > 5) ? atof(argv[5]) : 0.5;
        int M = 2048;
        int W = 2 * k + 1 + 2 * M, H = W;
        int X0 = k + M, Y0 = k + M;
        uint8_t *g = (uint8_t *)calloc((size_t)W * H, 1);
        if (!g) { fprintf(stderr, "alloc failed k=%d W=%d\n", k, W); return 3; }
        long bc = fill_cloud(g, W, X0, Y0, k, seed, dens);
        Res R; memset(&R, 0, sizeof R);
        clock_t c0 = clock();
        sim_grid(g, W, H, X0, Y0, k, cap, bc, &R);
        double el = (double)(clock() - c0) / CLOCKS_PER_SEC;
        printf("grid,%d,%ld,%llu,%ld,%d,%d,%ld,%ld,%ld,%ld,%ld,%d,%d,%d,%ld,%ld,%.2f\n",
               k, bc, (unsigned long long)seed, R.onset, R.censored, R.escaped,
               R.steps, R.black_at_onset, R.black_end, R.maxdist, R.dist_at_onset,
               R.hdx, R.hdy, R.wall, R.pilot_onset, R.first_exit, el);
        free(g);
        return 0;
    }

    if (!strcmp(argv[1], "cells")) {
        if (argc < 4) { fprintf(stderr, "cells <file> <cap>\n"); return 2; }
        int *X, *Y;
        long n = read_cells(argv[2], &X, &Y);
        long cap = atol(argv[3]);
        int k = 0;
        for (long i = 0; i < n; i++) { int ax = X[i] < 0 ? -X[i] : X[i], ay = Y[i] < 0 ? -Y[i] : Y[i]; if (ax > k) k = ax; if (ay > k) k = ay; }
        int M = 2048;
        int W = 2 * k + 1 + 2 * M;
        int X0 = k + M, Y0 = k + M;
        uint8_t *g = (uint8_t *)calloc((size_t)W * W, 1);
        for (long i = 0; i < n; i++) g[(long)(Y[i] + Y0) * W + (X[i] + X0)] = 1;
        Res R; memset(&R, 0, sizeof R);
        sim_grid(g, W, W, X0, Y0, k, cap, n, &R);
        printf("cells,%d,%ld,%s,%ld,%d,%d,%ld,%ld,%ld,%ld,%ld,%d,%d,%d,%ld,%ld\n",
               k, n, argv[2], R.onset, R.censored, R.escaped,
               R.steps, R.black_at_onset, R.black_end, R.maxdist, R.dist_at_onset,
               R.hdx, R.hdy, R.wall, R.pilot_onset, R.first_exit);
        free(g); free(X); free(Y);
        return 0;
    }

    if (!strcmp(argv[1], "inf")) {
        if (argc < 5) { fprintf(stderr, "inf <density> <seed> <cap>\n"); return 2; }
        double dens = atof(argv[2]);
        uint64_t seed = strtoull(argv[3], NULL, 10);
        long cap = atol(argv[4]);
        Res R; memset(&R, 0, sizeof R);
        clock_t c0 = clock();
        sim_inf(seed, dens, cap, &R);
        double el = (double)(clock() - c0) / CLOCKS_PER_SEC;
        printf("inf,%.2f,%llu,%ld,%d,%ld,%ld,%ld,%d,%d,%ld,%.2f\n",
               dens, (unsigned long long)seed, R.onset, R.censored, R.steps,
               R.black_end, R.maxdist, R.hdx, R.hdy, R.pilot_onset, el);
        return 0;
    }

    fprintf(stderr, "unknown mode\n");
    return 2;
}
