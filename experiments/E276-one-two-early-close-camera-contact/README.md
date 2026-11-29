# E276 · Recover a camera-close 1-2 line from the earlier wall contact

R000 enters the correct World 4 pipe on 3766 and starts playable 4-1
on 3981. Under the measured phase, the earlier pipe deadline is 3758
and the preceding playable target is 3960. E191 verifies integer
separation 124 allows warp activation on the middle-pipe support.
E227 has an earlier wall contact and faster roof approach, with
separation near the running norm. E227 used fixed rebound schedules.
E099 used independent steering from different opening movies.

## Exact seed and bounded native search

Use E227’s tracked `faster-lower-roof.fm2` through 3571. Pin the
full original-start FCEUX observation and require the original branch
RAM to match at all 2,048 bytes. Mario is at X2677.25/Y54 with
camera X2563, raw speed zero, cache 1, force 164, facing right
and moving left, with wall timer 16. An earlier unrefreshed restart
could recover enough pace after keeping the player closer to the
camera. Grounded or airborne results must be distinguished in replay.

Reuse E099’s native worker with E100’s camera-close ranking, target
height 64, target separation 124, separation weight 2 and width
160. Allow all 16 independent combinations of A, B, Left and Right
on 3572–3602, keeping simultaneous directions. Continue each
finalist with Right+B through 3662. This is at most 79,360 modeled-by-
emulation advances during the search and 9,600 finalist tail
updates. Preserve the inherited path and compare all 91 original
post-branch updates after restoring the starting state. The retained
beam and its bucket limit make this a bounded heuristic search.

Track earlier positive Y64 support and the closest live running
roof arrival. Require Y64 supported at raw 40 on 3662 and either
integer separation at most 123 with X at least 2808.9375, or
separation 124 with X at least 2809.375, to warrant a separate
warp continuation. Replay at least one new representative in pinned
FCEUX if it produces a meaningfully different contact or camera state.
Only the intended World 4 entry and playable split count as time
progress. Keep commands, controller 2 and the complete original start.
Keep bulk observations under ignored `local/experiments/E276/`.

## Native result

The beam completes 63,008 controller advances and 9,600 finalist-tail
updates. The original prefix matches all 2,048 archived RAM bytes on
3571. The unchanged native replay matches the pinned E227 observations
for all 92 sampled frames, including the root. Restoring the native
root and playing the original controller rows again reproduces all 91
post-branch updates. The original path stays protected at every layer.

The earliest changed positive ground state ties the inherited landing
on 3585 at X2686.375/Y64, raw +2, camera X2563 and wall timer 15. There
are 160 live finalists at 3662, of which 143 are grounded at Y64 and
raw speed 40. Their narrowest integer separation is 125.

| Frame-3662 route | Mario X | Camera X | Integer separation | Height |
| --- | ---: | ---: | ---: | ---: |
| Inherited E227 | 2834.1875 | 2704 | 130 | 65, falling |
| Closest changed camera | 2801.75 | 2676 | 125 | 64, grounded |
| Fastest changed separation 127 | 2817.8125 | 2690 | 127 | 64, grounded |
| Pinned E191 comparison | 2808.9375 | 2684 | 124 | 64, grounded |

The closest changed camera narrows the E227 gap by five integer
pixels and remains 7.1875 pixels behind E191 with one more pixel of
separation. A separate changed route reaches farther east at separation
127, which places Mario beyond the middle-pipe support if the same
separation holds at camera X2816. No row passes the roof gate for a
World 4 pipe continuation.

The [selected width-125 movie](candidates/closest-camera-roof.fm2)
matches the archived 2 KiB root in original-start FCEUX. The replay
confirms the positive landing on 3585, then camera resumption on 3600
at X2689.25/Y64, camera X2564 and raw +5. It matches every native
endpoint field recorded on 3662, including X2801.75, camera X2676,
Y64 and raw speed 40. The camera stays narrower than E227's inherited
route. The change does not reach the earlier E191 roof target, so no
pipe or run timing continuation qualified. [Compact evidence](evidence.json)

## Reproduce

Run from the repository root with the archived E227 pinned trace and
fresh ignored E276 output paths. The observer adds the archive checks
and diagnostic rows to the unchanged E099 controller ranking.

```sh
python3 -B experiments/E276-one-two-early-close-camera-contact/beam.py check
python3 -B experiments/E276-one-two-early-close-camera-contact/beam.py run
python3 -B experiments/E276-one-two-early-close-camera-contact/beam.py export
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E276/selected.fm2 \
  --out local/experiments/E276/fceux-selected-001 --start 3571 --end 3662
python3 -B experiments/E276-one-two-early-close-camera-contact/beam.py report \
  | diff -u experiments/E276-one-two-early-close-camera-contact/evidence.json -
```
