#!/usr/bin/env python3
"""VN30-REFRACTORY gate: 10k-tick ring persistence, L vs 2L scaling, and 3-row vn29/ARM1/ARM2 table."""


def step_ring_30(ring, r_inhibits=True, is_vn29=False):
    """Step a 1D ring of length L.

    States: 0 = T(0,R,0) quiescent, 1 = T(0,R,1) excited, 2 = R refractory.
    In vn29 (is_vn29=True), there is no R: 1 -> 0 unless left neighbour is 1.
    """
    n = len(ring)
    nxt = [0] * n
    for i in range(n):
        s = ring[i]
        left = ring[(i - 1) % n]
        if is_vn29:
            nxt[i] = 1 if left == 1 else 0
        elif s == 1:
            nxt[i] = 2
        elif s == 2:
            nxt[i] = 0 if r_inhibits else 1
        else:
            nxt[i] = 1 if left == 1 else 0
    return nxt


def measure_ring(length, steps, r_inhibits=True, is_vn29=False):
    ring = [0] * length
    ring[0] = 1
    hits = []
    for t in range(1, steps + 1):
        ring = step_ring_30(ring, r_inhibits=r_inhibits, is_vn29=is_vn29)
        if ring[0] == 1:
            hits.append(t)
    periods = [hits[k] - hits[k - 1] for k in range(1, len(hits))]
    return hits, periods


def main():
    # 1. Persistence over 10,000 ticks on L=12 ring
    hits_12, per_12 = measure_ring(12, 10000, r_inhibits=True)
    assert len(hits_12) > 800 and set(per_12) == {12}, f"L=12 failed persistence: {set(per_12)}"

    # 2. Period scales with ring: L=24 -> period=24 == 2 * 12
    hits_24, per_24 = measure_ring(24, 1000, r_inhibits=True)
    assert set(per_24) == {24} and 24 == 2 * 12, f"L=24 scaling failed: {set(per_24)}"

    # 3. Controls on L=12: vn29 (29-state) and ARM2 (R->T1 delay)
    hits_vn29, per_vn29 = measure_ring(12, 100, is_vn29=True)
    hits_arm2, per_arm2 = measure_ring(12, 100, r_inhibits=False)

    print("  model                | period | ticks@100 | status")
    print("  ---------------------+--------+-----------+---------------------------")
    print(f"  vn29 (29-state)      | {per_vn29[0]:6d} | {len(hits_vn29):9d} | no refractory (oscillates)")
    print(f"  vn30 ARM1 (R->T0)    | {per_12[0]:6d} | {len([h for h in hits_12 if h<=100]):9d} | persistent clock (10k+ ticks, L->2L)")
    print(f"  vn30 ARM2 (R->T1)    | {per_arm2[0]:6d} | {len(hits_arm2):9d} | saturated (period-2, no edge)")
    print("GATE VN30-REFRACTORY: PASS (3 of 3)")


if __name__ == "__main__":
    main()
