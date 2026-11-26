# E050 — can a screen-edge ending replace the 8-2 Bill wait?

This completed source/evidence audit tests a different ending route, not another
Bullet Bill timing grid. Parent is R000's unchanged original-start movie,
SHA256 `66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
No new emulator or input history ran. The desired score is correct 8-3 control
before 13122, with full original-start finish verification required for any
candidate. There is no candidate or record promotion here.

The retained approach spends the equivalent of 113.05 full-speed frames on
slowing for the Bill, but already begins ending countdown one frame after its
flag grab. Replacing that wait must also replace the immediate ending. E016's
existing direct no-Bill route grabs 101 frames earlier yet starts 8-3 63 frames
later; this is a measured comparator, not a new trial.

The earlier interval boundary requires task 4 by 12828. The reviewed source
bound generously permits ideal contacts, acceleration and terrain for ordinary
camera-offset construction, then checks the actual broken stairs and castle
loading. Its best bounds are:

| Granted route | Earliest task 4 | Late for the required gate |
| --- | ---: | ---: |
| High first-switch wrap | 12862 | 34 |
| Low wrap with castle star loaded | 12842 | 14 |
| Immediate low hit, absent star granted free | 12830 | 2 |
| Low second-switch wrap, immediate ending granted | 12846 | 18 |

The springboard is explicitly covered: its frozen horizontal motion and positive
camera scrolling do not supply cheaper positive separation. The bound excludes
powerup/injury physics, changed initialization, other position writers and a
new route to the rising Y165–167 full-flag contact. It does not establish global
optimality. No ordinary offset-recovery grid follows from this result.

See the [measured timeline](timeline-review/README.md) and
[source bound](screen-edge-bound/README.md). The timeline compares 69,089 shared
values across 1,171 frames from two retained baseline captures. Recheck the
source-bound arithmetic, 1,496 clock samples, 1,976 interval transitions and
loaded collision tiles without emulating:

```sh
python3 experiments/E050-eight-two-screen-edge/screen-edge-bound/check.py
python3 experiments/E050-eight-two-screen-edge/timeline-review/check_trace_mapping.py
```

The active research goal now prioritizes new glitches, route changes and
mechanisms that bypass quantization. This audit closes this particular ordinary
transfer and retains its exact reopening conditions.
