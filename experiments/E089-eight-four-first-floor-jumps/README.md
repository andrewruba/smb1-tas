# E089 — Jump from the earliest lower-floor landing in 8-4

Parent record R000 enters the second room's raised pipe on frame 16184,
starts playable control in the fish room on 16354 and finishes on 17868
displayed frames. This experiment seeks entry by 16183, an earlier actual
fish-room start, and a full-run saving through the ending.

E088's [earlier floor movie](../E088-second-room-startup-force/candidates/early-full-speed-floor.fm2)
reaches X2043.5625/Y176 on frame 16012 at raw speed 40. Its earliest tested
takeoff over the following plant was 16015. The pinned FCEUX trace shows
Mario facing left while running right on 16012, with horizontal force 104
and A released. An immediate jump can keep left-facing while moving right.
In `OnGroundStateSub` a Right press changes facing, while `JumpSwimSub`
in this dry room leaves it alone. `X_Physics` and `ImposeFriction` can apply
a different fractional acceleration even at the same capped running speed.

The first jump may also land on the east part of the plant's pipe. Solid
pipe top Y176 supports Mario at Y144. An east-side touchdown beyond X2128
would provide a higher takeoff than the Y176 floor after the pipe. E088's
tested one-hop route lands on that lower floor at 16059 and reaches the
far floor at 16131. Test the actual contacts and only pursue new useful
landings or movement states.

## Fixed first-jump test

Replay E088's exact original-start movie through 16012, using the stock
NTSC PRG0 game. Jump with Right+B+A on 16013 or 16014, holding A for one
through 32 updates. On 16013, before a 16014 jump, test Right+B, Left+B
and B alone. On the remaining updates use Right+B through 16072. The
128 changed histories plus the direct and restored parent controls are
bounded by 23,812 native updates. The second controller and reset history
are inherited.

Score the first valid pipe-top contact (including its east side), the
first floor contact beyond the plant, X progress and raw speed. Preserve
positions, controller inputs and the nearby enemies before and after
contact. A positive native result requires a second fixed test through
the actual raised pipe and original-start FCEUX for final timing. Full
timing uses the displayed axe and verifies the ending.

```sh
python3 experiments/E089-eight-four-first-floor-jumps/search.py --check
python3 experiments/E089-eight-four-first-floor-jumps/search.py
```

Generated inputs, trial logs and unselected exports stay in ignored
`local/experiments/E089/`.

## Jump again from the east part of the plant pipe

The first batch completed all 128 changed histories. Ten reach the east
part of the plant pipe at full running speed on 16048–16051. The
[earliest retained landing](candidates/first-east-pipe-landing.fm2) is
X2133.5625/Y144 on 16048, still facing left and running right. A second
movie reaches the same pose facing right. The first ordinary floor
landing beyond the plant remains 16059 in this batch.

Test a second fresh jump on every update after each measured landing
through 16052, using one to 32 updates of A. During the hold, use either
Right+B+A or A alone. Use Right+B on all other updates through 16134.
Use four exact seed movies: the two facing directions on 16048, a
left-facing landing with a different fractional force on 16049, and
the late left-facing landing on 16051. This produces 768 changed
histories and at most 130,540 native updates across the four batches.

The first horizontal overlap at the decorative pipe can occur on
16099 at X2261.0625 before any collision correction. Compare actual
full-speed Y128 support against E044's 16103 and E088's 16104, and
compare the following floor against their 16131. Keep a substantially
different supported pose for a fixed raised-pipe test if it supplies
a new way to get into the pipe early.

```sh
for seed in left right later-left lip; do
  python3 experiments/E089-eight-four-first-floor-jumps/transfer.py "$seed"
done
```

### Use the last supported position on the decorative pipe

The second jump produces 26 full-speed decorative-pipe landings on 16099,
four frames ahead of E044. The [retained movie](candidates/early-decorative-pipe.fm2)
is X2261.0625/Y128 on 16099. At 16113 it is still grounded, with X2296.0625,
raw speed 40 and horizontal force 220. Another tested route reaches that
same position with force 248. The earliest following floor landing is still
16131. The earlier pipe contacts give Mario more time on the pipe to
prepare his next takeoff.

At 16113, both remainders are large enough for one grounded Left+B update
to change facing without reducing integer speed. A second Left+B update
now uses the doubled friction and predicts raw speed 38 and X2300.9375,
just before the left foot would lose the pipe at X2301. E081 tested a later
takeoff after Left+B and neutral from a different force state. Try this
full-speed preparation and the resulting fresh A on 16116 through the
actual raised-pipe transition.

Use the force-220 and force-248 movies through 16113. Use Left+B on 16114
and 16115. Jump on 16116 with Right+B+A and hold A for 26–32 updates.
Keep Right+B through 16163 except for the A hold. Attempt a fresh walljump
on 16164 with A alone, Right+B+A, Left+B+A or Left+Right+B+A. Hold A for
2, 3, 5 or 6 updates and start Right+B after one, two or three updates.
Use Left+Right on 16175–16179, Right+B on 16180–16182, either Down alone
or Right+Down+B on 16183, and Down alone on 16184–16185. Outside the
declared edits, keep the parent rows. Each batch has 672 changed entries
and at most 223,031 native updates. Score the actual raised-pipe entry and
first fish-room control through 16420.

```sh
python3 experiments/E089-eight-four-first-floor-jumps/late_pipe.py 220
python3 experiments/E089-eight-four-first-floor-jumps/late_pipe.py 248
```

Both later-takeoff batches reach the predicted last support on 16115,
but their tested returns do not enter the raised pipe. Taking off on
16115 instead uses only the first Left+B update. Both starting remainders
can retain raw speed 40 while turning Mario left. This keeps the full
horizontal line and permits a left-facing running jump. In the earlier
E081 setup the Left+B update lost 1/16 pixel. Its full-speed alternative
was facing right.

From the same two exact movies, use Left+B on 16114 and Right+B+A on
16115. Hold A for 29–32 updates. Test the same four walljump inputs and
two Down presses as above, with one to five updates before restarting
Right+B. The added waits can keep the feet west of the pipe until Mario
is high enough to move right. This adds 640 changed entries and a
213,207-update ceiling per movie. Compare the actual fish-room start
against 16354.

```sh
python3 experiments/E089-eight-four-first-floor-jumps/late_pipe.py 220 --takeoff 16115
python3 experiments/E089-eight-four-first-floor-jumps/late_pipe.py 248 --takeoff 16115
```

## Verified results

Pinned FCEUX reproduces the east plant-pipe landing on 16048 and the
decorative-pipe landing on 16099. This is the first frame with a foot
overlapping the decorative pipe on the full-speed line. Twenty-six changed histories get
that contact. The earliest subsequent floor landing is 16131, matching
the earlier routes in E044 and E088.

FCEUX confirms the [last-edge jump](candidates/last-edge-takeoff.fm2)
from X2300.9375/Y128 on 16115. Mario reaches X2303.4375/Y123 at full speed
on 16116, then loses speed at the raised pipe. This route reaches
X2431.875/Y64 on 16183, 4.125 pixels short of the mouth. The two later
takeoff batches produce no entry.

Of the 1,280 full-speed left-facing takeoffs on 16115, 134 enter the
raised pipe on 16185 and reach the fish room on 16355. The
[retained continuation](candidates/first-fish-room.fm2) is at
X2433.375/Y64 on 16183, 2.625 pixels short. Original-start FCEUX
independently verifies its 16185 entry and 16355 fish-room start, both
one frame after R000. The replay ends in that room. This experiment
verified a different route to the raised pipe, with the current record
still at 17,868 displayed frames.

The nine batches add 3,520 changed controller histories. Run
`python3 experiments/E089-eight-four-first-floor-jumps/catalog.py` to
rebuild [compact evidence](evidence.json) from the ignored local runs.

## Direct overflight bound

The pinned last-edge jump starts at X2300.9375/Y128 after 16115.
The dry running-jump recurrence reproduces the next 47 observed
vertical positions, speeds, forces, and fractions with the saved A
input. Holding A throughout is the highest unobstructed trajectory.
Granting raw speed 40 from the first update gives the following
collision limits under the verified small-player probes.

| Jump age | Highest trajectory Y | Farthest X | Relevant contact |
| --- | ---: | ---: | --- |
| 41 | 65.25 | 2403.4375 | Last descending Y64–68 foot band needs X2420 |
| 42 | 69.25 | 2405.9375 | Last update above the side-check surface needs X2419 |
| 48 | 93.25 | 2420.9375 | Earliest horizontal overlap with either probe |

A direct foothold on the raised pipe would need a Y128 takeoff
at X2317.5 or farther east, or a takeoff from Y103 or higher at
the recorded decorative-pipe edge. These are necessary geometric
conditions for this one unobstructed jump. The retained E089 movie
and [E129](../E129-eight-four-raised-side-clearance/README.md) use
the lower foothold and a second jump. The source-only check used
the existing E089 trace with SHA-256
`4177516394ac6398260e164dff1d219a869bef945992944e0c2493940fe0da11`.
