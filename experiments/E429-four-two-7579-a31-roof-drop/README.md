# E429 · Check the frame-7579 A31 jump after a left-facing A8 reland

E311 enters the World 8 pipe on 7711 and starts playable 8-1 on
7933. A correct latch on 7710 can catch playable 8-1 on 7912.
E425 and E427 reach new launch states, but their exact descent
states overlap E356 and E374. Test one later downward sample
with Small Mario's ordinary NES controller inputs in stock
single-player Super Mario Bros.

## Fixed starting movie and inputs

Use the pinned E402 `left-facing-zero-roof.fm2` through 7546.
Small Mario is supported at X757.0625/Y32 with raw and cached
speed 40, leftward facing, rightward motion, horizontal force
164, zero running timer and stored Y fraction 56. Hold
Right+B+A on 7547–7554, Right+B on 7555–7570, then B only on
7571–7578. Twenty-four rightward air updates and eight coasts
should preserve full running pace. The expected first roof
reland on 7578 is **X837.0625/Y32**, raw and cached speed 40,
leftward facing, rightward motion, horizontal force 100, zero
running timer and stored Y fraction 48. The position and motion
remain predictions until native and original-start replay agree.

At that exact full-speed X, old E374 west-facing relands on
7578 from 7553/A4, 7555/A3 and 7556/A2 are in the force class
divisible by eight. The only compatible source in the residual
force class is 7558/A1 at force 44. Reaching force 100 would
take 31 Right additions modulo 32 in a 21-update hop. A final
ordinary ground Left preserves raw 40 only with at most 44
force left over. Recheck these statements in the reconstructed
older launch layer. Even a new launch motion can converge to a
previously tested descent.

## Next downward sample

Start the second running jump on 7579 with A held for exactly
31 updates. The first downward Y32–36 sample is on **7634** at
Y32, vertical speed 4, move force zero and stored fraction 128.
Archive E356's relaxed result grants X957 and raw +6 on that
sample, then X935.125/Y128 on 7658 at raw −24. That projects
X808.625 on 7710, inside the required X812.9375 mouth. It
remains a movement allowance until a controller route proves
it. That slow crossing would still be at X956.625 on 7633 and
farther west on 7632. The earlier downward samples in E425
and E427 would land back on the roof on the same approach.

## Bounded comparison and timing

1. Authenticate the E402 movie and local original-start
   trace, E025 loaded roof and pinned PRG0. Verify the A8
   prefix in one native comparison with direct and restored
   controls under 8,000 native advances. Play that one changed
   prefix from the original start through 7578 in pinned FCEUX
   2.8.0, NTSC and original PPU, under 8,000 completed movie
   advances. Require the predicted normal support and complete
   movement state, with agreement across all overlapping RAM
   observations. Report a discrepancy and stop the second jump
   comparison if the measured pose fails to authenticate the
   planned root. Preserve both simultaneous direction pairs,
   controller 2 and every FM2 command.
2. Reuse E427's common movement and gate comparison for this
   one 7579 A31 cell. Authenticate and reconstruct E356's
   **2,004** exact states and E374's **20** additional states.
   Limit the older first-hop reconstruction to possible normal
   relands through 7578, from first running takeoffs no later
   than 7558. Retain the stock dry launch admission, necessary
   X and signed raw-speed filter, exact X and complete
   horizontal motion. Check the first gate's exact vertical
   state and fall collision profile before applying overlap.
   Allow eight million relaxed/backward relation checks and 24
   million older exact moves with 150,000 states per layer and
   120 seconds per pass. A partial or unverified old set earns
   no subtraction by count alone.
3. Follow all distinct stock horizontal input effects from
   the one new pinned pose with the fixed takeoff and A hold.
   Subtract only exact old X, motion, frame, vertical state and
   fall-profile matches. Use E350's verified collision order
   to score only new states through the first right-pipe
   height. Give the new comparison eight million represented
   advances with the same layer and time caps. Label a lesser
   X from a movement maximum as a grant.
4. A projected contender earns up to eight million predecessor
   checks and 45 seconds to recover real controller rows. Play
   up to four changed native continuations through 7935 under
   10,000 advances each. Require camera X770, warp control 6
   and actual World 8 Down latch by 7710. Confirm playable 8-1
   on 7912 and the comparable calibrated displayed axe in
   pinned original-start FCEUX before claiming a run gain.
   Keep bulk evidence under `local/experiments/E429/`.

This test covers the stated A8 input preparation and one
second-jump timing.

## Pinned A8 reland

The [A8 movie](candidates/left-a8-coast.fm2) changes only
controller 1 on 7547–7554 and 7571–7578. The first pinned
startup timed out with zero trace rows. The isolated retry
completed and all **33** overlapping native and original-start
FCEUX RAM samples agree. On 7578 Small Mario is supported at
**X837.0625/Y32**, with raw and cached speed 40, leftward
facing, rightward motion, force 100, timer zero and stored
Y fraction 48.

## Exact gate comparison

The older reconstruction reproduces all 2,004 E356 states and
20 additional E374 states in 10,203,737 movement checks. At
identical motion the older launch layer reaches X837.0. The
measured A8 state is 1/16 pixel farther east.

| Second launch | A hold | First downward gate | Admitted states | Exact archived overlap | New descent states |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 7579 | 31 | 7634 | 971 | 971 | 0 |

The new pass takes 24,591 movement checks. All admitted X and
horizontal motion states match the earlier check at Y32,
vertical speed 4, move force zero, stored fraction 128 and the
same complete fall collision profile. No new return or timing
trial qualifies. The verified World 8 latch remains 7711 and
playable 8-1 remains 7933.

[Evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E429-four-two-7579-a31-roof-drop/a8_drop.py observe
python3 -B experiments/E429-four-two-7579-a31-roof-drop/a8_drop.py compare \
  | diff -u experiments/E429-four-two-7579-a31-roof-drop/evidence.json -
```
