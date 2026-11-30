# E471 · Measure the World 8 return from fractional right-pipe supports

R000 finishes on displayed axe frame 17,868. The pinned E122
route enters the World 8 pipe on 7711 and starts playable 8-1 on
7933. The earlier gate is the intended Down latch by 7710, live
8-1 by 7912 and a faster calibrated axe. E442 checks the
horizontal restart with a first A by 7666 and replays small
variations near its middle-pipe jump. The E131 earlier support
lands on 7657 at X944.0625, with its best E442 return still
short. E429 admits a hypothetical earlier 7658 support envelope
when grading roof falls. A usable X threshold depends on which
of the real follow-up heights can clear both gaps.

## Bounds

1. Authenticate the source, warp-room terrain and power-on
   controls from E122, E434 and the E442 early return. Use the
   ordered dry ground and airborne movement from E155/E310.
   Match the actual pipe contacts, raw speed, directions and
   vertical fields through 7710. Cross-check the independent
   Down on 7711 against the stock shallow feet and pipe tile
   pair. The sixteenth-pixel X threshold is a separate check
   from jump height and actual World 8 destination.
2. Keep E122 through 7659. Test a first Left+B+A on 7667–7671
   held for 1–3 or 5 updates, or walk off without A. Compare
   a one-row simultaneous-direction preparation and a plain
   Left+B approach for the late first jump. On a measured
   or modeled middle-pipe support, test a fresh jump after
   1–8 updates, holding A for 1–3 updates. Score middle
   support, actual raw speed and final X and height under a
   separate Down on 7710 or 7711. The E442 one-jump recipe is
   the matched control. Test up to ten native tapes and 12,000
   native advances. Pin a measured local improvement from
   power-on through 8-1.
3. As a separate model arm, grant X934 through X939 in
   sixteenths to a first right-pipe support on 7658, and
   X938 through X942 on 7657. Grant each original support's
   vertical fields and normal small size, and four aligned
   representative force phases 0, 20, 84 and 236. Start at
   raw -24 with camera X770 and warp control 6. Use E122 or
   E442's first three restart updates and the following
   Left+B arc. Vary the first A hold from 1–5 updates, the
   wait from middle support by 1–8, and the last A hold by
   1–3. Record the eastmost X of a modeled correct 7710
   mouth and valid next-jump geometry in each phase. These
   are conditional horizontal starting positions. No game
   state is changed to create a support. Allow up to ten
   million modeled movement updates total. If a real observed
   support qualifies, verify its actual FM2 continuation and
   8-1 and axe timing in pinned FCEUX. Keep bulk data in
   ignored local/experiments/E471. Preserve both controller
   ports and FM2 commands in physical comparisons.

Compare the observed 7659 support date over X934–938 in the
same conditional model and budget. Where the late first jumps
reach the middle pipe and the last approach without a modeled
latch, replay up to ten of them with Down on 7711 to verify the
late-jump result against the restored current route.

### Continue the closest archived 7658 support

The E278 native episode b7602-3-d7630-1 reaches X941.3125
on 7658 at raw -24, face 3 and force 220. This is beyond the
conditional 7710 limit. Compare its ordinary return to the
earlier E442 landing on 7657. Authenticate the E278 movie
and native trace. Starting with its first capped sample on
7653, clear Left on the last zero to five airborne updates
before support. Preserve X, Y and other movement, with force
as the only post-landing motion difference. Reuse the same
two restart preparations and short holds from the conditional
comparison, trying an actual modeled Down through 7712.
Pin the unmodified-phase and best different-phase returns
from power-on through playable 8-1. Score same-date X
independently of position on the first support and local
pipe-entry date. Allow up to two original-start movies and
use the remaining movement budget.

## Results

The ordered movement matches 156 updates in the three pinned
returns and reproduces the World 8 pipe contact for all three.
E122 and E434 use Down on 7711 at X812.6875. E442 first uses
Down on 7712. The left pipe needs both of Small Mario's feet
to sample the X800 and X816 top tiles. The east edge of the
eligible X range is X812.9375.

The late-first-jump comparison tries 41 opening schedules.
Twenty-four make middle-pipe support and none projects a latch
by 7711. Ten native candidates and the restored E122 control
use 8,295 advances. Every candidate agrees with the movement
model through its Down attempt. The closest candidate reaches
X816.6875 at raw -40 on 7710, which is 3.75 pixels east of the
early mouth and 1.5 pixels behind E122 at that date.

The conditional screen completes 5,928,072 movement updates.
The eastmost eligible first right-pipe X for each sampled phase
is as follows. These are modeled start positions, with the
tested stock return geometry and one of the two restart input
sequences. No movie is claimed to enter these supports.

| First support | Force 0 | Force 20 | Force 84 | Force 236 |
| --- | ---: | ---: | ---: | ---: |
| 7657 | 940.5 | 940.5 | 940.3125 | 939.9375 |
| 7658 | 938.0 | 938.0 | 937.8125 | 937.4375 |
| 7659 | 935.5 | 935.5 | 935.3125 | 934.9375 |

The actual E278 episode makes support at **X941.3125 on 7658**,
with raw -24 and force 220. The six coast preparations complete
94,098 modeled movement checks. Releasing Left on 7657–7658
changes the support force to 28 with the same position and
speed. Both best paths land on the middle pipe on 7681. The
[retained coast movie](candidates/earlier-supported-return.fm2)
then reaches **X816.3125 on 7710**, **7/16 pixel** farther west
than the matching unmodified-force route. It is 3/8 pixel
farther west than E442's 7657-support return at the same
deadline, and 3.375 pixels east of the actual 7710 mouth.

The unmodified-phase and two-coast movies each match all 59
modeled updates from power-on FCEUX. Both enter World 8 on
7712 and first reach playable 8-1 on 7933. The 7711 best local
entry and the earlier frame-rule deadline remain open.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E471-four-two-conditional-world-eight-return
python3 -B "$experiment/return_path.py" --native | diff -u "$experiment/evidence.json" -
```
