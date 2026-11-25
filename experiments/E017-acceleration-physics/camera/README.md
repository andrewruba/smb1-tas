# 4-2: preserve faster acceleration after the camera-offset clip

Two input-only acceleration techniques now survive a complete 4-2 wrong warp:

1. **A threshold-aware recovery hop:** briefly face left while integer speed
   remains at least 25, then jump right. The airborne facing mismatch preserves
   doubled acceleration. After the clip, full speed returns **six frames earlier**,
   gaining **2.4375 pixels** over the same parent. Combining E008's earlier clip
   state gives a **4.125-pixel** lead over its previously verified top route.
2. **Position-preserving force preparation:** release horizontal steering briefly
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

The 32 coast preparations all match X1303.875, Y64, camera1171 and speed40 at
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
its first40 field means the first speed40 *after that job's branch*, not an
absolute movement-time metric. Original-start detailed probes reuse E015's
`fast-continuation/probe.py`; no shared tool was changed.

## Plan and chronological observations


Arm of E017, plan commit `3444afa7b20fdb6ad0cfb2876a2565bf6733af3d`.
Budget: 8,000 explicit input entries, including controls and repeated horizons.
Only controller inputs change. Shared harness, ROM and prior evidence unchanged.

## Source-backed first hypothesis

`ImpedePlayerMove` sets the scroll-blocking side timer to16 only on a branch
that also clears integer X speed, while retaining the horizontal force fraction.
Thus simply avoiding that clear also loses the observed camera-offset source.
The recovery offers another lever: `X_Physics` doubles friction when facing
and movement directions differ. Airborne movement preserves facing, whereas
ordinary rightward grounded movement replaces it with Right.

E008's top route lands after the clip on6816 at speed24 facingLeft. Immediate
re-jumping would retain the walking cap24 because airborne speed below25 selects
that cap. The next grounded frame reaches25 but facesRight. Instead, once speed
is26 or more, a brief Left prep can set facingLeft while retaining speed at
least25; fresh Right+A then retains the run cap40 and doubled acceleration.
This costs braking initially and must be evaluated after the recovery and warp.
E008's grids changed clip entry/exit, not this later reacceleration hop.

## First family, defined before trials

Use each retained E008 seed: `top-route-seven-frame-local.fm2` and
`faster-contact-state.fm2`. Branch6814/end8000. For each, apply a prep starting
6817–6825 for1 or2 frames, choosing Left+B, Left+Right+B, or B-only, then a fresh
Right+B+A hop held1/2/4/8. Preserve all other source inputs. This is216 tuples
plus a no-op per seed: **434 entries**. The LR/neutral and early prep variants
also test the cap/facing hypothesis's failure cases.

Score complete correct8-1 readiness (R0007933), not X alone. Read-only replay of
these exact jobs through6843 records X, camera offset, speed/fraction, facing,
movement direction, state, friction and time first reaching40. Keep paired
position/offset/vertical states. Repair credible local leaders through the
middle route before interpreting later inherited-input failures.

## Recovery result and first continuation, defined before trials

The first434 entries confirm the threshold mechanism. On the verified top seed,
Left6818 spends152 fractional units without borrowing below integer speed25;
Right+A6819 preserves facingLeft and doubles friction to456 units. Full speed
returns6827 rather than6833: six frames earlier. At6843 X is557.25 instead of
554.8125 (+2.4375 pixels), with speed40 and groundY112. Combined with E008's
faster-contact state, Left6817/hop6818 reaches558.9375 (+4.125 pixels versus the
verified top seed), preserving camera-relative X132.9375.

The stronger local paths miss an inherited middle-platform jump at6953 after
walking off its earlier edge. This is a continuation failure, not loss of the
acceleration effect. The first continuation family preserves each selected
recovery prefix through6843, then translates the existing suffix6844–7180 by
0–4 frames earlier. Two retained parents ×five shifts +two no-ops =12 entries,
branch6843/end8000, full8-1 target. The later warp-zone inputs stay original;
retime them after a successful earlier wrong warp is observed.

Both one-frame-shifted middle continuations survive the platform sequence but
miss the wrong warp. The combined faster seed enters7164 atX1350.5625/camera1218,
loading the unwanted destination66. This is a late-brake/scroll-state issue:
its input-only recovery gain survives to the pipe instead of dying earlier.

Next bounded repair, defined before trials: on each retained shifted-middle
parent, branch7145/end8000, replace7146–7176 with B-only or neutral; insert
Left+B from a chosen7148–7154 start through the frame before LR+B7155–7159;
then Down+B7160–7166 held2. Require prep beforeLR beforeDown (all listed tuples
satisfy this). 7×5×7×2=490 per parent plus no-op: **982 entries**. This couples
braking and subpixel entry so camera remains1216 and saved integer scroll is0.
E008's previous brake family was on a different, un-repaired failed prefix.

The982 pipe repairs yield six correct8-1 entries, all7933. Four reach the correct
warp at7240, tying E008's best local route; two reach7241. The uncombined top
recovery seed reaches none in this grid. Retain the combined complete route:
Left brake7149, LR7159, Down7165. The improved recovery survives the middle but
its extra displacement is spent restoring the pipe's braking/scroll state.

## Coast-force phase before braking, defined before trials

Root's source audit identified a complementary mechanism: airborne neutral
steering skips `ImposeFriction`, while Right at maximum speed still updates the
fractional force although integer speed is capped. Thus coasting can select a
later fractional braking state without losing position. Here Mario is airborne,
facingLeft and at speed40 from7110 through7140. Doubling gives fractional
increment456 mod256=200;32 distinct coast lengths span its8-unit phase cycle.

Use `middle-repaired-fast.fm2`, branch7109/end8000. Clear horizontal bits for
0–31 consecutive frames starting7110, preserving A and B. Then set7146–7176
B-only and choose Left+B start7149–7153, LR+B7156–7159, Down+B7161–7165 held2.
32×5×4×5=3200 tuples, split into four800-tuple batches each with a no-op:
**3204 entries**. Retain the known no-coast completed route as an explicit member.
Observe exact X/Y/camera equality during coasting, resulting force, correct
warp and8-1 timing. This tests a physical state invariant, not arbitrary RAM edits.

Coast-force result: all32 preparations have identical X1303.875/Y64/camera1171
at7141, but their force values cover0–248 in steps of8. Eight tuples reach the
correct warp at7239, one frame earlier than E008's7240 and eight earlier than
R000. Canonical `c2-b7151-lr7158-d7164` removes steering7110–7111 only, preserving
A+B; it enters7164 atX1348.9375, camera1216, speed14, integer scroll0. The warp
mapping survives the whole entry. The inherited warp-zone inputs still give8-1
at7933, so this is a local improvement until the later continuation is retimed.

Next finite continuation, defined before trials: retained coast-eight-frame
movie, branch7238/end8000. Translate R000's warp-zone suffix by1–10 frames earlier,
starting at max(7239,7248−offset), through8000. Ten offsets plus no-op =11 entries.
Offsets above8 deliberately test early activation/landing failure; no input
before the real warp readiness is assumed to control Mario.


All warp-zone translations1–8 still reach8-1 at7933;9–10 fail. Thus the extra
local frame is measured but has not crossed the downstream rule.

## Last jump / brake ordering, defined before trials

The final pipe approach jumps7105 and holdsA through7127. Landing occurs7157;
LR on the next grounded frame can impose the24-speed cap, whereas airborneLR
above25 retains the40 cap. A shorter final jump may enable this cap and braking
earlier without changing horizontal motion before landing. Before a joint
repair, test A holds15–25 on the canonical coast movie, clearing A7105–7135
then placing the chosen fresh pulse7105. Preserve horizontal/B and the later
coast/brake inputs.11 holds plus no-op =12 entries, branch7104/end8000. Observe
landing height/time, speed cap, scroll and warp readiness; this is not a claim
that earlier landing itself saves time.

Jump diagnostic: holds18/19 land on the pipe at7153 (four frames earlier),
whereas the canonical23 lands7157. Holds15/16 miss the pipe and17 hits its side.
With unchanged brakes, hold18 overshoots by a fraction and loses the warp;
its earlier ground state is nevertheless a concrete opportunity for earlierLR.

Final coupled family, defined before trials: fix hold18 (the earliest successful
pipe-top landing), vary the same32 coast phases, Left brake7149–7153, LR7154–7157,
and Down7160–7164 held2. Branch7104/end8000 on the canonical coast movie; rebuild
changed masks from the pre-coast middle parent so each coast length is exact.
32×5×4×5=3200 tuples plus four batch no-ops =3204 entries. This brings the arm
to7859 entries, leaving141 for a final suffix continuation only. No further
broad input family is planned; retain whichever valid warp reaches earliest.

The coupled early-landing family gains another local frame: four tuples enter
7163 and reach correct warp7238, now two frames earlier than E008 and nine earlier
thanR000. Canonical hold18/coast5/brake7153/LR7157/Down7163 is retained separately.
The original later inputs still reach8-1 at7933.

Final continuation, defined before trials: canonical nine-frame movie,
branch7237/end8000; shift R000 warp-zone inputs1–12 frames earlier, beginning
max(7238,7248−offset). Twelve offsets plus no-op =13 entries. Final arm total
will be7872, below8000. This directly checks the actual downstream boundary;
the historical author's two-frame statement is not used as its calibration.
