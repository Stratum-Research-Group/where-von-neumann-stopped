# `k = 6` Two-Colour `100,000,000`-Draw Onset Dataset (Lossless Byte-Exact Archive)

This folder holds the **entire `5.45 GB` (`500` chunks $\times$ `200,000` draws = `100,000,000` draws)** raw onset sample for two-colour Langton's ant (`RL`) on the $6 \times 6$ box at $50\%$ density (`SEED = 20261214`, `CAP = 5,000,000` steps), compressed losslessly (`25.5x`, ~`213 MB` total across 10 files of ~`21 MB` each) so that the complete dataset lives directly in Git without Git LFS.

Every single unpacked byte — all `100,000,000` lines across `c000_onsets.txt` through `c499_onsets.txt` — is **100% byte-for-byte identical** to the reference sampler output and verified against [`chunks_000_499.sha256`](./chunks_000_499.sha256).

---

## Contents

| File | Description |
|---|---|
| `k6_chunks_000_049.k6pack.xz` … `k6_chunks_450_499.k6pack.xz` | 10 byte-transposed `lzma` (`.k6pack.xz`) archives, 50 chunks (`10,000,000` draws) per file (~21 MB each) |
| [`packs.sha256`](./packs.sha256) | SHA-256 checksums of the 10 compressed `.k6pack.xz` archive files |
| [`chunks_000_499.sha256`](./chunks_000_499.sha256) | Reference SHA-256 checksums for every unpacked raw chunk file (`c000_onsets.txt` .. `c499_onsets.txt`) |

---

## Quick Start: Unpack & Verify (Python 3 Standard Library Only)

No third-party packages are required (`lzma`, `struct`, `hashlib` from Python 3 standard library only):

```bash
# 1. Verify the 10 compressed archive checksums first
(cd data/k6_100M_compressed && sha256sum -c packs.sha256)

# 2. Unpack all 500 raw chunk files (5.45 GB) and verify every chunk's SHA-256 automatically
python3 scripts/k6_archive.py unpack \
    --archive-dir data/k6_100M_compressed \
    --out-dir tests/langton-ant/k6-100m-sampler/repro/chunks

# 3. (Optional) Re-verify unpacked raw chunks at any time
python3 scripts/k6_archive.py verify \
    --archive-dir data/k6_100M_compressed \
    --chunks-dir tests/langton-ant/k6-100m-sampler/repro/chunks
```

---

## Dataset Summary (`100,000,000` Certified Draws)

- **Box & Rule:** $6 \times 6$ box ($2^{36} = 68,719,476,736$ space), rule `RL`, density $50\%$, step cap `5,000,000`
- **Seeding:** Deterministic per `(chunk c, draw j)` via `mix64(20261214 + c + 0x9E3779B97F4A7C15 * (j + 1))` (`tests/langton-ant/k6-100m-sampler/onset_s.c` and `onset_k6_sample.py`)
- **Total Draws:** `100,000,000` across `500` chunks (`c000`–`c499`)
- **Certified:** `100,000,000` (`0` censored, `0` non-traversing)
- **Largest Draw Seen in Sample:** `273,547` steps *(note: a sample draw, not a census maximum; exceeds the exhaustive $5 \times 5$ census maximum of `233,232`)*
- **Rendered Figure:** [`paper/figs/runs/k6_2col_6x6_sampled.png`](../../paper/figs/runs/k6_2col_6x6_sampled.png)
