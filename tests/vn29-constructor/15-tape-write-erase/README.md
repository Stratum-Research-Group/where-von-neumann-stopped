# Suite 15 — 29-State Arm Write and Erase on Physical Tape `L` (`OURS`, Reconstruction)

Closes the write/erase half of `Figs. 31–37` (`MC + L`) and `Fig. 39` (`RWE`), where Burks (1966) prints only block diagrams.

## Design Choices & Rejected Alternatives (`OURS`)
1. **Cells driven by write:** The arm drives row `-8` at the 5 bit columns `12 - 2*j` (`j = 0..4`: `t0` marker + `t1..t4` data bits) using `T010` (`1` + `10001` = `110001`) for `1` and kill `1` (`U`) for `0`. *Alternative rejected:* `T110` (special-up), which would sensitize/kill ordinary scanner cells.
2. **Written state left behind:** `t0 = T010`, `t1..t4 = T010` (`1`) or `U` (`0`).
3. **Erase vs. writing `'0'`:** Writing `'0'` (`10001`) sets `t0 = T010` and `t4 = T010` (valid character `'0'`); **erase** kills all 5 cells (`t0..t4`) to `U`, leaving an unformatted blank slot (`EMPTY` on read-back).
4. **Immediate read-back:** `WE-1` verifies `14 / 14` characters written by the arm and read back by the `C00 + T000` scanner; `WE-4` verifies 1-bit write corruption is caught.

## Run
```bash
PYTHONDONTWRITEBYTECODE=1 python3 tests/vn29-constructor/15-tape-write-erase/verify_write_erase.py
```
