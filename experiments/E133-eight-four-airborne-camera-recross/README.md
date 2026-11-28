# E133 · Re-cross a camera pixel in the 8-4 turn hop

R000 enters the water pipe on 16549, starts playable water on
16719 and finishes in 17,868 displayed frames. Target actual
pipe entry by 16548 and verify the playable-water split.
Any improvement requires a complete original-start replay
through the displayed axe and ending in pinned FCEUX.

## Earlier-turn setup

E106 advances the camera by re-crossing X3455 on the ground.
Its earliest loaded running return from the lower floor is on
16536. The [E120 anchor](candidates/short-hop-anchor.fm2)
uses an earlier three-update jump. It is grounded on 16503
at X3448/Y128 and positive raw 20, facing both directions
with force 184 and camera 3336. It jumps on 16504, reaches
a turning peak at X3455.25, and grounds again on 16530
at X3443.6875/Y128 with raw −24. Its camera 3343 is two
integer pixels short of the water destination. Pinned FCEUX
confirms these checkpoint values in the unchanged movie.

In verified `JumpSwimSub` and `X_Physics`, the dry jump
retains facing 3. At the walk cap, either horizontal direction
adds or subtracts 416 force units, with raw magnitude limited
to 24. Neutral retains speed and force. `ScrollHandler`
can scroll again on a positive integer movement after Mario
has moved west across the same pixel. An airborne recross
may supply the missing camera progress while still allowing
the 16530 landing and early return.

## Finite input and camera screen

Keep the exact anchor through 16503 and A on 16504–16506.
On every update from 16504 to 16530 independently choose
Left, Right, or neither. Use the inherited B. The source
math compares exact sixteenth-pixel X, signed speed, force
and available camera progress. Since motion stays at least
80 pixels relative to the camera in this window, keeping
the maximum camera for identical movement states is
sufficient for the camera gate. Cap the score at 3345,
where the actual destination must be verified in replay.
Check the pinned parent arithmetic on all 27 updates.
No contact or destination parser is simulated in this
ordinary-motion screen. The limits are one million states
per update and 20 million transitions.

Rank floor states that reach camera 3345 by the optimistic
X on 16548, allowing two more leftward raw units each
update up to cap 40. The right edge of the mouth is
X3404.9375. Save up to 24 distinct leaders for native
controller replay through 16532. Score actual destination
2/0, floor pose and running state. A candidate within the
position bound earns a separately defined jump and Down
continuation. Preserve movie commands and controller 2.
Keep exhaustive data under ignored `local/experiments/E133/`.
