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
