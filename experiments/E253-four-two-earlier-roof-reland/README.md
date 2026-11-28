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
