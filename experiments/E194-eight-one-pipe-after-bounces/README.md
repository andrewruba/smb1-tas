# E194 · Reach the next 8-1 pipe after the delayed enemy bounces

R000 begins 8-1 on 7933 and 8-2 on 10979, then finishes at 17,868
displayed frames. E190's repaired earlier-warp route preserves the
same playable 8-1 start and gets past the recovered Koopa stomp.
Its [longer route](../E190-eight-one-late-koopa/candidates/longer-route.fm2)
misses the fresh A on 8894 while bouncing off the later Goomba. It
grounds at X2430/Y176 on 8909 and hits the pipe side on 8912.
R000 reaches running Y112 support on 8911 at X2442.9375.

## Starting state and hypothesis

Use the exact E190 movie through 8829 at X2235/Y123, raw horizontal
speed 39, facing left and moving right, with force 20. In the verified
game, `JumpSwimSub` skips horizontal friction on neutral dry airtime.
`X_Physics` doubles it with this opposite facing. A Right update in
the air should restore speed 40 without changing the initial jump.
The existing route stays at 39 through the two Goomba landings. It
bounces on 8876 and 8892 and falls after the second bounce into the
pipe approach. Changing the A release and restoring speed can move
those contacts or let Mario land farther west and launch a fresh
jump. Grounded takeoff and pipe support are measured in gameplay.

## Bounded controller comparison

Compare no acceleration input with one Right+B on 8830–8836 or
8877. Keep a single A hold from the original 8829 edge and first
release on 8837–8846. Omit the inherited 8894–8905 jump so the
landing can be measured after the bounces. All other controls through
8915 and the rest of the movie remain inherited. This is 90 distinct
changed histories before playback, with the automatic parent and its
restored control, at most 16,741 emulator updates.

Observe actual running speed, Goomba contacts and the first live
ground support after 8882, while west of the pipe face. A viable
grounded state earns a separately defined jump or other crossing
comparison. Replay selected new results from power-on in pinned
FCEUX. An earlier playable 8-2 requires calibrated full finish and
ending verification before any run-time claim.

```sh
python3 experiments/E194-eight-one-pipe-after-bounces/scout.py
python3 scripts/try_inputs_v2.py \
  --movie experiments/E190-eight-one-late-koopa/candidates/longer-route.fm2 \
  --config local/experiments/E194/scout.json --out local/experiments/E194/scout-001
```

Keep raw runs and generated configs under ignored `local/experiments/E194/`.

## Retimed crossing from the recovered running landing

All 90 changed scouts completed. A Right+B pulse on 8830 restores
raw 40 immediately. The 8844 release gets grounded at Y176 on 8896,
13 updates before the E190 predecessor. The first grounded X is
2402.5 with the earliest pulse, or 2399.5625 with the later pulse
on 8877. Both arrive at raw 40. One variant at X2398.3125 uses no
acceleration pulse and retains raw 39. Test these real launch poses.

Use the 8896 snapshots from `b8830-a8844`, `b8836-a8844`,
`b8877-a8844` and `b0-a8844`. Launch a fresh A on 8897–8900,
held for 10, 12, 14, 16, 20, 24, 28 or 32 updates. Compare
continuous Right+B through 8931 with A and B alone during the
hold and Right+B at other updates. Restore the inherited rows
on 8932. This is 64 changed histories per seed, one parent and
one restored comparison through 9160. Observe the first Y112
support and subsequent live running progress. R000 reaches Y112
support on 8911 and X3065.4375 on 9160. An observed live continuation
near baseline pace earns the actual 8-2 replay.

```sh
for seed in early middle late coast; do
  python3 experiments/E194-eight-one-pipe-after-bounces/cross.py "$seed" --check
  python3 experiments/E194-eight-one-pipe-after-bounces/cross.py "$seed"
done
```

## Verified crossing and continuation

The four crossing batches completed all 256 changed histories and
produced 164 pipe-top contacts. The [first running support](candidates/early-pipe-top.fm2)
reaches X2444.5625/Y112 at raw 40 on 8914, three updates after R000's
first support. The route dies on 8956. The [farthest live crossing](candidates/farthest-crossing.fm2)
lands on the pipe on 8921 and reaches X2594.75 at raw 4 on 9160,
470.6875 pixels behind R000. None meets the pace criterion for a
playable 8-2 timing replay.

Both movies were replayed from power-on in pinned FCEUX 2.8.0
through 9160. All 28 overlapping full RAM observations per movie
match the native harness. The [compact evidence](evidence.json)
pins their movies, checkpoints, and trace hashes.

```sh
for name in early-pipe-top farthest-crossing; do
  QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E194-eight-one-pipe-after-bounces/candidates/$name.fm2" \
    --out "local/experiments/E194/fceux-$name-001" --start 8894 --end 9160
done
python3 experiments/E194-eight-one-pipe-after-bounces/catalog.py \
  | diff -u experiments/E194-eight-one-pipe-after-bounces/evidence.json -
```
