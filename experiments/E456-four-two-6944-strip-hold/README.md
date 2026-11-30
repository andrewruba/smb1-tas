# E456 · Check the frame-6944 4-2 strip hold at camera X745

The R000 full-run reference finishes on displayed axe frame 17868.
Begin from the original-start E130 thin-strip input history through
6921 at X810.5625/Y176, raw and cached speed 40, camera X698 and no
side hold. E215's recorded cap coasts give all 64 four-aligned force
phases at the same starting pose.

Use the E423 running jump opened on 6928 with A held for 11 updates.
It first contacts the deep brick foot on 6944 at Y118 and camera X745.
E423's favorable phase bound is 131.875 held pixels. E448 and E449
reach 131.75 on earlier contacts, so look for two additional sixteenths
in the collision and restart here. The verified `ScrollHandler` runs
before the foot and side probes, and `ImpedePlayerMove` clears raw speed
without clearing acceleration force or the movement direction used by
the next foot probe.

## Bounds

1. Authenticate the pinned E130 trace, E215 prefixes, and E423
   terrain. Compare the E449 fast opener's stock-path contact keys and
   masks against the original exact opener for this date.
2. Start with stock phase 72. Cover the other 63 phases in groups of
   up to eight, splitting opening-width interruptions into smaller
   groups. Deduplicate reachable contact states by movement, X, camera
   and hold timer. Keep at most 360,000 opening states and 160,000
   carry states per layer, with 85 million transition requests total
   and 200 seconds for the phase comparison. Carry through the last
   held update, allowing the exact model's single lower-floor jump.
   Score the held X in sixteenths, with projected 6982 X as a tiebreak.
3. Verify the stock and strongest distinct alternate histories at or
   above 131 held pixels. Use Right+B as the matched continuation.
   Also try one Left or Left+B during the first seven updates after
   the hold, followed by Right+B+A held for 1, 2, 4 or 6 updates.
   Try stock Right+B+A without the left preparation with the same
   launch dates and hold lengths. Use at most 170 changed native
   tapes through 6982 and 35,000 emulator advances. Preserve both
   simultaneous direction pairs, controller 2 and FM2 commands.
4. Compare actual held separation and the 6982 bridge checkpoint.
   A new verified gain must increase the cross-date held ceiling,
   or improve bridge pace against the same-date Right+B replay while
   keeping the same camera gap. Replay the best qualifying tape and
   its matched reference from original start in pinned FCEUX. A bridge
   pass needs X911.625, raw 40 and 132 integer camera pixels, then the
   correct source destination 47/0 by 7160, World 8 pipe by 7710 and
   playable 8-1 by 7912 before full-run timing.

Keep bulk output under ignored `local/experiments/E456/`.

### First-foot upper bound

If the exact opening reaches its work limit, enumerate a superset of
stock first-foot states at the fixed X745 contact. Grant every X
fraction at X856, every four-aligned force, all raw speed caches 0–40,
either cardinal facing and either zero or nonzero running speed.
Fix raw speed zero, moving right, the west collision bit, and the
16-update side timer from the first deep reset. The running timer has
already expired after 16 airborne updates. E423 excludes a simultaneous
facing on this running launch, and the movement routine only tests
whether the stored running speed is zero before overwriting it.
Carry each facing and running-speed group independently under the same
ordered terrain and one-floor-jump model. Allow up to 12 million
transition requests, 160,000 states per layer and 65 seconds. This
analysis gives an upper bound over all controller phase roots. Its
synthetic opening states do not supply playable tapes.

## Results

The fast and original openers agree on all **14,640** exact
stock-force contact keys and their controller histories. The
phase comparison completes the 24 four-aligned force roots from
0 through 92 and covers **63,136** distinct first-foot states.
It reaches its 85-million transition budget while opening the
96–124 cohort, leaving 40 exact phase roots incomplete. Both held
position leaders tie the earlier movies at **X876.75**, camera X745,
raw 24 and timer 1 on **6967**. Their favorable per-update bridge
projection is X910.5.

The upper-bound comparison completes in 696,976 transition requests
and covers all **167,936** granted first-foot states. A first reset
at X855.9375 or farther west cannot improve 131.75 under the E423
contact and restart envelope. At X856, only the left-facing group
with nonzero stored running speed can retain at least 131 pixels.
Its maximum is **131.75**, achieved by the stock and alternate tapes.
This closes the remaining 2/16-pixel margin in E423's relaxation for
the fixed 6944/745 hold, even though the exact controller openings
for the other phases were outside the phase comparison budget.

The 170 native controller tapes and restored E130 trace take 29,554
NES advances and agree with all 62 pinned E130 control observations.
The [retained tape](candidates/alternate-left-6970-a1.fm2) changes
from Right+B to **Left on 6970**, then to **Right+B+A on 6971** for
one update. It first advances ahead of its matched Right+B control
on 6974 and gains **35/16 pixels** by 6982. FCEUX 2.8.0 replays both
tapes from power-on and matches all 62 native observations for each.

| 6982 replay | X | Y | Raw speed | Camera gap |
| --- | ---: | ---: | ---: | ---: |
| Force-0 opening with Right+B after the hold | 905.9375 | 176 | 37 | 131 |
| Same opening with the two-row restart | 908.125 | 148 | 40 | 131 |

The restart gains local movement. At the bridge it still needs 3.5
position pixels and one integer camera pixel. The 47/0 source and
World 8 timing are unmeasured for this branch.

[Compact evidence](evidence.json) · [Result rows](results.csv)

Use a fresh ignored local experiment directory for a reproduction.
With the recorded local output, the report command regenerates the
compact evidence.

```sh
set -o pipefail
experiment=experiments/E456-four-two-6944-strip-hold
python3 -B "$experiment/strip_hold.py" model
python3 -B "$experiment/strip_hold.py" upper-bound
python3 -B "$experiment/strip_hold.py" native
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B "$experiment/strip_hold.py" pin
python3 -B "$experiment/strip_hold.py" report | diff -u "$experiment/evidence.json" -
```
