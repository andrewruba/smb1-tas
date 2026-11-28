# E264 — Measure the 8-3 timing budget for skipping the castle walk

R000 reaches playable 8-4 on 15223. The E054 audit places the previous
timer-write cutoff at 14929 if the observed load and timing phase hold.
E028's real 8-3 pole-base clip skips the flag slide at clock 243, then
walks to the castle and triggers three fireworks. E060 demonstrates an
ordinary jump from beneath the 1-1 ground that skips both the slide and
castle walk. That replay uses a revived Koopa earlier in the level and
has no Bullet Bill at the pole.

Pin the existing original-start E028 and adapted E060 observations.
Compare first engine 5, star tasks 2, 3 and 4, clock digits, and the
post-grab foot and side contacts. Use E028's measured countdown and
firework duration to calculate what would happen if a new 8-3 grab
could also start star task 2 on the next update. Compare the first and
last clock-243 opportunity with the E054 cutoff. State the assumptions
on timer phase, music and transition explicitly. These are timing
targets and geometry constraints for a future controller family.

Use E028's saved f14492 foothold and the two actual subsequent rising
samples to identify why this setup falls outside the overlap between
a flag attachment and the first forced Right update's foot obstruction.
Read only the measured state and verified game code. No new input trial
or emulator replay is part of this comparison. Keep compact evidence of
the gates with the experiment and leave original captures in local storage.

## Archived results

| Pinned original-start replay | First engine 5 | Castle task 2 | Clock | Task 3 | Task 4 | Next playable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E028 8-3 base clip | 14495 | 14643 | 243 | 14887 | 14984 | 8-4 at 15265 |
| E060 adapted 1-1 donor | 4401 | 4402 | 225 | 4628 | 4660 | 1-2 at 5319 |

[E060's rising Y166 grab](../E060-full-flagpole-donor/README.md#completed-adapted-observations)
clears the right collision bit on the next update and starts castle task 2
without the walk. [E028](../E028-transition-discovery/README.md#full-ending-cost-and-the-clock-wait-boundary)
reaches task 2 148 updates after its grab. Its three fireworks spawn on
14919, 14951 and 14983. The task 3-to-4 interval is 97 updates, compared
with 32 in the E060 no-fireworks replay. The observed overhead is **65 updates**.

### Conditional clock-243 timing

Keeping E028's measured 341 updates from task 2 to task 4, a grab on
14495 that starts task 2 on 14496 saves 147 updates versus the E028 walk.
That gives a projected task 4 on **14837**, 92 ahead of the
[14929 deadline](../E054-route-prerequisite-audit/ending-clock/README.md#actual-timing-gates).
The interval phase and observed 167-update task 5-to-control duration
would put playable 8-4 at **15118**, 105 earlier than R000.

The unchanged clock changes from 244 to 243 on 14490 and would next
tick on 14514. The flag handler runs before the ordinary clock update
(`prg.asm:4113–4114,5314–5326`), so **14514 is the last grab that can
retain clock 243** on this phase. A full skip there projects task 4 on
14856 and playable 8-4 on 15139, 84 earlier than R000. If the clock
were held at 243 indefinitely, 14587 would be the timing-only cutoff
for task 4 by 14929 and playable 8-4 on 15202. The real clock window
ends earlier. All projections require next-update task 2, the measured
countdown and fireworks duration, unchanged interval phase and loading,
and the ending music buffer clear by timer expiry.

### What the saved stance can reach

E028's pinned post-frame 14492 footing is X3414.25/Y176, raw speed 0,
cached speed 1, with X force 196 and facing/moving right. The archived
jump samples Y172, Y168 and Y164. The relevant instruction hooks and
loaded metatiles agree on the following contacts.

| Update | Player Y | Probe | Tile | Observed result |
| --- | ---: | --- | --- | --- |
| 14494, jump update 2 | 168 | Side at (3427, 192) | `$61` base | Side obstruction, no attachment |
| 14495, jump update 3 | 164 | Side at (3427, 188) | `$25` shaft | Attachment and immediate engine 5 |
| 14496, first forced Right | 164 | Right foot at (3429, 196) | `$61` base | Aligns to Y160, right collision bit stays set |

The required overlap is a **rising Y165–167** grab in the left shaft
band at integer X3414–3417, with suitable head clearance and rightward
moving direction. At those heights, the side is still in the shaft and
the next forced Right foot sample takes the invalid-foot branch, which
can clear the right collision bit. At Y164 the height nibble is 4,
so `LandPlyr` runs instead. At Y168 the side has already reached the
base row. The relevant source paths are `HandleClimbing`, `DoFootCheck`,
`ImpedePlayerMove`, and `PlayerEndLevel` (`prg.asm:11371–11416,
11180–11229,11547–11584,4654–4675`).

A fresh dry jump from Y176 needs cached speed **at least 25** to sample
Y166 on its second update (`prg.asm:4858–4868,4931–4973`). A competitive
application would need a reachable footing far enough inside the base
to survive the preceding Y171 side check, then a rising shaft sample
with rightward movement. [E074's running approach](../E074-eight-three-lower-flag-approach/README.md#observed-lower-route-and-selected-replay)
stops short of that combination. No archived pose establishes the
required height and direction at the shaft from this saved footing.
There is no new timing result or input movie.

## Reproduce the audit

```sh
python3 -B experiments/E264-eight-three-castle-skip-window/audit.py --check
```

[Compact evidence](evidence.json) pins both ignored FCEUX trace and hook
files, the E054 baseline timing table and the local game source. The check
reads those files and reconstructs the tables and projections without
launching an emulator.
