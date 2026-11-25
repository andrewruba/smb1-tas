# E015 — Rebuild the earlier Bullet Bill route

## Plan before execution

User requested sustained pursuit of the E013/E014 lower-cannon lead. Optimize
coupled setup and continuation rather than reject a useful state because a
baseline jump later fails. Parent R000. Shared harness remains unchanged;
experiment-local search/observation is allowed. Controller-input-only movies,
unrestricted masks, original ROM and pinned emulators; no RAM/ROM edits.

Start with the earlier8-2 speed loss around11959–11978 (about9 pixels below
constant full speed) and repair subsequent jumps to preserve a faster approach.
Separately rebuild the stalled/camera-separated state at the final cannon,
including fresh jumps and wall-contact steering. Inspect alternate enemy-slot
assignments and cooldown trajectories. Retain intermediate movies/savestates
with distinct camera, movement, enemy and timer states, including slower local
states that can enable an earlier useful shot. Input grids must be defined
before each batch; adapted batches may follow measured failures.

Bound this research episode to at most100,000 explicit grid entries or1,000,000
adaptive state expansions, accounting for each separately. Use short staged
horizons and extend meaningful frontier states rather than blindly replaying
unchanged suffixes. No-op/restoration controls and original-start replay are
required. Initial diagnostic: accepted rightward lower Bill before12225;
final goal: correct8-3 readiness before13122 and verified full-run improvement.
Upper-shot/left-shot/slot-only effects remain diagnostics. Slot1 at12223 is a
lead, not a requirement if another valid setup yields the earlier useful shot.

Use independent pinned FCEUX playback for retained outcomes. Catalog concrete
breakthroughs and failure boundaries without claiming a universal impossibility.
Do not promote a record without calibrated full completion and actual saving.
