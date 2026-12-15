# Von Neumann 29-State Parametric Organs — Complete Verified Suite (Figs. 15–30)

Built 2026-12-15 against unmodified `vn29.py` (`db50c4a4...`), `pp1.py` (`38c664a2...`), and
`decoder.py` (`f305c5a6...`). Every script exits `0` on `PASS` and `1` on any failure.

## Commands

    PYTHONDONTWRITEBYTECODE=1 python3 decoder.py                 # Figs. 15-16 P, Figs. 21-22 D, Fig. 26 R & R_framed
    PYTHONDONTWRITEBYTECODE=1 python3 coded_channel.py           # Figs. 27-30 Coded Channel & Fig. 30 spacing law
    PYTHONDONTWRITEBYTECODE=1 python3 discriminator.py           # Fig. 25 '1' vs '10101' Discriminator Psi
    PYTHONDONTWRITEBYTECODE=1 python3 counter_fig23_ordinary.py  # Figs. 23-24 m-Return Counter from ordinary loops

## What Each Organ Establishes

### 1. Coded Channel — Figs. 27–30 (`coded_channel.py`)
- **Premise (from the Decoder Monotonicity Theorem):** Pure `{T0, C}` decoders `D(c)` (Figs. 21–22) fire iff the bus window covers `c` bitwise. Therefore `D(c)` separates `K` channels on **one shared 1-cell-wide ordinary wire** with **zero special states, zero clocks, and zero Fig. 42 crossing organs** iff the codebook is a self-framed antichain (`c_i[0] == c_i[-1] == '1'` and pairwise incomparable, e.g. constant Hamming weight `w`).
- **Measured:**
  - `3`-channel crossed 2D routing (`n = 5, w = 3` codebook `{'11001', '10101', '10011'}`, inputs `[a1, a2, a3]` -> outputs `[b3, b1, b2]`): **`210` cells, `0` special cells**, diagonal exact (`b1@82`, `b2@87`, `b3@41`), `g.cells == init`.
  - `4`-code `5 × 5` crossed + fan-in (`a1, a1_alt -> b1`) + fan-out (`a2 -> b2_east, b2_far`) network (`n = 6, w = 3` codebook `{'110001', '101001', '100101', '100011'}`): **`392` cells, `0` special cells**, `5/5` exact.
  - **Fig. 30 inter-word silence law:** Across all `9` ordered pairs on the 3-channel bus, boundary cross-talk occurs for inter-word bus silence `g = 0, 1, 2` zeros (`7/9`, `6/9`, `5/9` pairs ghost) and vanishes (`9/9` pairs clean) for `g >= n - 1 = 4` zeros (already `9/9` at `g = 3` on this codebook).
  - **Non-antichain control:** Replacing `c3` with `'11101'` (`w = 4`, covering `'11001'` and `'10101'`) leaks into `b1`, `b2`, and `b3`.

### 2. `1` vs. `10101` Discriminator Psi — Fig. 25 (`discriminator.py`)
- **Structure:** Because `'10101'` strictly covers `'1'` (`'10000'`), output `b1` (`'10101'`) needs only pure monotone `D('10101')` (`0` special states), while output `b0` (`'1'`) strictly requires non-monotone inhibition (`1` sealed internal special cell). Because one `P('11111')` rebuild cycle on `G_out = C00` blocks `6` consecutive arrival steps `[tau - 1, tau + 4]`, triggering a single `P('11111')` from `D('10101')` places all three raw pulses of `'10101'` (`offsets 0, +2, +4`, span `5`) at `{tau, tau + 2, tau + 4}`, swallowing all three in one `5`-step rebuild (`C00 -> U -> S_eps -> S_1 -> S_11 -> C00`).
- **Measured:** **`99` cells total, `1` internal special cell `(0, 24)`**, time-shift invariant (`b0 = t0 + 46` on `'1'`, `b1 = t0 + 24` on `'10101'`), verified across `23/23` shifted single-symbol runs, a `5`-symbol sequential tape stream on one wire, all `32` 5-bit inputs (`0` mutual-exclusion violations), and Section H unterminated outputs.

### 3. Triple-Return & `m`-Return Counter from Ordinary Loops — Figs. 23–24 (`counter_fig23_ordinary.py`)
- **Settles Chapter 23 (lines 2743–2749) & Chapter 34 (lines 4256–4263):**
  1. **Pure 11-state `{T0, C}` alone (`0` special cells anywhere):** **Impossible.** Monotonicity forbids turning `1 -> 0` or terminating `d` (`Control B`: stages never clear; `4` returns emit `8` responses on `d` and `2` on `b`). Placing a converter on the **start** input `a+` also fails (`Control A`: kills the ordinary loop cell to `U`, `0` output).
  2. **Closed ordinary loops (`0` special cells inside any loop, `0` special cells at `a+`) + `1` class converter (`C00 -> T130`) at each loop's `a-` stop input:** **Works and reproduces Figs. 23–24's exact protocol (`a -> d; c -> d; c -> d; c -> b + full self-termination to g.cells == init`), both with minimal `2 × 2` ordinary loops (`P = 5`) and with the book's exact `15 × 4` ordinary loops (`P = 35 = 7 × 5`, p. 180)!**
- **Measured:**
  - `m = 3` open-loop (`2 × 2` ordinary loops, **`432` cells, `3` special cells**): two irregular asynchronous cycles + stray `c` after termination (`d` fires `3 + 3 = 6` times, `b` fires `1 + 1 = 2` times, stray `c` gives `0`, `g.cells == init`).
  - `m = 3` closed in-grid handshake (`d -> responder -> c`, `2 × 2` loops, **`520` cells, `3` special cells**): two autonomous cycles from `a` at `t = 0, 600` (`d = [56, 205, 355, 656, 805, 955]`, `c = [146, 295, 445, 746, 895, 1045]`, `b = [525, 1125]`, `clean = True`).
  - `m = 3` book-sized **`15 × 4` ordinary loops** (`P = 35`, **`2,221` cells, `3` special cells**): autonomous closed handshake from `a` at `t = 0` (`d = [202, 663, 1125]`, `c = [458, 919, 1381]`, `b = [1680]`, `clean = True`).
  - `m = 14` generalized emitter-window counter (p. 181, `2 × 2` loops, **`2,434` cells, `14` special cells**): autonomous closed handshake from `a` at `t = 0` (`14` responses on `d`, `14` returns on `c`, `1` pulse on `b` at `t = 9270`, self-terminates to `clean = True`).
