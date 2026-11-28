# E135 · Reach the underside of the final 8-2 stair from the low ledge

R000 reaches playable 8-3 on 13122 and finishes with the
displayed axe on 17,868. A matching no-fireworks sequence
needs its six-interval timer armed by 12828 for the earlier
8-3 split. Measure actual section timing and the complete
original-start finish and ending for any gain.

## Low approach from an existing foothold

The [E114 bound](../E114-eight-two-lower-bill-bounce-bound/README.md)
places the ordinary low Bill launch beyond the earlier timing
gate. The [E060 donor](../E060-full-flagpole-donor/README.md)
demonstrates a different full pole ending from grounded Y192
beneath a floor. R000 already obtains that height at a previous
ledge on 12317, at X3261.9375 with raw speed 0, cache 21, force 64,
facing 3, moving left and collision 253. The usual six-update A
hold reaches the next step too high. E061's no-jump drops miss
the lower landing.

A one-update A hold is predicted to reach Y185 and sample the
solid foot on 12339 at X3284.4375 before a westward correction.
Omit Left on 12317 to get X3262/Y192 with force 224. The first
fresh Right+A then gets raw 2 instead of 1, reaching X3285.0625
before the 12339 foot check. The correction should leave
X3284.0625 and collision 254. Left on 12340 is predicted to move
1/16 pixel west before the falling foot pushes Mario east, preserving
overlap through the legal Y192 foot band on 12341. Source anchors
are `DoFootCheck`, `ImpedePlayerMove`, `X_Physics` and
`JumpSwimSub`. Grounding and survival require playback.

## Bounded controller check

Replay R000 through 12307. On 12308–12317 use inherited Left,
except keep all ten updates, replace any single with neutral or
Right, or replace any pair with neutral. On 12318 use Right+A
for one update, then Right through 12338. On 12339–12341 compare
twelve fixed input triplets. The first contact uses Right, neutral
or Left. The second tests Left, Left+Right or Right. The third uses
neutral or horizontal directions. Continue neutral through 12344.
The exact triplets are in the generator. Keep controller 2 and
all movie commands.

The 792 changed histories and parent/restoration checks allow
at most 41,685 native advances. Observe the first ledge, exact
foot corrections, and deeper Y192 support with X at least 3284.
An available support earns a separate continuation toward X3288
for the head probe and X3296 for the interior. Keep bulk output
under ignored `local/experiments/E135/`.

```sh
python3 experiments/E135-eight-two-low-stair-hop/scout.py --check
python3 experiments/E135-eight-two-low-stair-hop/scout.py
```

## First screen result

All 792 changed histories and the restoration check complete.
Only the twelve histories with the original ledge approach
are grounded on 12317. Omitting Left on 12317 does reach
X3262/Y192 and force 224, but the foot has already left the
old column. The movement state is falling, so A on 12318
does not launch a jump. No trial obtains Y192 support at
X3284 or farther east. The closest real low crossing reaches
X3283.1875/Y193, still airborne, on 12341.

## Approach the low ledge while moving right

The first screen arrives at the old low ledge moving left.
The left-side correction clears actual speed and leaves a
cached value. A new directional jump update replaces that
cache with the small acceleration from rest. Turn left sooner
relative to the fall, then steer right before the low foot
contact. If Mario is still far enough west to land on the
island, the left-side probe can leave positive speed intact.
This can give the one-update jump a different speed and X
rather than asking the stale ledge to hold a farther-east X.

Replay from the existing paratroopa rebound on 12274 at
X3226.4375/Y96, raw speed 40. Use Left for 0–13 consecutive
updates starting on 12275, with neutral up to 12287.
Use Left+Right on 12288 and coast for 0–5 updates. Use
Left until 12308–12324 in steps of two. At the selected
update begin Right+B and hold it through 12326. The 756
changed histories and two parent passes allow 51,690
native advances. Score the actual low floor, frame,
subpixel, cached speed and positive raw speed. Record full
frames 12312–12326. A living low pose with retained speed
earns a defined one-update hop and lower-step comparison.

## Rightward landing screen result and earlier facing setup

All 756 histories and the restoration comparison complete.
Six reach lower Y192 on 12318. All have X3261.9375, cached
speed 23 and actual speed zero, with stored force 160 or
188. No landing carries positive raw speed.

The earlier paratroopa setup has a capped grounded Left
option. On 12246 R000 is at X3156.4375 with raw 40 and
force 240. Left on 12247 applies a 208-unit subtraction
while the old facing still matches movement. This retains
raw 40, changes facing before the jump, and leaves force
32. Keep the original A and neutral inputs from 12248
through the rebound on 12274. The model predicts the
same X/Y and paratroopa contact there. The new left facing
can double the friction from 12275 and permit a slower
departure from the upper ledge.

Repeat the 756 turn/coast schedules from the preceding
section with that single earlier edit. Branch at 12246 and
preserve 12248–12274. Record 12247, the actual rebound,
and the lower ledge. The ceiling including parent passes
is 72,886 advances through 12326.

## Verified result

The last 756 histories preserve the predicted raw 40,
left facing, and force 32 at the paratroopa rebound.
They produce no Y192 grounded arrival on the old ledge.
The first attempt to start this batch still used the
later branch frame and was rejected by the harness before
emulation. The completed run uses the declared 12246
branch with the same controller schedules.

Across the three batches, 2,304 changed histories and
three restoration checks complete. The deepest real
[shallow hop](candidates/shallow-first-hop.fm2) reaches
X3283.1875/Y193 on 12341 from the original ledge. It
is 13/16 pixel short of the lower foot threshold and
continues falling. Pinned FCEUX 2.8.0 verifies the movie
from power-on through 12344 and matches all eleven
overlapping full-RAM observations.

The measured approaches supply neither a moving old-ledge
start nor the new stair support. The farther-east X3262
setup needs actual ground for its first A press. A different
contact would also need to reach the X3288 head threshold
to begin the donor-style underside continuation. No trial
reaches the flag or measures a new next-section start.
See the [compact evidence](evidence.json).

```sh
python3 experiments/E135-eight-two-low-stair-hop/return_ledge.py
python3 experiments/E135-eight-two-low-stair-hop/return_ledge.py --facing
cp experiments/E135-eight-two-low-stair-hop/candidates/shallow-first-hop.fm2 local/experiments/E135/hop.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E105-eight-four-nearer-fish/verify.py --movie local/experiments/E135/hop.fm2 --out local/experiments/E135/fceux-hop-001 --start 12316 --end 12344
python3 experiments/E135-eight-two-low-stair-hop/catalog.py
```
