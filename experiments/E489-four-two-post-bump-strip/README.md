# E489 · Check the second-strip approach from the first brick bump

R000 is the timing reference. The target is the intended 47/0
source pipe on 7160 or earlier, World 8 on 7710 or earlier and
playable 8-1 on 7912, with an original-start calibrated axe
replay for any qualifying improvement.

E487's A3 witness reaches X822.0625/Y112/raw 40 on 6926 with
camera X710 after the first-strip underside bump. It is one
pixel west of E473's unbraked right-facing cap line on that
frame and enters the shelf with a different descent history.
Its unmodified continuation first stops at X851.0625/Y132 with
camera X740 on 6938. E473 changes A from an earlier dry shelf
start and tests brakes only after the second-strip footing.
E423 begins the ordinary dry jump on the lower floor.

The stock small-player feet at X+3 and X+12 sample Y+32
before the sides. While running off the first strip, lowering
the advance just before X829 could preserve shelf support and
change the second-strip height at first contact. Keeping the
same approach but changing the next one or two directional
updates after first reset could also retain more eastward
motion. Measure the camera and running pace together.

## Bounds

1. Authenticate the E487 native root movie and trace receipts.
   Branch after the actual grounded sample on 6926. Use
   Right+B to the 6982 bridge except for these changes:
   fresh Right+B+A on 6927–6931 for 1–4, 6, 8 or 11 updates;
   or B-only, Left+B or Left+Right+B starting on 6927–6929
   for one or two updates, followed by either no hop or
   a fresh hop immediately afterward for one, three or six
   updates. Include a no-jump cap comparison. Allow 108
   native histories and 13,100 gameplay advances.
2. Check first-strip departure, early shallow support at
   X852+, first deep-foot and side resets, and the last
   held X before camera release. Compare fresh recovery
   on at most three distinct first resets before 6955.
   Test one Left+B or Left+Right+B on the first or second
   following update and then B alone through the second or
   fourth following update, with Right+B afterward. Prefer
   a greater held gap at comparable measured bridge pace.
   Allow 24 more histories and 8,500 gameplay advances.
3. Pin up to two original-start FCEUX replays for a new
   earlier live support or a new held-and-running pair.
   A live bridge with X911.625/raw 40/gap 132 qualifies
   for the source-pipe and World 8 continuation. Preserve
   controller 2, simultaneous directions and command rows.
   Keep bulk output under ignored `local/experiments/E489/`.

### Carry the wider stopped route over the lift

If the reset recovery improves X at the same held camera and
reaches running cap at the bridge, compare the fastest continuation
and its pre-recovery control. Branch after 6971, while the 6926
route is still grounded on the Y176 floor. Try each fresh
Right+B+A on 6972–6976 with A held 1, 3, 5, 7, 11 or 15 updates.
Use Right+B otherwise through 7055. Allow 60 changed histories
and 20,000 native advances including restoration controls.
Inspect the first live lift support, dry shore and X with camera
gap on 7044. Replay one matched new and control shore pair
from original start when there is a retained X gain at cap.
The earliest source requires both sufficient held separation
and running pace from the measured shore before testing Down.

## Results

The 108 opening trials produced 51 second-strip upper landings.
The earliest recorded landing was 6947 at X874.5625/Y112/raw 40,
nine frames after E473's comparable top footing. Of the 45
first west-side stops observed at 6938, 18 held camera X739 and
27 held X740. All 45 were at Y132. The no-jump continuation
held a 116-pixel gap and reached X903.1875/raw 38 on 6982.

Left+B on 6928–6929 moved the first side stop to
X850.75/Y132 with camera X739. The best of 24 follow-ups used
B alone on 6939 and Left+Right+B on 6940, then resumed Right+B.
It gained 1/16 pixel by the last held update on 6953 and 4/16
pixel at running cap on 6982. The held gap was 122 pixels in
both control and changed runs. The changed run first reached
the Y176 floor on 6949 at X856.625/raw 17 with five timer
updates left. Its timer reached zero on 6956 at X865.8125/raw 24.

The 60 lift trials produced ten matched pairs that reached the
dry shore and were at cap on 7044. All ten carried the 4/16-pixel
gain. The selected pair held A on 6974–6988, jumped over the
lift area directly and reached the dry shore on 7014. The
changed input reached X1077.125/raw 40 on 7044 and
X1104.625/raw 40 on 7055 at gap 122. Original-start FCEUX
matched the 130 native samples from 6926 through 7055 for the
[selected movie](candidates/j6974-a15.fm2) and all 85 samples
from 6971 through 7055 for the matched brake-only control.

The 192 trial histories took 40,786 native gameplay advances,
including restoration and control work. The changed route passed
the positioning threshold on the bridge at running cap and was
ten pixels short of the required camera gap. This search ended
at the shore. The recovery trials left A released through 6971,
including after landing on the lower floor while the camera was
still held.

[results.csv](results.csv) gives the measured comparisons.
[evidence.json](evidence.json) contains the archive and replay
hashes, branch counts, and selected states. Reproduction uses
the E487 `braked-running` outputs under `local/experiments/E487/`.
Run `python3 -B experiments/E489-four-two-post-bump-strip/shelf.py`
and compare its JSON output with `evidence.json` from this directory.
