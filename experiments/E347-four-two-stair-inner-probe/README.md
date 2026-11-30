# E347 · Check a direct entry below the 4-2 warp roof from the lower stair

E311 reaches the World 8 pipe on 7711 and begins playable 8-1 on
7933. An equivalent valid latch by 7710 can move playable 8-1 to
7912. A route inside the warp chamber from the west could avoid the
long eastward run and return. The score remains the actual World 8
pipe, comparable playable split and calibrated original-start axe.

E113 and E252 reproduce shallow descending foot corrections from
the X752 staircase. E252 reaches X760.3125 on the last such sample,
still west of the inner side probe at X766. E201 shows that starting
farther east can instead hit the preceding side on the first rising
updates. The exposed underside of the roof starts at X768. The
small-player right foot can first enter its probe range at X756,
where normal foot contact can force roof support. From Y37 to Y47,
a descending foot may push Mario east while holding the camera.
Depth before the foot and the dates of the low-speed samples
determine whether Mario can enter the inner probe at Y48. Read
`PlayerBGCollision`, `DoFootCheck`, `DoPlayerSideCheck` and
`ImpedePlayerMove` in the verified PRG0 source.

## Starting point and test

Use E310's verified four-tap staircase movie at X727.0625, Y64 and
raw speed 40 on 7534. Verify E025 loaded terrain, E310's exact
movement model against its inherited staircase samples, and E113
and E252's pinned eastward contact observations.

First grant every grounded launch X from X727.0625 through the
Y64 stair's support limit. Observe the loaded west face with the
actual head, feet and side order. For each of the running, walking
and standing dry jump classes, compare holds of one through 32
updates. Grant every allowable raw speed in the class before the
first collision, then up to two raw units of acceleration each
update. A collision can supply the actual one-pixel correction
and speed reset. A westward foot or left-side contact uses the
simulated or remembered moving direction. A discarded contact
may not create a new jump or alter the arc. Stop at the first
grounding on Y32, a head collision, or the first Y48-or-deeper
support. A first Y48 support can exercise the inner side probe
on that same update. The first-stage gate is an X766 side sample
at Y48 or deeper without a previous roof landing, as a prerequisite
for reaching the open chamber at X784 or farther east. Limit the
comparison to 12 million moves and 200,000 states per layer.
Keep distinct profiles and the best deeper contacts for comparison.

If the relaxed geometry passes, validate exact dry controls from
the E310 lower stair. Compare up to 512 native preparations and
continuous jumps with one early brake and a separate turn at the
first descending foot, through the measured Y48 support and the
next 12 updates. Allow no more than 60,000 native advances and pin up
to two useful changed contacts from power-on in FCEUX. A live chamber
entry earns an actual World 8 activation and latch check followed by
an original-start calibrated finish if the split advances. Keep all
original commands and both controller ports except the named
controller 1 masks, including simultaneous directions. Store bulk
evidence under ignored `local/experiments/E347/`.

## Cover each dry speed class

The first pass exhausted its cumulative bound in the running class.
Use an admissible reverse position screen that grants any horizontal
step up to the raw cap and any sign-compatible one-pixel response.
The forward comparison still uses each simulated raw speed and the
actual order of the probes. Give each of the three speed classes its
own twelve-million-move allowance. Try the arcs whose apex is closest
to Y37 first, then the other arcs. Keep the same position, depth,
model layer and gameplay limits. Report any incomplete coverage
separately by class.

## Finish the remaining long arcs

The per-class pass covers all 32 standing profiles, 21 of 32 running
profiles and 24 of 32 walking profiles. It finds no inner side
sample. Give each incomplete class one additional twelve-million-
move tranche, starting at its first unfinished hold and keeping the
other search and replay limits. No standing profile needs another
comparison. This finishes the continuous lower-stair jump family if
all remaining holds fit the two tranches.

The second tranche completes the walking class and leaves only
running holds 30–32. Check those three holds in one last allowance
of eight million moves under the same reverse and forward rules.

## Result

The movement model matches 27 four-tap staircase updates, 24
E113 contact updates and seven E252 contact updates in the pinned
replays. The new probe routine separately agrees on 14 descending
updates, including the inward corrections and stair landings.

The three completed tranches cover **96** dry jump profiles in
**57,500,520** distinct forward movement checks and **5,305,600**
reverse geometry checks. No admitted position reaches the X766
inner probe while below the roof. The deepest position recorded
among states kept by the reverse screen is X758.375. The known
E252 X760.3125 is an observed contact outside those retained
target-reaching lanes. No new native trial qualifies.

This result covers a continuous dry launch from the measured Y64
stair, with ordinary first head and foot order and the recorded
terrain. A prior change to the launch support, a head bounce, or
a sequence with an intermediate landing and renewed jump would
need a separate model.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E347
python3 -B experiments/E347-four-two-stair-inner-probe/stair.py \
  > local/experiments/E347/classes.json
python3 -B experiments/E347-four-two-stair-inner-probe/stair.py \
  --remaining local/experiments/E347/classes.json \
  > local/experiments/E347/remaining.json
python3 -B experiments/E347-four-two-stair-inner-probe/stair.py --max-advances 8000000 \
  --remaining local/experiments/E347/classes.json \
  --remaining local/experiments/E347/remaining.json \
  > local/experiments/E347/long-running.json
python3 -B experiments/E347-four-two-stair-inner-probe/stair.py --report \
  | diff -u experiments/E347-four-two-stair-inner-probe/evidence.json -
```
