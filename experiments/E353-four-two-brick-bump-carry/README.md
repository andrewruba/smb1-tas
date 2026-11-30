# E353 · Check mutable brick contacts during the first 4-2 shelf carry

E311 enters the correct source pipe on 7161, the World 8 pipe on
7711 and starts playable 8-1 on 7933. An equal 47/0 source entry
one frame earlier could reach playable 8-1 on 7912. For the standard
capped source approach, screen X564.125, raw 40 and 132 integer camera
pixels on 6843 before attempting the pipe. Use an actual comparable
playable split and the original-start displayed axe to score a save.

E349 treats the terrain as static and excludes new head contacts
with a mutable brick. The pinned E294 path already shows one such
contact on 6825. `PlayerHeadCollision` writes temporary metatile
0x23 and a bounce timer. The bouncing block routines can zero
vertical speed, which changes the next available foot sample.
A head bump may let a faster or better-separated floor route stay
under the obstacles. The source does not imply that the bump
supplies a new horizontal correction or an earlier pipe.

## Bounded comparison

Verify E349's pinned controls again. From its E311, E318 and
E294 original-start roots on 6796, rescan the static predecessor
graph through the first detected mutable head hit. Keep all E349
effective masks and its joint camera and pace bound up to the
hit. For admitting a hit only, grant an extra eastward pixel, a
fresh 16-update hold and the better of the projected or immediately
precollision raw speed. A permissive hit does not count as a
reachable useful continuation. Keep at most twelve distinct first-hit
histories, grouping by pinned root, tile, height and contact update,
and rank them by frozen-camera potential and pace. Allow no more
than eight million exact movement checks and 300,000 states per root.

Use the native replay harness to play those exact prefixes and
compare the actual head-bump writes with the position projection.
From each, use inherited relative or original-date recovery,
sustained Right+B, or a bounded zero-to-three-update coast
followed by a fresh A with one, two or four held updates on a
usable support. Limit the complete continuation to 480 explicit
histories and 65,000 native advances. Preserve simultaneous
directions, both ports and movie commands. Use the actual endpoint
at 6843 for scoring. A useful distinct head contact earns one
pinned original-start diagnostic. A qualifying carry earns an
earlier source-pipe replay through the destination and 8-1, then
calibrated full-run verification. Use only stock controller input.
Keep raw traces and trial movies in ignored `local/experiments/E353/`.

## Result

The three predecessor searches completed 2,119,840 modeled updates.
Of 1,440 mutable head contacts excluded by the static model, 1,104
passed the permissive pace and camera screen. Grouping by root, tile,
height and frame left five histories. All five hit the brick at
X496/Y80 on frames 6813–6815. Each actual contact writes metatile
0x23 and sets `BlockBounceTimer` to 16.

Across 195 changed continuations and two replay controls, the
native harness performed 22,945 advances. The fastest endpoint on
6843 is X547.3125 at raw speed 40 with the required camera gap of
132. It is 16.8125 pixels short of the pace threshold. The largest
camera gap is 134 at X546.4375 and raw speed 39. None of the tested
post-bump schedules qualifies for a source-pipe continuation.

Pinned FCEUX independently replays the earliest hit on frame 6813
from power-on and matches all 48 RAM observations from 6796 through
6843. The diagnostic preserves that early terrain change for
comparison. This result bounds the chosen first hits and the tested
post-bump schedules. No earlier playable split was measured.

[Pinned diagnostic movie](candidates/early-brick-bump.fm2) · [Compact evidence](evidence.json)

```sh
mkdir -p local/experiments/E353
python3 -B experiments/E353-four-two-brick-bump-carry/bump.py screen \
  > local/experiments/E353/screen.json
python3 -B experiments/E353-four-two-brick-bump-carry/bump.py native \
  > local/experiments/E353/native.json
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E353-four-two-brick-bump-carry/bump.py pin \
  | diff -u experiments/E353-four-two-brick-bump-carry/evidence.json -
```
