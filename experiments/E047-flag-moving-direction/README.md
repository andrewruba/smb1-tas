# E047 — Moving direction through the flag ending

Status: verified partial movement gain, no timing gain. Five explicit Right-only
input overlays confirm a **1.125-pixel castle-walk improvement**. The selected
history still reaches 1-2 at frame **2486**, and original-start pinned FCEUX
playback completes at **17,868 displayed frames**, tying R000. At frame 1413 it
is a quarter pixel short of advancing the castle collision by one frame.

Adding a small earlier acceleration gain changes the flag-base contact: Mario
lands at Y160 instead of completing the low clip. That history reaches 1-2 at
2507, 21 frames later. Both complete movies and the useful direction mechanism
are retained in the [results](RESULTS.md). This does not exclude a different
contact repair. The original five-entry [plan](plan.md) remains immutable.

The branch is1077, horizon2600, with6 logical episodes including the automatic
baseline,1 replay control and11,738 total updates. Complete movies, contact
milestones,540 trace snapshots and independent1-2 reference2486 use the existing
V2 runner. No child continuation is defined.

Check without gameplay:

```sh
python3 experiments/E047-flag-moving-direction/check_definition.py
python3 scripts/try_inputs_v2.py --config experiments/E047-flag-moving-direction/config.json --check
```

The fixed pilot was executed from clean commit `441c35a` using:

```sh
python3 scripts/try_inputs_v2.py --config experiments/E047-flag-moving-direction/config.json --out local/experiments/E047/pilot-001
```

The native run completed all 6 logical episodes, 1 replay control and 11,738
updates. Its 540 trace snapshots and 31 events preserve the decisive contacts;
the independent audit verifies every full movie export and historical baseline
comparison. Full FCEUX verification additionally matches 1,840 selected native
field values and the three calibrated endpoint images. See the separate
[finish comparison](evidence/fceux-comparison.json) for its scope and hashes.

A separate [clock/loading audit](clock-loading-audit.md) reuses existing E012
and E028 evidence. It finds no surviving lower-clock state among the 836 tied
surface arrivals, and no loading slack on the observed ordinary bonus-pipe
path. It adds no input histories or emulator runs.

Two further source checks narrow the follow-up. The
[fixed-schedule fraction model](source-phase-audit.md) reproduces 280 measured
values and checks 600,536 arithmetic transitions; all 64 force phases and small
upstream X losses remain at or below the measured .4375 moving-direction-1 flag
fraction. A half-pixel loss misses the shaft's integer-position gate. The
[earlier-jump repair](contact-repair-audit.md) instead loses the necessary
horizontal alignment. These are conditional source results, with no additional
controller trials; other jump schedules and contact heights remain outside them.

The [one-wait clock check](delayed-wait-audit.md) extends the source analysis to
a fresh jump one frame later. It validates 1,000 existing values; all 36 surviving
modeled grabs retain moving direction 2 and reach the castle one frame late, so
the lower clock only cancels that delay. A separate
[big-Mario contact check](big-mario-contact-audit.md) rejects a proposed upper
shaft contact: the upper probe skips climbable tiles, leaving the lower probe
blocked by the base. Neither check adds gameplay trials.

Immutable plan/config/input manifest, checker, source evidence and runtime are
pinned in `definition.json`. This README and experiment metadata remain mutable
outcome documents outside the pins. Raw logs and RAM stay under ignored local/.
