# E138 · Jump earlier from the lower 8-3 flag approach

R000 starts playable 8-4 on 15223 and finishes at 17,868
displayed frames. The immediately earlier playable boundary is
15202. E074 placed the corresponding castle timer gate near
14929, compared with R000's observed write on 14939. The
experiment scores first playable 8-4 and checks the actual
boundary in replay.

E074 tested jumps starting on 14483–14489. Its rising Y161
grab settled on the base and entered 8-4 one interval later.
Its Y158 grab tied R000. An earlier launch can approach the
shaft at a different height and on the descending half of the
jump. Test whether the attachment or the first forced Right
update reaches the castle sequence sooner. In the game code,
`HandleClimbing` attaches Mario, `FlagpoleRoutine` changes to
engine 5 as soon as Mario is at Y162 or the flag reaches Y170,
and `PlayerEndLevel` starts the star sequence if the forced
Right update clears the right collision bit. The order and
timing of these events are measured in the emulator.

Start from the pinned [E074 lower approach](../E074-eight-three-lower-flag-approach/candidates/lower-tie.fm2)
after frame 14456, at X3332.9375/Y176, grounded and running
at raw speed 40. Hold Right+B and begin A on each frame from
14457 through 14482. For each start, try every one-piece A
hold ending by 14492. Resume the unchanged movie from 14493.
This gives 611 changed schedules through 15255, with one
original-prefix control and one restored repeat. Controller 2
and the original power-on command are preserved.

Observe first attachment, engine 5, start of timer conversion,
the six-interval timer write, and playable 8-4. Replay any
earlier transition from the original start in pinned FCEUX
2.8.0. An earlier arrival earns a separately timed full replay.

```sh
python3 experiments/E138-eight-three-earlier-flag-jump/earlier.py
```

The harness writes trial traces and FM2s under ignored
`local/experiments/E138/`.

## Observations and replay

All 611 changed schedules completed and the original-prefix
control matched its restored repeat on all 799 frames. The
532 changed schedules that attached did so on 14489 with
clock 244 and heights from Y93 through Y160. Each reached
engine 5 on 14550. The slide can stop at a different height,
but these grabs still wait for the same flag movement.

507 schedules matched playable 8-4 on 15223. Another 25
reached it on 15244, and 79 missed the 15255 horizon. The
earliest star conversion in the changed set begins on 14668.
Its six-interval timer write on 14945 ties the E074 lower
approach and is 16 updates past the 14929 gate. None of the
79 missed approaches occupied X3412 or farther east at
Y165 or below on screen in the sampled 14487–14492 window.

The retained [Y142 grab](candidates/early-tie.fm2) presses A
on 14457–14472. Pinned FCEUX matches the native player state
at attachment and at the engine-5 change. It reaches playable
8-4 on 15223, executes the axe handler on 17867, and reaches
the ending on 18757. Its **17,868 displayed frames** tie R000.
The three PNGs around the axe differ from the R000 captures
only in 39 score pixels per frame in the HUD.

```sh
python3 scripts/measure_timing.py --limit 19000 \
  --movie experiments/E138-eight-three-earlier-flag-jump/candidates/early-tie.fm2 \
  --out local/experiments/E138/early-tie-fceux-repeat
```

[Compact evidence](evidence.json) pins the selected movie and
the ignored run artifacts. To start the timer within the
earlier interval on this route, a new approach would need
to change the forced castle sequence itself. E060 observed
that a rising Y166 grab can do this in 1-1. In 8-3 a normal
running jump from Y176 has a Y171 update before Y166. The
base limits that first update to X3410.9375. A second
2.5-pixel update is still 9/16 pixel short of the shaft.
A different support or contact sequence remains open.
