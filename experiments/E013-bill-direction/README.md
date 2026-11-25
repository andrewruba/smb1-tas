# E013 — Bullet Bill timing and direction

## Hypothesis and bounds

R000's final lower cannon at X3056/Y192 initializes the useful Bill in slot0 at12224,
then chooses rightward motion at12225. E010 produced slot0 initialization12199,
but Mario was to the left and stalled; the shot traveled left. That was not a gain.

Test post-load A/steering changes around12108–12240, including the12145 and12168
hops that E010 did not vary, and rebuild continuation of the early-left seed.
Observe final-cannon initialization in all first-three enemy slots, subsequent
accepted direction, survival, Mario/camera state, cannon timers, and slot history.
Direction is a position/proximity decision, not controlled by Mario's facing.
Read-only experiment-specific observers are permitted; shared harness unchanged.

Define finite generated grids before each batch, with up to12000 explicit input
trials across staged screens and adapted continuations. Reuse branch savestates
with no-op/restoration controls. Start branches before each changed setup, initially
score event/state through12280–12500; evaluate selected viable shots through8-3
control-ready13122 (horizon13250 or later). Never count an earlier rejected spawn,
wrong direction, death, or incompatible continuation as a full-run saving.
Preserve useful setup states and test full-start FCEUX playback for selected
representatives. No RAM/ROM modifications, no reset manipulation, no record
promotion without correct completion and calibrated timing verification.

## Results

Planned. Exact grids, event predicates and measured outcomes will be cataloged.
