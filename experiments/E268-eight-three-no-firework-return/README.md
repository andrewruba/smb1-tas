# E268 · Return from the 8-3 flag lip in the later no-firework window

R000 reaches playable 8-4 on 15223. E267 verified unattached Y160
landings at X3412.625 on 14494 and 14500. Its earlier grab horizon was
the last update that keeps clock 243. E060 and the ordinary E054
endings show that without fireworks task 4 starts on task 2 plus the
clock plus 33 updates. If task 2 starts one update after a new full
flag shortcut, clock 242 has room through its entire 14515–14538
window. The last such no-firework opportunity is a 14658 grab at clock
237, which projects task 4 on the 14929 boundary. The stock timer must
still be running, the interval phase must hold, and music and loading
must permit the earlier split. The score is actual playable 8-4 followed
by the calibrated displayed axe.

## Starting states and bounded input comparison

Use the exact E267 h04 and h08 original-start movies through their
measured Y160 landings. They are facing left with eastward raw speed
+12 and +1. Compare an extended retreat followed by running right.
The E267 ground trace plus the verified fractional gravity predicts
that h04 with Left+B through 14503 leaves the lip on that update at
X3411.75. It could reach the lower floor on 14511, two earlier than
the observed h08 return. This follows `DoFootCheck` and
`PlayerMovementSubs` and requires native measurement.

Use either Left or Left+B for 7–36 updates from each landing, then
neutral for 0–4 updates, followed by continuous Right+B. Keep A
released and hold the remaining route through 14658. Include the
unchanged controls, the already measured six-update E267 retreat, and
the exact h04 nine-update Left+B prediction. Select up to twelve
separate lower-floor turns by earliest safe footing, strongest signed
rightward return while west of X3414, and exact X/force diversity.
From those parents compare a new A edge at each frame in a local
twenty-update window around the first rightward return to X3408
through X3414 or its first side stop. Test A held one or three updates,
with the other controller bits inherited. If a path turns sooner and
leaves this band, test only the actual crossing. Report the observed
approach range and any time or selection limits. The two scouts use at
most 300 changed input schedules plus controls and the second arm at
most 480. The scripts may use shorter windows as long as they record
which approach opportunities were covered.

Keep original commands, controller 2 and simultaneous directions. On
an actual rising Y165–167 direct grab, inspect the first forced Right,
collision bit 0, task 2, clock digits, fireworks, timer write and
correct playable 8-4. An earlier split earns a complete pinned replay.
Replay at least one selected new floor or strongest flag contact in
pinned FCEUX from power-on even if timing is later. Keep raw observations
in ignored `local/experiments/E268/`.

## Observed floor returns

The two scouts completed 300 changed inputs plus the archived controls.
Both matched their E267 six-update retreats over the shared trace window.
Each retreat length includes a no-coast history and one rotating neutral
coast length. Lengths 7–21 include a second neutral coast length.

| Starting lip | Y176 floors | Earliest floor | Return samples at X3408–3414 | Running returns | Maximum return speed |
| --- | ---: | ---: | ---: | ---: | ---: |
| h04 | 143 | 14511 | 14513–14584 | 34 | +36 |
| h08 | 150 | 14513 | 14515–14592 | 46 | +38 |

The exact nine-update Left+B prediction walks off the h04 lip on
14503 at X3411.75. It then [lands on the lower floor](candidates/earlier-floor.fm2)
on **14511**, two updates earlier than E267, at X3409.375 with raw
speed −3. Pinned FCEUX from power-on matches all 47 shared full-RAM
samples. The longer retreats regain the running cache in 80 histories
before reaching the base.

On the no-grab h04 scout, clock 243 on 14513 becomes 242 on 14514,
clock 242 on 14537 becomes 241 on 14538, and clock 237 on 14657
becomes 236 on 14658. These are after-update readings. A grab can
retain the entering clock on the decrement update because
`RunGameTimer` returns while the newly selected ending engine is
below 8.

## Flag continuation

Select six distinct returns per guide using two early floors, two
fast returns and two more acceleration-force phases. All 12 selected
routes provide a full 20-update launch window. Test one or three
updates of A at every frame in those windows, for 480 changed inputs.
Every input attaches through the ordinary flag-slide engine. The
lowest recorded attachment is Y161. None of the 480 trials reaches
a rising Y165–167 attachment or starts task 2 on the next update.

The [leading return](candidates/return-contact.fm2) jumps on 14580.
It rises through X3410.6875/Y171 at raw +34 and X3412.875/Y166 at raw
+35 before a Y161 attachment on 14582. Moving A one update later
hits the base first, ejecting Mario to X3411.875/Y171 at raw zero
and leaving him at the same X on the Y166 update. The latter sequence
is native evidence. The leading return agrees with pinned FCEUX on
all 91 shared full-RAM samples.

These poses show why the ordinary outside jump is short despite the
longer running start. Its Y171 side probe hits the base from X3411.
If it stays west of that point, the next capped 2.5-pixel update
reaches at most X3413.4375, short of the X3414 shaft at Y166. If it
hits, the side reset removes horizontal speed before the Y166 step.
An interior foothold or a different starting height would change
that geometry.

The pinned contact has clock 240 and no fireworks. It reaches task
2 on 14767, task 4 on 15040 and playable 8-4 on **15328**, 105 frames
after R000. There is no earlier playable split or full-run gain.

```sh
python3 -B experiments/E268-eight-three-no-firework-return/return_search.py scout
python3 -B experiments/E268-eight-three-no-firework-return/return_search.py follow
python3 -B experiments/E268-eight-three-no-firework-return/return_search.py verify-floor
python3 -B experiments/E268-eight-three-no-firework-return/return_search.py verify-contact
python3 -B experiments/E268-eight-three-no-firework-return/return_search.py evidence \
  | diff -u experiments/E268-eight-three-no-firework-return/evidence.json -
```
