# E291 · Brake earlier into the 1-1 flag from the direct high stair

The E290 route comes down facing right at X3149.0625/Y152 on 1278.
The earlier E258 and E235 routes miss the castle probe at X3267 on
1413 by a quarter pixel. The timer must be written by 1816 to reach
playable 1-2 on 2465 under the observed ending. R000 reaches playable
1-2 on 2486 and finishes at the displayed axe on 17,868.

## Earlier brake and measured starts

Use the pinned E290 running jump from the Y64 stair. On 1276 its
right-facing X3144.0625 pose has raw speed 40 and force 232. With
inherited movement the descending Y164 sample on 1281 arrives at
integer X3156 or farther east, where its right foot can meet the
flag base. The verified `DoFootCheck` either lands on the block at
that height or takes a side correction at deeper overlap. The
`HandleClimbing` shaft test then uses the narrow horizontal band.
Moving direction and the X fraction at the grab control the automatic
castle walk. Earlier Left+B on 1277–1281 projects X3155.9375 on
1281, one sixteenth inside the clear side of the right-foot cutoff.
This changes the local contact sequence before the usual model start.

Confirm the saved Y152 witness against the E127/E167 movement model
and the existing E167 FCEUX control replays. Pin all 90 edited E290
carry starts on 1278, including their recorded controller movies.
Use the E290 Y152 witness from 1213 and compare 64 force phases.
Release Right on the first 0–63 of the airborne running updates
1214–1276, preserving A and B. For each phase compare inherited
Right+B on 1277–1278 with Left+B on both updates. Keep both original
controller ports and commands outside these edits. The 128 schedules
include the unchanged variant and must stay below 10,000 native
advances. Match both the X and the vertical arc to the checked model
through 1278, and reject any approach whose intended phase, collision
or movement fails the check.

## Contact and timing comparison

Group measured starts by Y on 1278. Retain one representative for
each exact movement pose. Use E235's checked equivalence on the
continuous Y176 floor and keep the full state elsewhere. Enumerate
all effective E127 inputs including simultaneous directions through
1289. Keep the verified permissive reachability cuts. Stop a height
group at one million live states or 18 million advances, with a
combined limit of 48 million. Report capped coverage explicitly.
Rank direct flag entries by actual height, direction and the modeled
castle and timer. A nonstandard grab height earns its own timing
observation.

Always replay the complete five-update Left+B witness, and compare
up to four distinct modeled contact leaders. If there are no direct
contacts, also replay the E290 original as a timing comparator.
Use the common R000 prefix through 1048 in the native V2 harness,
its restored comparison and no more than 11,352 advances. Observe
the flag mode, first floor and shaft contacts, castle task 2, timer
write and playable 1-2 through 2520. Independently replay the
strongest changed route from power-on in pinned FCEUX. An earlier
playable 1-2 earns a retimed complete replay and comparison with
the calibrated displayed axe and ending. Keep bulk data under
ignored local/experiments/E291.

## Verified results

The native preparation compares 128 histories. Each arm realizes all
64 force phases while preserving the measured running arc through
1276. The last two updates agree with the exact movement and contact
model in every preparation. The original-start E290 replay matches
six additional descent/contact updates, and the two older model
controls match 21 updates.

The 90 earlier archives and 128 preparations reduce to 172 distinct
movement states across 22 height bands. The full contact comparison
finishes at **10,695,624 modeled advances**, with no direct grab through
1289. The Y152 preparations alone contribute 128 states and 2,214,920
advances. This covers the measured roots and the ordinary movement
and flag-base inputs in the model. It does not model the ordinary
flag-lowering sequence beyond its first attachment.

The [earlier brake](candidates/earlier-brake.fm2) reaches
**X3155.9375/Y164 on 1281** at raw speed 36 with both sides clear.
It clears the first right-foot overlap by 1/16 pixel. The next two
updates produce foot corrections at Y168 and Y172. The Y176 landing
on 1284 leaves X3157.125 and raw speed zero. The inherited continuation
stalls short of the flag and reaches no playable 1-2 by 2520.

The unchanged E290 comparison enters ordinary flag mode on 1282 at
Y160, starts the castle task on 1447, and writes the timer on 1850.
Playable 1-2 is **2507**, one 21-frame interval after R000. Both
changed timing movies are verified independently from power-on in
pinned FCEUX. No earlier split qualifies for calibrated axe timing.

```sh
for stage in check phase model timing verify; do
  python3 -B experiments/E291-one-one-deep-flag-descent/contact.py "$stage"
done
python3 -B experiments/E291-one-one-deep-flag-descent/contact.py report \
  | diff -u experiments/E291-one-one-deep-flag-descent/evidence.json -
```
