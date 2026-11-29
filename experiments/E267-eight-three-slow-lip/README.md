# E267 · Brake before the 8-3 flag base to reach its outer lip

R000 starts playable 8-4 on 15223. E028's real pole-base clip
attaches on 14495 and reaches playable 8-4 42 frames late. E264
estimates enough time to skip the castle walk if Mario reaches a
rising Y165–167 flag contact with rightward motion by 14514. Timing
requires the next forced step to block and start castle task 2. The
playable 8-4 split and displayed axe determine any timing gain.

## Starting states and bounded comparison

Reuse the E028 `jump-14441-h04` and `jump-14441-h08` controller
prefixes. Their saved native roots are post-14470 X3367.9375/Y66 and
post-14466 X3357.9375/Y27, respectively. Both are at signed raw and
cached speed 40, force 28, facing left and moving right. Reproduce
the archived controls before comparing changes. Hold neither direction
until braking and then Left only, ending on 14494 for h04 or 14500
for h08. The source uses opposed-facing dry-air friction
(`prg.asm` X_Physics and LRAir). The fixed height guides are Y162 on
14494 and Y163 on 14500 before a possible Y160 landing. The h04
prediction for braking from 14479 is X3412.625/Y160 with raw +12.
The h08 prediction for braking from 14478 is the same footing with
raw +1. The archived high-speed landings from the earlier arcs
enter the shaft too high on the next update.

Vary first Left across the nine updates centered on each predicted
start. Use exact original commands and controller 2. Record each
update through 14514, and keep a distinct, living, unattached Y160
footing if reached. Verify a selected changed path from power-on
in pinned FCEUX, including complete RAM at each overlapping sample.
The source-derived X and velocity are predictions until observed.

For a genuine shallow witness, conditionally try fixed continuations
through 14514. After the landing, select Left, Left+B, or neutral
for 0–6 updates and then use Right+B. Independently test no fresh
jump or one fresh A on each available update from the reversal
through 14514. Use at most two distinct footholds per vertical guide,
preferring one slower and one faster. The maximum is 1,400 combined
continuations from the four parents. Score rising shaft height, moving
direction, immediate task 2 and any earlier playable 8-4. Keep bulk
output under ignored `local/experiments/E267/`. A useful foothold alone
does not measure time saved.
