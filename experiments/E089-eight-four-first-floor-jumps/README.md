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
