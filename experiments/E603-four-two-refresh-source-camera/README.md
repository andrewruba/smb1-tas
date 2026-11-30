# E603 · Refresh the camera hold on the early 4-2 source-pipe body

R000 is the displayed-axe reference. E599 retains the camera
at X1210 through 7160, one sixteenth short of separation
130. The stock side timer is one on that update. It expires
before scrolling on 7161. A new side correction can restart
the timer before the fast left-facing rehop. Measure how much
position and jump timing that extra hold costs. E512's Y133
descent has room for two subsequent east corrections before
body support. It gives a second, farther-east starting shape
if the same left-facing preparation survives the longer jump.

`ScrollHandler` runs before `DoFootCheck` and the side
checks. `ImpedePlayerMove` sets a fresh 16-update timer only
on a sign-compatible correction. A shallow foot may support
the next A edge even if a subsequent side correction moves
the cached sample's supporting foot off the tile. Preserve
that case separately and check the actual fresh-jump state.

## Bounds

1. Authenticate E599's force-252 original-start replay,
   E512's Y133 first stop and first two east corrections, the
   source pipe tiles, and the verified physics and scroll
   code. Compare E599's actual last held separation, first
   shallow foot and direction/force after the first mask.
2. From E599 on 7145, compare fresh A on 7146, 7147 or 7148
   with all eight horizontal/B masks, keeping A one update.
   For the later starts, independently choose one repeated
   preparation from Right+B, Left+B, Left+Right+B, B-only or
   neutral. Follow with Right+B until 7182. Allow 88 changed
   movies and 11,000 native advances. Count actual resets,
   launch, last held gap, shallow foot and the safe mouth.
3. From E512's A29/A21 route, set left facing on 7054
   as in E599 and omit Right for 0, 16 or 29 updates from
   7056, preserving A/B. Hold the original remaining
   approach. Try Left, Right, both or no horizontal during
   the two deep-foot updates 7146–7147, using one repeated
   pad with B. Independently choose Right+B, Left+B or
   B-only on 7148. Allow 36 movies and 12,000 native
   advances. Retain up to four actual left-facing body
   supports on 7147–7149. Try A1 or A2 on the next update
   with Left+B, Left+A without B, or B-only underneath A,
   and Right+B afterward. Allow 24 movies and 11,000
   native advances. Compare frame, gap and pace of the
   final body, last held update and shallow support with
   E512 and E599. Require useful joint improvement for one
   original-start replay per shape.
4. A physical shallow mouth within the safe camera earns
   a real Down check through descent and intended room.
   Score the objective only with valid World 8 by 7710,
   playable 8-1 by 7912 and calibrated original-start axe.

Preserve commands, both controllers and simultaneous
direction bits. Keep bulk files in ignored `local/experiments/E603/`.

### Carry the renewed gap through a legal entry

The early physical rehop holds separation 132 at the 7162
Y128 source footing. Start a second comparison at the actual
7158 airborne point and at that actual 7162 footing. Use all
distinct dry horizontal and B effects, including opposite
directions. Account for the remaining timer before each scroll,
the dry ordered foot probe, and effective Down separately.
Give each root at most two million moves and 150,000 states per
layer through 7169. Keep the first modeled zero-scroll mouth
and verify the earliest such recipe once in the native harness
and from original start through 7246. Confirm 47/0 through all
48 descent updates and playable intended room. Track the 7160
deadline separately from any later successful entry.

### Preserve the cached running speed for one blocked update

The second stop keeps the speed cache at 40 even though raw
speed is zero. On 7147 the inherited Right is blocked, applies
friction, and clears that cache. Released directions skip
airborne friction. Compare the eight horizontal/B masks on
that single update from the actual 7146 state, then hold the
inherited Right+B through 7182. Allow 8,000 native advances.
Measure the retained cache, the first east step, and X and gap
at the last hold and first shallow foot. Recheck zero-scroll
entry on a verified leading phase with the same dry model
and limits, and pin a new earlier correct entry or a stronger
physical foot.

From the leading cache-preserving replay, also start on 7154
and look only for an entry by 7166. For that check, discard a
state if capped motion cannot reach the mouth column on the
update before zero-scroll Down. Use the same movement and
state limits.

Repeat the 7166 check from the actual 7147 clear pose once
the second reset no longer masks directions. Grant up to two
raw units of eastward acceleration per update from at least
zero speed. Use that generous pace to prune both the 7162
shallow landing and the final mouth column. This comparison
requires the first dry foot on 7162, without a new collision
or fresh jump. Use the same movement and state limits.

## Results

The 88 early continuations take 10,475 native advances.
On the [second-hold replay](candidates/early-source-hold.fm2),
A alone on **7146** jumps with the original cache 40. The
side probe then resets the timer and pushes Mario to
X1331.4375 at raw zero. The next blocked Right clears
the cache but Mario keeps left facing and builds speed
east. On 7160 it reaches **X1341.0625/Y122**, 18/16 pixel
east of E599, with the camera still at X1210. The second
hold retains X1210 on **7161** at **X1342.5**, and the
**7162** Y128 foot reaches **X1344** with camera X1212,
for 132 pixels of separation. Original-start FCEUX
matches all 38 native rows.

The 36 deeper approaches take 10,775 native advances.
They keep left facing and the same cap approach through
7138. The strongest body support reaches **X1334/Y144**
on 7148. The 24 native rehops take 10,457 advances. The
[retained deep route](candidates/deep-source-hold.fm2)
refreshes the camera on 7149 and 7150 as well, then lands
on **7165 at X1342.8125** with camera X1211 and separation
131. The 38 pinned FCEUX rows match native playback.

The exact dry comparison from 7158 takes **300,915** moves
and finds 14 zero-scroll Down effects first on **7167**.
The fixed 7162 support has no qualifying entry in its
2,374-move comparison. Braking before the foot preserves
the approach column after the camera resumes. The [legal
body-recovery entry](candidates/renewed-source-entry.fm2)
replays **7167 at X1348.9375**, raw 15, camera X1216 and
saved scroll 0. It holds 47/0 through descent and reaches
the intended room on **7242**. All 89 native RAM samples
match original-start FCEUX. This verifies a complete
source entry from the early body recovery. It is six
updates behind the verified 7161 route.

In 7,506 native advances, the eight single-row changes
show that B alone on **7147** retains cache 40. The first
east step still moves 2/16 pixel, with force 196 instead
of 156. The [cache-preserving
replay](candidates/cache-source-hold.fm2) adds **3/16 pixel**
by 7161 and keeps that gain through the 7162 foot at
**X1344.1875**, with gap 132. At the last held update it
is **5/16 pixel** below X1343, the start of gap 133 at
camera X1210. Original-start FCEUX matches all 37
native samples. The exact comparison from its 7158
state still first admits 7167. Allowing independent
inputs before the dry 7162 foot from 7154 or the clear
7147 pose also finds no 7166 entry in 11,742 and 13,665
checks respectively. No frame rule is saved.

[Contact evidence](evidence.json) · [Native results](results.csv) ·
[Entry evidence](entry-evidence.json) · [Cache evidence](cache-evidence.json)

```sh
set -o pipefail
experiment=experiments/E603-four-two-refresh-source-camera
python3 -B "$experiment/refresh.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/refresh.py" --csv | diff -u "$experiment/results.csv" -
python3 -B "$experiment/pipe_entry.py" --play | diff -u "$experiment/entry-evidence.json" -
python3 -B "$experiment/cache_ready.py" --play | diff -u "$experiment/cache-evidence.json" -
```
