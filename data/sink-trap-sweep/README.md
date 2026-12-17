# Sink-Trap Sweep Data

Per-rule JSONs from the sink-trap sweep (`d=50, 90, 100` at `60,000` steps, `n=100`; `d=100` at `200,000` steps, `n=50`):

- `d50_s60000_n100-8459d6fd.json`
- `d90_s60000_n100-f0e68fea.json`
- `d100_s60000_n100-8b52127c.json`
- `d100_s200000_n50-76e28e2d.json`

Reproducing commands (`sw7_budget.py` / `swlib.py`):

```bash
python3 sw7_budget.py "50,70,90,100" 60000 100
python3 sw7_budget.py "60,100" 200000 50
```

Note: `pmax` is `5000` in the budget rerun and `2000` in the `20k` sweep.
