# 4-2: preserve faster acceleration after the camera-offset clip

Two input-only acceleration techniques now survive a complete 4-2 wrong warp:

1. **A threshold-aware recovery hop: ** briefly face left while integer speed
   remains at least 25, then jump right. The airborne facing mismatch preserves
   doubled acceleration. After the clip, full speed returns **six frames earlier**,
   gaining **2.4375 pixels** over the same parent. Combining E008's earlier clip
   state gives a **4.125-pixel** lead over its previously verified top route.
2. **Position-preserving force preparation: ** release horizontal steering briefly
   while already moving at maximum speed in the air. Position, height and camera
   remain identical, but the stored acceleration fraction changes. That improves
   the later pipe brake without spending the earlier movement gain. A shorter
   final jump then enables the grounded speed cap four frames sooner.

The combined best reaches the correct warp area at **7238**, **two frames earlier
than E008's best** and **nine earlier than R000**. Retiming the whole warp-zone
continuation nine frames earlier still reaches 8-1 at **7933**. This is measured
local progress, not a crossed frame rule or a new record.

| Route | Wrong-warp pipe | Warp area ready | Final warp pipe | 8-1 ready |
| --- | ---: | ---: | ---: | ---: |
| R000 | 7172 | 7247 | 7723 | 7933 |
| E008 best | 7165 | 7240 | 7723 | 7933 |
| E017 recovery hop, repaired | 7165 | 7240 | 7723 | 7933 |
| Add coast-force phase | 7164 | 7239 | 7723 | 7933 |
| Add earlier landing | 7163 | 7238 | 7723 | 7933 |
| Same prefix, retimed warp zone | 7163 | 7238 | 7714 | 7933 |

**7,872 explicit entries / 7,754 distinct exported movies / 17 harness runs.**
All configured no-op controls, restored-baseline checks and exact configuration
reproduction pass. Shared harness hashes are unchanged. Read-only observation
replays and original-start probes are separate from the trial count.

Retained local best: `candidates/coast-nine-frame-local.fm2`, SHA256
`6550aed18e37b3edd61326edebd36cd5212c7ce662443a80a0624e4690020695`.
The retimed suffix movie demonstrates the final-pipe timing; it is only section
validated here. Original-start native traces verify both complete transitions.
Pinned FCEUX independently confirms pipe entry 7163, warp readiness 7238,
8-1 readiness 7933, and full completion at the calibrated 17,868-frame
endpoint (axe 17,867; final ending 18,757). This remains a full-run tie.
The measurement and hashes are retained in `run-summary.json`;
[fceux-checkpoints.csv](fceux-checkpoints.csv) preserves decisive states.
Root independently archived section replays, the full-run measurement and visual
endpoint check in [camera-validation.json](../verification/camera-validation.json)
and [camera-checkpoints.csv](../verification/camera-checkpoints.csv). Their hashes
and the archive driver hash are pinned in the camera summary.

## Reuse and limitations

The recovery hop depends on **integer speed and its retained fraction**. A Left
prep at speed 25 can work when the fractional subtraction does not borrow below
25. Jumping too early instead locks the 24-speed airborne walking cap. The air
must also provide enough room for the hop; this is a reusable mechanism with
geometric constraints, not a universally faster input macro.

The 32 coast preparations all match X 1303.875, Y 64, camera 1171 and speed 40 at
7141, while their stored force spans 0–248 in steps of eight. See
[force-phases.csv](force-phases.csv). This demonstrates an input-controlled
hidden-state change with no preceding movement cost; it does not directly add
position or overwrite memory.

`catalog.py` reconstructs all 17 finite configs exactly and validates local
run/observer/probe hashes. [run-summary.json](run-summary.json) preserves source
commits, counts, controls, selected movies and toolchain hashes;
[screening.csv](screening.csv) catalogs each explicit entry;
[selected-checkpoints.csv](selected-checkpoints.csv) retains the decisive states.
Full dumps stay in ignored `local/experiments/E017/camera-*`.

Generators take `--out PATH`; `continue.py` also takes `--seed top|fast`, and
`coast.py` / `low_jump.py` take `--part 0..3`. Run their configs through unchanged
`scripts/try_inputs.py` with the seed named in each generator. The read-only
`observe.py --run RUN --out FRESH --end FRAME` replays exact source-job inputs;
its `first40` field means the first speed 40 *after that job's branch*, not an
absolute movement-time metric. Original-start detailed probes reuse E015's
`fast-continuation/probe.py`; no shared tool was changed.

## Plan and chronological observations


Arm of E017, plan commit `3444afa7b20fdb6ad0cfb2876a2565bf6733af3d`.
Budget: 8,000 explicit input entries, including controls and repeated horizons.
Only controller inputs change. Shared harness, ROM and prior evidence unchanged.

## Source-backed first hypothesis

`ImpedePlayerMove` sets the scroll-blocking side timer to 16 only on a branch
that also clears integer X speed, while retaining the horizontal force fraction.
Thus simply avoiding that clear also loses the observed camera-offset source.
The recovery offers another lever: `X_Physics` doubles friction when facing
and movement directions differ. Airborne movement preserves facing, whereas
ordinary rightward grounded movement replaces it with Right.

E008's top route lands after the clip on 6816 at speed 24 facing left. Immediate
re-jumping would retain the walking cap 24 because airborne speed below 25 selects
that cap. The next grounded frame reaches 25 but faces right. Instead, once speed
is 26 or more, a brief Left prep can set facing left while retaining speed at
least 25; fresh Right+A then retains the run cap 40 and doubled acceleration.
This costs braking initially and must be evaluated after the recovery and warp.
E008's grids changed clip entry/exit, not this later reacceleration hop.

## First family, defined before trials

Use each retained E008 seed: `top-route-seven-frame-local.fm2` and
`faster-contact-state.fm2`. Branch 6814/end 8000. For each, apply a prep starting
6817–6825 for 1 or 2 frames, choosing Left+B, Left+Right+B, or B-only, then a fresh
Right+B+A hop held 1/2/4/8. Preserve all other source inputs. This is 216 tuples
plus a no-op per seed: **434 entries**. The LR/neutral and early prep variants
also test the cap/facing hypothesis's failure cases.

Score complete correct 8-1 readiness (R000 7933), not X alone. Read-only replay of
these exact jobs through 6843 records X, camera offset, speed/fraction, facing,
movement direction, state, friction and time first reaching 40. Keep paired
position/offset/vertical states. Repair credible local leaders through the
middle route before interpreting later inherited-input failures.

## Recovery result and first continuation, defined before trials

The first 434 entries confirm the threshold mechanism. On the verified top seed,
Left 6818 spends 152 fractional units without borrowing below integer speed 25;
Right+A 6819 preserves facing left and doubles friction to 456 units. Full speed
returns 6827 rather than 6833: six frames earlier. At 6843 X is 557.25 instead of
554.8125 (+2.4375 pixels), with speed 40 and ground Y 112. Combined with E008's
faster-contact state, Left 6817/hop 6818 reaches 558.9375 (+4.125 pixels versus the
verified top seed), preserving camera-relative X 132.9375.

The stronger local paths miss an inherited middle-platform jump at 6953 after
walking off its earlier edge. This is a continuation failure, not loss of the
acceleration effect. The first continuation family preserves each selected
recovery prefix through 6843, then translates the existing suffix 6844–7180 by
0–4 frames earlier. Two retained parents × five shifts + two no-ops = 12 entries,
branch 6843/end 8000, full 8-1 target. The later warp-zone inputs stay original;
retime them after a successful earlier wrong warp is observed.

Both one-frame-shifted middle continuations survive the platform sequence but
miss the wrong warp. The combined faster seed enters 7164 at X 1350.5625/camera 1218,
loading the unwanted destination 66. This is a late-brake/scroll-state issue:
its input-only recovery gain survives to the pipe instead of dying earlier.

Next bounded repair, defined before trials: on each retained shifted-middle
parent, branch 7145/end 8000, replace 7146–7176 with B-only or neutral; insert
Left+B from a chosen 7148–7154 start through the frame before LR+B 7155–7159;
then Down+B 7160–7166 held 2. Require prep before LR before Down (all listed tuples
satisfy this). 7 × 5 × 7 × 2 = 490 per parent plus no-op: **982 entries**. This couples
braking and subpixel entry so camera remains 1216 and saved integer scroll is 0.
E008's previous brake family was on a different, un-repaired failed prefix.

The 982 pipe repairs yield six correct 8-1 entries, all 7933. Four reach the correct
warp at 7240, tying E008's best local route; two reach 7241. The uncombined top
recovery seed reaches none in this grid. Retain the combined complete route:
Left brake 7149, LR 7159, Down 7165. The improved recovery survives the middle but
its extra displacement is spent restoring the pipe's braking/scroll state.

## Coast-force phase before braking, defined before trials

Root's source audit identified a complementary mechanism: airborne neutral
steering skips `ImposeFriction`, while Right at maximum speed still updates the
fractional force although integer speed is capped. Thus coasting can select a
later fractional braking state without losing position. Here Mario is airborne,
facing left and at speed 40 from 7110 through 7140. Doubling gives fractional
increment 456 mod 256 = 200; 32 distinct coast lengths span its 8-unit phase cycle.

Use `middle-repaired-fast.fm2`, branch 7109/end 8000. Clear horizontal bits for
0–31 consecutive frames starting 7110, preserving A and B. Then set 7146–7176
B-only and choose Left+B start 7149–7153, LR+B 7156–7159, Down+B 7161–7165 held 2.
32 × 5 × 4 × 5 = 3200 tuples, split into four 800-tuple batches each with a no-op:
**3204 entries**. Retain the known no-coast completed route as an explicit member.
Observe exact X/Y/camera equality during coasting, resulting force, correct
warp and 8-1 timing. This tests a physical state invariant, not arbitrary RAM edits.

Coast-force result: all 32 preparations have identical X 1303.875/Y 64/camera 1171
at 7141, but their force values cover 0–248 in steps of 8. Eight tuples reach the
correct warp at 7239, one frame earlier than E008's 7240 and eight earlier than
R000. Canonical `c2-b7151-lr7158-d7164` removes steering 7110–7111 only, preserving
A+B; it enters 7164 at X 1348.9375, camera 1216, speed 14, integer scroll 0. The warp
mapping survives the whole entry. The inherited warp-zone inputs still give 8-1
at 7933, so this is a local improvement until the later continuation is retimed.

Next finite continuation, defined before trials: retained coast-eight-frame
movie, branch 7238/end 8000. Translate R000's warp-zone suffix by 1–10 frames earlier,
starting at max(7239,7248−offset), through 8000. Ten offsets plus no-op = 11 entries.
Offsets above 8 deliberately test early activation/landing failure; no input
before the real warp readiness is assumed to control Mario.


All warp-zone translations 1–8 still reach 8-1 at 7933; 9–10 fail. Thus the extra
local frame is measured but has not crossed the downstream rule.

## Last jump / brake ordering, defined before trials

The final pipe approach jumps 7105 and holds A through 7127. Landing occurs 7157;
LR on the next grounded frame can impose the 24-speed cap, whereas airborne LR
above 25 retains the 40 cap. A shorter final jump may enable this cap and braking
earlier without changing horizontal motion before landing. Before a joint
repair, test A holds 15–25 on the canonical coast movie, clearing A 7105–7135
then placing the chosen fresh pulse 7105. Preserve horizontal/B and the later
coast/brake inputs. 11 holds plus no-op = 12 entries, branch 7104/end 8000. Observe
landing height/time, speed cap, scroll and warp readiness; this is not a claim
that earlier landing itself saves time.

Jump diagnostic: holds 18/19 land on the pipe at 7153 (four frames earlier),
whereas the canonical 23 lands 7157. Holds 15/16 miss the pipe and 17 hits its side.
With unchanged brakes, hold 18 overshoots by a fraction and loses the warp;
its earlier ground state is nevertheless a concrete opportunity for earlier LR.

Final coupled family, defined before trials: fix hold 18 (the earliest successful
pipe-top landing), vary the same 32 coast phases, Left brake 7149–7153, LR 7154–7157,
and Down 7160–7164 held 2. Branch 7104/end 8000 on the canonical coast movie; rebuild
changed masks from the pre-coast middle parent so each coast length is exact.
32 × 5 × 4 × 5 = 3200 tuples plus four batch no-ops = 3204 entries. This brings the arm
to 7859 entries, leaving 141 for a final suffix continuation only. No further
broad input family is planned; retain whichever valid warp reaches earliest.

The coupled early-landing family gains another local frame: four tuples enter
7163 and reach correct warp 7238, now two frames earlier than E008 and nine earlier
than R000. Canonical hold 18/coast 5/brake 7153/LR 7157/Down 7163 is retained separately.
The original later inputs still reach 8-1 at 7933.

Final continuation, defined before trials: canonical nine-frame movie,
branch 7237/end 8000; shift R000 warp-zone inputs 1–12 frames earlier, beginning
max(7238,7248−offset). Twelve offsets plus no-op = 13 entries. Final arm total
will be 7872, below 8000. This directly checks the actual downstream boundary;
the historical author's two-frame statement is not used as its calibration.
