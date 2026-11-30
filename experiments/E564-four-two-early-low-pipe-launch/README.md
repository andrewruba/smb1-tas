# E564 · Launch from the earlier low pipe in the World 8 room

R000 is the timing reference. E518 preserves the fastest
intended room arrival on 7236. Its high-pipe chain stands
on the next lower pipe at X417.0625/Y80 on 7410, six
updates before E123's original foothold. The repaired
E518 movie waits until 7417 for the next A, reaches the
raised catwalk on 7431 and enters World 8 on 7711.

Use the actual early Y80 support for an earlier catwalk
jump. The catwalk begins at X480. Small Mario's right foot
samples X+12. At raw 40 the cap line puts the closest
earlier row at X467.0625 on 7430. A jump can change the
arrival and running force without clearing that horizontal
distance sooner. A different cap phase at the next long
jump may prepare the main roof.

## Bounds

1. Authenticate E518's repaired high-pipe original-start
   replay, the 7161 zero-scroll source and the actual 7236
   room. Verify the early Y80 support, catwalk and first
   ordinary Y32 support. From 7410 try fresh A on 7411–7419
   held 4–16 updates. Use Right+B otherwise through 7465.
   Compare the settled takeoffs and the actual inherited
   7417 launch. Allow up to 117 changed schedules and
   15,000 native advances. Keep real first Y32 support,
   cap pace, stored vertical phase and grounded force.
2. From up to two different on-pace catwalk footings,
   clear Right while retaining A and B for one, two or
   three updates on a short verified raw-40 airborne
   window. Retain the same realized landing and track the
   force into 7465. Allow up to six more tapes and 8,500
   advances. Compare up to eight distinct final states
   with E518's unchanged 7466 onward suffix through
   7940, in at most 13,000 advances. At warp lock verify
   camera X770 and warp control 6 and compare position,
   force, facing and fall phase. Measure actual World 8
   and playable 8-1 for any usable carry.
3. Pin at most one distinct useful catwalk or suffix in
   original-start FCEUX. A timing candidate needs World 8
   by 7710, playable 8-1 by 7912 and an earlier calibrated
   displayed axe. Preserve both ports, original commands
   and both opposing directions. Keep bulk observations
   in ignored `local/experiments/E564/`.

### Retain the westward sixteenth through the roof turn

If the first capped phases all spend a sixteenth on the
later 7524 grounded Left and miss the fixed suffix, use
the earliest cap catwalk and its one- to three-update coast
variants. Beginning after their true 7431 landing, compare
Right+B with up to three separated substitutions of B-only
or Left+B through 7465. Verify the known dry ground update
and allow at most one sixteenth of position loss. Use up
to 200,000 exact movement checks. Prefer late force nearest
the original 7465 force 88, with actual raw 40 and the
same motion flags, and require the modeled inherited
trajectory to retain raw 40 through 7524. Compare at most
six actual continuations and 13,000 native advances to
7940. The same single original-start replay allowance
covers the strongest real timing or positional result.

## Results

Of 117 jump schedules, 89 reach the Y32 catwalk with
the original running pace. The successful early phase
starts A9 on 7411 and lands at X469.5625/Y32 on 7431.
The six short coasts preserve their original landing
date and X while changing the horizontal carry force
by 28 per released Right. With unmodified later inputs
each of the four measured force phases spends 1/16
pixel on 7524 and preserves the warp lock at X882.0 on
7596. All four fail to reach the intended World 8 pipe
with the inherited return.

The additional ground comparison takes 5,938 movement
checks and yields six actual sampled paths. The best
uses B-only on 7454, 7456 and 7459. It keeps X554.5625
and raw 40 at 7465, changes horizontal force from 88 to
104 and preserves full pace into warp activation on
7596. Its original-start replay agrees with all 531
native samples and enters World 8 on **7711**. Playable
8-1 remains **7933**. The movie also preserves the
original 7161 source and 7236 intended room start.

Moving the middle B-only input from 7456 to 7457 carries
the same horizontal movement phase one sixteenth farther
west at 7465. It still activates the warp on 7596. The
matched position difference survives through the last
grounded sample at 7630. On 7631 the successful movie
walks off the roof at **X957.0**, and the westward
variant remains grounded at **X956.9375**. It leaves
on 7632, first reaches the right pipe on 7660 instead
of 7659, and misses the inherited return.

The four bounded native batches use 44,045 advances.
The [retained early launch](candidates/early-low-pipe.fm2)
offers a distinct verified phase with the existing
7711 and 7933 timing. No earlier frame rule is saved.

```sh
set -o pipefail
experiment=experiments/E564-four-two-early-low-pipe-launch
python3 -B "$experiment/catwalk.py" --pin | diff -u "$experiment/evidence.json" -
```

[Evidence](evidence.json)
