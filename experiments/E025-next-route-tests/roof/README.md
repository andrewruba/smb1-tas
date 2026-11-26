# E025 roof access: map before changing inputs

This arm executes the roof part of the committed E025 plan. The first operation
replays the existing E017 retimed movie unchanged, observing frames7526–7665.
Those map observations contain zero new input trials. The separately committed
initial28-entry pilot below has now completed; later families require their
own committed definition and release.

Parent: `experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2`,
SHA256 `d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d`.
The known7543 state is X744.5625/Y48, grounded, speed40, force56, camera632,
destination47/0. Its7544–7545 A pulse ascends to the roof. The unresolved question
is whether another ascent/contact can reach a useful lower path while still
activating warp control6, rather than merely reverse earlier atop the roof.

`map.py`/`map.lua` observe full after-frame RAM and loaded block buffers,
camera/parser/warp state, and selected screenshots. Native observation checks
every RAM frame and the terminal RAM against a full-state restored replay.
The separate original-start FCEUX observation also records player head/feet/side
samples, landing, side impediment and activation instruction events. FCEUX runs
are serialized by root. Neither worker writes game memory or registers.

Source: `BlockBufferCollision` at `prg.asm:12321`, player adder tables12295–12308,
head/foot/side ordering11149–11271, warp activation3118–3137 and pipe entry11497–11545.
The local byte-identical symbol table supplies the observer hook addresses.
Native instruction hooks are deliberately unused; only FCEUX supplies these.

After the map, define and commit at most32 ascent/drop entries, with exact
inputs, parent, branch and horizon. Only a distinct useful route or landing
earns up to256 separately declared return repairs. For ordinary capped motion,
`X - 2.5 * (7710 - landing_frame) <= 812.9375` is a necessary optimistic screen.
An actual new collision displacement needs a separate comparison. The primary
goal remains correct playable8-1 before7933; pipe7710/timer7766/8-1 at7912 is
conditional on unchanged loading path and interval phase.

## Map result before trials

Native and original-start FCEUX match all140 after-frame RAM snapshots exactly:
2048 bytes per frame,286720 bytes total. The950 actual player block samples also
match the source adders, buffer addresses and final loaded metatile bytes.
The parent hits no side-impediment branch during this window. Compact retained
geometry/events are in `evidence/map-*`; full traces and screenshots remain local.
`summarize_map.py` checks the evidence by default, without emulation.

The roof is solid0x61 at X768–959/Y64–79. Its left wall at X768–783 is solid all
the way through Y207 and joins the staircase. The interior above the three pipe
mouths is clear, but walking under the roof from the left is therefore blocked.
The open right drop shaft is X960–991, with a tall right wall beginning at992.
Pipe mouths are X800–831,864–895,928–959 atY160; the desired8-1 pipe is the left one.
The map retains page2 from7543 and page3 from7598 because later even buffer
columns are reused for page4; stale buffered tiles are not treated as geometry.

FCEUX observes the roof landing at7562 before snap, Y34 with feet on0x61; the
landing branch setsY32. Warp activation occurs7598 atcamera770. The old grounded
LR at7625 reduces speed40 to24. It remains on the roof through7633, falls from
7634, and first lands on the right pipe at7662, X935.5625/Y128. This landing's
ordinary optimistic bound is815.5625 at7710, already short of the needed812.9375.

## Initial28-entry pilot, completed

The unchanged parent above is the only parent. Branch7543; horizon7665.
`generate.py --out NEW.json` defines exactly28 entries. `probe.json` is its exact
reviewable configuration. All edits replace complete controller1 masks; other
rows, reset/header and controller2 remain inherited. The full correct8-1 target
is configured, but the short pilot is scored on route/contact state, not an
invented empty-target hit. A complete8-1 timing claim requires continuation8000.

1. **18 top-left corner/ascent entries:** jump7544–7549 × A hold1/2/4. Replace
   7544–7562 with RB before the jump, A-only for its selected duration, then
   neutral. Restore the parent from7563 onward. Jump7544/hold2 exactly reproduces
   the parent. Delays keep grounded running speed until the later corner contact;
   they change the vertical phase at the wall rather than merely the force phase.
   Small Mario's side samples add24 toY; the head adds18 and feet32. The foot
   handler skips landing while ascending and distinguishes descending low-nibble
   values below5 from the impediment branch. These timing-dependent samples
   justify a bounded contact test; none establishes a reachable clip in advance.
2. **One no-ascent diagnostic:** RB throughout7544–7562, then inherit. This tests
   the mapped solid barrier directly; it is not described as an open corridor.
3. **Eight full-speed right-edge approaches:** replace7625–7665 with RB before
   Left starts7626–7633, then Left-only through7665. No A in this window. The
   parent approach before7625 is retained. These omit the old grounded LR cap
   and test earlier falling/right-wall braking against the measured right shaft.
   E018 used LR followed4–10 frames later byLeft; it did not test this policy.
4. **One inherited no-op.** Along with the exact corner anchor, this gives two
   parent-identical explicit entries;26 entries change the movie. The harness
   also performs its separate automatic direct/restored-baseline controls.

Screen all entries for actual grounding/contact, X/subpixel, Y, speed/force,
facing/moving direction, camera, side timer, warp control and destination.
An interior visit counts as a distinct lower-route diagnostic only at X784–956,
Y≥80, y_high1, active correct area; merely embedding in solid wall/roof does not
count. Retain first real pipe-top landings and their ordinary distance bound.
Reject post-landing ordinary repairs when that bound fails. A distinct contact
displacement must survive subsequent frames and receive its own comparison.
At most256 repairs require a newly written, committed finite family after a
real gate passes; no automatic expansion or old E018 landing-grid rerun.

Root committed these exact bounds at `a568bf4` and explicitly released the batch.
The command used was:

```sh
python3 scripts/try_inputs.py --movie experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2 --config experiments/E025-next-route-tests/roof/probe.json --out local/experiments/E025/roof-probe-001
```

## Initial pilot result and independent replay

All28 entries completed, with26 changed movies and two exact-parent entries.
The complete baseline/no-op/anchor observer traces and terminal RAM agree;
restoration checks pass. No candidate reached the full8-1 target within this
short diagnostic horizon, and no full-run timing was measured.

|Retained diagnostic|Observed effect|Ordinary bound / consequence|
|---|---|---|
|`no-ascent-rb`|At7548 a side sample hits solid0x61; X757.0625 is corrected left to756.0625 and speed becomes0|No entry through the sealed left wall in the tested trajectory|
|`corner-j7547-h2`|First right-pipe landing7661 atX940.375/Y128, one frame earlier than parent|Even instantaneous cap from that landing givesX817.875 at7710, outside812.9375|
|`runoff-l7630`|Falls7628, six frames earlier; right-wall contact7638 clears speed; reachesY128 at7656 still falling atX963.125|Misses the right pipe; terminal7665 state cannot reach the desired pipe by7710 with ordinary motion|

The parent lands7662 atX935.5625, whose corresponding bound is815.5625. All
observed pipe-top landings fail the necessary bound. Other successful ascent
variants remain on the roof; no tested ascent enters the interior from the left.
All eight full-speed run-offs collide with the right wall and have no pipe-top
landing by7665. These results exclude ordinary repairs **from those observed
landing/terminal states**, not every earlier steering change. In particular,
the new earlier falling state remains useful evidence for a separately bounded
prelanding input test.

Three original-start FCEUX replays verify the table. Across their overlapping
native observation windows,366 frames match28 common fields exactly. Each also
matches18 unchanged-prefix full-RAM frames and its complete2048-byte terminal
RAM. Instruction hooks independently confirm the two solid-wall collisions and
the earlier pipe landing. `catalog.py` verifies input exports, configs, manifests,
hashes, coverage, controls, native observations and those replay comparisons;
default mode checks retained `evidence/probe-*` without running emulators.

Independent review identified the remaining novel policy: groundedLR just before
the edge, followed by a shorter1–3-frame gap before Left than E018 tested. A
separate four-entry supplement can fit the remaining initial32-entry ceiling.
No256-entry repair family has run or is automatically released by this result.
The original generator, config and successful observer/replay scripts remain
immutable; supplementary definitions and evidence are separate.


## Final supplement: stop at 32 roof entries

The [four-entry definition](SUPPLEMENT.md) was committed at `2859219` before
execution. All four entries and their restoration controls passed. Grounded
LR at 7628 changes speed 40 to 24 and facing to 3; all three changed approaches
begin falling at 7629. Gap 2 preserves facing 3 into that fall and lands on the
right pipe at **7657, X956.1875**: five frames earlier than the parent, but farther
right. Gaps 1 and 3 miss the pipe top and hit its side.

The gap-2 landing gives an optimistic ordinary-motion bound of X823.6875 at
7710, missing the required X812.9375 by **10.75 pixels**. No continuation repair
is justified from that landing under the stated bound. The earlier fall remains
an observed setup for a different prelanding policy, not a new timing record.
No additional initial entries or conditional repair entries were run.

The [retained gap-2 movie](candidates/lastground-lr7628-g2.fm2) was independently
replayed from original start in pinned FCEUX through 7665. All 41 overlapping
frames match 28 common fields, and complete terminal RAM matches. The four
selected roof diagnostics together match 407 frames across those 28 fields;
the original map and initial 28-entry evidence remain unchanged.

[Aggregate evidence](evidence/roof-aggregate.json) records 32 explicit entries:
29 changed entries and three parent-identical controls, yielding 30 distinct
movies. Automatic restoration controls and unchanged observations are separate.
There are zero repair entries and no full-run timing claim.

```sh
python3 experiments/E025-next-route-tests/roof/supplement_catalog.py
```

This checks the compact supplementary evidence without running an emulator.
