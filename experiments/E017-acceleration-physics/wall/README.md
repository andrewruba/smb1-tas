# E017 wall collision and fractional acceleration

Parent R000. Root plan committed `3444afa7b20fdb6ad0cfb2876a2565bf6733af3d`.
This arm has an 8,000 explicit-entry ceiling. Only controller inputs change;
shared harness, ROM, emulators and earlier experiment files remain unchanged.


## Outcome

**No earlier room or finish was found in this arm.** The completed screen has
5,393 explicit entries across 11 harness runs (4,875 distinct exported movies),
plus 59,616 arithmetic-model cases. All eleven no-op RAM controls and read-only
observer restore/repeat controls pass. The originally wrong 1-2 destination
predicate and failed first observer launch are retained and identified below.

Three mechanisms are useful for future searches:

- A short Left input can avoid the second raised-pipe ejection, gaining 0.9375
  pixel immediately. It changes moving direction and loses doubled recovery
  acceleration, so the lead is gone at the pipe-top landing.
- The raised-pipe tail can get within 1/16 pixel of Down entry one frame earlier.
  Switching to RB gives a valid tied continuation with extra alignment, but the
  earlier Down changes friction itself. None of these movies advances the room.
- Replacing 1-2's three early LR recovery frames with RB yields a 2.5-pixel local
  lead. The old roof jump is then one frame too late: Mario walks off the roof
  before pressing A. The unmodified continuation does not reach 4-1; this is a
  setup lead requiring repair, not a saved frame rule.

The source model exactly matches 6,480 measured ground-frame states from 1,296
sequences. Across 46 reachable force states and all 6^4 final masks, its best
prediction remains 1/16 pixel short. No new emulator trials were selected from
that enumeration. The model describes only this flat ground segment and says
nothing about globally optimal inputs or alternate collision setups.

## Source mechanism

`ImpedePlayerMove` (verified `prg.asm:11547`) zeros integer X speed but leaves
acceleration force `$0705` and absolute speed `$0700` untouched. The next fresh
jump can therefore use a high-speed vertical arc after the wall has stopped
horizontal movement. Baseline 16163 has X 2419.1875, speed 0, force 248, facing 2,
moving 1 and grounded Y 96. A-only 16164 launches using stale absolute speed 38,
then hits the side again and is ejected one pixel left. The collision flag masks
the next horizontal input before friction (`ImposeFriction`, 5091).

The sign-sensitive ejection can be skipped if the movement already points away
from that wall. A short Left/LR launch may avoid the second pixel of ejection,
but then changing moving direction can remove doubled acceleration. This is a
coupled tradeoff, not a claim of free displacement. At full running speed,
additional Right inputs can rotate the retained fractional force while the
integer speed remains capped; this offers another real-input setup variable.

E003/E007 moved named jump/brake pulses and coupled subsequent Right/LR phases.
They did not independently enumerate the first three post-contact direction
masks or prepare force while coasting at speed 40. Down+direction on the grounded
launch also nulls the internal directions before movement (`prg.asm:4382`),
while SavedJoypadBits keeps the raw mask; include it explicitly rather than
assuming it behaves like ordinary steering.

## First bounded family, defined before trials

Branch 16140, horizon 16420. Correct next-room target is world 7/level 3,
mode 1/task 3/engine 8, castle area 3, area pointer 101, entrance 12 and X page 12;
reference readiness 16354.

Keep the original approach and all later inputs. Set A freshly on 16164, held 1
or 2. Independently choose horizontal masks on 16164 (neutral/R/L/LR, with or
without Down), 16165 (neutral/R/L/LR), and 16166 (neutral/R/L/LR). This is
8 × 4 × 4 × 2 = 256 combinations. Add eleven controls that only overlay Right during
one old coasting frame 16146–16156, preserving A, to inspect force preparation.
Include one explicit no-op: **268 entries**. Observe full state 16141–16205 and
whole-room readiness; do not score temporary X lead alone.

First result: 268 entries, 36 reach 16354 and 232 miss by 16420. Left/LR launch
16164 skips the second ejection and leaves X 2419.125 versus baseline 2418.1875,
a 0.9375-pixel lead. But moving direction flips left, removing doubled friction
while recovering; the lead is gone by the pipe-top landing. Each one-frame
force-preparation probe keeps X unchanged and rotates collision force 248→192;
all tie the room, though pipe-entry speed becomes 20 instead of 19.

## Force preparation and independent pipe-top run, defined before trials

Branch 16140/end 16420. Prepare force with 0–11 consecutive Right overlays starting
16146, preserving the old A hold and capped running speed. Contact-frame 16163
is either the original neutral or Right. Preserve the original 16164–65 A jump
and rightward recovery. Starting 16174–16181, replace the remaining movement with
RB through the frame before a fresh Down 16181–16185 (only include switch < Down).
Clear old LR/braking/Down through 16188 after the selected switch; use Down alone
for 1 frame and neutral thereafter. This decouples the cap switch and final pipe
input from the former seven-frame LR block. Only combinations with switch < Down
are included: 12 × 2 × (7+8+8+8+8) = **936 tuples + no-op = 937 entries**.

The 937-entry pipe-top run screen contains 105 ties at 16354 and 144 arrivals at
16355; 688 miss the target. No earlier room. Max-speed force precharging changes
retained physics without changing early X, but none of these compositions saves
entry time. Total raised-pipe screening so far: 1,205 entries.

## Transfer: fresh-hop recovery after the 1-2 exit clip

Defined before trials. E011's baseline trace grounds at 3586 with speed 1,
facing 2/moving 1 and running-speed 40. Ground LR 3587–89 keeps it near X 2686;
RB 3590 then changes facing to 1 and subsequent acceleration is no longer doubled.
A fresh jump after 3586 could preserve opposite-facing airborne acceleration,
although the overhead/side block may obstruct it. This is earlier than root's
separate 3610+ recovery-hop tests and distinct from E011's existing 3579/3583 hops.

R000 branch 3585, horizon 4050. Correct 4-1 readiness target: world 3/level 0,
mode 1/task 3/engine 8, ground area 1, area pointer 0, entrance 0. Preserve 3586 and
original later route. Start a fresh jump 3587–3591, hold 1–6; maintain R/RB/LR/LRB
from takeoff through a chosen handoff frame 3599/3604/3609/3614, then restore the
original suffix. 5 × 6 × 4 × 4 = 480 variants + no-op = **481 entries**. Observe movement,
camera, warp state and correct destination; repair only useful local leaders.

The first transfer run used an incorrect destination pointer 0/entrance 0, so even
the no-op missed that overly specific target. Its movement evidence remains
valid, but no arrival comparison is scored from that run. The actual baseline
at 3981 is area pointer 194/entrance 6, X page 0. Before rerunning, correct the target
and repeat the same 481 entries, counting both horizons/configurations in the
arm total. The original config remains reproducible with `--initial-target`.
The first observer launch also failed on Lua keyword spacing before producing
observations; corrected read-only replay is retained separately. No inputs were
changed by this observer correction.

## Ground-only recovery sequence, defined before trials

The fresh-hop family is obstructed by the exit ceiling; every changed movie is
at least 44.875 pixels behind by 3635. Test the same opportunity without jumping.
At 3587–3589 enumerate masks neutral/R/L/LR/B/RB/LB/LRB/D/RD/LD/LRD independently,
then use continuous RB 3590–3635 and the original later route. Down with direction
is meaningful because internal directions are cleared while raw saved buttons
still control the grounded skid branch. Down+B duplicates the relevant movement
logic here, so it is not an additional alphabet symbol.

This is 12^3 = 1,728 tuples, split into two 864-tuple batches with one no-op each:
**1,730 entries**. Branch 3585/end 4050; corrected 4-1 predicate 194/6 with X page 0.
Measure local recovery and camera separately, then repair warp activation/turn
only for useful leaders. Preserve all earlier inputs and controller 2.

## Raised-pipe near miss and late-speed restoration

Inspection of the completed 937-entry screen finds a precise near miss:
`top-f0-c0-s16180-d16183` reaches X 2435.9375 after Down 16183, only 1/16 pixel below
the integer pipe-entry alignment. With Right instead that frame, the related
valid tied route reaches X 2436.0625. This is a measured input-sensitive alignment,
not a claimed earlier entry.

Before trials: restore Right after the old Left 16157 brake at a start 16158–16163,
for either 1 frame or continuously through 16163, preserving A. Keep the original
walljump and recovery, switch original LR to RB at 16179/16180/16181, then Down
alone 16183 and neutral through 16188. 6 × 2 × 3 = 36 tuples + the original no-op and the
unmodified near-miss seed = **38 entries**, branch 16140/end 16420. This changes
pre-contact displacement and retained force together, with the goal of recovering
the final 1/16 pixel without spoiling the narrow walljump.

The 38 late-restore entries did not advance the room. Adding displacement before
the wall introduces another side collision: the 16162 restore reaches X 2419.125
at 16168/Y 73 before ejection, whereas the successful baseline stays just below
that edge at X 2418.9375. Retain this geometric limit instead of treating extra
pre-contact speed as automatically useful.

Next finite correction, defined before trials: keep the original approach and
walljump, independently enumerate neutral/R/LR/B/RB/LRB on 16179–16182, then Down
alone 16183 and neutral 16184–16188. This is 6^4 = 1,296 tuples, split into two 648-tuple
batches with no-op and the known near-miss anchor in each: **1,300 entries**.
Branch 16140/end 16420, same complete next-room predicate. These four ground frames
cover the speed 24 cap crossing, inherited running timer and face-dependent
friction; earlier collision geometry stays exactly baseline.

The 1,300-entry final-ground screen retains the same 1/16-pixel near miss; no new
entry before 16354. This is close in position, not proof a frame is recoverable.

## Earlier landing with repaired facing, defined before trials

E007 changed approach A timing while leaving the old ground-facing Left 16134
fixed. When the second jump moved to 16134 it launched before that facing update,
so the changed approach arrived with right-facing rather than the baseline's
left-facing acceleration. Test repairing that state explicitly instead of
repeating its old pulse grid.

Branch 16070/end 16420. First jump 16075/16076/16077 held 32; second jump 16134/16135
held 24/25/26. Set ground-facing preparation to L or LR on second-jump−1, clearing
the former 16134 Left. Move the one-frame approach Left brake to 16156/57/58,
preserving A. Keep the baseline 16164 held 2 walljump, then its original recovery
through 16179 and the measured RB 16180–82/Down 16183 near-miss tail. This is
3 × 2 × 3 × 2 × 3 = 108 tuples + R000 no-op + near-miss anchor = **110 entries**. Watch real
grounding/facing, collision force, repeated ejections and the complete room.

## Expand force residues without changing X, defined before trials

The original preparation used doubled friction while facing left. Those updates
are multiples of 8, so they do not explore the other modulo 8 force class. On 16133
Mario is still airborne at full speed and faces his direction of travel;
overlaying Right invokes ordinary friction 228, changing force by 4 modulo 8 while
remaining speed-capped. Preserve the subsequent grounded Left 16134.

Two toggles for that 16133 Right, crossed with a net preparation count −11…+11:
negative counts remove Right from the first |n| frames 16135 onward (preserve A);
positive counts add Right to the first n coasting frames 16146 onward (preserve A).
Zero leaves both stretches unchanged. Keep the fixed RB 16180–82/Down 16183 tail.
**46 tuples + no-op + near-miss anchor = 48 entries**, branch 16070/end 16420. Verify
that intended zero-position-cost force preparation actually preserves contact X,
then compare complete pipe/room readiness; do not assume all residues are useful.

## Exact ground arithmetic, defined before enumeration

Validate a small source transcription against all 1,296 already-emulated final
four-frame sequences, comparing X/subpixel, integer speed, force, absolute speed,
facing/moving, friction, running flag/timer and speed cap after every frame 16179–83.
It assumes small Mario grounded on the flat raised pipe, no side collision,
no jump, no water and active gameplay. It does not simulate collision, scrolling,
pipe entry, enemies or future rooms. Its input states must be measured real-input
states; arbitrary RAM is never injected into gameplay.

Then take the 46 existing force-prefix states after 16178 and enumerate the same
six masks (neutral/R/LR/B/RB/LRB) on 16179–82 followed by Down 16183:
46 × 6^4 = **59,616 model cases**, separately counted from emulator entries. Select
up to 16 distinct best end-state paths per seed for real emulator verification
only if they exceed the existing 2435.9375-pixel near miss; include baseline and
near-miss controls. A prediction is only a ranking, never a validated time save.


## Final family results and continuation limit

The repaired-facing approach screen has 110 entries: the original no-op reaches
16354 and 109 modified/anchor entries miss by 16420. The 46 force-prefix variants
in the 48-entry residue screen reach 46 distinct collision-force values, including
252, but still do not advance entry. Force preparation is not always position
neutral: phase changes can make the brake leave integer speed 38 or 39, changing
contact X and later geometry. Treat the measured approach state as a whole.

The 1-2 ground recovery screen contains 1,728 changed movies and two no-ops. The
no-ops reach 4-1 at 3981; none of the changed continuations does. The best local
seed is `ground-5-5-5`, at X 2759.9375 after 3635 versus R000's 2757.4375; its camera
is 2628 versus 2629. A separate original-start replay through 3770 shows the first
obvious continuation failure is the roof takeoff, not proof of an unrepairable
camera mismatch: candidate 3663 is already falling at X 2829.9375/Y 64, whereas
R000 is still grounded at X 2827.4375 and jumps on 3664. Preserve this distinction
when reusing the local acceleration lead. Root's separate transfer arm owns
further roof/Piranha repairs; those trials are not counted here.

## Reproduction and evidence

Run from the repository root. The shared harness is unchanged. Each generator
writes a bounded config and never starts an emulator by itself. For example:

```sh
python3 experiments/E017-acceleration-physics/wall/generate.py --out /tmp/wall-contact.json
python3 scripts/try_inputs.py --config /tmp/wall-contact.json --out local/experiments/E017/wall-contact-reproduction
python3 experiments/E017-acceleration-physics/wall/observe-raised.py --run local/experiments/E017/wall-contact-reproduction --out local/experiments/E017/wall-contact-reproduction-observed
```

Use `observe-raised.py` for the 8-4 families and `observe.py` for the 1-2 families.
The preserved raised worker has the exact bytes used by those completed runs;
the generalized 1-2 worker adds warp-state observations. Both use input replay
and read-only RAM observations, with full-state restoration controls.

| Run suffix | Generator | Options |
| --- | --- | --- |
| contact-001 | `generate.py` | none |
| top-001 | `run_top.py` | none |
| exit-hop-001 | `exit_hop.py` | `--initial-target` (diagnostic wrong predicate) |
| exit-hop-002 | `exit_hop.py` | none |
| exit-ground-001/002 | `exit_ground.py` | `--part 0` / `--part 1` |
| late-restore-001 | `late_restore.py` | none |
| last-ground-001/002 | `last_ground.py` | `--part 0` / `--part 1` |
| facing-approach-001 | `facing_approach.py` | none |
| force-residues-001 | `force_residues.py` | none |

All generators require `--out CONFIG`. Exact config reconstruction, tool hashes,
movie provenance, target distributions and observer hashes are in
[run-summary.json](run-summary.json). [screening.csv](screening.csv) retains one
row per explicit entry. Full local emulator artifacts are ignored; selected
movement evidence, the full 1-2 lead probe and the initial observer failure log
are retained in [evidence](evidence/). The four movies under `candidates/` are
unpromoted diagnostics; their hashes and originating trials are in the summary.

With the completed local trace directories present, reproduce the source model
using `python3 experiments/E017-acceleration-physics/wall/ground_model.py --out
local/experiments/E017/wall-model-reproduction`. It first validates every compared
field before enumerating the fixed 46 × 6^4 cases. Its emitted two-control config
was not executed because no predicted leader beat the existing near miss.
Rebuild this arm's catalog with `python3
experiments/E017-acceleration-physics/wall/catalog.py`; it verifies the original
configs and evidence hashes without running any new gameplay trials.
