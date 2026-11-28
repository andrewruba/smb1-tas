# E122 · Face both ways before leaving the early 4-2 clip

E117 still supplies the fastest correct source-pipe entry on
7162. An entry by 7160 could put the World 8 pipe on the earlier
7710 gate with the measured E118 roof drop. The actual playable
8-1 split and displayed axe from power-on decide the timing.

## Why change the direction before the exit jump

E121's [earlier foothold](../E121-four-two-opening-acceleration/candidates/earlier-clip-floor.fm2)
is at X479/Y128 on 6796 with raw and cached speed 0, force
192, facing and moving left, camera 361, side timer 16 and
collision mask 253. Its 6798 exit is one frame earlier than
E117's exit and ultimately reaches X1333.25 on 7152, but the
camera is at 1202. The 131-pixel integer separation is one
short of the normal source-pipe requirement. On the last
frozen-camera update, 6813, it is at X492.75 with raw 24.
X493 on that update would provide the missing integer pixel.

On grounded 6797, Left+Right+B sets facing to 3 before the
collision mask is applied to horizontal movement. Mask 253
keeps effective Right for `ImposeFriction`. A predicted
fractional addition should leave raw speed zero and still
allow the one-pixel inward correction to X480. A+B without
directions on 6798 preserves the facing and force during
takeoff and may gain the next correction to X481. On 6799,
Right+B would then use doubled friction while starting with
leftward moving direction. The both-directions facing remains
opposed after actual movement flips right. This could get the
extra scroll separation during the existing timer hold.
Try one additional B-only update on 6799. At Y120 the left-side
probe still samples the same row. Holding raw speed at zero
may add a third one-pixel correction and refresh the side timer
for another update before accelerating.

An independent earlier branch uses A+B alone on 6797 to keep
raw speed zero and test a correction on the launch update.
These are predictions from `X_Physics`, `OnGroundStateSub`,
`JumpSwimSub`, `ImpedePlayerMove` and `ScrollHandler`. The
same-frame position, facing and timer require playback.

## Bounded launch scout

Replay the exact original-start E121 foothold through 6796.
Launch on 6797, 6798 or 6799. For each grounded update before
launch, independently choose B, neutral, Left+B, Right+B
or Left+Right+B. On launch choose A+B alone or with Left,
Right or Left+Right. Keep A for one to three updates. Before
continuous Right+B, use zero, one or two B-only updates after
launch, preserving the A hold. Inherit all other rows, the
second controller and original commands. No altered game
state is used.

The early batch has 216 changed histories through 6819. The
later batch has 900. Each includes the direct parent and a
restored control. The total ceiling is 39,352 frame advances.
Observe the corrections, camera, force and moving direction
after launch, last frozen camera update, and first stable
ground speed. A live lead with the required separation earns
a fixed continuation across the middle route and actual
source-pipe entry. Use pinned FCEUX to verify selected input
witnesses from power-on.

```sh
for family in early later; do
  python3 experiments/E122-four-two-facing-clip-exit/scout.py "$family" --check
  python3 experiments/E122-four-two-facing-clip-exit/scout.py "$family"
done
```

Keep exhaustive logs and unselected movies in `local/experiments/E122/`.

## Measured clip exits and middle-route transfer

Both exits face 3 with force 208 after Left+Right+B on 6797
and A+B on 6798. [Accelerating immediately](candidates/facing-acceleration.fm2)
on 6799 first reaches raw 2 and gives X493.4375 with camera
361 on 6813. It is grounded at X494.9375 with camera 362
and force 208 on 6814, for 132 integer pixels of separation.

The [extra coast](candidates/third-clip-correction.fm2) on
6799 pushes Mario to X482 and refreshes the timer to 16.
Right+B from 6800 reaches loaded ground at X494.4375/Y112,
raw 24, force 48 and camera 361 on 6814, one update before
the balanced E121 exit. This has 133 integer pixels of
separation. The next Right+B keeps 133 at X496/camera363
and crosses to raw 25 with force 248. These are changed
native state observations and will be checked in FCEUX.

From each exact 6814 state, use Right+B with one Left+B
preparation on 6815–6819 and Right+B+A for one to four
updates starting the following frame. Copy the leading
E117 continuation starting with its 6837 input, shifted
two or one updates earlier, unshifted, or one update later.
Use Right+B after copying its 7152 setup through the horizon.
This is 80 histories per seed, one direct and one restored
parent per batch, and up to 69,060 total advances. Measure
settled 6843 progress and actual live position, speed and
camera at the 7152 source approach. A lead with the required
separation earns an earlier Down test through warp-room control.

```sh
for seed in facing correction; do
  python3 experiments/E122-four-two-facing-clip-exit/carry.py "$seed" --check
  python3 experiments/E122-four-two-facing-clip-exit/carry.py "$seed"
done
```

## Earlier source pipe from the leading approach

The [leading approach](candidates/leading-approach.fm2) uses
the immediate acceleration exit, Left+B on 6816, four
Right+B+A updates, and copies E117 two updates earlier.
Pinned FCEUX confirms X1334.875/Y128 on 7152 at raw 40,
force 24, camera 1202 and destination 47/0. This is 2.75
pixels ahead of E121's grounded entry with the same integer
separation of 132 pixels. The extra correction exit reached
X1333.1875 with 133 pixels of separation in the native carry.

From the pinned leading approach, enumerate stock directional
and B masks without jumping through 7161. Reuse the ground
movement model and the integer camera movement rule from E121.
While Mario stays on the floor and the camera follows his
integer X, the entry needs X1348–1356, zero integer scroll on
Down, and camera at most 1216. Down only passes the filter
with neither horizontal direction held. The model is bounded
to 150,000 distinct states per frame and five million transitions.
Replay up to 24 distinct modeled entry states per frame through
7242 in the native harness. Confirm any early warp-room control
from power-on in pinned FCEUX.

```sh
python3 experiments/E122-four-two-facing-clip-exit/pipe.py
```

### Force from an earlier airborne coast

The first model evaluates 1,067,821 transitions from force 24.
It finds no grounded input sequence with zero scroll through
7161. The long jump before the approach offers another input
choice. In pinned playback on 7113–7143, Mario stays airborne
with facing left, moving right and raw speed 40. Right reduces
the force byte by 56 modulo 256 per update while speed stays
capped. `JumpSwimSub` skips horizontal friction without a
direction. Omitting Right while preserving the existing A and
B should keep position and add 56 to the final force per coast
frame, giving 32 distinct phases. This keeps the same geometry
and can change the first brake enough to enter on 7161.

Test zero through 31 coast updates ending on 7143. Model the
same ground and camera bounds independently for each expected
force. Replay the first early entry of each phase that earns
one, plus representative 1, 16 and 31 coast setups, through
7242. Check actual position, camera, and force on 7152, the
first source-pipe event, and correct warp-room control. The
native batch accepts at most 34 changed histories plus two
parent controls. Pin any early entry from power-on.

```sh
python3 experiments/E122-four-two-facing-clip-exit/phase.py
```

The modeled sweep covers 33,387,490 ground transitions and
finds no qualifying entry. Repeat the 32 coast phases from the
pinned 7150 observation at X1329.875/Y128, still in the air and
descending at raw vertical speed 4. The 7151 update uses air
horizontal physics, then the feet meet the same flat floor.
Vary its input and the first grounded update 7152 before the
same 7161 entry deadline. Keep the per-phase search and native
replay limits above. Check any modeled landing and pipe entry
in original-start playback.

The first landing screen reached its state ceiling. Prune a
state when even full speed cannot reach the mouth integer
before the last eligible Down. A zero-scroll entry must already
occupy that integer on the preceding update.

```sh
python3 experiments/E122-four-two-facing-clip-exit/phase.py --landing
```

### Carry the 7161 entry to World 8

The landing screen found four force phases that replay through
the same earlier source entry. Use the [zero-coast entry](candidates/source-pipe-7161.fm2)
from the native 7161 latch and 7236 playable room. Beginning
on the next update, copy E118's capped-fall roof route one
update earlier through 7714. Continue with the original R000
controller 1 rows on 7715 onward. Keep the source movie's
commands and controller 2 throughout. This fixed composition
tests the expected 7711 World 8 entry. Trace the source descent,
the actual World 8 latch, and the first playable 8-1 update
in pinned FCEUX from power-on.

```sh
python3 experiments/E122-four-two-facing-clip-exit/return_route.py local/experiments/E122/retimed-roof.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E122/retimed-roof.fm2 \
  --out local/experiments/E122/fceux-retimed-roof-001 --start 7150 --end 7940
```

## Verified result

The landing screen tested 104,150,682 model transitions across
32 phases. Omitting Right for 0, 9, 18 or 27 full-speed airborne
updates produced a qualifying sequence. All four replays match
the model at X1348.9375/Y128 with raw speed 15 and zero scroll
on 7161. The zero-coast entry first brakes in the air on 7151
and reaches integer X1348 on 7160. Pinned FCEUX confirms camera
1216 and destination 47/0 throughout the source descent, and
playable warp-room control on 7236.

The [roof continuation](candidates/world-eight-7711.fm2)
reaches the World 8 pipe on 7711 at X812.6875/Y128 and the
first playable 8-1 update on 7933. The inherited R000 inputs
complete the run with the internal axe on 17,867, displayed
axe on 17,868 and ending on 18,757. This gains a source-pipe
frame and a final warp-pipe frame relative to E117's roof
route. The suspected earlier 8-1 boundary still needs the
World 8 pipe by 7710.

The saved E122 replay also measures the missed tick directly. The World 8
pipe starts its 48-update descent on 7711. On 7766 the lives-screen
timer is still zero and the interval counter is zero. On 7767 the
interval first reloads to 20 and the screen routine then sets its
timer to seven. The first usable decrement is therefore on 7788.
Holding the same loading path and interval phase, setting the lives
timer by 7766 would catch the preceding tick and project playable
8-1 on 7912. The [catalog evidence](evidence.json) retains these
checkpoints from the original FCEUX replay.

Two independent clip changes improve the approach further.
[Right during the three earliest capped coast updates](candidates/phase3-approach.fm2)
on 6773–6775 gives a 6796 clip X479.375 and a 7152 approach
at X1335.25/camera1203. The [wider approach](candidates/wider-approach.fm2)
uses the following directions on 6773–6789, preserving the
parent A and B buttons. `N` has neither direction held.

```text
N N L L N L L L L L N R R R R R R
```

Pinned FCEUX confirms a 6796 clip at X479.5625/Y128 and a
7152 approach at X1335.4375/Y128, raw 40, force 24, camera
1202 and destination 47/0. It gains 9/16 pixel and one integer
pixel of camera separation over the entry parent. A zero-scroll
Down on 7160 must already occupy mouth integer X1348 on 7159.
With raw 40 on 7152, the ordinary grounded cap and braking
bound on the preceding seven speeds is 40, 40, 24, 22, 20,
19, 17. That requires X1336.625 or farther right on 7152.
The wider approach still falls 1.1875 pixels short of this
necessary bound. Air or collision changes have separate bounds.

[`catalog.py`](catalog.py) checks the [compact evidence](evidence.json),
native restoration counts and overlapping original-start FCEUX
samples. The native clips, carries and phase sweeps examined
1,286 changed histories in six batches. Additional clip screening
and exhaustive logs are in the ignored local experiment folder.
