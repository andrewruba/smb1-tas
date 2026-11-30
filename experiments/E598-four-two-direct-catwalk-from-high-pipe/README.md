# E598 · Jump directly to the 4-2 catwalk from the second high pipe

Use R000 for timing. E518 reaches the second high pipe
on 7380 and uses an immediate short jump to the low pipe
on 7410. E564 then jumps to the Y32 catwalk, touching
down on 7431 and retaining the 7711 World 8 latch. E518
only tested takeoffs one to four updates after the high
footing. A later long jump can travel beyond the low
pipe to the catwalk without that intermediate contact.
This changes the physical setup while keeping running
pace. Compare the earliest catwalk footing, its force
and vertical phase, and an actual fast return.

## Bounds

1. Authenticate the pinned E518 and E564 power-on
   replays, verified 7161 source and 7236 room, early
   high and low supports, and actual E025 terrain.
   From E518's second-high Y48 support on 7380, hold
   Right+B and compare a fresh A on 7394–7402 held
   8–32 updates. Check every effective roof, side and
   foot sample on the modeled dry arc through 7465.
   Keep the earliest genuine Y32 catwalk landing with
   full cap and no intervening Y80 support. Allow 225
   schedules, 22,000 ordered movement checks and an
   unchanged control. Quantify the earlier X468 foot
   threshold from the measured cap line.
2. From up to two distinct full-pace direct jumps,
   compare Right+B with B alone through 7465, always
   retaining the chosen A schedule. Keep one schedule
   for each exact cap-speed motion tuple, preferring
   fewer replaced updates. Allow 150,000 movement
   checks. Preserve all actual contact dates and
   positions. Match E564's 7465 horizontal motion and
   splice the existing 7466 onward controller inputs
   when the first shared jump resets the vertical
   fraction. A native batch of up to four changed
   tapes and one restored control may take 11,000
   advances through 7940.
3. Pin one useful changed approach from original
   start through the real warp and playable 8-1.
   Prefer an earlier footing or a distinct direct
   catwalk path that preserves the fastest latch.
   Compare World 8 by 7710 and playable 8-1 by 7912
   before a frame-rule claim. An earlier playable
   route also needs the calibrated displayed axe.
   Preserve both ports, commands and simultaneous
   directions. Keep bulk output under ignored E598.

## Results

Across 225 jump schedules, **182** reach the catwalk at
full running pace without an intervening landing. The
screen uses 19,125 ordered movement checks. Eight paths
touch down on 7431, the earliest date on this pace line.
At 7430 the right foot is still 15/16 pixel short of the
X480 catwalk tile.

The two selected paths use A16 on 7394 and A14 on 7396.
Both land on 7431 at X469.5625/Y32, retaining vertical
fractions 32 and 136. Their unchanged horizontal inputs
carry force 132 into 7465 and the inherited return misses
World 8. The force comparison uses 17,932 checks.
B alone on **7381, 7383 and 7385** preserves cap and
matches E564's exact horizontal state at 7465. The first
inherited jump on 7466 resets the different vertical
fractions. Both force-matched tapes then tie the verified
World 8 entry and playable 8-1 dates.

| Checkpoint | E564 via the low pipe | E598 direct catwalk |
| --- | --- | --- |
| 7410, X417.0625 | Y80, low-pipe support | Y−16, airborne |
| First catwalk support | 7431, X469.5625/Y32 | 7431, X469.5625/Y32 |
| Warp lock | 7596 | 7596 |
| First right-pipe support | 7659, X937.75 | 7659, X937.75 |
| 7710 checkpoint | X815.1875/Y125 | X815.1875/Y125 |
| World 8 latch | 7711 | 7711 |
| Playable 8-1 | 7933 | 7933 |

Four changed native movies and a restored control take
10,740 advances. Original-start FCEUX matches all 561
native RAM rows for the retained A16 path. The
[retained movie](candidates/high-pipe-direct-catwalk.fm2)
bypasses the low-pipe landing and retains the fastest
verified timing. It saves no frame rule.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
set -o pipefail
experiment=experiments/E598-four-two-direct-catwalk-from-high-pipe
python3 -B "$experiment/direct_catwalk.py" --play | diff -u "$experiment/evidence.json" -
```
