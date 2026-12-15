# Pre-registered predictions: extra test battery, Langton's ant programme

Frozen 2026-12-13 16:55 SAST, before any battery run. Every prediction and kill
criterion below was written down before the corresponding data existed.

Detector: the programme's own (period 104, last 728 positions, constant nonzero drift
over six consecutive period pairs, onset reported at the second block). Validated against
the paper before freezing: blank grid 10,088 and solid L=600 10,088, matching the paper's
10,088 exactly. Two smoke runs at k=512 (seed 3, onset 1,956,240) and k=2048 (seed 3,
onset 7,730,840) were used to time the simulator and are disclosed here; neither is part
of any test's sample.

Statements of "kill" are the result that would refute the claim under test. A test whose
prediction survives is a confirmation of the paper, not a discovery, and will be reported
as such.

---

## T1. The "+1 increment" of the cage is a tautology, not a measurement

Claim under test: paper section 7 and section 13 item 2, "the reachable radius grows by
exactly one cell per record event (495 events, no exception)".

Prediction: the increment is exactly +1 for *any* nearest-neighbour process, including ones
with no rule and no material, because |x| and |y| change by at most one per step and the
Chebyshev radius is a max of the two. Measured on a pure random walk and on a deterministic
expanding spiral as well as on the ant, the fraction of increments equal to 1 will be 1.000
in every process, and the maximum increment will be 1 in every process.

Kill: any record increment greater than 1 in any process. That would mean the radius
bookkeeping is not a Chebyshev max over a unit-step walk, and the claim would have content.

Verdict rule: if all processes give 1.000, the paper's 495-events-no-exception result is a
theorem of the metric, not a discovery, and the empirical content of the cage claim is
entirely in the dwell times (tests T2 and T3).

## T2. Cage exponent measured over the radii the escape actually uses

Claim under test: t ~ R^2.27 (pooled, 1,271 points, radii 2 to about 80), offered as the
mechanism behind the onset law.

Prediction: with record events out to R ~ 530 (clouds at k=512) and R ~ 1050 (k=1024), the
pooled log-log exponent of time-to-reach-radius-R against R stays in [2.1, 2.5], and the
local slope d log t / d log R evaluated in the window R in [200,530] exceeds the local slope
in R in [5,20] by less than 0.4. In words: the exponent is not a small-R artefact.

Kill: pooled exponent outside [2.0, 2.7], or a local slope at large R that exceeds the
small-R slope by 0.4 or more. A rising local slope would mean 2.27 describes only the first
two decades of a curve that keeps steepening, and the paper's use of it as the mechanism for
the onset law would be an invalid extrapolation.

## T3. The dwell tail: stable index, collapsing scale

Claim under test: "the cost of a ring is heavy tailed and grows with the ring".

Prediction: dwells are heavy tailed at every radius band with a Hill index (10 per cent tail)
that shows no monotone drift with radius, and after rescaling each band's dwells by its own
median the survival curves of adjacent bands agree to a Kolmogorov distance below 0.15.

Kill: a Hill index that drifts monotonically across the five bands by more than 0.5, or
adjacent-band Kolmogorov distance above 0.30 after rescaling. Either would mean there is no
stable tail law and "heavy tailed and grows with the ring" is a statement about the mean
only, which weakens the cage from a distributional claim to a trend.

## T4. Exit distance under shape families

Claim under test: the road forms outside the material at a distance past the edge that does
not depend on the material (measured in the paper on squares only, plus 12 runs of
nearest-cell distance).

Prediction: for disc, annulus, triangle, two separated blobs and a graded-density cloud, the
median distance from the ant's Chebyshev radius at onset to the material's bounding box stays
within 22 +/- 6 cells, the median distance to the nearest original material cell stays within
7 +/- 5 cells, and no run builds its road inside its material.

Kill: any run whose road starts inside the bounding box of its material, or a shape family
whose median box distance differs from 22 by more than 8 cells, or a nearest-cell median
above 15.

## T5. Periodic boundary conditions versus the open plane

Claim under test: that the road's position relative to the material is a property of the
material's edge and not of the plane.

Prediction: on a torus of side 2k+64 the onset distribution matches the open plane (ratio of
medians within 1.3), and on a tight torus of side 2k+8 the highway is either absent in more
than 20 per cent of runs within the cap or the onset median differs from the open plane by
more than a factor of 2.

Kill: if the tight torus highways as readily and at the same times as the open plane, the
material's edge is doing no work in the story and "the road is built outside the material" is
a description of plane geometry rather than a mechanism.

## T6. Does a short cage prefix predict the onset? (held-out sizes)

Claim under test: paper section 10, "no usable precursor", which was measured on local
patterns; this tests the cage instead.

Prediction: no predictive power. Fitting log onset on the first 30 record times, the mean
dwell for r <= 20, the first-exit time and the radius at step 5,000, on sizes k in {8,16,32,64}
and testing on held-out sizes k in {24,48}, the Spearman correlation on the held-out sizes is
at most 0.30 and the median multiplicative error is above 1.8.

Kill (which would be a positive): held-out Spearman above 0.50 with median multiplicative
error below 1.6. That would be a usable precursor that the paper says does not exist, and it
would be the most valuable single result of the battery.

## T7. A sufficient certificate for permanence

Claim under test: the paper's own caveat that its detector certifies observed periodicity, not
permanence, and its next-test 4 (adopt a sufficient certificate).

Certificate implemented: at the detected onset, for each of the last 20 period pairs, the
entire configuration within Chebyshev radius 20 of the ant's position is congruent, up to the
per-period drift, to the configuration within radius 20 of the position one period earlier.
That is a genuine sufficient condition: the next 104 steps read only cells inside that ball,
so the dynamics repeat exactly.

Prediction: the certificate passes at the detected onset in at least 95 per cent of runs, and
the certified distance past the edge is invariant in k to within 6 cells of spread in the
medians across k = 128 to 2048.

Kill: the certificate passing in fewer than 50 per cent of runs, which would mean the paper's
"highway" is for most runs only observed periodicity and its caveat is far larger than stated;
or a certified distance that trends with k.

## T8. Unbounded material: a stripe and a half-plane

Claim under test: "the road forms outside the material" in the case where the material has no
far edge, only a near one.

Prediction: in a stripe of half-width W with W = 10, 50, 200 (material unbounded along the
band), the ant leaves the band through one of its two flat sides and builds the road outside
it, at a median distance from the band edge within 22 +/- 6 cells, with no trend in W. On a
half-plane (material only at x >= 0) the road forms in the white half-plane at the same
distance from the boundary.

Kill: no highway within 20,000,000 steps for W = 200, or a distance median that trends with W
by more than 6 cells, or any run building its road inside the material.

## T9. Is the escape term really diffusive?

Claim under test: the paper's central mechanism, that the time to leave the cloud is
proportional to the cloud's area (first exit / k^2 between 0.57 and 0.78 over k = 384 to 2048).

Prediction: over k = 32, 64, 128, 256, 512, 1024 with 40 runs each, the median first-exit time
scales as k^p with p in [1.85, 2.15], and the ratio first-exit/k^2 shows no systematic rise
with k beyond the noise.

Kill: p above 2.2 or below 1.8. A p above 2.2 would mean escape is slower than diffusive and
the "escape time proportional to area" half of the model is wrong; a p below 1.8 would mean it
is faster, and the fitted coefficient a = 0.91 in onset = a k^2 + L would need another
explanation.

## T10. The lag at k = 4096 and 8192, and the additive form

Claim under test: the paper's own stated falsifier for the additive decomposition, "a lag that
keeps growing past k = 2048 instead of saturating, or an onset-to-cells ratio that stops
falling". The paper has five sizes, the largest at k = 2048, and the lag medians across them
are 108,642, 164,359, 214,274, 186,383 and 218,206.

Prediction: at k = 4096 (40 runs) the median lag stays below 300,000 steps, i.e. it saturates;
the onset-to-cells ratio keeps falling from 0.95 at k = 2048 to at most 0.90 at k = 4096; and
the two-parameter form onset = a k^2 + L fitted over k = 512 to 4096 reproduces every median
within 15 per cent. At k = 8192 (20 runs) the median lag stays below 400,000.

Kill: a median lag at k = 4096 above 400,000 (twice the k = 2048 median), or an
onset-to-cells ratio that rises at k = 4096, or residuals of the two-parameter fit above 25
per cent at k = 4096. Any of those breaks the additive decomposition the paper calls one of
its four new results.

---

## What would make the whole battery a failure

If the predictions above are all confirmed, the battery has tested the paper and found it
standing, and it should say so plainly rather than hunting for a headline. The one result that
would be a genuine new finding rather than a confirmation is a kill on T6 (a usable precursor)
or on T2 (an exponent that keeps steepening, which would explain the gap between 2.27 and the
measured 0.80).
