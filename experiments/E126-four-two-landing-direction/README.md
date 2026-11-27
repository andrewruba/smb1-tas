# E126 · Change direction on the last 4-2 clip landing

R000 is the parent record at 17,868 displayed frames. E122
enters the correct source pipe on 7161 and the World 8 pipe
on 7711. An earlier source entry could move the World 8
pipe onto the 7710 gate. Score actual playable 8-1 and the
calibrated displayed axe from power-on.

## Hypothesis and inputs

E122's [wider approach](../E122-four-two-facing-clip-exit/candidates/wider-approach.fm2)
is at X476.5625/Y122 on 6793 while being pushed right,
with camera 361. By 6796 it is grounded at X479.5625/Y128,
raw speed zero, moving and facing left. Its 6797 Left+Right
and 6798 neutral-direction jump use two more inward pushes.
It reaches X495.5/Y112 at raw 24 on 6814 and retains 133
integer camera pixels. The middle route reaches X1335.4375
on 7152, 1.1875 pixels short of E122's ordinary 7160 bound.

`ImpedePlayerMove` corrects the position and refreshes the
side timer only for an eligible speed sign. `ChkMoveDir`
can change moving direction while preserving facing during
air movement. A tiny positive speed on the landing update
could leave facing left and moving right, allowing doubled
air acceleration on the next update. The tradeoff is losing
an inward pixel and perhaps unfreezing the camera earlier.
Observe both quantities on the actual inputs.

Begin after 6793 from the exact E122 leading, phase-3 or
wider movie. Independently choose B-only, Left+B, Right+B
or Left+Right+B on 6794–6796. Compare these departures:

- Fresh A on 6797 with B alone, or with Right+B.
- Fresh A on 6797 with B alone and a B-only coast on 6798.
- Left+Right+B on 6797 and A+B on 6798, followed by Right+B,
  one B-only coast, or a second A update with Right+B.

End on 6819, with continuous Right+B filling the later rows.
Keep controller 2 and all movie commands. Each of three
batches has 384 configured histories plus the two parent
controls. The ceiling is 50,487 native frame advances. Record
the first deep floor, last held-camera update, and the first
running support. A competitive earlier support with sufficient
camera separation earns a defined continuation through source
pipe entry. Keep exhaustive output under `local/experiments/E126/`.

```sh
for seed in leading phase3 wider; do
  python3 experiments/E126-four-two-landing-direction/nudge.py "$seed" --check
  python3 experiments/E126-four-two-landing-direction/nudge.py "$seed"
done
```
