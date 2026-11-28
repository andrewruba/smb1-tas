# E246 · Steer independently through the 8-4 water-pipe return

R000 enters the water pipe on 16549, reaches playable water on
16719 and finishes on displayed axe frame 17,868. The earlier target
is a real latch by 16548 with destination 2/0 and playable water
before 16719. Confirm any resulting saving with calibrated pinned FCEUX
playback from power-on through the ending.

E241 loads water early and reaches X3406.4375/Y80 on 16548 with
the original return. The pipe mouth's east limit is X3404.9375.
On 16531 Mario first grounds at X3441.9375/Y128 with raw/cache speed
−24 and facing 3. Left+B on 16532 brings raw speed to −26 but
faces left. A running jump from there first clears the east edge on
16542 at X3420.8125/Y87. Holding the faster facing through a later
takeoff ran into the pipe side. E245 used a small set of return
steers from its loaded ground states. Independently choosing the
turn and jump inputs can change the first westward crossing and
the first eligible Down landing together.

## Stock small Mario movement comparison

Branch from E241's exact 16530 airborne pose or from any recorded
E245 scout with destination 2/0, X3426–3468 and live Y128 ground
on 16524–16532. Keep E245 controller prefixes intact up to each
recorded root. Deduplicate identical movement and collision state
at the same update. The known room geometry is the Y32 ceiling,
the Y160 floor and the water pipe at X3392–3423 with mouth Y112.
Check the loaded block columns in the original observation and
selected roots. Use E155's horizontal input filter and masked
friction, and the verified dry jump, gravity, foot and side order.
Confirm all modeled movement fields on E241 and an independent
test window before using the search. Actor motion and camera writes
are outside the arithmetic. All selected roots already load water.

On each ground update test all combinations of Left, Right and B.
On each airborne update test the four Left/Right masks. Test an
independent fresh A edge from Y128, then holding or releasing
A independently during that jump. Allow one new jump per start.
On potentially eligible gameplay updates test Down alone or Down
with steering from air. Check the two mouth tiles on the update
with a descending foot sample. Also record the deadline position
on actual Y80 support with effective Down.

Preserve exact position, motion, vertical and side state when
merging within a frame. Prune only if a deliberately favorable
westward movement rule cannot reach X3406.5 by 16548. It permits
maximum dry acceleration, faster directional skids and a free
one-pixel west correction with speed reset. Partition the E245
roots by starting update. Each group has at most six million
model advances and 260,000 live states. Report any incomplete
group. Replay up to eight leading distinct measured-prefix
movies in the native harness through 16725 and pin the earliest
changed entry or a new close control. Any earlier playable entry
earns a full-run continuation.

```sh
python3 -B experiments/E246-eight-four-independent-pipe-return/return_model.py check
python3 -B experiments/E246-eight-four-independent-pipe-return/return_model.py screen
python3 -B experiments/E246-eight-four-independent-pipe-return/return_model.py replay
```

Bulk outputs stay under `local/experiments/E246/`.

## Verified result

The movement and pipe handling match all 27 checked updates in
the original-start E241 and E245 observations. The screen completes
534,340 modeled advances from 723 distinct states, including 19
within the relaxed travel cut. None predicts a latch by 16548.

The closest modeled effective Down is X3406.5/Y80 at raw −39,
1.5625 pixels east of the mouth. Both selected histories match
that position in the native game. They enter on 16549 and start
playable water on 16719. The [retained return](candidates/independent-return.fm2)
matches the native game at all four tracked updates and both
transitions in pinned FCEUX from power-on. Its complete calibrated
replay ties the displayed axe at 17,868, reaches the ending on
18,757 and matches the three E001 finish images byte for byte.

The coverage applies to the measured loaded states and ordinary
floor, jump and pipe collisions. The comparison leaves earlier
outbound state changes and enemy-assisted motion outside its scope.

[Compact evidence](evidence.json)

```sh
export QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy
python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E246-eight-four-independent-pipe-return/candidates/independent-return.fm2 \
  --out local/experiments/E246/fceux-leading-001 --start 16530 --end 16725
python3 -B scripts/measure_timing.py \
  --movie experiments/E246-eight-four-independent-pipe-return/candidates/independent-return.fm2 \
  --out local/experiments/E246/finish-001 --limit 19000
python3 -B experiments/E246-eight-four-independent-pipe-return/return_model.py report \
  | diff -u experiments/E246-eight-four-independent-pipe-return/evidence.json -
```
