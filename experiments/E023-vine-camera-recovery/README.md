# E023 — Recover the lift and repeat the vine camera step

## Result

**Changing the approach makes the camera step repeat.** Pinned FCEUX verifies
two positive vine-placement steps in one original-start route: **+2 pixels,
then +1 pixel**. The next bounded continuation finds no third positive step.
This is a retained mechanism/setup result, with no level or full-run timing gain.

The original failure is a missed descending lift. At 7513, Mario lands at Y80 on
the lift at Y112 and jumps from it at 7524. By the later snap-back at 7581, the lift
has descended to Y176. The repeated A press at 7604 occurs while Mario is falling
and cannot start a jump. At 7618 his feet are almost at lift height, but his left
bounding-box edge is already 6 pixels beyond the lift's right edge. FCEUX's
platform and jump hooks verify that causal sequence.

The repaired route clears the climb-side timer immediately, moving the first
camera correction to 7559, **22 frames earlier**. Delaying horizontal departure
keeps Mario over the lift: he lands at 7590, jumps at 7595, and reaches the raised
block at 7629. A further jump/reversal rebuilds the roof/vine approach with a
positive saved scroll value, enabling another facing 0 placement and camera step.

| Route / selected movie | Second placement and correction | State after correction |
| --- | --- | --- |
| [Faster return](candidates/second-step-fast.fm2) |7692: X2954, camera 977; 7693: camera 978|X978/Y48, falling |
| [Return onto the lift](candidates/second-step-lift.fm2) |7737: X2954, camera 978; 7738: camera 979|X979.0625/Y35, grounded on lift at Y67 |

The second route's total camera change 951→979 is **28 pixels: 3 from the two
teleport corrections and 25 from ordinary movement**. The first route reaches 978
with the same 3 teleport pixels plus 24 ordinary pixels. These totals do not mean
that teleportation moved the camera by 27 or 28 pixels. Every large placement
still corrects to camera-left on its next frame; distant scenery is not reached.

The subsequent search starts from the grounded 7738 state and evaluates up to
384 further frames. It completes 192 layers/268688 action expansions without a
third positive step, so the planned recurrence stops after one of at most three
rounds. The [retained continuation](candidates/repeat-continuation.fm2) is also
verified from original start through 8122. Its camera stays 979 after the second
step. This heuristic negative result is not proof that no other timing, approach,
or phase choice can repeat again.

Contact heights Y33–48 all preserve the first two-pixel correction in the tested
height family. Down did not lower Mario below Y48 at this attachment. The tested higher
setups landed later on the descending lift;
the earliest Y48 setup is the only tested recovery family to reach the high
foothold (11 entries). No tested height crosses the Y<32 automatic-climb trigger.

## Coverage and retained evidence

- **3611 explicit grid entries**, including inherited noops; 10 additional
  automatic direct/restored controls. [Native catalog](evidence/native-summary.json).
- **377648 beam action expansions**: 43696 fast return, 65264 slower return,
  268688 continuation; 6 automatic controls. These are not complete grid trials.
  [Beam catalog](recovery/evidence/summary.json).
- Three unchanged native movie observations, each with its own two automatic
  controls, are separate from search counts. Five original-start FCEUX replays
  match 1074 overlapping native frames across 156 common fields and verify the
  decisive instruction ordering. [Verification](verification/README.md).

Selected movies are verified only through their recorded section horizons;
later inherited suffixes are not validated full-run continuations. No flag/axe
contact or next-level timing gain is claimed. R000 remains 17868 displayed frames.
`early-camera-step.fm2` is a native-screened setup parent; its prefix through7559
is reproduced by the later FCEUX-verified routes, but its separate neutral suffix
does not have its own full FCEUX replay. The verification table names each movie
and comparison horizon explicitly.
Shared harness, original record, ROM and emulators are unchanged. All changed
gameplay is controller input; the observers only read state. The plans below
were committed before their respective searches and retain their original scope.

## Question and prior evidence

Why did E022 stop after its two-pixel camera step, and can a changed approach
or vine-contact height allow repeated camera advances using controller inputs?
Parent record R000 remains the 17868-frame displayed-axe benchmark. Immediate
research parent is E022 `candidates/camera-step.fm2`, SHA256
`848b6eb01c9b82a91be6a8d3ddd270cd445fca915f21484b99b0d9d61ce94e98`.
All interventions are controller inputs. Observers read state; experiments
restore complete emulator savestates, preserving original movie prefixes,
reset commands, controller2 and both opposite-direction pairs.

Existing E022 FCEUX evidence reveals a concrete recovery dependency. At7513
Mario lands atY80 on a descending lift in slot3 (ID$27), worldX940, Y112.
He rides it until the jump at7524. At the next correction7581, this lift is
already atY176. The inherited recovery leaves its horizontal span before Mario
falls far enough to land; the fixed A pulse therefore occurs in midair.
The block-buffer contents at7499 and7581 are identical. This indicates a lift-
phase and approach problem, not disappearance of terrain or a repeat lockout.
New instruction observations will verify the decisive platform collision.

Source facts in the byte-identical `external/smb1-disassembly/src/prg.asm`:
`ProcLPlatCollisions`/`SetCollisionFlag` sets grounded state on descending
top contact (10964–11007); `PositionPlayerOnVPlat` sets Mario to platformY−32
and clears vertical speed (11042–11058). `CheckForJumping` needs a fresh A edge
and grounded state (4910–4933). Airborne Right does not change facing
(4781–4789), so E022's facing0 also persists until a suitable grounded/climbing
interaction. Climbing with no lateral input immediately clears the side timer
(4851–4852). At7556 the parent already has ordinary attachment, facing1,
X1017/Y48 and saved scroll2; it need not wait until7580 to switch sides.
ContactY<32 starts automatic cloud-area climbing (11417–11424).

Hypothesis: clear the side timer and change contact height earlier, while the
descending lift is still high; or delay horizontal departure after the existing
camera step to catch that lift and use a fresh jump to rebuild vine attachment.
Success requires a second positive camera step at a real large placement and
its correction, then a playable repeatable setup. Ordinary camera movement is
measured separately. A flag/axe or next-level claim requires the actual game
state, not merely distant X. Frame-rule deficit is unknown; no run saving is
assumed and no promotion without full original-start pinned FCEUX timing.

## Exact initial families, before trials

Both use the same parent movie and original ROM SHA256
`f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de`.

**Height/early switch:** branch7556, end7716. One inherited noop plus174 entries:
wait neutrally for0/8/24 frames; then choose one of29 vertical preparations
(neutral1, Up1..16, Down1..12 frames); then LR or LRUD for1 frame; neutral to
the horizon. Vertical-only input also clears the climb-side timer. Score actual
height, retained attachment, large placement/camera correction, automatic cloud
entry, lift position and subsequent grounding. Cloud entry is a different
destination, not a repeatable same-area camera setup.

**Lift catch:** branch7581, end7901. One inherited noop plus858 entries. Begin
horizontal R or RB after0..40 neutral frames in steps of4; independently press
A starting branch+16..64 in steps of4 for8/24/40 frames. A during the horizontal
delay is A-only; otherwise it overlays the chosen horizontal mask. No other
buttons are pressed. Score actual lift grounding, fresh jump, safe foothold at
X1024..1088 with Y≤112, normal vine attachment and large recontact. Preserve
useful landing/height states even if no repeated camera step occurs yet.

Exactly1034 initial entries plus four automatic direct/restored controls.
Later adaptive families have a4096-entry reserve but require a concrete,
committed definition before execution. Any beam search requires a separate
explicit action set, depth, width, score, pruning limits and expansion ceiling.
Unused bounds are not a promise to run uninformative combinations.

Use the E023 experiment-local observer adapted from E021's bounded worker,
adding moving-lift positions/collision flags and vertical/input state absent
from the shared harness. Shared tools remain unchanged. The pinned native nesl
build screens inputs; selected mechanisms are replayed from original start in
pinned NTSC/original-PPU FCEUX with read-only instruction hooks.

After this plan is committed, generate each family and choose fresh outputs:

```sh
python3 experiments/E023-vine-camera-recovery/generate.py height --out local/experiments/E023/height.json
python3 experiments/E023-vine-camera-recovery/native/run.py --config local/experiments/E023/height.json --movie experiments/E022-repeated-large-teleport/candidates/camera-step.fm2 --out local/experiments/E023/height-001
```

Use `lift` for the second generator family. Retain selected FM2s, compact
evidence and bounded conclusions here; bulk traces, trial movies, screenshots,
states and video remain ignored in `local/experiments/E023/`. The plan stage
contains no new input-trial result.

## Initial findings and altered-height recovery family, before execution

All175 height entries and859 lift entries completed with restoration controls.
The174 modified height entries each produce facing0 X2954 and a two-pixel
camera step to953, at placement heights33–48. None crosses the Y<32 automatic-
climb boundary. Down does not lower contact below48 because of the block beneath
the vine. Neutral continuation catches the lift in all174 modified height
entries. Clearing the climb timer makes the earliest correction7559,22 frames
before E022's7581. The original late-state recovery grid can also catch the lift
and jump, but finds no vine attachment or grounded high foothold in its bounds.

Apply exactly the859-entry lift family to each of these three height parents:

| Family | Movie in `local/experiments/E023/height-001/candidates/` | Branch | Y / liftY | SHA256 |
| --- | --- | ---: | --- | --- |
| early | w0-neutral1-lr.fm2 | 7559 | 48 / 155 | 3124242919bd578fc737d93a90f50bb3994a4fba9b27de8f0e4758863b09ae05 |
| middle | w0-up8-lrud.fm2 | 7566 | 40 / 162 | eb1fa48849d11bdb57613fedffbe2e3a743fcbfade94ded91402fd982a7385aa |
| high | w0-up16-lrud.fm2 | 7574 | 33 / 169 | 477b42caabb941612820537c1983337b8e756318898c4bdaac984982af9b4c5e |

Every branch has X/camera953, state2, facing0, speed0, xsub16 and saved scroll2.
Horizonal delay0..40 step4, A onset branch+16..64 step4, hold8/24/40, R/RB,
plus inherited noop, are unchanged. Each horizon is branch+320. Total2577
additional explicit entries, consuming the4096 reserve and leaving1519 entries.
Score actual platform landings, grounded high footholds, normal/large vine
contacts, immediate camera deltas and survival. The earlier seed improves lift
phase; higher seeds test the tradeoff against time spent falling. No preselected
result or assumption of successful repeat. Any further approach/second jump
requires its own exact definition before trials.

## Foothold recovery and bounded return search, before execution

The early grid produces11 entries with grounded footholds atY112 around the
revealed block, but none yet reattaches to the vine. The middle grid has no such
foothold. These are useful approach states, not repeated camera gains. During
these approaches ordinary movement also advances the camera; it is kept separate
from the original two-pixel placement step.

Define two finite heuristic return searches from the following complete
`local/experiments/E023/early-001/candidates/` movies:

| Seed | Parent | Branch | State | SHA256 |
| --- | --- | ---: | --- | --- |
| fast | d12-j36-h40-rb.fm2 | 7629 | X1054.5/Y112, grounded, speed40, camera965 | 1d7674a4eb0302401b74f553d31e7cab3a1178fd08717a56a757e1fd9d44e07a |
| slow | d12-j36-h40-r.fm2 | 7642 | X1044.5625/Y112, grounded, speed24, camera960 | 5a19c27cc8c4e3ae669dcc70337a75dcecd88f01662a7c1afc9fca54775dd96d |

Each uses192 layers of two-frame actions, width96, at most two nodes per bucket,
and these16 complete controller masks: neutral, R, RB, RA, RBA, L, LB, LA, LBA,
A, B, LR, LRB, LRA, LRBA, U. Preserve simultaneous directions exactly. No
arbitrary state changes. Full savestates restore nodes; full internal-RAM
deduplication and bucket pruning are heuristics, not proofs of state equivalence
or global optimality. Buckets are floor(X/8), floor(Y/8), state, facing, sign of
horizontal speed, A-held, and whether the climb-side timer is zero.

The goal is an actual new large placement (page>8), followed on the next frame
by correction to camera-left with camera greater than at that placement, still
in world3/level1/area2, engine8, Yhigh1. Track the pending placement across action
boundaries. Search live states require engine8 in that area, Y16..208 and
X900..1120, except a pending large placement; reject death, area changes and
automatic cloud climbing. Score pending large states100000; ordinary vine
attachment atX1017/facing1/state3 with saved scroll1..3 scores10000; otherwise
score −0.6×abs(X−1014)−1.5×abs(Y−48), plus12 for grounded Y≤112, plus signed
horizontal speed/32. This prioritizes roof/vine recovery while retaining diverse
heights, positions and direction states. It does not score ordinary rightward
camera movement as the teleport goal.

Stop after the earliest layer with a goal, sorting goals by earliest frame,
greatest immediate camera delta, greatest camera, then lexical input sequence;
otherwise stop at192 layers or no live nodes. Per-seed ceiling294912 action
expansions, total589824, counted separately from the3611 explicit grid entries.
Export the successful complete FM2 or best final retained node, with exact
path/config/worker/tool hashes and direct/restored baseline checks. No extra
tail controller trials are implicit in this definition. A further repeat cycle
requires another explicit bound and plan. Selected outcomes must receive
original-start pinned FCEUX verification.

## Repeated step and bounded consecutive-cycle extension, before execution

Both return searches find another facing0 placement with saved scroll1. The
fast seed uses43696 action expansions: placement7692 atcamera977, correction7693
atcamera978/Y48/state2. The slow seed uses65264: placement7737 atcamera978,
correction7738 atcamera979/Y35/state0. These are second positive placement-driven
camera steps after the earlier951→953 step. Intermediate movement accounts for
the remainder of the camera advance and must not be credited to teleportation.
The original-start FCEUX checks are being recorded separately.

The slow path's correction also lands on the now-cycled descending lift,
providing a new immediately grounded setup. Extend only that selected state:
parent `local/experiments/E023/recovery-slow-001/candidate.fm2`, SHA256
`7fedceafb037e480d9cf5eca9852718223fcfadc7f130e7f135064c108cc298f`, branch7738,
X979.0625/Y35, state0, camera979. Run at most three consecutive additional
beam rounds, each with the same16 masks, two-frame chunks,192 layers, width96,
two-per-bucket pruning, eligibility, goal and ordering defined above. The initial
state assertion changes from groundedY112 to the pinned state's actual Y/state;
no gameplay state is modified. `recovery/cycle.py` and its separate worker keep
the original search's source/hash provenance intact.

Each successful round's selected full FM2 at its measured goal correction is
the next round's parent; record/hash its movie and exact frame/Y/state before
launching the next round. Stop at the first round without a positive camera
step or after three rounds. Per-round maximum294912 action expansions; total
additional ceiling884736. These counts are separate from grid input entries,
automatic direct/restored controls and unchanged movie observations. Preserve
the resulting routes even if repeated steps are slow, lose lift access later,
or cannot approach a level ending. No timing improvement is assumed.
