# E143 · Drop west of the isolated 8-2 ledge

R000 starts playable 8-3 on 13122. For the matching ending
phase, an earlier 8-3 on 13101 needs the six-interval timer
armed by 12828. A full flag grab around 12455 is the conditional
contact target. Score the actual transition and independently
verify the complete displayed finish for any gain.

E135 approaches the isolated X3248–3263 column from the east.
The westward side contact clears horizontal speed at the old
Y192 foothold. The resulting jump hits the final X3296 stair's
side before it can retain a foot overlap. This experiment tries
to drop west of the isolated column by changing the jump before
the final Paratroopa. The gap over X3232–3247 gives a different
entry to the same old ledge. A Y192 landing from the west might
allow an inward recovery that leaves running speed for the
final gap. The earlier fixed observations start at or after
the original rebound and do not cover this departure.

The pinned E025 map shows floor at Y224 at the isolated column
and empty terrain immediately west. The small player's right
foot adds 12 to X; the right side adds 13. From the west, foot
overlap begins at X3236 and side overlap at X3235. A normal
Y192 landing needs a descending low nibble 0–4. A momentary
support on the left edge earns further screening only if the
replay preserves a playable foothold or a distinct inward
correction. Compare the next stair at X3284 and the ideal lower
head-probe gate X3288 as secondary outcomes.

Keep the R000 prefix through 12240. Test fresh A on 12243–12251
with holds 1, 2, 3, 4, 6, 9, 12 or 16. On the preceding update
use either Right+B or Left. Maintain Right+B outside the
following fixed profiles, overlaying A on the independent
hold window.

| Profile | Left | Neutral before restoring Right+B |
| --- | --- | --- |
| run | none | none |
| brake58 | 12258–12272 | none |
| brake62 | 12262–12276 | none |
| brake66 | 12266–12282 | none |
| coast58 | 12258–12272 | 12273–12290 |
| coast62 | 12262–12276 | 12277–12294 |

The 864 schedules and two parent passes run through 12356.
Record live left-gap drops, lower old-ledge support and final
stair support. Preserve the movie commands and controller 2.
Keep raw batches in ignored `local/experiments/E143/`.

```sh
python3 experiments/E143-eight-two-west-ledge-drop/drop.py
```

## Observations and replay

All 864 changed histories complete and the restored control
matches. 228 reach the west gap at Y172–196. No changed
history acquires the lower isolated ledge or the following
stair support. The [closest early drop](candidates/west-drop.fm2)
leaves the previous step with rightward raw 16 around 12280,
touches the isolated column's side on 12286 at Y137, and is
stopped there repeatedly while falling. On 12300 it reaches
X3234.9375/Y192 with raw 6. On the next update it reaches
X3235.4375 before the side response, 9/16 short of foot
overlap. The response sets raw speed to zero and X3234.4375.

From the last geometrically clear X3234.9375, a clean landing
at X3236 needs at least 17 raw units. To retain X3236 after
the one-pixel correction, that update needs at least 33 raw
units. None of these profiles reaches that lower band while
retaining the necessary incoming speed.

Pinned FCEUX 2.8.0 matches all 52 full game RAM observations
from the original start on 12277–12328. The selected replay
ends at the low-column comparison. It does not reach the new
foothold or earn a timing continuation. [Compact evidence](evidence.json)
pins the movie and both observations.

```sh
cp experiments/E143-eight-two-west-ledge-drop/candidates/west-drop.fm2 local/experiments/E143/west.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E143/west.fm2 \
  --out local/experiments/E143/fceux-west-repeat --start 12277 --end 12328
```
