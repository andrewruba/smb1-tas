# E132 · Carry earlier acceleration phases to the 4-2 warp roof

R000 is the record at 17,868 displayed frames. The pinned E122
World 8 pipe latch is 7711 and the playable 8-1 split is 7933.
Aim for the conditional 7710 pipe gate, then measure the actual
playable split and full displayed finish from power-on.

## Earlier force preparation

Use the pinned [E123 movie](../E123-warp-room-ground-start/candidates/earlier-high-floor.fm2)
through 7469 at X564.5625/Y12 and raw speed 40. It has two
airborne ranges on the ascent, 7470–7523 and 7542–7560, in
which Mario faces and moves right. Neutral preserves raw 40
and the stored horizontal force. Adding Right while keeping
the A and B bits leaves raw 40 at the cap and adds 228
modulo 256 to the force. Neither choice changes position
fraction or vertical motion in the source movement model.

Add Right to the first `n` and `m` rows of those ranges.
The first landing force is `(232 − 28n) mod 256`. Require
this to be at least 208 so the original grounded Left on
7524 does not decrement raw 40. In the second range, the
roof landing force is `(232 − 28n − 208 − 224 − 28m) mod 256`.
The term 224 comes from four unchanged doubled Right inputs.
Take one representative per force. Use Right+B on
7561–7619. Right+B on 7620 gives all 64 multiples of four
at raw 40. B alone on 7620 gives twelve more force and
running-timer pairs, with force 0 through 44 and timer 9.
E131's later capped preparation reached eleven distinct
grounded states on 7620.

## Bounded native check

Use each of those 76 prefixes with twelve brake schedules
from E131. For each first drop frame from 7629 to 7632,
take the three highest-ranked distinct pad sequences after
7620 among the [E131 screen](../E131-four-two-interleaved-roof-turn/README.md)
leaders. Copy each schedule through its modeled support,
then continue with Left to 7660. Preserve the original movie
commands and controller 2. This yields 912 changed histories
plus the parent and restoration check, with at most 182,043
native advances from the original start.

Verify raw 40 and unchanged X/Y on the earlier roof landing
and warp activation, verify the correct activation at camera
770, and measure the actual force and running timer on 7620.
Observe first roof departure and useful support. Apply E131's
optimistic X812.9375 bound for 7710. Any support passing it
earns a separate native return and pinned FCEUX replay.
Keep full trial data under ignored `local/experiments/E132/`.

```sh
python3 experiments/E132-four-two-earlier-roof-force/scout.py --check
python3 experiments/E132-four-two-earlier-roof-force/scout.py
```

## Verified result

All 912 changed histories and the restoration check completed.
Each changed route preserves the roof landing on 7560, the
warp trigger on 7596 at camera 770, and raw speed 40 with
the original X/Y on 7620. All 76 force and timer pairs
match the source calculation. All changed histories found
right-pipe support on 7657–7660.

The [closest support](candidates/nearest-support.fm2) carries
force 0 and timer 9 into frame 7620. It reaches X937.75/Y128
with raw −24 and force 52 on 7659. It ties E131's best
optimistic bound of X813.75 on 7710, 13/16 pixel east of the
mouth. The earliest supports also tie E131's X944.0625/Y128
on 7657. None of the twelve brake schedules paired with the
new force states earns a World 8 pipe continuation.

Pinned FCEUX 2.8.0 replayed the closest support from power-on
through 7660 and matched all five overlapping full-RAM
observations. This confirms the new capped start and the tied
support. The actual World 8 latch and displayed finish were
not measured. See the [compact evidence](evidence.json).

```sh
cp experiments/E132-four-two-earlier-roof-force/candidates/nearest-support.fm2 local/experiments/E132/near.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E105-eight-four-nearer-fish/verify.py --movie local/experiments/E132/near.fm2 --out local/experiments/E132/fceux-nearest-001 --start 7560 --end 7660
python3 experiments/E132-four-two-earlier-roof-force/catalog.py
```
