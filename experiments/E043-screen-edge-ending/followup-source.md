# E043 — Ending prerequisites checked after the offset pilot

This follow-up uses the verified source and existing R000 observations. **No new
movies, emulator runs or controller searches were made.** It separates three
prerequisites from the already reproduced donor ending. None is a game-wide
optimality claim or a replayed alternative route.

## 8-3 needs the castle's star object after a screen-edge wrap

The ordinary R000 8-3 ending grabs the pole on14489, enters engine5 on14550,
and first reaches StarFlagTask2 on14662:173 frames from grab to countdown.
These are rows of the unchanged E025 trace identified below.

The star that processes the ending is a separate enemy object, ID49, created by
the castle parser at world column224/X3584. `CastleObject` creates it at the
appropriate castle-length phase (`prg.asm`3305–3330). Setting StarFlagTask1 in
`PlayerEndLevel` does not itself create that object: the1→2 transition and timer
conversion belong to `RunStarFlagObj`/`GameTimerFireworks`
(4654–4675,9587–9627).

R000's saved rows bracket its actual creation:

| Frame | Camera | Current parser column | Parser task | Relevant active objects |
| --- | ---: | ---: | ---: | --- |
|14460|3230|224|0|Flagpole object48; no star49|
|14461|3233|224|7|Star49 in slot0 atX3584; flagpole48 remains|

The source also supplies a necessary spatial gate. Initialization renders24
columns from page0 (2148–2170); each subsequent32px of accumulated camera scroll
permits another two-column parser set (2538–2575,4144–4159,4193–4205). Thus
camera>=3232 is required to begin columns224/225 under this ordinary area load.
At camera3175, even finishing pending tasks can render only through221. The
columns CSV records223 on14452,224 on14461 and225 on14465. The actual3233 spawn
reflects R000's3230→3233 camera step, not a universal movie-frame timing.

In contrast, the donor-style right switch at the8-3 pole requires camera<=3175:
the pole column is3424, ordinary attachment is3417, and the switch adds14 to3431;
3431−3175=256 triggers the wrap. A normal forward-only camera cannot first load
the later castle star and then return to that smaller camera value. Thus an early
wrapped collision can at most set task1 while the required star is still absent.
It cannot immediately reproduce the donor's task2/countdown event.

After that hypothetical wrap, `PlayerEndLevel` continues to force Right. Its
scroll lock is only cleared after Y>=174 (4654–4665); ordinary camera scrolling
then needs renewed forward progress and parser work. The ordinary high-grab
comparison initially offers173−62=111 frames of nominal ending reduction before
setup, timer/interval and loading costs. It is not a111-frame verified saving.

A conservative conditional catch-up bound illustrates the missing cost. Grant
immediate walking-cap raw24/1.5px per update after wrapping toX<3175, an immediate
unlock, and the full1.5px camera advance once relativeX reaches80. Reaching that
threshold takes at least54 updates; moving the camera from3175 to3232 takes
another38. The high-grab sequence therefore needs at least62+54+38=154 updates
to task2 even before charging the post-creation object update. This leaves at
most19 of R000's173 frames for the offset setup. Actual stair collisions, the
fall, acceleration and the slower camera motion below relative112 only add cost.
This is a deliberately optimistic source bound, not an observed154-frame route;
no hypothetical exact174-frame ending is asserted.

For scale, ordinary126px offset building costs at least75.6 full-speed frames in
the existing motion-block argument. R000 has only7.9 frames above an ideal
ordinary approach: control13122 atX40/raw0 to the earliest pre-grab X3414 gives
`(3414−40)/2.5 + 9.5 = 1359.1` updates, versus its observed1367. Consequently the
new loading requirement cannot be treated as affordable merely because the pole
contact is earlier. A changed full ending would still require clock, fireworks
and comparable next-section timing; none was executed here.

This conclusion is scoped to the ordinary parser/camera and the donor-style
high-grab wrap. An independently demonstrated early object creation, camera
rollback, different ending predicate or other position writer would need a new
analysis.

## A simple right-side low flag approach is not supplied by the last stairs

The E025 loaded columns place8-3's last support atX3280–3295, topY80, and the
flag column at3424: ballY32, shaftY48–176, baseY192. The floor to its right is
Y208. Small Mario stands atY48 on the final support and Y176 on that floor.

R000's latest supported launch is measured at14440→14441:

| Frame | X | Y/high byte | Raw X speed | State |
| --- | ---: | --- | ---: | --- |
|14440|3292.9375|48/1|40|Grounded|
|14441|3295.4375|43/1|40|Jumping|
|14472|3372.9375|221/0|40|Apex; vertical speed0|
|14486|3407.8125|5/1|38|Descending|
|14487|3410.1875|9/1|38|Descending|

The movie holds A for32 frames,14441–14472. Once vertical speed becomes
nonnegative, `JumpSwimSub` selects falling force regardless of continued A
(4755–4799); this is already the maximum ordinary high-speed height fromY48.
There is no dry-ground midair jump (4910–4942).

Small-Mario side probes useX+2/X+13 and Y+24. The lower side check exits aboveY8
(11237–11271). `HandleClimbing` accepts player-X low nibble6–9, **not the probe's
low nibble**: `BlockBufferCollision` returns the player's own coordinate
(11371–11384,12295–12363). Consequently the dangerous shaft alignments are
3414–3417 from the left and3430–3433 from the right.

Granting uninterrupted raw40, the latest support can reach at mostX3410.4375
on jump update47, when Y is already9. It would need57 updates to clear the far
band atX3434, whereas the descending Y<8 interval ends after update46. Earlier
launches from the same or lower support cannot increase this horizontal reach.
The proposed ordinary jump over the pole, landing on its right, and reversing
is therefore blocked before its turnaround cost even matters. The last1-1
support/pole geometry is identical translated−256; the same prerequisite fails.

Even granting arrival on the right floor, the immediate fast low jump left has
a second obstruction. With cached speed>=25, its first two rising heights from
Y176 are171 and166. To avoid the base on the first update, the left side probe
requires integerX>=3438. At the2.5px speed cap, the second update cannot reach
farther left than3435.5, outside the required3430–3433 shaft band. If the first
update instead enters the base, negative speed causes a+1 ejection and raw-zero
reset, preventing the needed second-update displacement (11547–11587).
Moreover, at3430/3431 the rising head probeX+8 hits the shaft, sets vertical
speed1, and the foot-impedance path returns before side attachment. Ascending
Y165–167 right attachment would need3432/3433, or a different setup that avoids
this ordering (11148–11223).

This is a reachability obstruction for those two simple approaches, not proof
that a right grab could never end the level quickly. Flag attachment forces
facing1 and snaps to the pole's left side while preserving incoming moving
direction (11386–11456). A hypothetical Y165–167 grab from the right could first
clear bit1 with a+1 foot correction, then allow forced Right to establish moving1
and clear bit0 on a later invalid-foot check. That conditional mechanism could
avoid the two24-frame climbing waits; it has not been replayed. An inside-base
clip, an alternate bounce/support, or another position writer remains outside
the simple-route closure. Ordinary Y162–164 contact is separately covered in
[the low-contact assessment](low-contact-source.md).

## Injury calls the controller during shrink, but mostly cannot move

The earlier observation that injury engine10 calls `PlayerCtrlRoutine` while
TimerControl is239..201 is correct. Treating all39 calls as movement updates is
incorrect. The decisive source ordering is:

- Damage sets engine10, state1, TimerControl255 and InjuryTimer8 without clearing
  raw X speed or RunningTimer (10583–10610). NMI freezes ordinary frame timers,
  including SideCollisionTimer and RunningTimer, while TimerControl counts down
  (117–141).
- At TimerControl240, `PlayerInjuryBlink` reaches `ExitBlink` with Z set. Its
  `BNE` is **not taken**; it falls through to `InitChangeSize`, sets animation0,
  sets `PlayerChangeSizeFlag`, and flips size (4562–4581).
- `PlayerMovementSubs` calls physics but skips the entire movement dispatch while
  that flag is set (4702–4729). BG collision still runs afterward (4391–4420), so
  an actual background correction can still add at most1px per update.
- Graphics advance shrink animation only on FrameCounter mod4=0 and clear the
  flag on its tenth increment (14026–14037). Injury's odd-frame graphics skip
  does not remove those mod4=0 increments (13757–13768). Movement precedes this
  graphics update (4090–4102).

If damage occurs on frameC, shrink begins atC+15. Its flag clears atC+51..54,
depending on the four-frame phase. Only **0–3 actual moving updates** remain
before C+55/TimerControl200 calls `DonePlayerTask` without movement. The first15
updates and that final update are16 immobile updates. Normal timer countdown
resumes atC+56. This is source arithmetic, not an observed damage trajectory.

Therefore a side timer16 at the damage frame does not supply39 updates of free
acceleration. The36–39 controller calls blocked by the animation can only build
offset through ordinary one-pixel BG corrections; the last0–3 updates can move.
The mushroom growth also costs59 non-moving updates (4548–4558), before any
acquisition or collision-alignment cost.

As a deliberately generous conditional budget check, grant all3 final moving
updates and all15 following timer-live updates raw40 with no acceleration cost:
45px of free separation. Under the ordinary-offset assumptions of
[the existing bound](offset-cost-bound.md), the remaining126−45=81 pixels cost
at least48.6 full-speed frames. Adding growth59 and damage's16 immobile updates
gives123.6 frames before acquisition. Even granting another5px for boundary/cache
slack leaves120.6. This exceeds even the111-frame nominal grab-to-task2 reduction
above, before requiring the tighter next-section boundary; it is not a newly
replayed or globally optimal timing bound. Injury's stale graphics cache,
different collision geometry while powered, and any alternate position writer
require explicit treatment in a broader claim. The independent star-loading gate
above further removes the assumed immediate8-3 countdown payoff.

## Evidence identity and limits

All source line numbers refer to `external/smb1-disassembly/src/prg.asm` at SHA256
`01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`.
The8-3 object data is `external/smb1-disassembly/src/levels/objects.asm`,
`L_GroundArea2` at119–133, SHA256
`b9fbea0d03404a66977e3f4f400db56e48ece23f104da5e5d383683573b3198b`.

Existing local-only observations are
`local/experiments/E025/fresh-r000-001/trace.csv` (SHA256
`558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c`)
and `columns.csv` in the same directory (SHA256
`4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477`).
Column numbers in the CSV are16px units; rows areY32,48,...224. The parent is
`movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
The measurements above are existing R000 observations; modified trajectories,
right-side attachment and injury recovery remain source predictions. There are
zero additional executed histories or timing promotions from this follow-up.
