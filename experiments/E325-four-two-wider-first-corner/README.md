# E325 · Enter the first 4-2 brick corner one camera pixel farther east

E311 enters the intended source pipe on 7161, the World 8 pipe on
7711, and playable 8-1 on 7933. The earlier window needs the World 8
pipe by 7710. The ordinary earlier source approach needs X564.125
at running speed with at least 132 integer camera pixels on 6843.
Measure the intended destination and playable split before scoring a
new calibrated original-start finish.

## Starting states and hypothesis

Use the 64 original-start E311 force preparations after 6770 that
E314 replayed at X433.0625/Y176, raw and cached speed 40, camera X321.
The E314 and E317 exact corner checks imposed camera X361 as a
maximum. E317's geometry relaxation, which permits any forward step
up to running cap, allows the ordinary eleven-update A arc to touch
the brick at up to X474.4375 on 6789. At this contact the camera
would be X362. The best actual X361 contact is X473.6875.

E323 needs at least X494.0625 at the Y112 shelf on 6813 with
favorable force, or X494.3125 with its immediate Right+B phases.
Merely translating the two-nudge exit east also moves the camera
by one pixel. Test the actual foothold, force and camera together.
A useful outcome needs to retain or recover the 132-pixel offset.
Use the verified `ScrollHandler`, `DoFootCheck` and
`ImpedePlayerMove` and the actual loaded collision tiles from E317.

## Bounded comparison

1. Use E317's verified movement and solid-tile recurrence. Check its
   controls and all 64 preparations. Use all E317 grounded inputs
   through 6772 that produce a running jump and replay
   the 6773 takeoff with eleven A updates. Vary every Left/Right
   combination while holding B. Permit camera X362. Retain only
   branches whose allowed forward steps could reach X474.0 or farther
   at the descending first foot on 6789. Stop before the inward
   correction. Cover at most 500,000 states per layer and 16 million
   modeled transitions. Compare maximum contact X and force, and
   retain up to six input histories with distinct contact X/force.
   Rank by deeper contact, then acceleration phase. Ground/air state
   follows the measured vertical arc and simultaneous directions stay
   intact.
2. For each retained prefix, start with E318's inward turn and
   lower-floor inputs through 6796. Test the E318 one-update A on
   6797 with all four direction masks and A up on the next update
   with B alone or Right+B. Test Right+B recovery as recorded or delayed
   by one update, then use the E318 shelf release. Include the two
   unmodified E311 and E318 exit controls. Use the native bounded
   harness with up to 108 paths and 30,000 advances through 6843.
   Check loaded tiles, first and second foot, first Y128 and Y112
   supports, X, force, speed and final camera separation. Validate the
   strongest distinct successful contact from power-on in pinned
   FCEUX. An actual pace-qualified approach earns a separately
   bounded course to the correct next section.

Keep selected input movies and compact evidence here. Keep generated
trial data at `local/experiments/E325/`.

## Result

The movement model matches 128 archived ground updates and all 17
airborne updates in each of three pinned control movies. It verifies
all 64 archived force phases and admits 838 distinct launch states.
The free-step comparison reaches X474.4375, as in E317.

The wider exact comparison completes **2,710,300** stock movement
advances with up to **109,257** states in one layer. By the end of 6787,
180 actual movement states can still reach the deeper contact under the
free-step assumption. None preserves that possibility with real movement
on 6788. The screen finishes without reaching either limit and finds no
first foot at X474.0 or farther. The verified X473.6875 contact at camera
X361 remains the strongest measured contact on 6789.

The result applies to uninterrupted positive movement on the 6773
eleven-A arc from the measured 6770 starts. The recovery and timing
comparisons had no qualifying contact. No new gameplay or timing
replay was needed. [Compact evidence](evidence.json)

```sh
python3 -B experiments/E325-four-two-wider-first-corner/wider.py \
  | diff -u experiments/E325-four-two-wider-first-corner/evidence.json -
```
