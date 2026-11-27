# Powered hazard interruption: bounded follow-up

Read-only source and retained-evidence audit, 2026-11-26. **Zero new controller
histories, zero emulator runs, and zero RAM/state modifications.** This extends
the sibling `transition-audit/` prerequisite note; it does not change E051 or
reopen the parked roof/donor work. `facts.json` pins twelve inputs;
`selected-states.csv` copies twenty complete original E025 rows.

**Decision: no input pilot is presently justified.** The source does allow a
powered hammer/firebar to replace an active transition, but the examined routes
do not turn that interruption into an earlier required room or ending. The
specific new closures below are stronger than merely saying damage costs time.

## 1. Side-pipe recovery cannot use injury's early controller calls

Damage writes engine10, state1, TimerControl255 and InjuryTimer8 without clearing
raw X speed (`prg.asm:10583–10610`). At hit+15, TimerControl240 starts shrinking;
hit+16 is the first `PlayerCtrlRoutine` call. The shrink flag prevents movement
dispatch until graphics clear it at hit+51..54. Only zero to three actual
movement updates remain before hit+55 cleanup; normal engine8 control resumes
on hit+56 (`4562–4597`, `4702–4729`, `13757–13768`, `14026–14037`). Background
collision still runs during the controller calls. These are source schedules,
not new injured-player observations. E043's follow-up already establishes the
animation correction; the apparent 39-frame free-movement window is invalid.

The new decisive side-pipe restriction is `ChkGERtn` (`11316–11325`): engine7
returns, and **any engine other than8 also returns**. Therefore an injured
player cannot restore side-entry engine2 on hit+16, even if already aligned at
X low nibble zero. Side contact may still update attributes or the timer before
that check; it does not start the pipe routine. The suspended timer is not
decremented by injury (`SideExitPipeEntry`/`ChgAreaPipe`, `4517–4527`). This closes
the tempting combination of a partly elapsed pipe timer, early injury collision
and a favorable interval phase. It does not rule out an additional, different
engine writer that has not been demonstrated at that contact.

Both hammer and firebar collision themselves reject nonzero TimerControl
(`10375–10414`, `8877–8956`). They cannot repeatedly restart damage during that
same frozen interval. Ordinary enemies and power-ups require engine8
(`10468–10504`), so plants beside an emergence do not supply the special
interruption at all.

## 2. The actual 8-4 room loads do not wait for an interval boundary

`HandlePipeEntry` has no corresponding engine8 guard after background collision;
a still-aligned injured player could enter vertically during the early
controller calls. However it always overwrites ChangeAreaTimer with48
(`11497–11513`). It cannot resume a partially elapsed descent. More decisively,
non-warp castle vertical entry and side exit select AltEntranceControl2
(`4495–4527`). `DisplayIntermediate` skips directly to screen task8 whenever
AltEntranceControl is nonzero (`950–981`), bypassing the seven-interval-tick
screen wait. Initialization also clears TimerControl (`2135–2145`, `2254–2273`).

The unchanged E025 observations agree:

| Entry | Engine | Area-change task0 | Emergence begins | Correct control | Total |
| ---: | ---: | ---: | ---: | ---: | ---: |
|15747|3|15795|15821|15917|170|
|16184|3|16232|16258|16354|170|
|16549|3|16597|16623|16719|170|
|17415|2|17467|17493|17589|174|

All four emerge at Y240 and finish at Y144. E032 independently retains730
successful explicit water entries, all174 frames to correct final-room control.
These counts are old evidence, not new trials and not a claim about every
abnormal engine state.

Consequently, damage immediately before an otherwise available vertical entry
cannot pay back its at-least16-update delayed activation through a21-frame
loading boundary on this path: there is no such wait to bypass. Interrupting a
descent is worse under the same position/destination assumptions, since its full
48 updates must be written again. This conclusion grants an already acquired
power-up for free. It excludes a new position writer, different destination,
different entrance mode, or a cancellation that actually leaves Mario in a
useful earlier world location.

## 3. The remaining emergence-cancellation prerequisite is absent nearby

The first three emergence states contain ordinary plants; those cannot hit
engine7. At the final entrance, the first measured HammerBro is born on17497,
slot4, X4368/Y184. Mario is X4152/Y236, four updates into emergence, and stays
at X4152 until normal control17589. Even granting a hammer immediately and
generously charging both the bro's maximum leftward0.5px and a hammer's1px
movement for all92 remaining updates gives X>=4230, still78px right of Mario.
Actual spawn delay and the hammer's +2px origin only worsen that bound
(`5777–5782`, `5820–5873`, `8316–8337`). This is a bound on that measured room
initialization, not all conceivable altered enemy phases or placements.

At the water exit, the nearest short firebar is centered atX1028; its maximum
radial displacement is40px. The unchanged entry is already X1076.3125/Y112 on
17415 and reaches X1088.125 during the animation. The earlier audit records the
ordinary collision gap and the rendered-OAM caveat. No new close transition
hazard is established here. The nearby later final-room pipe is not a known
useful destination shortcut.

Injury graphics blinking does not retain a stale scroll position for the whole
descent. GameEngine recomputes relative position each update; the injured
graphics path skips odd frames but reaches RenderPlayerSub on the alternating
ones (`4099–4102`, `13757–13768`, `13892–13896`). Thus the hypothetical stale
camera aid is an extra refresh interval, not48 unchecked scrolling updates.
It does not bridge E033's >100px earlier-mouth destination gaps on the ordinary
stationary-X pipe path. A separate writer or graphics-suppression mechanism
would require its own demonstrated prerequisite.

## 4. Ending interruption remains conditional, not a tested route

Clock conversion in StarTask2 can continue while TimerControl suppresses normal
timers (`9587–9651`, NMI `117–141`). This remains a real distinction from pause.
But injury cleanup restores engine8, while engine5 is responsible for recognizing
StarTask5 and moving to the next level (`4592–4597`, `4654–4699`). An ending hit
therefore needs both a reachable hazard and a way to restore the required ending
engine. No affordable such state is present in the saved late8-3 corridor;
its last measured bro is aroundX2973–2975, whereas the pole isX3424. The earlier
audit's no-overlap finding is scoped to those saved states, not a global enemy
transport impossibility.

Growing costs59 nonmoving updates when charged directly; injury also has the
animation interval above. They cannot simply be subtracted from a purported
ending benefit without accounting for existing waiting. In particular, 8-2 has
a measured Bullet Bill wait, so this audit does **not** claim that every powered
route must add59 real frames. Absorbing acquisition/growth into that wait and
carrying the status through8-3 are unmeasured route prerequisites. This possible
accounting does not remove the side-entry guard, reset48, fixed alternate-entry
loading, or missing ending-near hazard.

Repeated background +1 corrections during shrink are possible in principle,
but are not a faster horizontal writer: movement dispatch is disabled and one
such correction contributes at most1px/update. A frozen vertical pose might
make a new contact sustainable; no concrete required-destination or ending
contact using that distinction was found. It should not be credited with the
discarded39-frame acceleration window.

## Reopening gate and smallest meaningful experiment

There is no source-supported new family to run now. A future two-history
overlap/no-overlap pilot would become meaningful only after an original-start
powered setup demonstrates **either** a hammer/firebar that can reach an
emerging player early enough to beat the remaining emergence after recovery,
**or** an ending-near hit plus a concrete engine5 restoration path, **or** a
different position/destination writer during shrink. It must compare the actual
correct next-room/control or calibrated finish, including acquisition and all
added real frames. Merely observing engine10 or a shifted interval is not a
time-gain gate.

All source anchors refer to the pinned verified `prg.asm`. No global optimality,
new complete-run result, or impossibility of an unspecified new glitch is
claimed.
