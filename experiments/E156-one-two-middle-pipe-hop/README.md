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

The batches contain 432 and 336 configured trials through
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

## Results

All 768 trials and both replay controls completed. They
represent 738 distinct changed movies. The trials record
426 active warps and 163 grounded westward supports. The
later batch's initial observation window began
on its branch frame and was rejected before any gameplay;
the corrected window began on the next update.

The [short turn](candidates/short-turn.fm2) uses Left+Right
on 3712 and Left+B+A on 3713. It loads the warp on 3723
and first heads left on the middle-pipe floor at
X2935.625/Y128 and raw −15 on 3736. Even moving west at
2.5 pixels per update after that would reach only X2880.625
on 3758, 19.6875 pixels east of the mouth's far limit.

The [two-update brake](candidates/running-brake.fm2) has no
turnaround jump. It loads the warp on 3722 and reaches
grounded X2940.8125/Y128 at raw −2 on 3723. An ordinary
recovery that gains two raw speed units every update and
keeps full speed across the gap still reaches only X2874.6875
on 3758, 13.75 pixels east of the required alignment.

Original-start FCEUX 2.8.0 matches all 41 shared full-RAM
samples of the hop and all 37 of the ground return. No
changed history meets the earlier mouth target under the
ordinary movement comparison. No Down continuation or
earlier 4-1 timing was measured. [Evidence](evidence.json)

```sh
cp experiments/E156-one-two-middle-pipe-hop/candidates/short-turn.fm2 local/experiments/E156/hop.fm2
cp experiments/E156-one-two-middle-pipe-hop/candidates/running-brake.fm2 local/experiments/E156/ground.fm2
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E156/hop.fm2 --out local/experiments/E156/verify-hop-repeat \
  --start 3705 --end 3745
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E156/ground.fm2 --out local/experiments/E156/verify-ground-repeat \
  --start 3709 --end 3745
```
