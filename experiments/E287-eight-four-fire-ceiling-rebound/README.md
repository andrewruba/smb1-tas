# E287 · Compare Fire Mario’s jump under the 8-4 raised-pipe ceiling

R000 enters the raised pipe on 16184, 267 updates after gaining control
in the second room. For a one-update lead, effective Down must reach
the pipe at integer X2436–2444 by update 266. The E129 small-Mario
run misses that mouth by 1/16 pixel. E280's longer small-Mario jump
does return from the ceiling, but it is still above the pipe on 16183.

## Archived controls and comparison

Use the pinned E240 Fire Mario traces and unchanged movies. Both
donors have their first Y96 wall support on update 246. MrWint’s
3665M enters the room on 65208, has support on 65454 and must latch
by 65474. HappyLee and Mars608’s 3728M enters on 65166, has support
on 65412 and must latch by 65432. The first new A input leaves either
Mario upright. The 3728M donor already strikes the ceiling and
provides a control for the resulting vertical fraction.

The source uses Y+4 for a standing big player's head and Y+18 for
Small Mario. The floor and the bottom side probes agree between
these sizes. The E025 tiles put the ceiling at Y32–47, and the pipe
mouth begins at Y96. The upright head meets the ceiling earlier in
the rise, while the player's Y coordinate is still larger. The relevant
source is `HeadChk`, `LandPlyr`, `HandlePipeEntry` and the
`BlockBuffer_X_Adder`/`BlockBuffer_Y_Adder` tables.

Reuse the E155 wall model and apply the standing head check. Match
the original observations from eight updates before each wall
support through each last pre-latch update. Separately replace
Left/Right on those last eight approach updates, preserving the
donor’s other input bits, and keep the resulting Y96 supports with
fresh A and running cache. From each support hold A for 7–20 updates.
On the first six, use any of the four Left/Right masks. Continue
holding Right, with Right+B+Down on update 266. Compare the height
before the foot check, the resulting pose, and the mouth threshold.
The script reads the old movies and receipts and performs arithmetic.

## Result

The model matches all 56 checked updates of the two original movies.
3728M's 10-update A hold contacts the ceiling on 65426 at
X2426.625/Y42 and reaches Y61 on 65432. In 3665M, the short jump
lands on the pipe at 65465 and builds running speed there. It passes
X2436 on 65474 with Right+B and effective Down absent. Both original
movies latch on update 267 and gain fish-room control on update 437.

The last-eight-update direction substitutions retain 121 distinct
3665M supports and 134 distinct 3728M supports, including the originals.
Across 2,543,618 modeled jump updates, only A holds of 11 and 12 put
descending feet into the pipe's Y64–68 landing band on update 266.
Their pre-landing Y values are 66 and 64. The best of each reaches
X2435.4375 at raw speed 24, 9/16 pixel short of the two-tile mouth.
The ceiling trajectories use the airborne walking-speed cap until
the landing on update 266.

Granting either same Fire Mario wall pose one update earlier gives
a geometry target. A 13-update A hold then reaches X2436.9375 and
pre-landing Y66 on the deadline. The exact donor approaches cannot
provide that foothold through these last eight updates. Even granting
2.5 pixels of rightward movement on every preceding update in that
window, they reach at most X2418.1875 and X2418.125 on update 245.
The right foot needs X2420 before the wall correction. This would
take an earlier change to the starting position or a different
kind of support. The earlier wall pose exists only in the arithmetic.
There were zero new emulator trials and zero measured timing gains.

```sh
python3 -B experiments/E287-eight-four-fire-ceiling-rebound/compare.py \
  | diff -u experiments/E287-eight-four-fire-ceiling-rebound/evidence.json -
```
