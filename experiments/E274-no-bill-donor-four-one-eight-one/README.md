# E274 · Trace two no-Bill castle-walk skips from the pinned donor

E272's archived full playback verifies the stock PRG0 controller input
adaptation of [Destroyer3886's submission](https://tasvideos.org/10643S).
Its 8-3 ending uses a Bill. Use the same complete replay to isolate
how this movie handles 4-1 and 8-1, where earlier work measured very
different routes using left-edge screen placement or an underfloor
Beetle. Reuse the pinned E272 observations and load zero new movies.

## Fixed comparison

Identify the comparable playable 4-1 and 8-1 intervals and their next
levels in both E272 and R000. Pin the input and both original-start
trace hashes. In 4-1 retain the first abnormal actor conversion, the
first low contacts, the late gap entry, the final underfloor jump and
the forced movement that starts task 2. In 8-1 identify the exact
ordinary actor at the final bounce, the relevant low collision and
both forced updates after attachment. Extract their before/after
position, signed motion, actor state, collision bits, clock, task and
playable elapsed cost. Validate hypotheses against the verified
`EnemyToBGCollisionDet`, `EnemyStomped`, `HandleClimbing` and
`PlayerEndLevel` branches. Treat actor identities and frame events as
observed and any direct transfer or budget as source arithmetic.

Compare this to E043's 4-1 screen-placement donor and E068's 8-1
underfloor Beetle. A position or timing difference is useful if it
changes the setup or accepted grab directions for a future stock
warps experiment. A full elapsed gain requires a distinct controller
movie from the R000 category and the calibrated displayed finish.
This survey only retains compact evidence for the original transitions.
