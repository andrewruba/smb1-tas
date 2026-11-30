# E528 · Recover from the earlier walking foot at camera X679

R000 is the timing reference. E527's original-start 6930
state reaches X797.5/Y63 at camera X679 after seven eastward
corrections. The next two updates encounter the upper right
side and both push Mario west to X795.5. The required left-side
probe at X798 is outside the favorable 6931 movement bound.
A negative raw step can instead skip a west correction while
still clearing the Right collision bit. This may retain a
better phase for reaching the far side of the camera hold
on the lower brick.

## Bounds

1. Authenticate the original-start E527 diagnostic generated
   by its native batch. Check 6923–6938 and the loaded upper
   brick, lower floor and normal scroll. Read `DoPlayerSideCheck`,
   `ImpedePlayerMove`, `ImposeFriction`, and `ScrollHandler`.
   Distinguish a side-bit change from a real west correction
   and record the side timer independently. Start after the
   actual 6930 X797.5/Y63/raw0 state at camera X679.
2. Try all pairs of Left+B, Right+B, Left+Right+B and B alone
   on 6931–6932. Coast B-only after the pair until continuous
   Right+B resumes on 6933–6937, then run to 6982. Allow
   80 changed histories and 11,300 native advances. Require
   the restored parent to match its original-start trace.
   Measure the lower Y112 support, last held camera update
   and X at raw 40 on 6982. Preserve commands, both ports
   and simultaneous directions.
3. From up to two real leading lower-brick supports with
   camera X679 and X beyond the restored comparison, try
   fresh A1 or A2 immediately or after one supported update,
   with ordinary Right+B or a one-row grounded Left+B prep
   where available. Allow 12 changed histories and 8,000
   native advances. Pin one useful controller phase or camera
   gain from the original start. A raw-40 bridge at X911.625
   with 132 camera pixels earns an intended 47/0 source test by
   7160, World 8 pipe by 7710, playable 8-1 by 7912 and the
   calibrated displayed axe. Keep bulk receipts under ignored
   `local/experiments/E528/`.

### Wait for the running jump

The best skipped-correction route lands on the lower brick on
6943 at X802.375, raw 17. An immediate jump selects the walking
class and reaches only raw 24 before the bridge. From the best
lower-foot prefix and the best last-held prefix, try fresh A
on 6951–6957 after the actual grounded cache reaches 25.
Compare holds of one, three or five updates, with the inherited
Right+B prep or an alternate Left+B on the prior grounded
update. Allow at most 84 changed movies and 11,500 native
advances through 6982. Require a measured running launch and
pin a useful capped bridge lead at equal or better camera gap.

## Results

The 80 opening histories take 11,194 native advances. Forty
skip one west correction while still clearing the Right bit.
The best of these reaches lower-brick support on **6943 at
X802.375/Y112**, raw 17, **23/16 pixel** east of the restored
control on that update. The farthest last-held position is
**X806.3125 on 6947**, a separate double-correction route,
5/16 ahead of the restored control and still at camera X679.
The initial histories and 12 immediate rehops supply no
raw-40 bridge. The rehops take 7,658 native advances.

The later-jump batch takes **10,778 native advances** across
72 histories, of which 60 take off with the running cache.
The best absolute running position is X885.3125 at gap 126.
The [retained equal-gap movie](candidates/west-walking-restart.fm2)
uses Right+B on both side updates, coasts on 6933, then
presses Left+B on 6953 and taps A on 6954. The Left prep
keeps raw and cached speed 25 while changing the facing.
It reaches **X884.375/Y112 on 6982 at raw 40 and gap 127**,
**38/16 pixels** ahead of the matched Right+B preparation
at the same gap. All 53 native samples match original-start
FCEUX.

The held phase is still 4.6875 pixels short of an integer
gap of 132. Even ordinary uninterrupted cap after 6982
projects the retained bridge only to X1329.375 on 7160.
This leaves the source timing gate open.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E528-four-two-west-of-walking-handoff
python3 -B "$experiment/recover.py" | diff -u "$experiment/evidence.json" -
```
