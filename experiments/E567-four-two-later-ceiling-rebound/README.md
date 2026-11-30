# E567 · Reach the first 4-2 east bank from a later ceiling rebound

R000 is the full-run timing reference. E311
leaves the first shelf at X563.5 with 132 camera
pixels on 6843. E424 requires X564.125 at that
gap for an ordinary earlier source brake. All
later movement on that line is already capped
before braking. E378 and E379 compare physical
east-bank contacts after ceiling rebounds from
6759–6765. E390 checks later rebounds for an
inward return against the west bank. A later
head contact at X448 followed by a slower
east-bank approach could alter the deep foot
and camera hold before the first shelf.

## Bounds

1. Authenticate E128's original-start upper-shelf
   movie and E378's verified X432 rebound. Start from
   E128's actual Y112 support after 6764 at
   X418.0625, raw 40 and camera X306. Check
   `PlayerHeadCollision`, `BumpBlock`,
   `DoFootCheck`, `DoPlayerSideCheck`, and
   `ScrollHandler`. Verify the loaded X432/X448
   ceiling, the west side of X480 and the original
   pending-block state.
2. Try fresh A on 6766–6768 held 7–9 updates.
   On the preceding grounded row use either Right+B
   or Left+Right+B. In each jump use no further
   brake, or start Left+B on 6773, 6775 or 6777
   for 6 or 10 updates, preserving A. Otherwise
   hold Right+B. Observe up to 126 changed
   tapes and 12,000 native advances through
   6796. Verify the original and restored
   controls. Identify the actual first X448/Y80
   block bump and its slot, shallow crossing,
   first east-bank deep foot or side stop, and
   first later supported Y128 state.
3. Keep up to four distinct newer real stops
   through 6791, preferring earlier date, lower
   camera and farther-east position. From those
   actual contacts reuse E363's ordered static
   carry and E378's relaxed hold-versus-pace bound.
   Compare a first-shelf target of X563.5625,
   raw 40 and at least 132 camera pixels on 6843.
   Allow up to one million exact moves per root,
   four million total and 300,000 states per
   layer. Use the existing bounded arithmetic
   and report unsupported changing terrain
   separately. If no new joint lead qualifies,
   pin one genuine new contact from the original
   start as a diagnostic. A verified joint
   candidate earns up to two controlled local
   carries and an original-start FCEUX replay.
   X564.125 at cap and the qualifying gap earns
   intended source by 7160, World 8 by 7710,
   playable 8-1 by 7912 and the calibrated
   displayed-axe check.

Preserve both controller ports, FM2 commands and
simultaneous directions. Keep bulk work under
ignored `local/experiments/E567/`.

### Delay the first east foot by one update

The strongest accessible X448 rebound starts
its Left+B brake on 6773. On 6782 it is still
airborne at X460.0625/Y100, raw 31. Its normal
release reaches X466.25/Y112 on 6785 and
lands shallow on 6786. Extend Left+B for one
through five updates from 6783 to keep the
right foot west of X480 for longer. For each
length, compare the normal forward recovery
and Left+B on 6788 followed by B alone through
6791. This adds at most ten native movies and
7,100 advances from the verified scout state
through 6796. Score any new deep east-bank
contact with the same four-root carry and
original-start verification allowance.

The delayed comparison produces four distinct
X357 stops and one farther-east X358 stop.
Check the fifth root within the same one-million
per-root limit so the wider X and later camera
combination receive the same position test.
Allow up to five million exact moves across
the five observed stops. Reuse the pinned
X357 original-start diagnostic.

## Results

The first 126 histories use 10,860 native advances.
They produce 68 verified X448/Y80 head bumps and
58 X432/Y80 bumps. The actual X448 contact dates
are 6773, 6774, 6775 and 6778. The only camera
stop in this first X448 set is a held Y128 floor
on 6796. The strongest earlier gap fall hits the
X448 brick on 6773 at X440.5/Y76 and raw 39, and
reaches X466.25/Y112 airborne on 6785. Its normal
release lands shallow on 6786.

The ten follow-up histories use 6,950 advances
and reach five distinct deep east-bank contacts
on **6787**. Extending the brake by two updates
keeps the right foot just west of X480 on 6786.
The next falling foot is sufficiently deep to
reset horizontal speed and hold the camera.
The selected diagnostic is verified from power-on
in FCEUX with 33 matching native observations.

| Frame | X | Y | Camera | Raw speed | Event |
| ---: | ---: | ---: | ---: | ---: | --- |
| 6773 | 440.5 | 76 | 328 | 39 | X448/Y80 head bump |
| 6785 | 465.625 | 112 | 353 | 30 | Airborne in the gap |
| 6786 | 467.5625 | 116 | 355 | 31 | Right foot still west of the bank |
| 6787 | 468.5625 | 120 | 357 | 0 | West correction at the east bank |

The separate one-update extension reaches X469.0625
at camera X358 on the same frame. Its paired inward
recovery gives X469/Y128 support on 6789. All five
distinct stops finish the exact carry comparison
in **2,832 moves**. The favorable hold-and-pace
bound takes 279,172 reset checks with no fallback.
Every carry loses the joint shelf condition by
6791. No new route reaches the one-sixteenth
target at gap 132, so no source trial qualifies.
The pinned contact stays in ignored
`local/experiments/E567/delay-east-foot/candidates/l2-turn0.fm2`.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E567-four-two-later-ceiling-rebound
python3 -B "$experiment/rebound_later.py" | diff -u "$experiment/evidence.json" -
```
