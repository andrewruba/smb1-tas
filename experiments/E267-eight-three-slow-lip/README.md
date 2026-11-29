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

## Verified landings

The 18 changed histories produced exactly two distinct unattached
Y160 landings. Both matched the predicted position and raw speed.
The unchanged controls reproduced 94 archived E028 movement samples.

| Guide and first Left | Landing | X / Y | Raw / cached speed | X force |
| --- | ---: | --- | --- | ---: |
| [h04, 14479](candidates/h04-left-14479.fm2) | 14494 | 3412.625 / 160 | +12 / 12 | 180 |
| [h08, 14478](candidates/h08-left-14478.fm2) | 14500 | 3412.625 / 160 | +1 / 1 | 84 |

Both landings remain in normal engine 8, facing left and moving right.
Pinned FCEUX replays the complete controller prefixes from power-on and
matches all 2,048 RAM bytes on all 94 overlapping frames, including both
landings and the original suffix through 14514.

## Bounded continuation result

The two measured footholds produce 558 distinct changed continuations
after deduplicating identical input rows. The optional A is a single
update on the selected frame. The input horizon is 14514, with one
additional inherited update observed to check for immediate task 2.

| Guide | Changed histories | Grabs by 14514 | Maximum grab Y | Histories that ground at Y176 |
| --- | ---: | ---: | ---: | ---: |
| h04 | 336 | 335 | 160 | 0 |
| h08 | 222 | 157 | 160 | 60 |

All recorded grabs use the normal flag slide. The h08 continuations
first reach Y176 on 14513, leaving one input update before the
[clock-243 deadline](../E264-eight-three-castle-skip-window/README.md#conditional-clock-243-timing).
The best cached speed on that floor is **2**, compared with the **25**
needed for the two-update rise to Y166. The corresponding native
history holds Left+B for six updates, then Right+B. On 14513 Mario is
X3409.5/Y176 with raw speed −2. The next update leaves him at the same
X with raw and cached speed zero. The h04 continuations never reach
grounded Y176 before the cutoff.

The slow shelf gives Mario enough room to retreat. In these fixed
continuations, the retreat reaches the lower floor too late and without
the running speed needed for a Y165–167 grab. No continuation starts
task 2 immediately or qualifies to measure an earlier playable 8-4 or
displayed axe.

## Reproduce

```sh
python3 -B experiments/E267-eight-three-slow-lip/search.py landing
python3 -B experiments/E267-eight-three-slow-lip/search.py follow
python3 -B experiments/E267-eight-three-slow-lip/search.py verify
python3 -B experiments/E267-eight-three-slow-lip/search.py evidence \
  | diff -u experiments/E267-eight-three-slow-lip/evidence.json -
```

The landing and follow stages create the named ignored E267 batch
directories. The evidence command reads the retained archives and
checks the trace hashes and complete RAM comparisons without playback.
[Compact evidence](evidence.json) · [Result rows](results.csv)
