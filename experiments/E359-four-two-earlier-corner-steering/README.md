# E359 · Steer earlier into the first 4-2 brick corner

R000 and the pinned E311 remake reach playable 8-1 on 7933. E311
takes the intended source pipe on 7161 and the World 8 pipe on 7711.
Test whether a deeper first brick contact can carry to X564.125 at
running speed with at least 132 integer camera pixels on 6843. A
successful continuation must reach the real 47/0 source pipe by
7160, the World 8 pipe by 7710 and playable 8-1 by 7912. Use the
original-start calibrated displayed axe to measure a full-run gain.

## Starting state and hypothesis

Use the original-start E311 `remake-from-r000.fm2`, SHA-256
`192f82846d338f925eaf93a8cb81086429cdc2ed407f4140b370aa3c35be9b79`,
and its pinned trace in `local/experiments/E311/fceux-transfer-001`.
Mario first reaches the Y176 floor on 6766 at X423.0625, with raw
and cached speed 40, force 76, camera X311, right facing and motion,
clear sides, no side timer and running timer zero. E314, E317 and
E325 keep the inherited ground input through 6770 at X433.0625.
Changing the four previous grounded updates may give the 6773
running launch a distinct position, speed or force. E314 finds
X473.6875 at the descending foot on 6789 with camera X361. E325
permits camera X362, where the same arc has geometric room until
X474.4375, and scores contacts from X474. The new comparison starts
at the first floor update and admits X473.75 or farther with
camera X362 or farther west.

Use `PlayerCtrlRoutine`, `PlayerPhysicsSub`, `ImposeFriction`,
`ScrollHandler`, `PlayerBGCollision`, `DoFootCheck` and
`ImpedePlayerMove` in the verified disassembly. A deep descending
foot calls the correction before checking the sides. Measure X
before that correction and use the camera from the same update.

## Bounded comparison

1. Verify the E311 trace and E314's archived phase preparations and
   controls. Recover the 64 floor phases from those controller movies
   on 6766 by the verified capped recurrence, or observe them with
   the existing native harness if an invariant cannot be checked from
   the saved data. A measurement arm may use the 63 E314 Right-omission
   histories and two controls from 6632 through 6766, at most 15,342
   native advances. Check that every admitted state shares the measured
   room, floor height, camera, collision bits and movement fields
   apart from the four-aligned remainder. Confirm the inherited
   6767–6770 rows reach the archived E314 6770 phases.
2. Vary Left, Right and B independently on 6767–6772, without a
   fresh jump. Keep simultaneous directions. Check the actual loaded
   floor tiles, state and camera before deduplicating identical states.
   Admit live Y176 floor starts with positive raw and cached speed
   of at least 25 and clear sides for a fresh 6773 running jump.
   Model all four airborne directions with B held and eleven A updates
   on 6773–6783. Compare through the first solid contact or 6789.
   Reuse E317's checked vertical profile, ordered head, feet and side
   probes, camera update and reverse position screen. Allow at most
   500,000 states in each layer and 21 million total modeled updates.
   Report distinct launch states and contacts with X at least 473.75
   by camera column, and report any unfinished coverage separately.
3. Carry at most six useful new contact histories into the E311 and
   E318 floor restarts. Test the inherited masks and the E325 restart
   family with up to 108 changed native histories and 30,000 native
   advances through 6843. Check the first two corrections, Y128 and
   Y112 supports, cap and camera. Pin up to two distinct useful
   witnesses from power-on in FCEUX. A pace-qualified state earns a
   separately bounded source approach, actual destination and timing
   check. Keep both controller ports and all commands outside the
   defined controller 1 changes. Keep raw observations and all trial
   data under `local/experiments/E359/`.

## Result

The capped recurrence connects all **64** frame-6766 starting
remainders to their archived E314 observations on 6770 in 2,752
phase checks. The inherited ground comparison matches all 128
archived updates. The ground search includes the stale coin at
X448/Y192, which can be collected without impeding player movement.
Six grounded updates produce **24,702** distinct running launch
states after the conservative position screen.

The ground and air comparison completes **11,801,248** movement
checks. The largest air layer holds 358,358 states. The generous
arc reaches X474.4375, while the modeled stock inputs tie the
previous **X473.6875 at camera X361** first foot on 6789 in 22
distinct contact states. Every deeper position through camera X362
misses the comparison's movement constraints. The closest contact
remains 1/16 pixel short of the continuation gate. No native restart
or source timing replay qualified.

E314 recorded 14 distinct movement states at the same contact
position. The E359 summary retains the tie count and the single
leading state. Its raw and cached speeds of 38 and force of 84 match
the E317 leader. The remaining tied states have no saved field-by-field
comparison for ranking a later floor restart.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E359-four-two-earlier-corner-steering/steer.py \
  | diff -u experiments/E359-four-two-earlier-corner-steering/evidence.json -
```
