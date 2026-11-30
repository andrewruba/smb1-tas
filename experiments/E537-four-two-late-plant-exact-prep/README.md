# E537 · Preserve more of the late tall-plant running line

R000 is the timing reference. E533's pinned later jump obtains
X1347.625 at camera X1216 on 7157. It is already continuously
at raw 40 after 7123. The faster E533 inputs reach X1321.375 at
raw 40 on 7146, 1.25 pixels ahead of the pinned witness at
that check, with the same gap 131. Use the faster measured
cohort as the pace baseline. E523 and E450 show the last
camera-safe position for that gap, so a new X gain alone cannot
qualify the source. The touchdown must support a real hold or
different legal timing and still allow 47/0 on 7160.

## Bounds

1. Authenticate the E485 tall footing and E533's complete
   preparation and carry archives. Start at X1237.5625/Y64 on
   7110. Verify the plant's first overlap check on 7115, its
   left edge and the player box's right edge. The late running
   jumps are at Y54 or Y59 on that check. A successful plant
   pass at those heights must be at integer X1245 or earlier.
   Wider collision or an actual change to the plant remains
   outside this model.
2. Use the pinned exact E210 horizontal model for grounded
   preparation and the first air inputs. Before A on 7114 or
   7115, compare all eight horizontal and B masks, including
   the B-released classes missing from E533. Give the launch
   and any subsequent 7115 update independent horizontal
   masks. Start A only from a supported state with cached
   speed at least 25. Keep the full movement tuple and position
   through the plant check, with actual positive motion. Use
   Right+B after the check through 7128 and verify that these
   states remain airborne until that date. Allow 500,000 exact
   movement checks and 60,000 states per layer. Compare the
   projection and real replay to E533's fastest branch, with
   +6/16 pixel at 7146 as the pre-source pace goal.
3. From up to two leading exact recipes per launch date, use
   A5, A7, A8, A9, A11, A13 or A19, preserving A on the two
   checked launch updates where applicable. The missing odd
   lengths test distinct release and contact phases. Allow up
   to 28 actual tapes and 9,000 native advances through 7160.
   Measure cap recovery, latest first source stop, true shallow
   support, and actual camera at the mouth. A new useful pace
   or contact earns one original-start FCEUX replay. A candidate
   qualifies only with a real 47/0 latch by 7160 and intended
   descent, World 8 by 7710, playable 8-1 by 7912, and verified
   displayed axe. Preserve commands, both controller ports and
   simultaneous directions. Keep bulk data under ignored
   `local/experiments/E537/`.

### Replay the measured last safe sixteenth

If a real running movie reaches X1347.9375 at camera X1216
on 7157, change only controller 1 on 7158 to dedicated Down.
Use the single selected original-start FCEUX run through 7239
to verify the complete pre-latch trace, the saved scroll and
destination over descent, and the actual room. This consumes
the planned original-start replay. The scoring gate remains
intended 47/0 and the earlier playable split.

## Results

The exact model matches 1,396 live precheck updates and 780
post-plant airborne updates in E533. It reproduces all 20
archived running-class clearances at the 7115 plant boundary.
Across **4,152** new movement checks, the best 7114 launch
again reaches the cap line at X1276.375 on 7128. The 28 real
continuations match their measured projections there. The
best 7146 X remains **1321.375**, tying E533's faster batch
line. Sixteen first source stops all occur on 7151. None
establishes a new camera hold at usable source pace.

The closest safe movie uses Right without B on 7111, Right+B
on 7112, Right without B on 7113, Left without B on 7114, and
fresh Right+A on 7115. It holds A through 7123, using Right+B
underneath from 7116. On **7157** it reaches **X1347.9375/Y128**
at raw 40, camera X1216 and destination 47/0. This gains **5/16
pixel** over E533's pinned movie on the same update. The gap
is still 131. The whole source-mouth column begins on the next
sixteenth and needs an actual camera hold to stay at X1216.

The [original-start Down replay](candidates/late-plant-boundary-down.fm2)
matches all 48 native observations through 7157. Down on
7158 latches 47/0 at X1350.4375 and stores +3 scroll with
camera X1219. On 7159 the camera advances to X1222 and the
destination changes to 66/8. The game loads entrance 8.
The 8,610-advance native comparison and actual FCEUX descent
establish a local fractional gain, with no earlier intended
source or playable 8-1 split.

```sh
experiment=experiments/E537-four-two-late-plant-exact-prep
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie "$experiment/candidates/late-plant-boundary-down.fm2" \
  --out local/experiments/E537/fceux-late-plant-down --start 7110 --end 7239
set -o pipefail
python3 -B "$experiment/prep.py" | diff -u "$experiment/evidence.json" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
