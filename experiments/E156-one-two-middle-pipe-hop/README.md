# E156 · Use a short turnaround hop from the 1-2 middle pipe

R000 enters the World 4 pipe on 3766 and starts playable
4-1 on 3981. The measured loading phase makes 3758 the
conditional entry deadline for playable 4-1 on 3960. Any
earlier correct transition needs a full original-start replay
and an earlier displayed axe in pinned FCEUX 2.8.0.

E098's camera-close route lands on the middle pipe on 3705
at X2914.0625/Y128, raw 40 and camera 2790. That separation
allows camera 2816 at integer X2940 while Mario can still
stand on the pipe. Its grounded turnaround first reaches
raw −2 on 3723 and falls short of the World 4 mouth even
with optimistic acceleration. E097's short hops start with
more camera separation and have to travel farther east.

Try a fresh hop while braking on E098's camera-close route.
The verified `GetXPhy2` facing check doubles friction in
the air if facing differs from movement. On the ground,
`GetPlayerAnimSpeed` and `OnGroundStateSub` can change
that facing before the westward run builds speed. A short
jump after a simultaneous-direction preparation can preserve
the facing mismatch through the westward motion. The hop
still has to preserve enough eastward motion to load the
warp and return onto the middle pipe.

## Bounds and replay

Use the original-start E098 `grounded-return.fm2` through
3705 and `grounded-warp.fm2` through 3709. The latter is at
X2924.0625/Y128, raw 40 and camera 2800. Use Right+B up to
the preparation beginning on 3708–3716, or 3710–3716 for
the later seed. Prepare with one Right+B, one Left+B, one
or two Left+Right, Left+B then Left+Right, or Left+Right
then Left+B. Follow that with Left+B for the remainder of
the test. Add a fresh A to the first post-preparation update,
held one through six or eight updates, or omit A for a
grounded control. Preserve movie commands and controller 2.

The batches contain 432 and 336 changed histories through
3745, plus the automatic replay comparisons. Measure actual
warp control 4 at camera 2816 and the first leftward Y128
support. A full return has to reach integer X2852–2860 at
Y128 with effective Down. The stock measured launch from
X2932.6875/raw −23 on 3735 needs 31 additional updates,
making a matching 3727 stance a useful target. For a new
stance screen the remaining distance to X2860.9375 even
with immediate cap 40 before defining the final jump and
Down pulse. Retain useful earlier motion independently of
that optimistic test. Exhaustive observations stay ignored.

```sh
for seed in first later; do
  python3 experiments/E156-one-two-middle-pipe-hop/turn.py "$seed"
done
```
