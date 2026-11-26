# E044 — Upstream paratroopa contact

Four fixed controller histories confirm a new paratroopa stomp before the
previous 16070 search branch. The shortest extension, adding only A16041,
lands on16086 at X2228.5625/Y176 with raw/cache speed40 and unchanged baseline
X/camera. Its inherited inputs then lose speed and fail the route. The longer
extensions chain another stomp but hit the next pipe.

[Results and compact evidence](RESULTS.md) preserve all four outcomes and the
[complete selected movie](candidates/hold-5.fm2). No earlier room or calibrated
finish has been achieved. A [31-entry fresh-jump recovery](recovery/README.md) is
defined from the useful ground state; selected original-start FCEUX validation
is defined in [verification-plan.json](verification-plan.json), not yet run.

The parent is R000. The executed pilot branches after16036, changes only A on
16041–16043, and observes through16420. Its full pretrial scope, source rationale,
controls and commands are preserved in the exact [initial README](evidence/initial/README.md).
[definition.json](definition.json) retains its original pins; the original runtime
checker pins that historical README and must be used from definition commit
4095620 for a new reproduction. Current validation uses
`python3 experiments/E044-upstream-paratroopa/catalog.py`, which explicitly
checks the archived README against the pretrial hash. Runtime scripts and input
histories were not changed after execution.

The compact pilot evidence keeps the identity of its original builder, preserved
at [the initial catalog script](evidence/initial/catalog.py). The current catalog
checks the same immutable evidence while accounting for this updated README.
