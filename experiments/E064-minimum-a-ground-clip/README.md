# E064 — Measure the minimum-A 4-2 ground-clip route

Parent record R000, 17,868 displayed frames. This experiment inspects HappyLee,
Kriller37, DaSmileKat, Kosmic and periwinkle's published
[minimum-A submission #7094S](https://tasvideos.org/7094S), 37,525 FCEUX inputs.
The authors describe a ground clip that gains screen-relative X for the 4-2
wrong warp and credit a 21-frame improvement within their category. Its actual
contact coordinates, setup cost and timing relative to R000 are open.

## Hypothesis and objective

A floor contact may generate the separation needed at the wrong-warp pipe with
a shorter setup and recovery than the upper-brick clip. At the useful approach,
the scroll suppression in `ImpedePlayerMove` / `ScrollHandler` can let player X
advance without equivalent camera progress. The destination can still change
through the later pipe animation. Inspect pinned `prg.asm` at 4165, 6858/6996,
11180/11237 and 11497/11589 alongside observed contacts and area initialization.

R000 uses a lower approach at the X480 brick wall. The E042 experiments already
include a different Y176 drop under the X800–831 platform, sustained ejections
at the X1152 pipe and an interior search from that later pipe checkpoint. E061
and E062 address lower-floor contact primarily in 8-2. Establish the donor's
actual geometry and sample pose before asserting that any tested contact is
different or transferable. The donor starts with different earlier inputs and
may have a different player size, enemy history or interval phase.

The immediate objective is a trace of the actual 4-2 ground clip, the correct
source pipe and playable warp area, final warp pipe, and correct 8-1 control.
At each useful contact retain position and vertical fractions, Y speed/force,
pose, horizontal speed, camera separation, collision/timer state, terrain
and relevant actor state. Compare elapsed times from the first engine-8 frame
in the main underground area. A timing claim requires a later original-R000-
start transfer. E017 measures final pipe 7714 and 8-1 control 7933. Entry by
7710 is the conditional gate for 8-1 control at 7912 on that same
loading path and interval phase. A verified faster full run must finish before
17,868 at the calibrated displayed axe endpoint.

## Fixed observation

Exactly one unchanged original-start replay is authorized. The official movie
uses FCEUX movie version 3, `emuVersion 22020`, the pinned PRG0 ROM checksum,
NTSC, original PPU, one controller and zero command rows. Start is pressed on
row 41 and the next nonneutral input is the movement mask on row 197. These are
file facts. Replay the exact bytes from power-on in pinned FCEUX 2.8.0 and
observe whether active gameplay starts. If startup diverges, keep that result
and define any startup adaptation separately.

Stop after 15,000 completed emulated frames, with a 180-second wall limit.
The observer records full 2 KiB RAM after each completed frame and bounded
instruction snapshots for room initialization, parser, terrain contact, enemy
stomp and accepted pipe entry. The ownership log associates reading hooks with
before/after callbacks. An instruction without a matching completed-frame
owner remains explicitly unowned. The after-frame summary identifies the
initial underground entrance separately from the mutable destination globals.
No input histories are generated, no game state is written and no reset or row
changes are inserted. The shared trial harness does not validate this FCEUX
original-start compatibility or the reached instruction contacts.

Keep the ZIP and original FM2 under ignored `local/reference/`, and all
observation output under ignored `local/experiments/E064/`. The byte-identical
download and extraction from this turn can be installed with:

```sh
cp /private/tmp/smb1-minimum-a-7094s.download local/reference/happylee-minimum-a-7094S.zip
cp /private/tmp/smb1-minimum-a-7094s.fm2 local/reference/happylee-minimum-a-7094S.fm2
```

The official archive is available from the submission's
[Download link](https://tasvideos.org/7094S?handler=Download). If retrieving it
again, extract its sole FM2 member without conversion or newline changes.
`definition.json` pins the complete archive and member, ROM, source, observer,
and comparison evidence. Check the pins, update generated progress and commit
the definition before any gameplay.

```sh
python3 experiments/E064-minimum-a-ground-clip/observe.py --check
python3 experiments/E064-minimum-a-ground-clip/observe.py --out local/experiments/E064/donor-001
```

Report startup sync and the observed contact and section timings with selected
evidence. A transfer grid, startup adaptation, longer horizon or record
promotion requires its own definition. No new gameplay observation, local
saving or record claim exists at definition time.

## Observed route and timing

The official movie synced from the original start in pinned FCEUX 2.8.0.
The observer recorded15,000 completed frames,1,300 read-only instruction
snapshots and zero unowned hooks. The donor enters 4-2 with Fire Mario.

| Event | R000 elapsed from main 4-2 control | Donor elapsed | Donor deficit |
| --- | ---: | ---: | ---: |
| Active main 4-2 | 0 | 0 | 0 |
| Correct source pipe | 588 | 655 | 67 |
| Playable warp area | 663 | 730 | 67 |
| Final warp pipe | 1,139 | 1,209 | 70 |
| Playable 8-1 | 1,349 | 1,412 | 63 |

The first side collision at donor13,860 samples the floating tile at X800.
It removes one pixel and resets speed. Mario reaches the upper ground at
Y176. The later ground clip uses the lift at X940. The lift first appears
at donor13,840/Y80, then lowers Mario to X986.625/Y207 by14,010.
A fresh crouched jump reaches the floor edge at14,021 with pre-ejection
X1000.9375/Y181. Left sets moving direction2 for the next foot check.
Seven one-pixel right ejections then move Mario through the edge with a
fixed camera. Grounded Y192 begins14,029 and the route continues along
the lower floor. The crouched ejections use sampler14, the same geometry
selected by small Mario. Separate reachability and post-clip recovery checks
would be needed for a small-Mario transfer.

On ordinary pre-lift movement, the donor's exact lift launch comes too
late for the existing faster warp-zone continuation. The area's enemy stream
loads the lift's logical X928 at camera625 or later, then adds12 pixels.
Ordinary scroll adds at most3 pixels per update and checks the prior
screen-relative X against80. Granting instant full speed from X40, this
puts the first load at elapsed266 or later. The lift uses240/256 pixels per
update, so descending from Y80 to239 needs at least169 updates even with
maximal initial fraction. From the donor's jump X986.625, also granting
instant full speed and zero clip cost, reaching source-pipe X1348 needs145
more updates. The optimistic source entry lands on R000's frame7,164 or
later, five frames beyond the conditional 7,159 gate for the existing
warp-zone duration. A shallower launch, an earlier lift phase from different
movement, or a shorter warp-zone route lies outside this bound. The replay
verifies the donor mechanic and its setup cost. R000 remains17,868.

Run `python3 experiments/E064-minimum-a-ground-clip/analyze.py` to
reconstruct [the compact evidence](evidence.json) from the ignored original
trace and output hashes. The original preflight pinned this README on the
definition commit `0130db9`, before these observations were appended.
