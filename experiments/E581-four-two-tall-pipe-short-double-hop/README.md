# E581 · Short and delayed jumps from the earliest tall footing

R000 is the displayed-axe reference. E576 reaches the tall
pipe first on 7112 at X1236/Y64, raw 40 and gap 132, then
waits for A6 on 7115. It lands at the source on 7151 and
enters on 7161. Its 84 source preparations sample the first
two fresh launches from each tall root. E559 uses the later
7114 root, from which its 7116 and 7117 jumps meet the tall
Piranha. E547 alters last-brick releases at gap 131. Try a
short leap from the earlier root or a later run-off angle.
If either creates a renewed top or last-brick foot at speed,
a fresh short jump from that physical support can change
the source descent before the camera limit.

The stock fresh A check uses the actual prior support and
cached speed. While falling, the foot check runs before side
contact. A shallow foot snaps to its top, whereas a deeper
one can stop movement after scroll already advanced. Screen
real contact, actors, X in sixteenths, and the resulting
camera together.

## Bounds

1. Authenticate the original-start E576 branch and verified
   game source. Start on actual FCEUX frame 7112. Run off
   with Right+B as one changed control. Compare fresh A on
   7113–7115 for holds 1–4, 11–13 and 15–18, and fresh A
   on 7116–7120 for holds 1–10, 12, 14 and 18. Otherwise
   keep Right+B. Include the unmodified A6 on 7115 in the
   comparison. Allow 100 changed histories and 14,500 native
   advances through 7156. Track accepted jump, tall plant
   clear or overlap, new tall or last-brick support, source
   correction, actual pace and source-foot date.
2. Select up to three distinct real return footings at Y64 or
   subsequent Y112 last-brick footings, with no live collision
   suppression, camera gap at least 132 and raw 39–40. Prefer
   earlier support at each height and speed retention. Use the
   first two grounded fresh-A dates after each contact, with
   A1–4 or A6. Run through 7156 within 30 changed histories
   and 9,000 native advances. Preserve the previous actual
   support and the remaining Right+B controls.
3. Compare up to four live cap-paced source approach shapes
   that land shallow by 7152, preferring the earliest date,
   then a different actual preceding Y phase. Compare one
   B-only or Left+B input on 7147–7151 and the two matched
   Left/Right variants on 7150–7151, preserving A. Allow 48
   changed schedules and 10,000 native advances. For all new
   distinct clean source floors through 7152, match two
   verified movement updates then apply the E557 exact motion
   through 7160/7161, with camera at most X1216 and one
   million total brake checks. Compare grounded preparation
   on 7159, raw speed, and actual remaining scroll. E332
   already bounds ordinary dry motion from the unchanged cap
   line without terrain or actor position changes. Include the
   E576 result alongside any new measured floor or correction.
4. Pin one new earlier source or useful setup in original-start
   FCEUX. Require true zero-scroll 47/0 through descent and
   intended room control. A real new 7160 entry earns World 8
   by 7710, playable 8-1 by 7912 and calibrated axe checks.

Keep both controller ports, movie commands and simultaneous
directions. Put bulk trials under ignored `local/experiments/E581/`.

### Carry the two-update short arc at capped force

The 7113 A2 route reaches X1333.5 at raw 40 and spare
fraction 248 on 7151. Its 7147 Left route spends one
sixteenth and ties E576's brake. Omit Right on the latest
one through 33 eligible airborne controls on 7114–7146,
retaining A and B on their original updates. Compare
with either Right+B or Left+B on 7147. Confirm native
pace and vertical motion through 7146. Allow up to 66
more changed movies and 10,600 native advances. Apply
the same grounded brake to the additional measured
sources within one million more model checks. Only a
new useful real position, control phase or earlier latch
earns the single original-start allowance. If a force
variant makes no better source, keep a short-arc tie only
if it verifies distinct vertical carry with the same time.

## Results

The 99 initial tapes produce 16 shallow source feet.
Twelve occur on 7151, three on 7152, and one on 7153.
Sixty-six tapes reach the X1256 Piranha on 7117, including
every late recipe from 7116 onward and the run-off control.
None finds a renewed Y64 or subsequent Y112 brick support,
so there is no grounded second launch in this comparison.

Fresh A for two updates on **7113** clears the Piranha and
preserves the full running line to **X1333.5 on 7151**.
This is one sixteenth ahead of E576's retained source foot.
The arc falls at Y126 on 7150 and keeps vertical carry 248
on the first source foot, compared with Y125 and carry 8
for E576. The exact brake from the constant-Right source
foot projects X1347.0625 on 7159, one sixteenth behind E576.

The 44 landing-input tapes all retain the 7151 footing.
The 66 additional cap coasts produce 63 distinct actual
source phases. All maintain the same vertical path, X and
camera through 7146. No clean 7150 pose gets past X1331,
one pixel short of the first possible source foot. Both
brake comparisons take **997,808** checks and tie the
reference at **X1347.125, raw 17 on 7159**. Down by 7160
is outside the verified zero-scroll routes in these bounds.
The 209 changed native movies and restored controls take
30,796 advances.

The [original-start FCEUX replay](candidates/short-arc-source.fm2)
uses A2 on 7113 and Left+B on 7147. It spends one sixteenth
before the source floor to recover the strongest brake.
It matches 40 native observations, lands at X1333.4375 with
vertical carry 248, and enters **47/0 on 7161** at X1348.9375,
camera X1216 and zero saved scroll. The intended room starts
on **7236**, tying E576. The shorter jump gives an alternate
verified descent with the existing frame-rule timing.

[Compact evidence](evidence.json) · [Native results](results.csv)

```sh
set -o pipefail
experiment=experiments/E581-four-two-tall-pipe-short-double-hop
python3 -B "$experiment/short_hop.py" | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/short_hop.py" --csv | diff -u "$experiment/results.csv" -
```
