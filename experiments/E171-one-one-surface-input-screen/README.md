# E171 · Vary inputs across the entire 1-1 bonus exit

R000 returns to the 1-1 surface on 1048, starts playable 1-2 on 2486,
and finishes in 17,868 displayed frames. An earlier 1-2 needs the
six-interval timer by 1816 on the measured loading path. E167 still
reaches the castle probe a quarter pixel short of the earlier update.
Measure playable 1-2 and the calibrated displayed finish for any route
that earns a timing continuation.

## Different departure from the bonus pipe

E157 compared fixed hop and grounded runoff inputs, then enumerated
the final terrain contacts starting on 1069 from E090's first hop.
It matched X2669.0625 at raw 40 on 1086. The estimated ordinary
approach position for keeping the foot on the later flag base is
X2669.5625 at that same frame. E167's near-grab test starts much later.
Vary the entire pipe departure to look for a reachable first hop or
ground acceleration that supplies the earlier lead.

In the verified game, `CheckForJumping` takes the jump class from cached
speed. `X_Physics` doubles friction when facing and moving direction
differ, and `OnGroundStateSub` can change facing on the last supported
update. The handoff between the first hop, the pipe lip and the lower
floor determines whether early acceleration survives. Read the actual
movement and grounding for each selected history.

## Bounded emulator comparison

Replay the exact E090 original-start `faster-surface-start.fm2` through
1048, when Mario stands at X2616/Y144 with no horizontal speed. Use
the existing E104 native worker with this stock starting point. From
1049 through 1086 vary all 32 combinations of Left, Right, Down, B and
A, preserving simultaneous directions, the original commands and
controller 2. Each beam retains at most 288 states, reserves up to 108
each for grounded and airborne poses, and protects the unchanged E090
continuation. Compare a two-update and a five-update velocity weighting
for ranking. Maximum of 350,208 controller updates per beam, plus each
original start and replay control. The worker keeps emulator savestates
and reads game state; full-RAM grouping and the beam width are pruning
heuristics. The fixed-input harness cannot select children per frame.

Record the best generated and retained X on each layer, first raw 40,
grounding, and the terminal fraction and speed. A grounded running lead
beyond E090 or a new route that meets the X2669.5625 projection earns a
separately defined flag approach. Verify distinct useful histories from
power-on in pinned FCEUX. Keep trial output under ignored `local/experiments/E171/`.

```sh
python3 experiments/E171-one-one-surface-input-screen/screen.py --check
python3 experiments/E171-one-one-surface-input-screen/screen.py short
python3 experiments/E171-one-one-surface-input-screen/screen.py long
```

## Carry tied positions into the ending

Both screens complete 327,616 controller updates. They briefly reach
1/8 pixel ahead of E090, then tie X2669.0625 at 1086. Among the final
leaders at that X and raw speed 40, the same horizontal position is
reachable with different force and airborne or grounded states. Test
whether those differences matter at the flag even when X ties.

Take one actual controller history per Y, grounded state and stored
force from the tied final leaders, up to 16 histories. Use each with
the inherited E090 inputs from 1087 and with E167's selected early-stair
and flag inputs from 1087. These are at most 32 changed schedules to
2520 and two controls, for at most 51,096 native updates. Watch the
first playable 1-2 update, castle contact and six-interval timer write.
Replay a competitive endpoint and selected new movement from power-on.

```sh
python3 experiments/E171-one-one-surface-input-screen/carry.py --check
python3 experiments/E171-one-one-surface-input-screen/carry.py
```
