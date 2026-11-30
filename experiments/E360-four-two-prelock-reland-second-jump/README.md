# E360 · Check whether a prelock 4-2 roof reland improves a second jump

The verified World 8 pipe entry is on 7711, with playable 8-1 on 7933.
A comparable latch by 7710 can reach playable 8-1 on 7912. An actual
earlier split and calibrated displayed axe replay from the original
start determine whether the run gains time.

E357 bounds two jumps begun after camera lock. E310's pinned
`near-lip.fm2` begins its first jump earlier and relands on frame
7610 at X917.0625/Y32. A second fresh launch may be early enough.
E355 gives a farthest X for each complete horizontal phase reached
while grounded. Since a fresh jump initializes vertical movement,
a reland with the same phase and a smaller X is already covered at
that date, provided its second launch falls inside the earlier screen.

## Bounded comparison

1. Start with the pinned E310 `near-lip.fm2` trace. Verify the normal
   Y32 support on 7610, raw and cached speed, full motion tuple, warp
   control and camera X770. Recheck the stock and fresh-jump controls
   used by E355. Reconstruct its exact grounded farthest-X layers from
   the 64 recorded E132 frame-7596 movement states. Compare the pinned
   reland against the layer for its actual date, including the timer,
   facing and movement direction. Keep the E355 independent east-wall
   bound and verify E357's pre-reversal cap before using it here.
2. Bound the latest second launch using the E356 earlier pace ceiling,
   all 99 dry hold schedules and the E350 first-downward gate through
   7652. Grant all relaxed input movement before the second launch.
   Include any qualifying dates later than E355's existing screen.
   For E356's frame-7584 root, compare first running jumps on 7585–7596
   that reland early enough. Use the normal Y32 reland samples and keep
   the farthest X for each complete horizontal phase. Grant a fresh A
   input after the reland for this upper bound. Compare the states
   against E355 for the same dates. Combine the reland and ground-layer
   work under 16 million movement checks, 120,000 states per layer
   and 90 seconds. Allow up to eight million additional relaxed checks
   for the launch horizon. Report any unfinished comparison.
3. If a reland can reach an unrepresented launch or an eastern X
   beyond E355's bound, first use the relaxed second-launch and gate
   criteria to prioritize it. Permit up to four distinct source state
   comparisons, starting with the pinned E310 reland, or one pooled
   exact screen if it can include them within 15 million extra movement
   checks, 120,000 states per layer and 90 seconds. Keep exact contact
   order through first pipe height and the favorable 7710 return. If
   a substantial unmatched frontier remains, record its dates and
   size for a separately bounded follow-up.
4. For any projected qualifier, require a reachable controller input
   path and try up to six native continuations and Down timings. Verify
   actual warp activation, the World 8 pipe by 7710 and playable 8-1.
   Preserve both controller ports, FM2 commands and simultaneous inputs.
   Replay qualifying movies from the original start in pinned FCEUX
   through the calibrated displayed axe. Store raw evidence under
   ignored `local/experiments/E360/`.

## Result

The original-start E310 trace places the frame-7610 reland at
X917.0625/Y32 with raw and cached speed 40, horizontal force 124,
rightward facing and movement, the running flag set, and timer zero.
E355's grounded layer lacks that exact motion tuple on 7610.

The earlier relaxed pace envelope still gives a last qualifying second
launch on 7616. Its 100 qualifying launch and fall cohorts take
1,155,037 movement checks. E357's pre-reversal bound still limits
eastward travel to X956.5625 before a westward reversal by 7631.

The first-hop comparison finishes in 7,060,302 movement checks.
Across the reland dates 7605–7615 it compares 62,043 date and motion
maxima. There are 22,801 with either a complete movement state
missing from E355 or a position east of its bound. The pooled
follow-up propagates these differences to the second launch and
removes downward positions already checked for identical motion and
fall geometry. It finishes 42 cohort comparisons in 9,845,622 checks.
Only 17 new first-downward states survive across four cohorts. All
17 fail the favorable return screen through first pipe height.

No new gameplay movie qualified for verification. The result covers
the known E310 reland and the bounded E356 running-class first hops
from frame 7584, followed by one direct second jump. Other first-hop
classes and earlier relands from E310 remain outside this comparison.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E360
python3 -B experiments/E360-four-two-prelock-reland-second-jump/second.py screen \
  > local/experiments/E360/screen.json
python3 -B experiments/E360-four-two-prelock-reland-second-jump/second.py report \
  | diff -u experiments/E360-four-two-prelock-reland-second-jump/evidence.json -
```
