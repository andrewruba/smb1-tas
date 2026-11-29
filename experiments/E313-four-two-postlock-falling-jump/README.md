# E313 · Reach the 4-2 roof corner while already falling

E122 enters the World 8 pipe on 7711, starts playable 8-1 on 7933,
and ties R000’s displayed finish at 17,868. An actual World 8 pipe
latch by 7710 can test playable 8-1 on 7912. The original-start
playable split and calibrated axe decide whether the route saves time.

## Starting state and hypothesis

Use the pinned [E122 movie](../E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2)
through 7596. Small Mario is grounded at X882.0625/Y32, raw and
cached speed +40, force 72, facing and moving right. The camera
has locked at X770 with warp control 6. Sustained running reaches
X957.0625 on 7626, the first full-speed position beyond the roof’s
left-foot support. A fresh jump can approach this edge with
downward speed already built up. The test compares whether braking
before that approach and steering at the falling corner can preserve
enough westward speed for the return.

E197 ends its launches on 7596. E243 steers around the corner from
one 7590 launch. E310 ends its earlier-turn launches on 7585.
E078 tested one- to three-update holds beginning on the analogous
post-lock roof. The archived E122 native scout in
`local/experiments/E122/agent-roof-early-hop` covers launches
7597–7606 with holds 1–10, turns on 7618–7630, and a neutral or
Right glide. This experiment starts at hold 11.

## Bounded controller histories

1. Launch on 7597–7603 and hold A for 11–22 consecutive updates.
   Keep Right+B before launch. For launches on 7598 or later, also
   compare Left+B replacing the last grounded input before launch.
   From launch until braking, compare Right+B or B alone, keeping
   the scheduled A. Start sustained Left+B on 7618–7630 through
   7666. The 13 launch and preparation pairs, 12 holds, two glides
   and 13 brake choices give 4,056 initial histories.
2. For each hold and launch, calculate the first two descending
   updates where an unobstructed jump from Y32 would reach Y32 and
   Y44, respectively. From each initial history, fork independently
   at those two windows from 7626 onward if the preceding pose is
   at X944–976 inclusive and Y is 60 or less. Replace each of
   the three updates beginning at that window with any independent
   horizontal mask while holding B. Preserve scheduled A and
   resume the original schedule after the pulse. Keep the ordinary
   base schedule and count distinct motion states and completed
   updates. Reusing the saved arithmetic prefix keeps the bound at
   22 million movement advances through
   7666, with up to 519,168 window variants plus the initial histories.

Use E310’s terrain and signed-Y movement with the exact loaded E025
map. Match the unchanged E122 full movement state at every update
from 7596 through 7666 before accepting the arithmetic. Observe both
descending windows, renewed roof contacts, side or foot correction,
the first westward clearance at Y56–63, and the first actual right
or middle pipe support. The Small Mario foot samples use X+3/X+12
and Y+32, while the sides use X+2/X+13 and Y+24. In the source,
the descending foot check precedes the side checks. The `LandPlyr`
path snaps Y and the adjacent `ImpedePlayerMove` path can correct X
by one pixel and erase the raw speed.

Rank support and any distinct pipe-skipping approach by the E131
optimistic return, with up to two more raw westward speed units per
update, raw magnitude capped at 40 and a maximum mouth X of
812.9375 on 7710. Include the best near-lip descending position and
earliest westward clearance as separate diagnostics. Replay up to
24 selected distinct histories through 7666 in the native controller
harness, with the direct and restored controls and a cap of 9,600
native advances. Compare the exact movement states and confirm camera
X770 and warp control 6. Independently replay up to two leading
distinct measured results from power-on in pinned FCEUX.

A measured state that passes the necessary mouth bound earns a
separately defined finite return and actual Down-latch test. Preserve
controller 2 and all movie commands. Keep bulk arithmetic and native
outputs under `local/experiments/E313/`.
