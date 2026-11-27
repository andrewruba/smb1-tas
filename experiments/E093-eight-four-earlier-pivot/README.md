# E093 — Advance the 8-4 fish-room pivot by one update

R000 enters the water pipe on 16549, begins playable water on 16719
and finishes in 17868 displayed frames. E092 gives Mario a better
leftward position and a running floor launch on 16534. The ordinary
arc from that frame still reaches Y88 on 16542, one update too late
to clear the pipe side at running speed for an entry by 16548.

The E092 movie first loads the required destination 2/0 on 16510.
On 16509 Mario is at X3456.6875/Y128 with cached right speed 11.
The same Left+Right preparation one update earlier keeps too much
right speed because `GetPlayerAnimSpeed` only resets the skid below
11. The E063 re-cross verifies another path to the same destination.
It lands on the lower floor three frames earlier, skids left across
X3456 on 16510, and advances the camera to 3345 when it crosses back
on 16512. It need not reach X3457. The measured two routes make this
a question of both the camera step and the acceleration state.

`ImposeFriction` carries the fractional remainder even at the speed
cap. `X_Physics` uses the previous facing and direction for its
acceleration multiplier. `ScrollHandler` can increment the camera
when Mario re-crosses an integer pixel after retreating. Test the
ordering with different force, brake, and preparation inputs on the
two outbound arcs. A first hop on 16511 or earlier could put Mario on
the floor on 16531, leaving a grounded running boost on 16532 and a
high return jump on 16533. Both floor contact and the required
leftward alignment must be measured.

## Fixed search

Replay the exact E092 `pivot.fm2` and E063 `early-skid-recross.fm2`
through 16474 in the original NES game. Both movies and the ROM are
pinned. Use Right+B until braking on 16491–16494. Omit Right from
the first 0–16 of the updates starting at 16475, preserving A from
the parent. From the brake onward use Left+B, preserving A up to the
turn preparation. Test fresh one-update jumps on 16509–16512 with
these preparation and jump pairs:

- Left+Right then Left+B+A.
- Right+B then Left+B+A.
- Left+Right+B then Right+B+A to try the E063 positive re-cross.

The original A hold before the new jump is preserved where it exists.
Hold Left+B after that jump through frame 16534. Preserve the second
controller, the original commands, and all rows outside the window.
The generator retains 815 changed E092 histories and 816 changed
E063 histories. The batches allow at most 131,048 native updates
including the parent controls and restoration checks.

Record the water destination load, grounded leftward turn and first
loaded ground at raw left speed at least 25. Compare every pose from
16508–16512 and 16529–16534. Screen for a viable new return with
loaded ground at Y128 by 16532 with speed at least 25 and enough left
position to clear the east wall. A qualifying root earns a separate
return trial through playable water. Use pinned FCEUX from the
original start for any measured timing gain and verify the displayed
axe endpoint and ending before promotion.

```sh
python3 experiments/E093-eight-four-earlier-pivot/phase.py --check
python3 experiments/E093-eight-four-earlier-pivot/phase.py e092
python3 experiments/E093-eight-four-earlier-pivot/phase.py e063
```

Generated configurations and full emulator observations are local-only
under `local/experiments/E093/`.

## Measured outcome

Both batches completed all 1,631 changed histories and their two
restoration checks. The earliest changed destination load is 16507.
One E092 phase reaches X3457/Y128 with the destination loaded on
16509, but its cached speed is 11. Left+Right on 16510 accelerates it
right to raw 13 and the next jump continues right initially. The
tested cached-speed-10 arrivals on 16509 are still short of the
destination. An update that loads the destination and a jump that
reverses promptly were separate constraints in these trials.

Three histories reach running ground on 16532. Their furthest west
position is X3444.0625/Y128 at raw −25 and facing left. R000 is at
X3443.25 and raw −26 on that update. Even granting the changed
left-facing route one raw speed unit of acceleration on every air
update through 16548, it can travel only 33.4375 pixels, before
charging any contact. It needs 39.125 pixels to reach the pipe mouth.

The closest route uses the E063 outbound arc and Left+Right on
16511. It loads water at X3457 exactly on that update, jumps with
Left+B+A on 16512, and grounds on 16532 at X3436.9375/Y128 but
raw −24. Left+B on 16533 reaches X3435.3125 at raw −26. This is
3/8 pixel west of E092's corresponding running position. Its
ordinary running takeoff still starts no earlier than 16534, and
the east-side clearance bound in E092 still applies. No tested
state qualified for a new return batch.

Pinned FCEUX replays of the earliest running-floor history and the
[closest turn](candidates/closest-floor.fm2) match all 308 compared
values across their 22 checkpoints. Both observations stop at 16534.
The first two launches of the running-floor replay timed out before
recording a frame with the offscreen Qt backend. The minimal Qt
backend completed the same replay. [Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie experiments/E093-eight-four-earlier-pivot/candidates/closest-floor.fm2 \
  --out local/experiments/E093/fceux-closest-floor-001 --start 16508 --end 16534
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie local/experiments/E093/phase-e092-001/candidates/c6-l16492-j16510-both-left.fm2 \
  --out local/experiments/E093/fceux-fast-floor-003 --start 16508 --end 16534
python3 experiments/E093-eight-four-earlier-pivot/catalog.py
```
