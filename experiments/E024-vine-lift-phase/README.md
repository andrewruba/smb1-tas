# E024 — Wait for the lift before repeating the vine camera step

## Result

**Waiting for the lift fixes the third step and supports a longer chain.** The
selected original-start FCEUX replay has nine positive camera corrections:
**+2, then eight +1 steps**. Six new wait–land–jump cycles return Mario safely to
the vine; the following correction advances the camera once more but leaves
the lift beyond Mario's reach. All gameplay changes are controller inputs.

The earlier third-step failure was a lift-phase/return-trajectory problem, not
a repetition counter. Waiting292 frames before the second placement moves the
lift landing to8041 atY63. A fresh jump at8042 retains facing0; the vine contact
at8075 and correction8076 add another2 pixels. This separate
[third-step movie](candidates/third-step.fm2) is verified through8110. For a
longer chain, a short grounded Right approach restores normal facing before
the jump, allowing Mario to attach and wait on the vine again.

The [camera-chain movie](candidates/camera-chain.fm2) includes the two initial
corrections and these additional cycles. Times are consumed input frames.

| Cycle after the second correction | Neutral wait | Correction | Camera | Lift landing Y | Confirmed vine return |
| --- | ---: | ---: | ---: | ---: | ---: |
|1|220|8302|980|63|8355|
|2|219|8576|981|63|8627|
|3|220|8849|982|64|8901|
|4|221|9124|983|64|9173|
|5|219|9394|984|64|9446|
|6|222|9670|985|64|9719|
|7, failed recovery|1 in retained diagnostic|9722|986|none in288 waits|none|

The final limit is horizontal overlap. At camera985, FCEUX verifies the last
landing at9680 with Mario's left hitbox edge and the lift's right edge both at
screenX3 (world988). At camera986, Mario's left edge is screenX3/world989 and the
lift ends at screenX2/world988. At9746 his feet exactly reach the lift's top at
Y157, but the one-pixel horizontal gap prevents landing. All288 waits in this
round produce a positive correction and none reaches a valid lift landing.
Waiting changes lift height, so it cannot repair this horizontal gap. This is
a limit of direct recovery onto this lift, not proof that every other route is
impossible. The [last repeatable vine setup](candidates/last-repeatable-vine.fm2)
is retained at9719, camera985.

Camera951→986 is35 pixels total: **10 teleport-correction pixels and25 ordinary
movement pixels**. The new chain stage contributes7 correction pixels and no
ordinary camera movement. Each large placement still snaps back on its next
frame; no flag, axe, distant destination or next-level gain was reached. R000
remains17868 displayed frames; no record promotion or run-time saving is claimed.

## Coverage and verification

- Waiting:550 explicit entries (549 modified plus inherited noop),2 automatic
  controls. All549 waits preserve attachment and produce+1. Of these,285 catch
  the lift within the horizon. Some other post-release tails die and reload;
  no automatic vine entry or ending occurs in this family.
- Landing returns:1953 explicit entries,6 automatic controls. There are440
  stable normal-return entries and26 valid same-area immediate camera steps.
  Another58 large placements enter automatic climbing and are excluded.
- Chaining:2016 wait entries and10800 return entries,2 automatic controls.
  Six rounds confirm normal returns; round7 has no valid landing and stops
  the policy. This is a finite phase/grid policy, not an exhaustive input search.
- Two separate unchanged native movie observations have four automatic
  controls. Two pinned FCEUX2.8.0 NTSC/original-PPU replays from original reset
  match **2781 frames across156 common fields**, with instruction-level checks
  for fresh jumps, corrections, the last edge landing and the final miss.

[Wait evidence](evidence/wait-summary.json), [return evidence](evidence/returns-summary.json),
[chain evidence](evidence/chain-summary.json), and
[FCEUX verification](verification/summary.json) include hashes, bounds and scope.
`camera-chain.fm2` is verified through9777 and `third-step.fm2` through8110.
`chain-parent.fm2` through8080 and `last-repeatable-vine.fm2` through9719 are
prefix-identical to the verified chain; their separate inherited later suffixes
are not validated continuations. Full traces and raw per-trial data remain
local-only under `local/experiments/E024/`. The plans below preserve the bounds
committed before each trial stage.

## Question and starting evidence

What stops a third positive camera correction, and can waiting on the vine for
the lift's next pass make the return repeatable? R000 remains the baseline record
at17868 displayed frames. The immediate parent is E023's
`candidates/second-step-lift.fm2`, SHA256
`7fedceafb037e480d9cf5eca9852718223fcfadc7f130e7f135064c108cc298f`.
E023's third-step search began after the second correction at7738; it did not
retime that correction. Its unsuccessful bounded beam is not a repetition lockout.

Branch after7736 consumed frames: Mario X1017.0625/Y38, climbing, facing1,
speed0, climb-side timer0, saved horizontal scroll1, camera978. The descending
lift is slot3, ID39, X940/Y65, fractional remainder192. A neutral wait is expected
to preserve the attachment and saved scroll while the lift cycles. This must be
confirmed by emulator observations, not assumed from source alone.

Verified disassembly facts (`external/smb1-disassembly/src/prg.asm`): neutral
`ClimbingSub` clears the side timer and does not refresh saved horizontal scroll;
neutral climb physics stops vertical movement. `ScrollHandler` ignores the
ordinary relative position39 here. `MoveLiftPlatforms` adds240/256 pixels per
active frame and wraps the Y byte: a screen pass takes273/274 frames, while the
exact Y/fraction period is4096 active frames. A real fresh jump requires grounded
state. `PutPlayerOnVine` computes absolute placement from the screen's right page,
not from the previous large position. Source placement/scroll order still causes
the next-frame camera-left correction.

Potential later geometric constraint: this lift ends at world988, while small
Mario's left box edge is integerX+3. Camera-left clamping may eventually prevent
overlap beyond camera985. This is a hypothesis about direct lift recovery,
not a claim that all routes or camera tricks are impossible.

## Initial waiting family, committed before execution

Use the original ROM SHA256
`f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de`.
Branch7736, common end8408 (672 further frames). One inherited noop plus549
modified entries: wait neutrally for each integer0..548 frames inclusive, hold
Left+Right for one frame, then neutral through the common horizon. Exactly550
explicit entries and two automatic direct/restored controls. Opposite directions
are intentional; controller2 and original movie/reset prefix remain intact.

Observe attachment, height, facing, camera and saved scroll throughout each wait;
actual large placement and next-frame camera delta; lift identity, phase and
bounding box; first true grounded lift landing after correction; survival and
area/engine changes. Ordinary camera movement is measured separately. A useful
landing is not by itself a third camera step or level/run timing gain.

Reuse E023's unchanged experiment-local native observer: it supplies lift identity,
phase, collision boxes and jump/input fields absent from the shared bounded
harness. It changes controller inputs only and restores complete emulator states.
Selected mechanisms will be replayed from original start in pinned FCEUX2.8.0,
NTSC/original PPU, with read-only instruction hooks. No ROM or gameplay memory
writes. Native and FCEUX hashes and exact candidate prefixes must match.

```sh
python3 experiments/E024-vine-lift-phase/generate.py wait --out local/experiments/E024/wait.json
python3 experiments/E023-vine-camera-recovery/native/run.py --config local/experiments/E024/wait.json --movie experiments/E023-vine-camera-recovery/candidates/second-step-lift.fm2 --out local/experiments/E024/wait-001
```

Adaptive return families require a committed exact parent hash, branch, input
choices and horizon before execution. Initially reserve up to4096 explicit
return entries and up to8 recurrence rounds, with each round's deterministic
selection/action policy defined before trials. A heuristic search, if needed,
requires its own declared bounds and is counted separately. Retain selected
movies and compact evidence here; full traces and other bulk artifacts stay in
ignored `local/experiments/E024/`. No record promotion without full original-start
timing verification against R000 and the calibrated displayed finish event.

## Landing-phase return grid, committed before execution

The waiting family completed550 explicit entries with restoration controls.
Spot checks confirm stable neutral attachment and a one-pixel correction after
a full lift pass. Full-family auditing is recorded separately. Choose among
waits>=273 by closest first genuine lift-landing height to64,80,96, breaking
ties by earliest landing then trial ID. All selected states have camera979,
X979.0625, state0 and speed0. The selected local parents are:

| Target | `wait-001/candidates/` | Branch | Actual Y / lift Y | SHA256 |
| --- | --- | ---: | --- | --- |
|64|w292.fm2|8041|63 /95|49d19e70f8e56c468f10b34501b87f40c63b08947cd0a51b9b5768b3ef34c9b5|
|80|w306.fm2|8059|80 /112|edb8d2750cdf07ed775c1547ee548d1eec325251d64dbee7d0c7e7800a11c6f3|
|96|w319.fm2|8076|96 /128|b85a956dc7cba1c22af6bf3c0da82d461ca80c31774f1cc6693e00f28f1da4c2|

Each search ends160 frames after its branch. Apply R or RB for a lead of each
integer0..12 frames, then start A. Independently choose A hold8/16/24/32/40
frames and horizontal hold8/16/24/32/40 frames after the lead. Release each input
when its duration ends; remaining input is neutral. Exactly650 modified entries
plus one inherited noop per seed,1953 explicit entries and6 automatic controls.
These use1953 of the4096 reserved return entries. Observe every intermediate
frame, so a useful vine attachment before subsequent input is retained. Goal
setup: same area/engine, X1017, climbing/facing1, saved scroll1..3. Also track
actual jumps, lift catches, high footholds and any already-realized correction.
Do not score a normal attachment as a third step. A later trigger/wait requires
its own pinned parent and predeclared plan.

Generate with `generate.py return --branch FRAME --out CONFIG` and run the
unchanged E023 native driver with the corresponding parent above. Output names
are `return-64-001`, `return-80-001`, and `return-96-001` in local E024 evidence.

## Bounded lift-phase chaining policy, before execution

The return grids produce both direct large contacts and normal vine attachments.
For example, `return-64-001/candidates/l00-a16-r24-r.fm2` produces a third
correction at8076 (+2 pixels); it is retained as `candidates/third-step.fm2`,
SHA256 `d4a06bd867ca133334b9ba8e1bef39c3e80cbee4ae57c89fa74d0c5cd546ec9c`.
Its independent original-start replay is recorded in the verification evidence.

Start the recurrence instead from normal attachment at8080 in
`return-64-001/candidates/l09-a16-r32-rb.fm2` (also `candidates/chain-parent.fm2`),
SHA256 `7f7751122752bd406f89f8971afd6b662dd54d14b8086441b523dd019af70785`.
Mario is X1017/Y34, climbing/facing1, saved scroll1, camera979, side timer24.
This route has two corrections so far. Waiting must clear the side timer before
another LR pulse. No camera advance is assumed from a normal attachment.

Run at most8 sequential rounds, stopping at the first round without a confirmed
normal return. This is a new explicit finite policy, expanding the initial
return reserve: at most2304 wait entries and14400 return entries in this stage.
Each round evaluates neutral waits1..288, LR1, then up to96 neutral frames after
LR, stopping at the first real same-area lift landing. The wait must preserve
attachment, facing, height, saved scroll and camera; correction must be a real
positive step. Select three distinct landings nearest Y64,80,96, in that order,
breaking ties by earliest landing and wait number, requiring Y32..176.

From each selected full landing state, run600 returns: lead1..12, R/RB, A holds
8/16/24/32/40 and horizontal durations8/16/24/32/40 after the lead, neutral to a
160-frame horizon. Lead0 is omitted because it preserves facing0 and can make
another immediate large placement, whereas this policy seeks an attachment on
which Mario can wait. On first normal X1017/climbing/facing1/saved-scroll1..3
contact at Y>=32, test two neutral frames and require stable attachment, height,
camera and saved scroll, with cleared side timer. Reject intervening unexpected
large placements or area/engine exits. Rank confirmed returns by saved scroll
ascending (prefer one-pixel increments), earliest confirmation frame, distance
of Y from48, wait number, then controller-mask byte path. The winner becomes
the next round's complete state and original-start movie prefix.

All candidates use complete savestate restoration. A direct and restored
inherited-suffix baseline comparison covers the fixed initial branch plus
8*(288+1+96+162) frames. These two controls are separate from finite entry counts.
Keep compact per-entry wait/return outcomes, round selections, hashes, selected
movies and exact replayed input prefixes; bulk states remain local. If no landing
or return exists in a round, retain a representative failed continuation and
state precisely the tested bound. A later overlap limit is specific to this
lift-assisted method. The custom worker avoids logging hundreds of fields for
every branch and implements the declared state-dependent neutral confirmation,
which the fixed-input harness cannot do directly.
