# Missing pole flag: height-preservation gate

Source-only review, 2026-11-26. Zero new input histories, emulator launches or
manufactured states. Source anchors refer to the verified
`external/smb1-disassembly/src/prg.asm`. The force reviewer owns post-wrap
collision and the complete payoff; this note establishes the earlier handoff.

**Y149–151 survives before the switch.** The same sufficient source argument
extends to Y149–159. Actual slot pressure, initial contact and camera separation
have not been demonstrated together, so this is not a reachable candidate yet.

## Conditions and exact update order

Assume small Mario, Y high byte1, master timer0, no pause or extra interruption,
and a first grab from a nonclimbing state. The shaft stays loaded. Slot5 must no
longer contain ID48 by the next engine4 update, for example after a genuine
CastleObject fallback. Camera separation must keep the attached position on the
right until its first +14 climbing switch.

For a clean rising initial grab, pre-X=flagX−10 or flagX−9 keeps head X+8 outside
the shaft while the lower right-side probe X+13 reaches it. Player X nibbles6/7
pass the thin-shaft test (11370–11384). Let C be that first contact update:

| Update | Source consequence |
| --- | --- |
| C | The nonclimbing movement path sets ClimbSideTimer24 (4716–4725). Shaft contact installs engine4, state3, facing1 and ScrollLock, and snaps X to flagX−7 (11386–11460). It does not write Y. A slot5 ID49 makes the later FlagpoleRoutine return at its ID48 test (5466–5473). |
| C+1 | NMI reduces the climb timer to23. NoFPObj increments engine4 to5 and returns without PlayerCtrlRoutine or BG collision (4631–4647). |
| C+2 | PlayerEndLevel forces Right only (4654–4656). With state3 and no Up/Down, climbing physics sets vertical speed and force0 (4880–4910). ClimbingSub adds zero to the inherited fractional dummy, with no carry or Y displacement (4805–4822). |
| C+2…C+23 | The climbable-foot and lower-side reattachment path below preserves Y/state3 and the attached X. The climb timer continues decrementing. |
| C+24 | Its first expiry permits the +14 right climbing switch (4823–4854). The empty NoFPObj update still consumed a timer decrement, so it does not postpone the switch to C+25. |

These offsets count uninterrupted ordinary updates. A pause or rendering overrun
would require observed movie-counter alignment. Replacement at the end of C also
works for this handoff: while ID48 still exists, the ordinary FlagpoleRoutine
keeps a middle-height contact in engine4; the next update finds it replaced.

## Why the shaft does not round the height

At snapped X=flagX−7 and Y149–151, the left foot is outside the pole and the right
foot sees shaft `$25` at Y181–183, metatile row176. `ChkFootMTile` tests climbable
tiles **before** vertical speed and the low-Y nibble. `$25` passes the `$24`
threshold and goes straight to the side check (11180–11210,11596–11603). It does
not land at Y144 and does not impede movement at the shaft.

After the X snap the head may overlap shaft, but vertical speed0 skips its upward
collision response (11152–11158). BG collision temporarily changes state3 to2;
the lower side at Y173–175 then reattaches. Engine5 takes FlagpoleCollision's
direct PutPlayerOnVine branch, restoring state3 and X without writing Y
(11108–11118,11386–11389,11428–11460). The moving-direction updater preserves the
incoming direction at raw horizontal speed0 (4394–4403).

The same argument holds for Y149–159: feet remain in shaft row176 and the lower
side stays in shaft rows160/176. Nibbles5–15 would become invalid-foot cases only
after the foot tile changes from climbable shaft to solid stairs. At Y160/161,
feet instead reach the solid base row192 and round to160, reproducing E050's
ordinary obstruction. Y145–148 can stay attached but have landing nibbles1–4
against the wrapped solid, so they do not meet the proposed invalid-foot gate.

A descending first contact also takes the climbable-foot early return and
skips the upward head response. Rising X=flagX−10/−9 is the clean sufficient
condition audited here; no reachable descending setup is asserted.

The retained 8-2 columns200/201 have stair `$61` in row176; its pole column216
has shaft `$25` there and base `$61` at192. The force review determines the
post-wrap displacement, ending bit and timing budget from that geometry.

## Initial star state, clock and music

CastleObject writes the chosen slot's X/page, Y-high1, flag1, Y144 and ID49
(3318–3330). It does not reset StarFlagTaskControl, enemy state or either timer.
Ordinary prior initialization supplies task0. ID49 dispatch does not run the
pole object's handler; FlagpoleRoutine returns on the changed ID. The inherited
pole state/timers therefore do not select a different initial star task.

At task1, GameTimerFireworks reads the live clock's final digit and explicitly
sets FireworksCounter plus the star's Enemy_State, then advances task2
(9601–9620). Thus stale pole state is replaced before fireworks use it. On task3
the star overwrites its own interval timer with6 before task4 (9695–9712).
Inherited timers do not bypass that wait with a single star.

FlagpoleCollision still queues Silence and saves the pole sound on C. NoFPObj
does not play/clear that saved slide sound. PlayerEndLevel queues win music only
after Y>=174 with ScrollLock still set (4657–4666). A preserved middle-height
ending can consequently begin its star countdown before that music trigger;
whether it stays absent or is queued later depends on the complete post-wrap
pose. Source prediction of a missing win-music trigger is not a measured saving.

Replacement does not initialize or reset ClimbSideTimer: its normal24 comes
from the player's nonclimbing movement path, not from the pole object. A delayed
castle load after the grab must account for FlagpoleCollision erasing cannon
Bills from slots0–4 (11397–11401,3143–3157); pre-grab occupancy is not necessarily
available afterward.

Source hashes and selected retained geometry are in evidence.json. There is no
new gameplay or timing result. The next gate is actual controller-reachable
slot5 replacement plus this middle-height pose and the required separation.

## Alternative pole removal: ordinary 4-1 writers

This additional source/retained-terrain check asks whether NoFPObj can be reached
without five-slot CastleObject fallback. The general answer is that direct
power-up or vine setup would replace the pole object. The inspected 4-1 route
does not supply an affordable late trigger for those writers.

| Candidate operation | Actual source restriction |
| --- | --- |
| Fireball hit | FireballEnemyCollision visits only slots4…0 (10226–10243), so it cannot hit the pole in slot5. |
| Moving shell / enemy collision | EnemiesCollision rejects either participant with ID>=21 (10740–10776), including pole48. The pole has no normal-enemy collision handler. |
| Walking the pole offscreen | ID48 dispatches NoRunCode; its separate FlagpoleRoutine calculates/draws offscreen bits but does not call ordinary erasure. Its sprite-only path is not the normal EnemyGfxHandler death/erase path. |
| Global enemy clear | KillAllEnemies and KillEnemies both visit only slots4…0 (9251–9259,3143–3157). FlagpoleCollision's Bill clear therefore preserves slot5. |
| Power-up or 1-up block | SetupPowerUp writes ID46 and the rest of slot5 directly (6050–6082). This really could remove ID48, but needs a usable block hit after the pole is created. |
| Vine block | VineBlock explicitly selects slot5 and Setup_Vine writes ID47 (6294–6298,5573–5594). Ordinary room-entry vine setup follows initialization, which has already cleared the prior pole and terrain. |
| Piranha spawn | VerticalPipe checks carry from FindEmptyEnemySlot and skips spawning if slots0–4 are full (3431–3434). It does not use the fallback slot5. |
| Jumpspring spawn | Jumpspring does ignore the full-slot carry and can write ID50 into slot5 (3734–3749). That still requires five occupied ordinary slots and a later spring record; 4-1 contains no spring. |
| Frenzy / ordinary enemy spawn | The active slot5 flag prevents entering the empty-slot allocation path. Ordinary enemy data also does not contain a direct power-up/vine/flag/star spawn record in the audited 34 streams. |

For 4-1, retained visit7 contains only three slot5-producing item tiles:
mushroom `$c1` at X400/Y144, hidden 1-up `$60` at X1472/Y80, and mushroom `$c1`
at X2368/Y144. There are no vine or spring tiles. The nearby X3520/Y144 block
is `$58`, a coin brick. Its block-code table selects CoinBlock, not SetupPowerUp
(6260–6298); reaching 100 coins increments lives and does not spawn an item.

The ordinary parser requires camera at least3232 to render the flag's column225.
R000 first records the pole in slot5 at frame5324, camera3243 and MarioX3355.5.
Thus the last item block at2368 is already864 pixels left of even the necessary
camera threshold, outside the ordinary forward-only reachable screen. Waiting
or building more rightward separation does not move that block back on screen.
This is an ordinary parser/camera constraint, not a statement about an unshown
new backward-camera writer or room-entry route.

There is also no delayed item-spawn callback to carry from that earlier block.
PlayerHeadCollision calls BumpBlock, which dispatches the item setup in the same
collision call (6170–6223,6245–6298). Subsequent block animation does not postpone
SetupPowerUp until after the pole loads. A power-up already alive when the pole
parses is itself replaced by FlagpoleObject's ID48 write; its old movement
handler no longer runs through ID48 dispatch.

This closes these specified ordinary removal operations on the inspected 4-1
geometry. It does not reject all possible special-slot or parser mechanisms.
Five-slot castle fallback remains the concrete unresolved creation gate; a new
actual late item, spring, allocation or camera writer would reopen the cheaper
removal question. Selected rows and hashes are in writer-evidence.json.

The independent payoff review is at
`../nofp-payoff-review/README.md`. It also examines a distinct **late** overwrite
after an ordinary engine4 update has cleared the climb timer; the C+24 schedule
above assumes early replacement and must not be applied to that later variant.
