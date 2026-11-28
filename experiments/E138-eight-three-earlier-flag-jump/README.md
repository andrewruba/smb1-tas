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
