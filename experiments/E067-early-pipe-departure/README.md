# E067 — Jump from the earlier high pipe in 8-4

Parent R000 finishes in 17,868 displayed axe frames. E066 reproduces a
grounded turn with the water destination ready by 16,511. The accompanying
water arrival is seven frames later than R000. This test changes the
outward route before the lower-floor landing on 16,449 that anchored
E039 and E066.

At R000 frame 16,427, Mario is grounded on the first decorative pipe at
X3268.25/Y96, speed40. Its floor support extends through the last measured
grounded frame16,436/X3290.75. R000 walks off the pipe, lands on lower floor,
and jumps from Y128. A direct running jump from the earlier Y96 support
can carry Mario toward the opposite side without first visiting that lower
floor. The ceiling is solid across the approach at metatile Y32. An ascending
small Mario head probe at Y+18 can contact it, setting vertical speed to1
and cutting the arc. The earlier cutoff could allow a different descent
past the Piranha and an earlier grounded turn. Exact clearance and recovery
remain predictions until replay. Source anchors are `CheckForJumping`,
`PlayerBGCollision` and the bound box adders in the verified local disassembly.

## Frozen approach test

Consume R000 through16,427. Try the fresh A press on16,429–16,437, separately
with and without Left+B on the preceding grounded update to prepare facing.
Hold A for12/16/20/24/28/32/36 updates. Use Right+B until the independently
chosen Left+B brake on16,486/88/90/92/94/96. Keep the respective A state
during the brake. Hold Left+B after the brake through16,552. The initial
screen tests756 changed input histories and includes one automatic baseline
and one restoration control. The ceiling is111,177 total native updates,
including the original prefix. Controller2 and the original reset are kept.

Record a candidate ceiling contact when vertical speed changes from negative
to1 at player Y14–29. Record normal-control survival past X3423 and the first
loaded leftward Y128 floor turn. A true ceiling collision requires the resolved
instruction path or matching tile/position evidence. Tile contact, camera
lead and a good floor state are diagnostic. A promising state must beat the
observed E066 floor-turn timing or offer a materially better X/left-speed
state. It can then earn a separately defined return through comparable water
control. The overall goal remains a calibrated original-start displayed finish
earlier than17,868.

```sh
python3 experiments/E067-early-pipe-departure/generate.py
python3 experiments/E067-early-pipe-departure/generate.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E067/generated/approach.json --check
python3 scripts/try_inputs_v3.py --config local/experiments/E067/generated/approach.json \
  --out local/experiments/E067/approach-001
```

## Native result and frozen independent replay

All 756 changed histories were evaluated. The ceiling-contact predicate fires
in 648 of them. None clears the outgoing pipe and reaches X3424 in normal
control within the defined first-pass window. The baseline clears it at
16,490. There are no changed grounded leftward turns with the water
destination loaded. The engine remained in normal control at the diagnostic
horizon, so these were obstruction results rather than observed deaths.

The [retained witness](candidates/ceiling-contact.fm2) samples the low ceiling
near X3335/Y29 on 16,454, changing vertical speed from negative to +1.
Replay that exact movie once from power-on in pinned FCEUX through16,515.
This changes zero controller rows and observes the outbound obstruction and
subsequent position; there is no later return family from this batch.

```sh
python3 scripts/measure_timing.py --limit 16515 \
  --movie experiments/E067-early-pipe-departure/candidates/ceiling-contact.fm2 \
  --out local/experiments/E067/fceux-ceiling-001
```
