# E399 · Bump the underside of the second 4-2 brick strip

R000 is the parent. The known correct 4-2 source entry on 7161
reaches the World 8 pipe on 7711. The target is the correct
source on 7160, the World 8 pipe by 7710 and playable 8-1 by
7912, followed by a faster original-start displayed axe.

E382 ends a second-strip trajectory at a head contact or shallow
landing. Its closest ordinary ascending-stop route is 1/8 pixel
short of the 132-pixel hold. E389 bounds two westward stops and
checks a fresh jump from shallow Y112 support. A different late
jump from below the strip can first bump its underside while
still carrying speed, or bump it immediately after a side stop.
The head response changes vertical speed before the feet sample
on the same update. That could add time in the band where a foot
or side probe renews the camera hold.

## Bounded comparison

1. Use the pinned E130 `fast-descent.fm2` through 6921 at
   X810.5625/Y176, raw and cached 40, camera X698. Check its
   original-start and ROM hashes, the three E382 pinned controls,
   and the actual loaded tile rows from X800 through X944. Read
   `CheckForJumping`, `HeadChk`, `CheckForSolidMTiles`,
   `PlayerHeadCollision`, `BumpBlock`, `DoFootCheck`,
   `DoPlayerSideCheck` and `ImpedePlayerMove` in verified PRG0.
   Check which underside tiles can bump and whether `$23` still
   participates in player collision. Count head events distinct
   from standing landings and descending side responses.
2. Compare the geometric head sample on 6928–6960 against
   exact dry vertical profiles from 6922–6944 at each of the
   three launch classes and A holds through 35. Grant every
   rightward position under the pace cap until the first head
   or side response. Run a native scout for at most 720 distinct
   masks from the E130 start. Give preference to the first
   geometry that can produce a changed vertical arc and to
   actual short brakes around such a head check. Vary the A
   date and hold, one ground preparation and one earlier or
   later Left+B brake. Keep any observed first head and any
   preceding stop separately. Cap at 52,000 native advances
   through 6982. First verify the unchanged restoration and
   pin up to two changed head-contact witnesses from power-on.
3. From each distinct observed head state, grant a favorable
   continuation at the real camera, side timer and signed raw
   speed. Give both head velocities if the stored trace does
   not distinguish the bump and bounce-timer path. Use the
   actual foot and side order and two-unit friction bound.
   Allow arbitrary force phase, any dry input and favorable
   ordinary floor support. Keep continuations after the head
   separate from completely unobserved head states. Compare
   the first and last possible contact frame with the joint
   X911.625/raw40/gap132 bridge gate. Cap the post-head screen
   at eight million movement checks, 150,000 states per layer
   and 250,000 relaxed position or vertical checks. An
   unsupported metatile, unmodeled landing or cap is reported.
4. A modeled joint pass earns up to 256 changed controller
   continuations from its actual native root, at most 24,000
   additional native advances, and a pinned original-start
   replay of any qualified bridge. Use only controller input
   edits, keeping both simultaneous direction pairs, controller
   2 and movie commands. A verified bridge earns a source-pipe
   and World 8 playback with calibrated full finish if earlier.

Use the native bounded harness for the changed-input scout and
a focused script for the source-guided placement and scoring.
Keep bulk evidence under ignored `local/experiments/E399/`.
