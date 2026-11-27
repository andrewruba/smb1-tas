# E124 · Recover from the earlier shallow 4-2 clip

R000 remains the parent record at 17,868 displayed frames. E122
enters the correct 4-2 source pipe on 7161 and the World 8 pipe
on 7711. An earlier source entry or a different useful camera
state could move the last pipe onto the 7710 timing gate.

## Shallow start and departure inputs

Reduce the original 6773 clip jump to an eight-update A hold
through 6780. The two exact inputs in `recover.py` originate
in the E122 shallow-contact scout. Their first wall floor is
6790 at Y128, camera 357, timer 16 and collision mask 254. The
force-24 start has X470.375 and the force-80 start has
X470.3125. The established E122 clip lands farther east on
6796 and later preserves at least 132 integer camera pixels.

The shallow wall occupies the right side sample at X+13/Y+24.
`JumpSwimSub` masks Right at the beginning of the jump. A
grounded Left or Left+Right before A may avoid clearing the
horizontal speed too soon or hold the double-friction facing
through the exit. Repeat the same 384 trials from each of the
two exact starting movies. Jump directly on 6791 or use
Left+B or Left+Right+B on 6791 and jump on 6792. Independently
choose the first three airborne directions. The direct launch
uses all directions, and the prepared launch uses neutral or
Left on its first update. Hold A for one through three
updates. Keep B held and use Right continuously after the
three test updates through 6819. Include direct and restored
parent controls. Keep command rows and controller 2 intact.

Measure upper floor, raw speed and integer camera separation.
Use the E122 ordinary source gate X1336.625 on 7152. With
maximum ordinary motion of 2.5 pixels per update, this needs
at least X564.125 on 6843. A lead at the target also needs
132 or more integer camera pixels for the ordinary pipe
approach. The arithmetic excludes new collision displacement.

```sh
for seed in 24 80; do
  python3 experiments/E124-four-two-shallow-clip-recovery/recover.py "$seed" --check
  python3 experiments/E124-four-two-shallow-clip-recovery/recover.py "$seed"
done
```

Pin the best separation witness in FCEUX from power-on and
compare the available full RAM snapshots. Exhaustive native
output and unselected replays stay in `local/experiments/E124/`.
