# E361 · Compare the tied first-corner restarts in 4-2

E359 reached the same deepest first foot as E314 at X473.6875/Y118,
camera X361, on 6789. It counted 22 distinct contact states. E314
counted 14 and recorded forces 32–84 in steps of four. A matching X
can produce a different restart if cached speed, facing, running
state or force survives the foot correction. E318 verifies that the
force at the following Y128 floor can decide whether a fresh jump
keeps a second eastward correction and one more camera pixel.

Use R000 as the parent and E311's original-start remake as the movie
base. The pace gate is X564.125 at raw 40 with at least 132 integer
camera pixels on 6843. An earlier timing result requires the real
47/0 source pipe by 7160, the World 8 pipe by 7710, and playable 8-1
by 7912. For a comparable faster run, check the calibrated displayed
axe in pinned FCEUX from the original start.

## Exact comparison

1. Verify E359's E311 movie and phase archives and repeat the same
   six grounded updates from 6766 and fixed 6773 eleven-update A arc.
   Capture the complete modeled horizontal state at frame 6789 for
   contacts at X473.6875/Y118 and camera X361. Recover a controller
   prefix for each state. Repeat the same air calculation using the
   original E314 preparations on 6771–6772 from their verified 64
   frame-6770 states. Reproduce the E359 count of 22, E314 count of 14,
   and the previously recorded forces. Leave the earlier experiment
   files and their saved reports intact. Allow up to 21 million
   modeled movements across the two arms and at most 500,000 states
   per layer. Report incomplete comparisons if a ceiling is reached.
2. Compare each contact before and after the source-ordered
   `ImpedePlayerMove` correction. The correction sets raw speed to
   zero, moves Mario one pixel west and installs a 16-update hold.
   Distinguish changes in surviving cached speed, force, facing,
   direction, running state and side bits from changes that disappear
   on the correction. For novel corrected states, model the inherited
   E311 and E318 inputs through the first inward turn and settled
   Y128 floor on 6796, using the same fixed vertical and loaded-terrain
   checks as the earlier corner studies. Retain a changed support or
   held-camera state only while its pace can still reach the 6843 gate.
   Prefer additional east corrections, a distinct useful low-force
   launch and the best forward position with the held camera. Use at
   most six novel exact prefixes for playback. If the selected suffixes
   merge into prior states before the launch, record that and stop.
3. Replay the selected prefixes with the inherited E311 and E318
   restarts and E325's already defined variations on the 6797 fresh
   A direction, the 6798 B-only or Right+B input and the one-update
   recovery delay. Use at most 108 changed histories and 30,000 native
   advances through 6843. Keep both controller ports and all movie
   commands outside the defined controller 1 changes. Observe the
   corrections, support dates, X, camera, and raw and cached speed.
   Confirm at most two useful distinct changes from power-on in
   pinned FCEUX. If a path meets the pace gate, retain it for a bounded
   source continuation and real original-start World 8 timing. Keep
   generated traces and unselected movies under `local/experiments/E361/`.

## Result

The two arms complete **14,541,484** modeled movement checks. They
reproduce all **22** E359 contacts and **14** E314 contacts at
X473.6875/Y118 and camera X361 on 6789, including the complete input
prefix for each state. All 14 E314 states appear in the E359 set.

The eight additional states have forces 56–84 in steps of four.
Each matches a prior state in every field except `RunningSpeed`
at `$0703`, which holds 39 in the additional state and 40 in the
prior state. Their actual raw and cached speeds are both 38 before
the forced stop. The only source read of `RunningSpeed` branches
on zero versus nonzero. Both stored values take the same friction
branch. The forced stop therefore leaves the same 14 movement
states for the recovery, and both inherited input histories lead
to the same 14 Y128 floor states as the earlier contacts.

The correction and seven following updates match both pinned E311
and E318 traces. The exact comparison found no new restart state
to carry to 6843. No native histories or timing replays qualified.

[Exact states and input prefixes](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E361-four-two-tied-corner-restart/ties.py \
  | diff -u experiments/E361-four-two-tied-corner-restart/evidence.json -
```
