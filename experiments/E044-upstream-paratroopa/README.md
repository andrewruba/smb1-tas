# E044 — Upstream paratroopa contact

Four fixed controller histories confirm a new paratroopa stomp before the
previous 16070 search branch. The shortest extension, adding only A16041,
lands on16086 at X2228.5625/Y176 with raw/cache speed40 and unchanged baseline
X/camera. Its inherited inputs then lose speed and fail the route. The longer
extensions chain another stomp but hit the next pipe.

[Results and compact evidence](RESULTS.md) preserve all four outcomes and the
[complete selected movie](candidates/hold-5.fm2). Original-start FCEUX verifies
85 full RAM snapshots and five executed stomp hooks for that movie.

The separately defined [31-entry fresh-jump recovery](recovery/RESULTS.md) has
also completed. Five histories reach the correct next room at16354, tying R000.
They provide full-speed pipe-top landings and ground after the gap up to two
frames earlier; the fixed later wall approach consumes that local advantage.
No earlier room or calibrated finish has been achieved.

The [higher-pipe coast audit](coast-audit.md) now checks a specific continuation
in source arithmetic. A negative-speed coast can avoid an extra wall ejection,
but all 36 defined arithmetic cases remain too slow; even a generous later
acceleration bound falls 2.125 pixels short of the earlier entry. The isolated
block near the destination remains hidden and cannot provide the assumed
intermediate landing. No additional controller histories ran for this audit.

The [earlier-floor comparison](earlier-floor-audit.md) retains a distinct,
unexecuted force-residue proposal. Its ordinary restart loses the potential
advantage. Compact prior archives do not establish exhaustive coverage of that
state space, so this is a bounded result, not a proof that every continuation
fails. The verified stomp and higher/earlier support states remain available
for a new mechanism that can use them.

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
