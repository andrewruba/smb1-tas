# E006 — Ranked setup hypotheses

These were **untested hypotheses when E006 was completed**, ranked by usefulness of the next bounded
experiment, not estimated probability of a world record. Measurements refer to
R000's calibrated FCEUX after-frame trace. Code references pin our byte-identical
disassembly revision; source comments alone are not runtime evidence.

## Follow-up tests — 2026-11-25

These original hypotheses have now had bounded tests; their larger state spaces
remain open. Read the evidence before repeating the same grids.

| Lead | Experiment | Observed result |
| --- | --- | --- |
| 1 | [E007 raised-pipe approach](../E007-raised-pipe-approach/README.md) | Changed contact states; earliest room still16354. Shorter hold ties17868 in FCEUX. |
| 2 | [E008 top route](../E008-4-2-top-route/README.md) | **7 local frames gained**, warp-ready7240;8-1still7933; FCEUX finish17868. Preserve this partial gain. |
| 3 | [E009 grounded turn](../E009-grounded-turn/README.md) | Destination/reversal5frames earlier, best valid water9frames later. |
| 4 | [E010 cannon history](../E010-cannon-history/README.md) | Monitored Bill initializes25frames earlier but goesleft; candidate fails. No earlier8-3. |
| 5 | [E011 clip+warp setup](../E011-exit-warp-setup/README.md) | LocalX/camera tradeoffs; repaired route ties3981/17868. Also produces Minus World. |
| 6 | [E012 unusual effects](../E012-weird-code-effects/README.md) | Independently verified Minus World and persistent pipe-entry failures; no run gain. |

The exact remaining margin to an earlier4-2 downstream boundary is still
unmeasured. Do not subtract the7-frame local gain from the historical author's
two-frame claim: these are different route/state observations.

## Recommended order

| Priority | Hypothesis | Setup to change | First meaningful score |
| --- | --- | --- | --- |
| 1 | 8-4: better raised-pipe contact | Earlier hops, Y/vertical phase, X fraction and facing | Correct next room before 16354 |
| 2 | 4-2: faster top route plus residual optimization | Route into bricks, camera separation, final subpixel/braking | Correct warp arrival; ultimately 8-1 before 7933 |
| 3 | 8-4: grounded turn instead of fixed airborne turn | Ground/air state, facing, running timer and return hop | Water-ready before 16719 |
| 4 | 8-2: prepare a useful Bill sooner | Earlier enemy occupancy and reused cannon cooldowns | 8-3 ready before 13122 |
| 5 | 1-2: combine exit clip with warp activation | Clip geometry, camera progress and return trajectory | Correct 4-1 arrival before 3981 |

Pre-final improvements must cross the relevant transition boundary. Their local
frame savings can be useful without changing the next-level time; preserve those
states for combination. The numerical boundary deficit is unknown except for
HappyLee's historical 4-2 claim, which we have not reproduced. Within 8-4, measure
the actual room transitions, then the displayed axe endpoint before **17868**.
Do not assume all pipe transitions obey one universal 21-frame formula.

## 1. 8-4 raised pipe: manufacture a better grounded contact

**Observation.** At 16162 Mario is X=2417.8125, raw horizontal speed 38. At 16163
speed becomes zero; at 16164 he is ejected another pixel backward as the walljump
begins. From 16162→16184 he advances only **18.4375 pixels in 22 frames**.
The 36.5625-pixel deficit relative to uninterrupted 2.5 px/frame is a ranking
signal, not recoverable time. Baseline pipe entry is 16184; next room ready 16354.

**Mechanism.** The [foot collision path](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L11180)
can take `LandPlyr` with a suitable solid sample, nonnegative vertical speed, and
the collision-returned vertical coordinate nibble below 5. It aligns Y and clears
`Player_State`. Otherwise the same region can impede horizontal movement.
A [fresh A edge](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L4910)
can jump from the grounded state outside water. [Collision ejection](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L11547)
can zero speed and move one pixel while retaining X fraction. This makes contact
height, approach fraction and the order of landing/jumping meaningful variables.
It does not establish arbitrary wall traversal or an available faster clip.

**Intervention.** Start before the hops at 16077 and 16135. Vary approach jump
start/hold and landing phase jointly with later contact and fresh-A timing. Seek
an earlier useful grounded frame, or fewer ejections and less acceleration loss.
E003 fixed the 16135 approach jump and held it through 16159, so its negative
late-input grid did not explore this state family.

**Watch / reject.** Inspect X/fraction/speed/force, Y/vertical velocity/fraction,
`Player_State`, collision bits, side-collision timer and A-edge state. Foot bytes
`$00/$01` and nibble `$04` must be sampled at the collision routine, not as generic
end-of-frame RAM. Reject an apparent wall-exit gain unless it reaches the correct
next room earlier and can continue; retain a tied arrival with a genuinely
useful downstream state. First falsification is failure to generate a different
valid contact state despite changing the earlier hop, or losing all benefit
before the room transition.

## 2. 4-2: faster top-brick route, then recover its remaining margin

**Observation.** Baseline raw X speed is zero for **19 samples, 6785–6803**, but
Mario still changes position. The repeated one-pixel steps are consistent with
collision ejection, but this trace does not log its execution; the first sample
also includes movement before speed becomes zero. Two steps move backward at
6792/6796.
Camera remains at 357 through 6818; full raw speed 40 returns at 6843. From
6784→6843 Mario advances 67.6875 pixels in 59 frames, while camera-relative X
increases from 112.9375 to 132.625. That is purchased setup, not idle time.

HappyLee says the top-brick route was faster, remained two frames short of the
earlier 21-frame boundary, and the bottom route was selected for entertainment.
This is an [author report](https://tasvideos.org/2964S), **not our measured margin**.
Reconstructing that faster route is a stronger first step than assuming the
baseline's entertaining route is already the fastest local traversal.

**Mechanism and hard constraint.** The ejection branch of [ImpedePlayerMove](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L11547)
sets a 16-frame timer that [suppresses scrolling](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L4165).
The [area-pointer stream](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/levels/enemies.asm#L214)
first loads destination `$2F`, entrance 0, then has an unwanted `$42`, entrance 8
command at page 5:X`$F0` (world X1520). The parser extends screen right by 48 and
rounds down to 16; screen right is camera left+255. Thus camera **1216** keeps its
boundary at 1504; camera **1217** makes the unwanted command eligible at 1520,
subject to parser progress. [Boundary code](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L6878).

Baseline enters at 7172, X1348.9375, camera 1216, raw speed 15, with **zero integer
movement that frame**. The camera stays1216 throughout frames 7172–7220. The movement
routine stores integer displacement in `Player_X_Scroll`; [vertical pipe entry](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L4495)
keeps calling scrolling with that saved value. Consequently, arriving with greater
speed can keep scrolling during entry and spoil the warp. Destination globals
are not privately latched at the Down press; follow them through the animation.

**Intervention.** Branch before the brick approach, reproduce the top route, then
jointly optimize its final X fraction/braking and camera offset. A separate arm
can change the existing bottom route's contact height/fraction to avoid repeated
ejections while retaining sufficient camera separation. Its 79.8125-pixel
straight-line deficit over 6784→6843 is not a savings estimate. Score the tuple:
entry frame, destination `$2F`/0, camera ≤1216 through entry, and saved integer
scroll 0 (a sufficient baseline-like constraint, not a proof other states fail).

**Watch / reject.** Track collision timer, grounded/facing/moving state, camera,
saved scroll, enemy-data offset, area-parser phase and destination. Baseline warp
area ready at 7247, 8-1 ready at 7933. First falsification: the faster route loses the
required camera state/destination, or cannot reproduce the claimed local lead.
Even a faster warp-area arrival is only partial until later boundary timing
preserves the gain. Combine useful residual local gains instead of discarding them.

A one-frame parser stall or crowded enemy list is a weak shortcut by itself:
enemy processing continues during entry, and row-$0E commands bypass the ordinary
sixth-slot restriction. Any proposed overwrite avoidance must survive the entire
transition, not merely the Down frame.

## 3. 8-4 turnaround: exploit grounded skid behavior

**Observation.** The water destination loads at 16515, exactly when camera first
reaches **3345**. Mario reaches X3457 with raw speed 2, stops at 16516, and moves
left at 16517. Pixel 3456 is sampled seven times. The [destination command](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/levels/enemies.asm#L43)
is at world X3648; 3648−255−48=3345. Baseline parsing has no observed delay at
this threshold. Reversing earlier without another setup would miss the destination.

**Mechanism.** [Ground movement](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L4735)
calls `GetPlayerAnimSpeed`. Its [ProcSkid branch](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L5058)
can copy facing into movement direction and clear horizontal speed and force
below absolute raw speed11. The path requires a saved button other than A and
direction bits unequal to moving direction; these direction bits may be zero,
so B-only is not categorically excluded. Normal airborne `LRAir` skips this snap.
Ordering matters: facing is read by this subroutine before the ground routine
updates it from the current directions.

**Intervention.** Suppress or replace the 16503 jump, prepare facing/running/ground
state earlier, and brake later so a grounded snap still reaches camera 3345.
Redesign the return hop as part of the same strategy. E002 always imposed a
five-frame hop beginning 16500–16506; E005 only varied final Down pulses with
steering fixed. Neither tests this different movement state.

**Watch / reject.** First establish whether the terrain permits safe grounding
at the required location; that is unresolved. Watch grounded state, facing,
moving direction, absolute speed, friction/force, running timer, camera and
`AreaPointer`/`EntrancePage`. Require destination 2/0 and water readiness before
16719 (baseline pipe 16549), then full continuation. Falsify if grounding is
geometrically unavailable, snaps short of 3345, or loses more time reaching the
pipe than it saves at the turn. Faster stopping alone is not success.

Simply entering the pipe and hoping its animation loads the water destination
is also weak: ordinary scrolling stops once relative X falls below 80 and does
not scroll left. Current pipe X around 3405 cannot push camera to 3345 through
that ordinary mechanism. A different camera/scroll state would have to be shown.

## 4. 8-2: prepare the Bill through earlier cannon history

**Observation.** Frames 12289–12392 repeatedly visit world X3261–3283 around the
Bullet Bill setup. Pixel3282 has 11 samples across four visits; the longer
submaximal-motion window is 12275–12457. None of this proves equivalent idle time.
Baseline ending trigger 12475, next-level ready at 13122.

**Mechanism.** [ProcessCannons](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L5665)
visits enemy slots 2, 1, 0. Occupied slots skip spawning **and cooldown decrement**.
A free slot samples an LFSR byte to select a cannon record; a nonzero timer
counts down only when selected. At zero, a permitted attempt resets it to 14.
[SetupCannon](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L3694)
cycles six records, replacing position but not resetting their cooldowns.
The [level's ten cannon objects](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/levels/objects.asm#L367)
therefore reuse records; final two sit at page 11:X240, Y160/192. This makes earlier
cannon history a concrete long-range variable. Which record supplies the useful
baseline Bill and its inherited timer still need runtime confirmation.

The LFSR advances every NMI. Frame-preserving input changes should be described
as changing enemy availability and RNG **sampling**, not arbitrary reseeding.
A newly created Bill can also be rejected for offscreen/proximity conditions;
its direction and eventual bounce geometry matter as much as its creation time.

**Intervention.** Inspect the approach around 12150–12289, identify when the useful
cannon loads, then branch before that load (earlier still if its inherited timer
requires it). Change earlier enemy despawns/stomps and camera trajectory, retaining
different cannon/slot histories even when Mario's local X is worse. Adapt the
bounce to each promising Bill trajectory rather than replay a fixed final jump.

**Watch / reject.** Enemy flags/IDs, six cannon page/X/Y records and timers,
LFSR bytes, camera, Bill position/direction, interval phase. RAM references:
flags `$000F…`, cannon offset `$046A`, page/X/Y `$046B/$0471/$0477`, timers
`$047D…`, LFSR `$07A7…`. The current trace does not contain these.
First falsification: relevant histories are invariant or earlier Bills are
unusable. Primary score is 8-3 readiness before 13122, not Bill spawn or flag
contact; preserve a local gain that could combine to cross the boundary.

## 5. 1-2: clip, activate the warp, and return as one problem

**Observation.** The exit collision region has 15 zero-speed samples at 3571–3585,
with later occupancy near X2686 through 3590. Camera stays near 2563. Mario later
reaches X2944 at 3720, reverses, and enters the pipe at 3766 near X2860. There are 45
leftward steps within the normal-engine segment after that turnaround.

**Mechanism / intervention.** The same collision timer couples wall escape to
camera progress. [ScrollLockObject_Warp](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L3118)
and [WarpZoneObject](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L5357)
control warp activation; pipe destination selection uses `WarpZoneControl` and
Mario's low X byte. Start before the exit clip and vary its height/fraction
jointly with the outward-and-return path. Seek activation with a better turn
state, not simply a faster wall escape. The current trace cannot establish the
earliest legal activation because warp control/parser state is missing.

**Watch / reject.** Warp control, scroll lock, parser progress, camera and pipe
selection alongside player motion. First test whether activation can occur with
less outward travel; reject if the earlier return lacks the required warp state.
Score correct 4-1 readiness before 3981 and eventual continuation. This is a
lower-priority lead until the activation threshold is measured.

## How to use these hypotheses

Allocate the next experiment ID; choose one state family and a finite setup
window before generating inputs. Use the existing bounded harness where it fits;
keep any hypothesis-specific inspection code inside that experiment. Extra
observations above are proposed checks, not features already in the harness.

Retain representative candidates with different contact, camera, destination,
velocity and enemy/timer states. Do not merge or discard them merely because
they have equal X, or because one is temporarily behind. Verify promising
outcomes from the original start in pinned FCEUX and use the calibrated finish.

The original recommended next step was hypothesis 1: an earlier-hop/contact experiment in
8-4. No input enumeration, candidate movie, new replay or record promotion was
performed in E006. [Profile and provenance](README.md).
