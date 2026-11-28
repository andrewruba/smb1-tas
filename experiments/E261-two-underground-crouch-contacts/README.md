# E261 — Compare crouched and standing contacts in 1-2 and 4-2

The aim is to identify a collision technique that retains horizontal
movement and can inform more than one underground passage. R000's
benchmarks are playable 4-1 on 3981, playable 8-1 on 7933, and the
displayed axe on 17,868. Score actual game state and time across each
passage. The source movies have separate category objectives.

## Source and fixed observations

- [Wade07's 6899S no-left submission](https://tasvideos.org/6899S)
  describes crouching to reach a foothold inside the 1-2 exit obstruction,
  then standing and running within the wall. The route collects an early
  mushroom and takes the middle pipe to World 5. Use the archived author
  input to locate the stance change and measure actual escape speed.
- [OmerAras55 and Brandon's 6785M minimum-presses publication](https://tasvideos.org/6785M)
  uses a crouched jump with Down held in the 4-2 warp room. The authors
  attribute one fewer jump to avoiding the ceiling with the crouched
  collision probes. Measure the approaching pace, landing, pipe latch
  and playable 8-1 in the exact final published movie.

Both archive headers name the pinned PRG0 game data. The verified game
source selects a different block-probe set for standing Big Mario than
for crouched or Small Mario. A crouch set on ground persists into the
jump. The input filter can clear the horizontal direction and Down when
they are combined on ground. Compare the retained movement and relevant
contact branch in the emulator, including those effective input bits.

Pin the exact downloaded FM2 bytes and commands. Observe from power-on
in pinned FCEUX, using full internal RAM on frames 2400–5600 for 6899S
and 8800–9900 for 6785M. Enable a neutral second input port only if the
observer requires it. No changed author gameplay occurs in the fixed
observations. Record actual crouch/size, immediate ground and wall
contacts, horizontal speed and camera separation, first control after
the pipes and relevant geometry. Before any changed-input replay, define
the exact stance toggle and matched input control using those measured
frames. Keep the author movies and exhaustive traces under
`local/experiments/E261/` with attribution.

## Fixed stance comparisons

The unchanged 6899S replay is grounded with crouch set on 3942 at
X2675.125/Y32, raw speed zero, cached speed 19, and the wall timer at
16. The next input is Right+A with A already held. Compare two exact
variants on 3943. Both remove Right and keep A; one adds Down. The
matched pair has no directional horizontal request on that update.
Continue the original suffix through 4350 and measure whether toggling
the stance changes the wall corrections and subsequent acceleration.

The 6785M control reaches X917.0625/Y128, grounded at raw −35, on
9390. On 9391 it uses Down+B+A to launch while crouched and coasts at
raw −35. Remove Down on that first jump update only. Keep B+A and all
later original rows. This leaves the horizontal input unchanged and
uses a standing jump. Observe the first diverging vertical contact,
speed, actual World 8 latch and playable 8-1 through 9670.

The first 6785M observer timed out at startup with no trace. The complete
control uses the E182 neutral-controller adapter and the same author
controller-1 input, ROM and timer. Retain that adaptation for its changed
comparison. Three changed movies each earn one original-start replay and
a full-RAM match at the last unchanged row before comparison.

## Verified result

All three changed movies match the original-start full-RAM branch in
pinned FCEUX. The complete standing 6785M change uses the second attempt
after a cold startup timeout. Both original and changed controller
movies can be reconstructed from the pinned public downloads.

**1-2.** At the original wall foothold, Mario has already lost all raw
speed. In the matched pair the standing input moves Mario one pixel east
on 3943, while the crouched input moves him one pixel west. Both have
zero raw speed on that update and have identical horizontal requests.
The standing path matches the author's escape at X2688.3125 on 3964
and reaches running speed 40 on 3989. Both standing movies reach
playable World 5 on 4334. The crouched comparison has no exit by 4350.
The stance switch supplies the favorable correction and leaves the
following acceleration necessary. Transfer to R000 would require a
powered approach and the intended World 4 return.

**4-2.** Both movies start the jump with raw speed −35 and reach
X888.625/Y75 on 9403. The crouched movie is still rising at raw vertical
speed −3, while the standing movie has vertical speed +1. The crouched
path keeps horizontal speed −35 and clears the overhead ledge. On 9420
the standing path is already at Y128 and begins to lose horizontal
pace. The published crouched path enters the World 8 pipe on 9439
and reaches playable 8-1 on 9651. The standing comparison is still in
the warp room on 9670. Small Mario uses the same block-probe set as
crouched Big Mario, so the comparison supplies no new collision clearance
for R000's already-small route.

The two tests show how a stance change can alter the first solid contact
without requiring a different horizontal input. The replay scope measures
the author passages and their immediate destinations.

[Compact evidence](evidence.json) · [Result rows](results.csv)

Save the download from each linked source as `6899S.download` and
`6785M.download` in `local/experiments/E261/` before preparing the controls.

```sh
python3 -B experiments/E261-two-underground-crouch-contacts/stances.py prepare
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E261/no-left.original.fm2 \
  --out local/experiments/E261/no-left-control-001 --start 2400 --end 5600
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E261/minimum-presses.fm2 \
  --out local/experiments/E261/minimum-presses-control-002 --start 8800 --end 9900
python3 -B experiments/E261-two-underground-crouch-contacts/stances.py check
for variant in no-left-standing no-left-crouched minimum-presses-standing; do
  python3 -B experiments/E261-two-underground-crouch-contacts/stances.py play --variant "$variant"
done
python3 -B experiments/E261-two-underground-crouch-contacts/stances.py report \
  | diff -u experiments/E261-two-underground-crouch-contacts/evidence.json -
```
