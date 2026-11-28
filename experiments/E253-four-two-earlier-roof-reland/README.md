# E253 — Reland on the 4-2 roof after an earlier launch

E122's World 8 pipe on 7711 reaches playable 8-1 on 7933 and the
displayed axe on 17,868. Target an actual World 8 latch by 7710.
If one occurs, check playable 8-1 on the same run and replay the
retimed suffix from power-on in pinned FCEUX.

## Starting state and hypothesis

E243's 7590 launch and 17-update A hold reland on the warp roof
on 7632 at X955.5/Y32, raw +11 and left facing. The first edit
that changes the reland's continuation is on 7633. E197 looked
at earlier launches but discarded all paths that landed on the
roof again. E131 and E145 start from the usual Y32 running line.
An earlier reland close to X957 could carry the jump's vertical
fraction and low horizontal speed into a different roof run-off.

Use E123's [earlier raised floor](../E123-warp-room-ground-start/candidates/earlier-high-floor.fm2)
through 7541. The second preparation sets Right on 7542–7543
while preserving A, replacing the original neutral horizontal
inputs. E132 checks that these capped airborne updates change
the fractional acceleration force without changing X/Y. A fresh
jump from the roof resets the vertical jump accumulators. Loaded
foot probes establish the reland and the departing position.

## Bounded scouts and reland continuation

Use both force preparations and launch on 7586–7589. Test each
preceding input as Right+B or Left+B. Launch with Right+B+A for
15–20 updates, and switch to sustained Left+B on 7614–7620 while
preserving any active A hold. Preserve the original input before
the preparation and across the intervening roof approach. The
672 controller schedules run in the native V2 harness through
7665 with direct and restored controls. Track warp control 6,
loaded roof contacts around 7626–7634 and the first right-pipe
support at Y128. Preserve simultaneous directions and controller 2.

From up to six distinct live grounded reland prefixes at X954–957
on 7626–7632, vary the next three updates independently with B held
and all four horizontal masks, then resume Left+B through 7665.
Prioritize earlier relands which can pass X957 promptly with their
recorded pace. The extension is at most 384 changed controller
histories, with the original row sequence retained as a control
for each root. Compare measured right-pipe support and the E131
optimistic return bound. A support short of the bound earns an
earlier-entry trial only when it offers separate collision geometry
that the ordinary return comparison excludes.

Check the best earlier reland and strongest right-pipe support
against pinned NTSC/original-PPU FCEUX. Use the actual playable
transition and calibrated finish for any saving. Exhaustive data
and unselected movies stay under ignored `local/experiments/E253/`.

## Early reland and first continuation

The 672 changed scouts all activate warp control 6. They produce
287 roof contacts, 195 contacts in the near-lip band, and 103
right-pipe supports. Pinned FCEUX confirms the
[early reland](candidates/early-reland.fm2) is airborne at
X953.375/Y30 on 7625, grounds at X955.5/Y32 with raw speed +34
on 7626, and runs off at X957.5625 with raw +33 on 7627. Its
roof contact is six updates before E243's. Its inherited turn
passes east of the pipe at the landing height.

The first six renewed run-offs start from the earliest 7626
relands at raw +31 to +34. Their 378 changed histories and six
restoration checks produce eight right-pipe supports. The best
uses Left+Right+B, B, and Left+B on the first three updates
from the X954.1875/raw +31 root. It lands on 7656 at X955.5625
with raw −23. Even the relaxed return reaches X824.5625 on
7710, 11.625 pixels east of the World 8 mouth cutoff.

The first continuation launch stopped before any changed
controller history because its redundant roof diagnostic was
already true at the grounded branch. The rerun removes this
diagnostic from continuation batches. The failed receipt stays
under ignored local output.

Pinned FCEUX confirms the [best renewed run-off](candidates/best-support.fm2).
Both selected original-start replays match the native checkpoints in
the [compact evidence](evidence.json). No measured support reaches
the earlier mouth bound, and no changed pipe timing qualifies.

```sh
python3 -B experiments/E253-four-two-earlier-roof-reland/reland.py check
python3 -B experiments/E253-four-two-earlier-roof-reland/reland.py scout
python3 -B experiments/E253-four-two-earlier-roof-reland/reland.py continue
python3 -B experiments/E253-four-two-earlier-roof-reland/reland.py select
python3 -B experiments/E253-four-two-earlier-roof-reland/reland.py report \
  | diff -u experiments/E253-four-two-earlier-roof-reland/evidence.json -
```

## Lower-speed run-off comparison

The original selection favors the earliest exit and keeps only the
rightward +31 to +34 roof landings. Rank all distinct observed near-lip
ground states from the scouts using the E131 ground physics for the
three planned steering updates and the E145 fall and terrain checks
after they leave the roof. Check this arithmetic against the six
completed native run-off batches before relying on its rankings.

Exclude the already tested roots. Choose up to six slower roots with
distinct right-pipe outcomes or vertical fractions, favoring the best
relaxed return at 7710. For each selected root, replay all four
horizontal masks with B on each of the next three updates. Continue
Left+B through 7665. Cap the supplement at 384 changed histories
plus direct and restored controls. Confirm the best actual support
from power-on in pinned FCEUX. If an actual support meets the bound,
test its World 8 pipe entry and the calibrated finish in gameplay.

### Verified lower-speed results

The calculation matches support or no support on all 384 masks
from the first six native batches, including all eight measured
landing poses. Across 171 observed near-lip states, it evaluates
10,944 three-input schedules and 343,673 movement updates.
The slower pool has 111 starts at raw +1 through +24. Select the
three strongest distinct projected pipe supports and three more
from different reland frames. The selected starts span 7628–7632
at raw +11 through +20.

The six new batches complete 378 changed histories and six restored
controls. They produce 165 right-pipe supports. All 384 input masks
match the calculated support outcome and pose. The
[strongest support](candidates/slow-support.fm2) relands on 7631 at
X954.6875/Y32 with raw speed +13. Left+Right+B, B, and B put it
over the lip on 7634 at X957.0625. It clears the roof at
X958.375/Y56 on 7644 with raw −5 and reaches the right pipe
on 7662 at X937.625/Y128 with raw −24.

Pinned FCEUX from power-on matches all 2,048 RAM bytes at five native
checkpoints. The relaxed return projects X821.125 on 7710, 3.4375
pixels closer than E253's first continuation and **8.1875 pixels
east** of the mouth cutoff. The replay ends at the support horizon.
[Lower-speed evidence](slow-evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E253-four-two-earlier-roof-reland/slow.py check
python3 -B experiments/E253-four-two-earlier-roof-reland/slow.py run
python3 -B experiments/E253-four-two-earlier-roof-reland/slow.py select
python3 -B experiments/E253-four-two-earlier-roof-reland/slow.py verify
python3 -B experiments/E253-four-two-earlier-roof-reland/slow.py report \
  | diff -u experiments/E253-four-two-earlier-roof-reland/slow-evidence.json -
```
