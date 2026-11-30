# E410 · Compare early running roof hops from the left-facing 4-2 start

R000 is the parent. The verified World 8 pipe entry is on 7711
and playable 8-1 begins on 7933. Test for an actual World 8 entry
on 7710 and playable 8-1 on 7912, followed by the calibrated
displayed axe from the original start.

E402 reaches the first Y32 roof support on 7546 at X757.0625,
raw and cached speed 40, facing left and moving right. Its 64
horizontal force values come from checked cap-preserving prefixes.
E405 and E406 pin left-facing Y32 relands on 7567 and 7569 from
two short fixed hops. Both fixed schedules miss their ordinary
run-off targets. E374 completed broader first-hop comparisons
from E310's east-facing support. The earlier left-facing setup
can supply a doubled-friction hop before that earlier origin can
prepare a left-facing jump on the same cap line.

## Bounded comparison

1. Verify the E402 pinned original-start movie, both E405/E406
   reland witnesses, PRG0 and the E025 loaded roof. Check both
   retained vertical profiles and compare the E374 ordinary
   first-hop recurrence with these known relands. Use the
   validated motion tuples and hold profiles for a running jump.
   A fresh jump resets inherited vertical position phase. Keep
   both direction pairs and track full horizontal movement state.
2. Seed the frame-7546 left-facing support with all 64 checked
   E402 force preparations. Allow every distinct ordinary ground
   input up to the first running takeoff on 7547–7584. In flight
   reuse E374's exact horizontal comparisons with every stock dry
   running hold through the first normal Y32 reland. Retain the
   greatest X per motion tuple and reland date in each collision
   profile, including the E405/E406 controls. Grant the lesser
   in-roof X positions for the continuation. Bound the pre-hop
   and air states with backward necessary X and raw speed from
   the exact 56 and 944 E345 ordinary release goals. Use up to
   1.5 million relaxed relation checks and 32 million first-hop
   movement checks, 180,000 states per layer and 120 seconds.
   Compare running launches only. Other launch classes, a prior
   roof fall and a second fresh jump are outside this scope.
3. Use E374's exact position bitsets and overlapping archive
   comparisons from the retained relands to the ordinary release
   dates 7630 and 7631. Allow 20 million phase operations,
   400,000 exact states in a layer and 120 seconds, with the
   existing 18-million-check backward-fall limit per cohort.
   Report any incomplete first-launch or continuation dates.
4. A projection earns recovery of its actual first-hop position,
   prefix and later controller choices under a separate limit of
   15 million represented movement checks and 90 seconds. Verify
   a recovered route with at most four native controller inputs
   through 7935, using at most 10,000 native advances per
   distinct prefix. Require actual warp control 6, camera X770,
   the correct World 8 pipe and an earlier playable split. Replay
   any qualifying movie from the original start in pinned FCEUX
   through the calibrated displayed axe. Keep bulk evidence under
   ignored `local/experiments/E410/`.

## Result

The pinned E405 and E406 routes reproduce all 44 movement
updates from the E402 support through their first Y32 relands.
The E410 reland bounds include both measured position and motion
states at full pace. The backward position and raw-speed screen
uses 39,558 relaxed checks.

All 38 first-launch dates finish in 5,853,607 movement checks.
The reland comparison retains 38,593 motion and date combinations
with the zero signature and 36,809 with the 248 signature. Each
combination retains its greatest supported X. The continuation
grants all allowed positions at or west of that X, and omits the
exact overlaps with the completed east-facing E371 and earlier
fraction-zero E364 controls.

The exact ordinary comparison completes both release dates in
3,753,579 phase operations. The zero signature matches none of
the 56 targets on 7630. The 248 signature matches none of the
416 targets on 7630 or the 528 on 7631. No projection qualified
for a changed pipe replay. The verified World 8 entry stays 7711.

[Evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E410-four-two-early-left-hop-envelope/left_hops.py \
  | diff -u experiments/E410-four-two-early-left-hop-envelope/evidence.json -
```
