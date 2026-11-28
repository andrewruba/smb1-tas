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

Keep separate score classes for routes that reach integer
X3457 and those that remain west of it. At most twelve
histories per class earn native playback.

```sh
python3 experiments/E133-eight-four-airborne-camera-recross/screen.py
python3 experiments/E133-eight-four-airborne-camera-recross/screen.py --replay
```

## Verified result

The source model matches the 27 pinned anchor updates and
evaluates 661,026 directional transitions. It retains 40,314
floor states predicted to reach camera 3345, including 1,039
that never reach integer X3457. The best optimistic position
is X3408.9375 on 16548, four pixels east of the mouth.
No modeled state passes the timing bound.

All 24 selected controller movies load the true destination
2/0 and land on 16530 at their predicted X, raw speed, and
stored force. The [closest loaded floor](candidates/closest-loaded-floor.fm2)
loads water on 16517 and grounds at X3448.3125/Y128 with
raw speed −20. The automatic parent and restoration checks pass.

The [airborne recross](candidates/airborne-recross.fm2)
moves from X3455.9375 to X3456 on both 16516 and 16518,
without any ground contact between them. The two crossings
advance the camera from 3343 to 3345 and load water on
16518. The maximum X in this turn is 3456. On 16530 it is
grounded at X3448.5625 with raw speed −19. Its optimistic
deadline X is 3409.8125, 4.875 pixels outside the mouth.

Pinned FCEUX 2.8.0 verifies both movies from power-on
through 16532. All 58 overlapping full internal RAM
observations match native playback. The new camera interaction
does not earn an actual pipe or full-run timing trial.
See the [compact evidence](evidence.json).

```sh
mkdir -p local/experiments/E133
cp experiments/E133-eight-four-airborne-camera-recross/candidates/closest-loaded-floor.fm2 local/experiments/E133/near.fm2
cp experiments/E133-eight-four-airborne-camera-recross/candidates/airborne-recross.fm2 local/experiments/E133/recross.fm2
for name in near recross; do
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "local/experiments/E133/$name.fm2" \
    --out "local/experiments/E133/fceux-$name-001" --start 16503 --end 16532
done
python3 experiments/E133-eight-four-airborne-camera-recross/catalog.py
```
