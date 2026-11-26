# E044 — Upstream paratroopa contact

**Defined, not run.** Four fixed histories test whether extending an existing
jump by one to three A frames produces a previously unobserved enemy contact
before the common branch used by E007 and E038. No timing gain is predicted as
an outcome, and no continuation search is authorized by this definition.

## Parent and bounds

Parent is immutable R000, `movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Branch after frame **16036**; run every history through **16420**. The only
editable bits are A on **16041–16043**. All other P1 bits, P2, reset commands,
headers, prefix and suffix remain byte-identical. Opposite directions are
preserved. `generate.py` reconstructs all four full movies in memory and checks
these restrictions without running an emulator.

At the branch Mario is X2103.5625/Y144, grounded, raw/cache speed40, force24,
facing2/moving1, collision255, side timer0, previous A/B0, Y fraction0 and
Y dummy168. World7/level3, mode1/task3/engine8, area type3, pointer101,
entrance1; camera1991. These are existing FCEUX trace observations.

| Entry | Changes | Meaning |
| --- | --- | --- |
| noop | None | Exact R000 control |
| hold-5 | Add A16041 | Extend original16037–16040 hold by one frame |
| hold-6 | Add A16041–16042 | Extend it by two frames |
| hold-7 | Add A16041–16043 | Extend it by three frames |

There are four explicit entries, three changed histories, and zero conditional
entries. Harness and observer automatic control/repeat executions are recorded
separately. No broad late-input grid, input search or recovery is included.

## Source facts and actual nearby enemies

R000 stomps Buzzy slot4 at16007 (ID2/state0→4) and jumping Koopa slot1 at16083
(ID14→0). Its first jumping Koopa, slot0, is missed: at16069 the recorded enemy
is X2193/Y170 while Mario is X2186.0625/Y174. The bounding boxes are close
horizontally but Mario is below the enemy's box. At16067 horizontal overlap has
not yet begun. The later pair cannot directly fix the raised-pipe wall:
at16168 slot2 is X2452/Y185, over33px ahead and far below Mario.

`PlayerEnemyCollision` checks alternating FrameCounter parity and actual boxes.
With an overlapping normal paratroopa and descending Mario, the source takes
`EnemyStomped`, demotes ID14 to0, and sets Mario's vertical speed to `$fc` (-4).
It does not reset Mario's vertical fraction or replace the current gravity
force, jump origin or minimum jump height. Thus a changed bounce is a different trajectory, not automatically a
higher or faster jump. Enemy collision bits and actual demotion must establish
the event; a Y-speed change alone is insufficient.

Pure source arithmetic for the original four-frame hold exactly reproduces
the existing vertical trace16037–16069. Extending the hold by one frame predicts
Y168 with downward speed4 on16069, six pixels higher, while capped motion can
preserve X. The small-Mario box would then be Y188–200, overlapping the actual
enemy's Y179–191 box; X boxes also overlap. Frame16069 has the same collision
parity as the measured16083 stomp. This supports a **plausible, unmeasured**
new contact. The two adjacent holds test that discrete contact window. They
must be checked for both a new slot0 demotion and any retained slot1 stomp;
the baseline already has the latter event. `predict.py` reproduces 165 existing
vertical fields, then reports source-only predictions for the three holds.

This earlier history precedes E007/E038's16070 branch. E007 varied the16077 and
16135 hops, while E018's wall work used selected approaches and later branches.
This coverage distinction does not establish that a continuation will succeed.

## Measured gates and scoring

Observe every frame through16420, including all2048 RAM bytes and all six enemy
slots. Compare native baseline/noop watches to the retained R000 traces where
fields correspond. Required early checks are accepted jump16037, actual
slot0 demotion/contact near16069, retained raw40/X before contact, and resulting
Y speed/fraction/dummy, collision bits, facing and moving direction.

Track all later enemy contacts, the first useful grounded state near the
X2272–2303/Y160 pipe, crossing its side, and passage over the following pit
X2304–2351. A low bounce could hit that pipe; the inherited A16077 and later
inputs are not a presumed repair. With unchanged capped X, pipe-top support
can yield Y128 ground during16099–16114, and post-gap floor support can begin
on16131, against baseline's actual16133 landing. These are conditional geometry
gates, not observed changed-input landings. Retain a real new affordable state even when
the inherited suffix fails, but do not automatically expand the experiment.

At the raised destination pipe record first X2419 contact, Y71-or-higher side
clearance at the actual collision, cached speed/force at grounding, accepted
fresh jump, and first valid Down entry. Exact target is world7/level3,
mode1/task3/engine8, area type3, pointer101, entrance12 and X page12. The primary
score is correct next-room control **before16354**, not an earlier stomp or
standalone X lead. Compare the existing16183/2435.9375 near miss only under
actual Down input and matching landing geometry.

A new measured bounce/height and an affordable downstream state can earn a
separately defined repair. No conditional trial or new record is approved here.
Any later full-run claim requires original-start pinned FCEUX verification and
the calibrated displayed-axe endpoint.

## Tools and controls

Use the unchanged bounded input harness. The local read-only observer extends
E028's worker with all six enemy slots, stomp counters, and per-frame full RAM;
the old worker alone lacks those data. It restores complete emulator states,
checks branch RAM/frame counter, repeats the complete baseline RAM sequence,
requires noop equality, and compares all terminal RAM against the harness.
No memory/register/ROM writes or partial-state construction are used.
The watched vertical fields include both gravity forces, jump origin page/Y,
minimum jump height, Y fraction/dummy and player state, so a falling stomp can
be distinguished from the baseline's fresh-jump gravity.
The driver requires 175 watched fields per snapshot and 55,440 comparisons
against existing physics/enemy observations, including the original branch.

After root reviews and commits the pinned definition and gives GO:

```sh
python3 experiments/E044-upstream-paratroopa/check_definition.py
python3 scripts/try_inputs.py --config experiments/E044-upstream-paratroopa/config.json --out local/experiments/E044/pilot-001 --timeout 180
python3 experiments/E044-upstream-paratroopa/observe.py --run local/experiments/E044/pilot-001 --out local/experiments/E044/observed-001
```

The observer records five histories (direct baseline plus four entries), each
with384 snapshots and watched rows: **1920 exported full snapshots**. An
additional baseline repeat is checked but not exported. Store trial dumps and
savestates locally; select compact evidence and movies only after actual results.
`definition.json` pins source, original input, existing evidence, toolchain,
shared tools and this local definition. Root owns Git and global catalog updates.
