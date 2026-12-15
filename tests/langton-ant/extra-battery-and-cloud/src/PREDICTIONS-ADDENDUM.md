# Addendum to the frozen predictions, 2026-12-13 16:58 SAST

Written after the T5 main result (loose torus matches the open plane; tight torus
censored 40/40) and before the margin sweep below was run. The main battery's
predictions in PREDICTIONS-FROZEN.md are unchanged.

## T5b. Margin sweep: how much clear space does the road need?

Setup: a 50 per cent cloud of half-width 32 placed inside a torus of side 64+2m, so the
material has m cells of clear plane on each side before the torus wraps. m = 4, 8, 10, 12,
14, 16, 18, 20, 22, 24, 28, 32, with 40 runs each, cap 5,000,000 steps.

Prediction: the fraction of runs that build a highway rises from 0 at m = 4 to 1 at m = 32,
with the transition centred between m = 12 and m = 22, i.e. on the 22-cell formation distance
the paper measures. A threshold at a margin near 22 would mean the exit distance is not only
descriptive but necessary: the road needs that much clear plane, and no less.

Kill: a threshold far from 22 (below 10 or above 30), or no threshold at all (all or nothing
across the whole sweep), which would mean the tight-torus failure in T5 is about the wrap
destroying the road rather than about clearance.

Reported as T5b and labelled as an extension added after T5's main result.
