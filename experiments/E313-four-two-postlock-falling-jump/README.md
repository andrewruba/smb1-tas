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

## Verified result

The movement model matches all 70 unchanged E122 updates. The
screen completes all 4,056 initial schedules and 187,968 variants
from 2,937 eligible windows, for 5,058,448 total movement advances.
It finds 10,483 distinct pipe supports and 27,655 distinct bypass
poses. All 24 selected native histories match the model on all
1,680 movement updates. The selected movies retain the warp lock.

The [best pipe support](candidates/support.fm2) reaches the full-speed
roof-edge X957.0625 at frame **7626**, already falling at Y6 with raw
vertical speed +4. It is still traveling east at raw +40. The east
wall stops it at X978/Y42 on 7635. It lands on the right pipe on
7657 at X955.75/Y128 and raw −24. That support is two updates
earlier than E122 and 18 pixels farther east. The relaxed return
reaches X826.75 on 7710, **13.8125 pixels short** of the World 8 pipe.

The [earlier turn](candidates/near-lip.fm2) passes X961.8125/Y26
on 7630 with raw +28 and downward speed +4. The earliest selected
westward clearance occurs on 7638 at X977.4375/Y58, raw −5, after
the east wall stops that separate history. The best bypass falls
below the right pipe on 7657 at X957.125/Y134 and still projects
X828.125 on 7710. No measured approach earns a Down-latch test.

Pinned FCEUX independently replays the two retained movies from
power-on and matches 71 full-RAM samples each. No earlier World 8
pipe entry, playable split, or displayed finish was measured.
[Compact evidence](evidence.json)

```sh
python3 -B experiments/E313-four-two-postlock-falling-jump/descent.py check
python3 -B experiments/E313-four-two-postlock-falling-jump/descent.py screen
python3 -B experiments/E313-four-two-postlock-falling-jump/descent.py native
for case in support near-lip; do
  QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
    python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E313-four-two-postlock-falling-jump/candidates/$case.fm2" \
    --out "local/experiments/E313/fceux-$case-001" --start 7596 --end 7666
done
python3 -B experiments/E313-four-two-postlock-falling-jump/descent.py report \
  | diff -u experiments/E313-four-two-postlock-falling-jump/evidence.json -
```
