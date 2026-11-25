# Earlier enemy and cannon history

The useful result is an input-only change to the final enemy-slot arrangement at
nearly full Mario speed. It has **not** advanced the accepted lower Bill beyond
R000's frame 12225, and it is not a completed run improvement.

- `repaired-upstream-route.fm2` sends the final paratroopa to slot 3. A lower Bill
  temporarily occupies slot 1 on frame 12207 and rejects on 12208, blocking that
  slot during the paratroopa allocation. Mario is only 0.125 pixels behind R000
  at frame 12280. Slot 1 is free by 12223, but the premature shot reset the lower
  cooldown, which is still 12 after that frame.
- `upstream-slot3-lower-tie.fm2` keeps Goomba1 alive through that premature shot
  opportunity. The lower Bill flies right on 12225, matching R000; the upper Bill
  flies right on 12243, eight frames earlier than R000. The paratroopa remains in
  slot 3. Mario is 1.3125 pixels behind R000 at frame 12280.

Both complete input movies were independently replayed in pinned FCEUX from the
original movie start. They survive through frame 12300. See
[verification manifests](../verification/upstream-validation.json) and
[frame checkpoints](../verification/upstream-checkpoints.csv). These checks do
not certify a finished section or full run.

The arm used **4,713 explicit entries / 4,619 distinct movie hashes** across
13 harness batches, 19 read-only batch observations and seven narrow probes.
Counts include explicit no-ops and exclude each automatic baseline. All batches
were within the 6,000-entry allocation and the 1,000-entry per-batch limit.
The shared harness, ROM and emulator were unchanged. Opposite-direction inputs
were allowed. All timing here uses the harness's after-input frame convention.

The sections below preserve the bounds recorded before each batch. Final
reproduction details and the retained partial Buzzy-skip route follow them.

E016 plan committed before trials at `2f86eb7`. This arm owns this folder and
ignored `local/experiments/E016/upstream-*`. Only controller inputs change;
shared harness, ROM, emulator and prior experiment evidence remain unchanged.
Initial allocation: at most6,000 explicit entries, counted including controls.

## First family, defined before execution

New setup interval11541–11690, earlier than E010's11750 branch. In R000, A11550
held24 demotes Koopa0 on11553 (facing right), defeats the leftward Bill in slot2
on11559, and demotes Koopa1 on11585 (facing right). The defeated Bill stops atX1452
and clears11599; record3 then fires a second leftward Bill fromX1680 on11601/02.
The Koopas clear11638/11683. These facts come from the existing E010 baseline
probe; source `EnemyStomped`10623 and `ProcessCannons`5665 connect contact state,
slot occupancy and persistent cannon timers. `SetupCannon`3693 does not reset
reused timer records. E010 did not vary this earlier interval.

Branch11540, horizon11690. Remove original A11550–11573, then start its replacement
on11542–11553 and hold1–28 frames. Keep all other original buttons and later inputs.
This is12×28=336 tuples plus a no-op: **337 entries**. Score survival, horizontal
position/speed, changed Koopa/Bill history and cannon timers. Preserve useful
partial states and repair fresh landing jumps if the original suffix fails.

## First observation and repair grid

The337-entry grid contains full-speed changed histories. A11542 held25 skips
Koopa0 and the first Bill stomp; Mario still matches baseline X/Y at11599. The
old leftward Bill now clears11607 instead of11599, so record3's next Bill fires
11608 instead of11601. Its new collision kills Mario11637 under the old suffix.
The11549-held28 variant also shifts Koopa1 demotion to11589. Both complete movies
are retained before repairs. These are setup effects, not final-level gains.

Next bounded grid, defined before execution: two retained prefixes; first repair
jump starts11612/11615/11618/11621, held1/2/4/6/8; next starts11633–11641, held1/2/4/8.
Remove original A11612–11615 and11635–11636; preserve later A11648–11651. Apply RB
from11609–11690 while preserving A, explicitly replacing the old Left11634.
Branch11540, horizon12030. **2×4×5×9×4=1,440 tuples +2 no-ops =1,442 entries**, split
into two721-entry batches. This tests the altered Bill collision and retimed
fresh ground jumps, then checks whether the original later route remains viable.

## Fraction boundary repair, defined before execution

The first coupled repair reaches11820 at baseline X2100.5625/Y111/speed40, with
record1/3 timers12/1 versus baseline0/4. Retained `repaired-first-bill.fm2` has
SHA-256 `8a54a7e5d4a7feb134d228c2ef483ec01d1d8047675fa1a4158a995ec45d6d1e`.
It survives the shifted Bill but later gains0.125 pixels through an inherited
friction contact. At11913, R000X2332.9375 landsY176; changedX2333.0625 misses the
edge atY177. It falls and hits the next wall11916. This is an exact collision
boundary, not evidence that its changed cannon history is unusable.

Two finite repairs, both encoded relative to R000 and branching11540 through12280:
(1) pulse11885–11910 for1/2 frames, horizontal masksL/LB/LR/RB/neutral preservingA,
then RB recovery through11930:26×2×5=260 tuples +no-op=261.
(2) replace A11885 hold with0–8 frames, and11917 pulse with fresh11913–11920 held
16/18/20/22, keeping other inputs:9×8×4=288 tuples +no-op=289.
**550 additional entries.** Check repaired ground states, surviving final approach
and final all-slot Bill events; subsequent original-input failures remain repairable.

The1–2-frame pulses recovered only0.0625 pixels in the measured case:11913X2333.0
still misses the integer boundary. Before the next batch, widen just that exact
control: pulse11885–11894, length3–8, L/LB preservingA and RB recovery through11930.
**10×6×2=120 tuples +no-op=121 entries**, same branch11540/horizon12280.

The3-frame Left pulse restores11913 ground atX2332.8125, only0.125 pixels behind
R000. A subsequent tall-pipe stall exposed a repair confound: RB recovery through
11930 had overwritten the original Left11914 ground turn. The next brake then
ended11961 at speed37 instead of34. Before testing, define the correction: repeat
the120 fine-pulse tuples, but stop RB recovery after11913 and preserve every
original input from11914 onward. **121 additional entries**, same branch/horizon.
This is a correction to the experiment-specific continuation, not a harness edit.

## Compose other initial histories and preserve Goomba1

The restored-turn grid produced a viable full-speed final approach:
`repaired-upstream-route.fm2` (`56aa11ee2231c196afb22fb7cb754134f7e43c257082444b5ec7247c14ff3f01`)
is0.125 pixels behind R000 at12280. Its inherited record1/3 timers are4/6 at12030
and0/2 at12105. A transient lower Bill occupies slot1 on12207, rejects12208 for
proximity, and sends the final paratroopa to slot3. Slot1 is free on12223, but the
premature shot reset the lower cooldown to14. No accepted final Bill yet.

Next finite composition, defined before execution: select all66 original-family
movies that exactly match X1548.0625 with engine8 on11599 in the completed read-only
checkpoints. Preserve their inputs through11580; apply the repaired continuation
from11581 onward. Use either recovered fraction pulse at11889 or11890 (three Left
frames, RB until11913), and A12145 hold4/8/9/12. This is66×2×4=528 tuples +no-op:
**529 entries**, branch11540/horizon12280. The hold variants test keeping Goomba1
alive through the premature lower sample, while the initial prefixes retain
other Koopa/Bill histories rather than assuming the first repaired seed is unique.

## Earlier Buzzy Beetle occupancy, defined before execution

The66-prefix composition found accepted lower rightward flight12225 with the
paratroopa in slot3 by holding A12145 for9 frames, preventing the premature12207
reset. Upper right flight is12243. This is a setup tie, not an improvement.

A different upstream source control remains untested: baseline A11727 held5
stomps Buzzy0 on11743, leaving a stationary shell atX1904 until11816. Avoiding or
retiming that stomp can keep it walking left and free slot0 earlier, changing
cannon sampling before later table reuse. This initial jump also precedes E010's
11750 branch. `HandleStompedShellE`10683 sets the shell state; ordinary movement
and `OffscreenBoundsCheck`10167 determine its later lifetime.

Two prefixes (R000 and the repaired upstream route); replace A11727–11731 with
start11722–11731, hold1–24; keep all other existing inputs. Branch11540/horizon12280
so each earlier prefix is replayed as input edits. **2×10×24=480 tuples +no-op=481
entries.** Observe changed shell/contact history and repair surviving partial
routes rather than treating an inherited later jump as mandatory.

## Repair the Buzzy skip, defined before execution

The initial family can skip Buzzy0: base A11728 held2 lands11750 atX1925.5625,
full speed40. The unchanged suffix dies11751 on Buzzy1. This is a fresh-jump
repair opportunity, not a required slowdown. Probe
`local/experiments/E016/upstream-buzzy-probe-001/trace.csv` verifies the landing
and absence of the first stomp. Select first jumps (11728,2), (11728,3),
(11729,2), for each of R000 and the repaired upstream prefix. Remove the old
A11763–11768; add a new second jump11750–11753 held1–16. Preserve the existing
11777 hop and all later inputs. **2×3×4×16=384 tuples +no-op=385 entries**,
branch11540/horizon12280. Observe both Buzzy histories, survival and cannon state;
retain any changed-history partial route for later repair.

The384 repaired tuples still hit Buzzy1 on11751/53: a fresh jump starts too close
to it and the first rising frame is insufficient. Before finalizing, one bounded
lateral-spacing repair: retain A11728h2, apply L/LR at11743/11745/11747 for3/5/7
frames, use RB recovery through11761, and replace old11763 hop with fresh
11751–11753 held4/8/12/16. Both initial prefixes are retained. **2×3×3×2×3×4=432
tuples +no-op=433 entries**, branch11540/horizon12280. This allows a small speed
tradeoff to preserve an earlier shell-free history; later original jumps remain
repairable if the new collision geometry actually survives.

All432 spacing tuples still collide11751/53. The short air pulses do not remove
enough X to give the fresh jump two rising frames. One last source-guided spacing
range is defined before execution: L at11730/11734/11738, length10/14/18, then RB
until11761; fresh second A11751–11753 held4/8/12/16. Same A11728h2, two prefixes,
old11763 hop removed. **2×3×3×3×4=216 tuples +no-op=217 entries**. This explicitly
tests a several-pixel sacrifice; a surviving history will be cataloged even if
its later original suffix needs rebuilding. No other Buzzy widening is planned.

The stronger repair skips both Buzzies. The selected11738 Left14 / secondA11752
held16 reaches a new top-of-cannon landing11781; oldA11777 has already been held,
so Mario never gets a fresh jump and coasts to a stop. Preserve both complete
seed movies, then one final finite continuation: RB11752–11842 preservingA,
remove originalA11777–11798, replace with11780–11785 held12/14/16/18/20/22/24/26.
**2×6×8=96 tuples +no-op=97 entries**, branch11540/horizon12280. This tests the
new fresh landing and avoids the now-unnecessary Left11762.

## Final Buzzy-skip result

The first 481-entry grid and two smaller repairs did not produce a final-cannon
route. The stronger spacing repair did skip both Buzzies. Its fresh second jump
lands on top of a cannon at frame 11781, so the original 11777 jump was too early.
The final 97-entry continuation repaired that jump and freed slot 0 at 11807,
nine frames before the baseline shell clears at 11816. At frame 11820 Mario is
X2091.9375, 8.625 pixels behind R000. With the R000 earlier history, inherited
record1/3 timers are 14/2; with the earlier Bill-skip history, they are 12/14.

Both `buzzy-continuation-*.fm2` retain the full changed prefix. Neither reaches the
final cannon under its inherited later suffix. The base variant remains alive
but stalls around the later gap at X2321.8125 by frame 12280. The upstream variant
stalls earlier. This is a reproducible new occupancy control, not a faster route.
No further widening was run after this bounded continuation.

## Reproduction and evidence

`audit.py` regenerates all 13 trial configurations in memory and checks that each
exactly matches its recorded configuration. It verifies the unchanged shared
harness/ROM/emulator hashes, no-op RAM restoration, observer output/source-job
hashes, narrow-probe trace hashes, and provenance of every retained movie. The
read-only Lua observer also checks a repeated baseline's RAM, events and
checkpoints before reporting completion. Retained movie hashes and the complete
run/observer/probe manifests are in [run-summary.json](run-summary.json).

From the repository root, generators accept `--out <new-config.json>`. Run a
configuration with:

```sh
python3 scripts/try_inputs.py --config <new-config.json> --out <new-run-folder> --timeout 240
python3 experiments/E016-bill-synchronization/upstream/observe.py --run <new-run-folder> --out <new-history-folder>
python3 experiments/E014-slot-release/observe.py --run <new-run-folder> --out <new-cannon-folder>
python3 experiments/E016-bill-synchronization/upstream/audit.py
```

Earlier generators depend on the retained movies named in their source. The
composition generator also reads the completed first-family checkpoints and
candidate movies. Preserve or regenerate that first batch before composing.
Raw ignored outputs are under `local/experiments/E016/upstream-*`; the tracked
screening tables and manifest keep the bounded negative results reviewable.

| Batch suffix | Generator and arguments | Entries |
|---|---|---:|
| bill-001 | `generate.py` | 337 |
| repair-001 | `repair.py --part 0` | 721 |
| repair-002 | `repair.py --part 1` | 721 |
| fraction-001 | `fraction_repair.py --family fraction` | 261 |
| hold-001 | `fraction_repair.py --family hold` | 289 |
| fraction-fine-001 | `fraction_fine.py` | 121 |
| turn-001 | `restore_turn.py` | 121 |
| compose-001 | `compose.py` | 529 |
| buzzy-001 | `buzzy.py` | 481 |
| buzzy-repair-001 | `buzzy_repair.py` | 385 |
| buzzy-space-001 | `buzzy_space.py` | 433 |
| buzzy-strong-001 | `buzzy_space_strong.py` | 217 |
| buzzy-continue-001 | `buzzy_continue.py` | 97 |

Source anchors in the byte-verified `external/smb1-disassembly/src/prg.asm`:
`SetupCannon` (3693–3709) reuses six records without resetting timers;
`ProcessCannons` (5665–5691) samples only free enemy slots 2, 1 and 0;
`Chk_BB` (5710–5720) clears a rejected Bill without resampling that slot;
`BulletBillHandler` (5731–5751) chooses direction and forces ±0x18 speed;
`EnemyStomped` (10623 onward) and `HandleStompedShellE` (10683) change enemy
movement and lifetime. Thus the observed timer/slot changes follow from input
history, not RAM edits. Earlier normal rightward Bills move at 1.5 pixels/frame
and cannot catch Mario running at 2.5; inherited speed is not an alternate route
to faster synchronization.

The remaining concrete target is a coupled prefix that preserves the useful
slot availability while avoiding the premature lower-cooldown reset. None of
these bounded families achieves an accepted lower Bill before frame 12225.
