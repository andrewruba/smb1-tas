# E418 · Check the frame-7574 second jump after an early left-facing reland

This is original single-player NES Super Mario Bros. movie timing
with stock controller masks and read-only emulator observations.
E311 verifies the World 8 pipe latch on 7711 and playable 8-1 on
7933. A correct latch on 7710 can catch playable 8-1 on 7912.
The actual destination, playable split and calibrated displayed
axe from the original start determine a gain.

E402 pins X757.0625/Y32 on 7546 at raw and cached speed 40,
horizontal force 164, facing left and moving right. E415 pins
an A4 reland on 7572 and finds complete overlap with E356 at
the immediate 7573 second jump's downward gates. Moving the
second launch one update later allows a different first hop.
From the E402 movie, Right+B+A on 7547–7551 and then Right+B
is predicted to reland normally on 7573 at X824.5625/Y32,
raw 40, force 188, still facing left and with Y fraction 144.
The older E310 full-pace left reland on that date starts from
a different force class. A different reland earns an exact
overlap check at the downward gate. The A5 pose is a prediction.

## Bounded first hops and fixed second launch

1. Authenticate the original-start FCEUX receipts for E402 and
   E415, the pinned PRG0, E025 roof geometry, and the complete
   64 E402 force preparations. Recheck the running jump
   controls and the loaded normal Y32 support. Use only the
   same dated E402 roof origin with its verified force paths.
2. Allow independent ordinary ground steering before a first
   running takeoff on 7547–7553. From each launch allow the
   distinct dry continuous A holds from 1 to 32 whose first
   downward Y32–36 sample occurs by 7573. Keep only a normal
   Y32 reland. Longer holds whose earliest normal landing is
   later cannot feed this date. Preserve Left+Right and Up+Down
   through the stock input filters. Allow ordinary steering
   after the reland through 7573, without another takeoff or
   an earlier run-off. Keep the easternmost X for each full
   horizontal tuple and date. Use the E374 necessary X and
   raw-speed bounds for a direct second drop, including its
   class checks and flight age. E410's ordinary-release
   pruning is a separate comparison.
3. Allow a second running jump only on 7574. Reproduce the
   following stock E356 cells with the relaxed position and
   raw-speed test and its original launch-class admission.
   Retain the gate's Y, speed, force and fraction along with
   its exact fall collision profile. Use at most eight million
   relaxed and backward relation checks.

   | Second A hold | First downward gate | E356 exact states | Additional E374 states |
   | --- | ---: | ---: | ---: |
   | 29 updates | 7628 | 0 | 0 |
   | 30 updates | 7629 | 316 | 0 |
   | 31 updates | 7629 | 316 | 0 |
   | 32 updates | 7630 | 1,030 | 0 |

## Exact overlap and playback condition

1. Reconstruct the E356 gate sets for only the four stated
   cells. Authenticate E374's completed coverage receipt and
   verify the saved counts. Subtract only a downward X and
   complete motion tuple that the old check admitted at the
   same date with the equivalent vertical state and fall
   profile. A failed or partial reconstruction leaves its
   affected cell un-subtracted. Allow at most 18 million
   represented updates for old exact reconstruction.
2. Advance the new first-hop and second-launch maxima with
   the stock movement and collision order. A necessary X
   grant below a motion maximum remains a grant. Score only
   unmatched exact gate states through first right-pipe height
   against E350's X812.9375 deadline at 7710. Allow up to
   16 million new represented updates across first hops,
   ground steering, second flight and new descents. Set a
   150,000-state width and 120-second limit for each exact
   comparison. Report any interruption and keep old and new
   counts separate.
3. A survivor at the 7710 mouth bound earns at most eight
   million movements and 90 seconds for exact controller
   recovery. Verify any recovered schedule through 7935 with
   up to four native histories and 10,000 advances per distinct
   prefix. Preserve controller 2 and every FM2 command. Require
   actual warp control 6 at camera X770 before the drop and a
   real World 8 latch by 7710. Verify playable 8-1 and the
   calibrated displayed axe from the original start in pinned
   FCEUX. Keep bulk observations under `local/experiments/E418/`.

This comparison fixes the second launch at 7574. Other dates,
slower first jumps and different contact geometry remain separate.

## Completed first hops

The E402, E405, E406 and E415 replay receipts verify the
earliest left-facing support and the three retained reland
controls. The earliest eligible first reland is 7567. A
west miss at X755.9375 on that date could reach only
X913.4375 even at full cap by the last downward gate on
7630. Any retained first hop must therefore have caught
the roof on its first normal Y32–36 sample.

| First launch | First holds that can reland by 7573 |
| --- | --- |
| 7547 | 1–5 |
| 7548 | 1–4 |
| 7549 | 1–3 |
| 7550 | 1–3 |
| 7551 | 1–2 |
| 7552 | 1 |
| 7553 | 1 |

The comparison includes all 19 dated hold choices. It
retains 5,952 complete horizontal motion maxima before
the second takeoff, including the projected full-speed
A5 arrival at X824.5625 with left facing and force 188.
That particular arrival remains a model state.

## Exact downward gate result

The old exact reconstruction uses 6,624,188 movement
checks and reproduces all saved E356 counts. The new first
and second movement pass uses 706,283 checks. The direct
backward position and speed filter takes 79,673 checks in
addition to the necessary geometry work. Every retained
downward state agrees with a previously checked state at
the same X, with the same complete movement and equivalent
vertical state and fall profile.

| Second A hold | First downward gate | Admitted from new roots | Exact old overlap | New drop states |
| --- | ---: | ---: | ---: | ---: |
| 29 updates | 7628 | 0 | 0 | 0 |
| 30 updates | 7629 | 316 | 316 | 0 |
| 31 updates | 7629 | 316 | 316 | 0 |
| 32 updates | 7630 | 1,030 | 1,030 | 0 |

No new descent qualifies. The comparison runs no changed
controller movie, and the verified World 8 latch stays 7711.

[Evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E418-four-two-7574-left-second-drop/delta.py \
  | diff -u experiments/E418-four-two-7574-left-second-drop/evidence.json -
```
