# E046 — Retimed paratroopa launch

Status: completed, no timing gain. Parent: R000. The two changed histories
confirm an ascending paratroopa stomp that retains gravity40, after a short
plant-clearing jump and fresh floor jump. Both lose horizontal speed at the
next pipe on16099 and miss the correct-room target through16420. The no-op
and automatic baseline reproduce room16354. These are native diagnostics;
no new FCEUX replay, calibrated finish or record promotion is claimed.

[Results and compact evidence](RESULTS.md) retain both complete input movies,
contacts and bounded failures. The immutable [plan](plan.json) and
[source audit](source-audit.md) distinguish pretrial predictions from results.

The batch has an exact no-op, jump16036 held1 followed by jump16065 held32,
and jump16037 held1 followed by jump16066 held32. Changed histories use RB
on16036–16133 except their specified A holds, then resume the original suffix.
The branch is16035 and horizon16420. The automatic baseline makes4 logical
episodes,3 distinct full
movies; the baseline replay is1 additional control. The full budget, including
original prefix and control, is17,960 emulator updates.

The pilot preserves full RAM for16035–16135 and16160–16185, contact milestones
and terminal states. Earlier full-speed pipe support and a retained-gravity
stomp are diagnostic findings. Correct-room readiness is scored against
R000 frame16354 independently of a failed parent suffix. Native events do not
certify a displayed finish. No child continuation is defined yet.

The initial eight-entry no-hop proposal was rejected before freezing or trials:
historical RAM reveals a Piranha collision on16039. These two short clearing
jumps address that missing prerequisite. No no-hop history was executed.

Check the frozen definition without gameplay:

```sh
python3 experiments/E046-retimed-paratroopa/check_definition.py
python3 scripts/try_inputs_v2.py --config experiments/E046-retimed-paratroopa/config.json --check
```

The reviewed definition was committed as `9e229ea` before this completed run:

```sh
python3 scripts/try_inputs_v2.py --config experiments/E046-retimed-paratroopa/config.json --out local/experiments/E046/pilot-001
```

`definition.json` pins input construction, plan, source evidence, ROM and runtime.
README and experiment metadata remain mutable outcome documents outside those
definition pins. All trial dumps and full-RAM outputs stay under ignored local/.
