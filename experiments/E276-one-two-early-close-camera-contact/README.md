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
