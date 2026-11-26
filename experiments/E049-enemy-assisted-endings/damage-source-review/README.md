# 4-1 damage-assisted contact prerequisites

Source-only review; compact evidence is committed. No emulator, input family, movie modification or donor
retrieval was attempted. The reported discussion of TASVideos 10643S supplies
an external lead, not a verified input sequence or measured setup in this
repository. Its donor was unavailable; no precise donor behavior is asserted.

## Result

There is no justified pilot from the retained R000 flag approach. Ordinary
shrinking neither supplies a new Y position nor changes the relevant foot/lower
side probes, and the actual approach has no damaging enemy at the flag. In
particular, granting damage at R000's first Y166 base contact does not turn its
descending contact into the rising full-flagpole-glitch contact. This closes
that direct substitution only, not every powered or damage-assisted route.

The next prerequisite would be an actual controller-reachable powered state and
enemy overlap in a different geometry: either a rising Y165–167 contact in the
flag's accepted X band, or a distinct interior support/contact state with a
source-backed path to it. No retained state in this audit meets that gate.

## What damage changes, and what it does not

All source references below are to the pinned `external/smb1-disassembly/src/prg.asm`.

- `ForceInjury`/`SetPRout` at 10587–10610 sets small status, injury timer 8,
  engine 10, state 1 and master timer 255. It does not write X, Y, horizontal
  speed or vertical speed. Small Mario would die instead; a mushroom must
  already have been collected.
- `InitChangeSize` at 4572–4581 changes `PlayerSize` and the animation flag,
  not position. The lower collision point remains Y+24 and both feet remain
  Y+32 for both sizes (`12296–12308`). The upper/head probes differ, but the
  upper side path explicitly skips climbable shaft tiles (`11243–11267`).
  Thus the rejected big-Mario upper-shaft idea is not repaired by injury.
- With damage on frame C, the source schedule has no controller movement on
  C+1…C+15. At C+15, timer 240 falls through to start shrinking. On the following
  controller calls, `PlayerChangeSizeFlag` skips movement dispatch after
  physics (`4699–4729`), while background collision still runs (`4391–4415`).
  Graphics clear the size flag at C+51…C+54, depending on the four-frame phase
  (`14026–14037`). There are at most three moving updates before C+55 calls
  `DonePlayerTask`; ordinary timers resume on C+56. These are source predictions,
  not a measured injury movie.
- Background corrections during the frozen movement interval can still change
  X by one pixel. They cannot be treated as free full-speed movement. A left-side
  correction needs nonpositive raw X speed; positive speed skips that displacement
  (`11547–11589`). The prior claim of 39 free acceleration updates was already
  rejected in E043's `followup-source.md`.

Flag contact can overwrite engine 10: `FlagpoleCollision` checks engines 5/4,
but has no engine-8-only requirement (`11386–11423`). Therefore a future setup
must inspect the actual transition rather than blindly charge a complete injury
animation. Conversely, overwriting engine 10 does not itself clear `TimerControl`
or the size-change flag; it can bypass the ordinary timer-200 `DonePlayerTask`
cleanup. An early flag transition is not proof that the remaining freeze cost
has disappeared.

## Actual R000 flag geometry and the failed direct substitution

Visit 7 of the retained E025 columns places the pole at X3600: ball Y32,
shaft Y48–176, base $61 at Y192, and floor $54 at Y208/224. Ordinary left-side
shaft attachment accepts integer player X3590–3593; the reflected right band
is X3606–3609. These are player-X low-nibble tests, not the probe's nibble
(`11371–11384`, `12324–12363`).

| Frame | Player X | Y | Signed vertical speed | Raw X speed | State / engine |
| --- | ---: | ---: | ---: | ---: | --- |
| 5417 | 3587.9375 | 162 | 4 | 40 | jumping / 8 |
| 5418 | 3589.4375 | 166 | 4 | 0 | jumping / 8 |
| 5421 | 3590.3125 | 176 | 0 | 0 | grounded / 8 |
| 5422 | 3590.25 | 172 | -4 | 255 | jumping / 8 |
| 5423 | 3590.1875 | 168 | -4 | 255 | jumping / 8 |
| 5424 | 3593.1875 | 164 | -3 | 0 | climbing / 5 |

At Y166, a foot samples Y198 in the base and the player's low nibble is 6.
While vertical speed is nonnegative, `DoFootCheck` takes its invalid-foot
impedance tail-jump and returns without running the side attachment check
(`11180–11223`). Both accepted X bands overlap the base with a foot. Damage
preserves the positive vertical speed, and the size change preserves the foot
offset. Freezing this pose therefore preserves the obstruction. A fresh A cannot
make a dry-land midair jump while this invalid-foot state remains ungrounded
(`4910–4942`). Altered moving direction could change an X correction, but does
not remove the foot-before-side prerequisite.

## Enemy and powerup prerequisites are also missing

R000's last Spiny is at X3269/Y184 immediately before it disappears on 5364.
Lakitu changes to retreat state 1 on 5309, at X3382/Y40 with Mario X3318.0625;
it disappears on 5381 at X3310, while Mario is X3497.9375. Frames 5381–5424
contain no active ordinary damaging enemy; the remaining objects are the star
and flag. These are measured route facts, not a bound on manipulated spawns.

`EndFrenzy` sets Lakitu state 1 (`7874–7889`); that state clears the frenzy
buffer and moves it left (`9062–9099`), and `CreateSpiny` requires Lakitu state 0
(`7300–7310`). A damage-at-flag proposal must therefore show its actual retained
enemy/spawn history, rather than assume the baseline Lakitu follows to the pole.

The measured 4-1 layout has mushroom blocks $c1 at X400/Y144 and X2368/Y144.
R000 passes the first above its underside (frame 4140: X395.5625/Y77), so it
does not simply hit it on the inherited trajectory. The later block is near
the frame-4930 X2370.5625/Y142 jump. No hit, collectible mushroom, or powered
continuation is present in these retained states. `SetupPowerUp` uses slot 5,
starts the emerging object in state 1, and collision is enabled only at state
6 or higher (`6050–6139`). That requires five quarter-rate increments, about
20 updates; the first eligible frame depends on the spawn/update phase, before
accounting for actual bounding-box overlap.

## Budget to repay

R000 grabs at 5424, begins star task 2 at 5550, reaches task 3 at 5891 and task 4
at 5923, then correct underground 4-2 control at 6584. It already skips flag
descent. Its grab-to-countdown cost is 126 frames; a hypothetical immediate
full-glitch countdown on grab+1 could remove at most 125 of those frames.
The ordinary same-phase task-4 gate is 5914, but powerup/injury freezes change
the interval phase, so 5914 must not be reused as a fixed absolute threshold.

An ordinary mushroom growth costs 59 updates with no player movement. Completing
the ordinary injury schedule adds 55 updates, though some can make BG corrections
or, near its end, normal movement. If none gives useful progress, those two
animations alone consume 114 of the hypothetical 125-frame reduction, leaving
only 11 before acquisition, positioning and any residual ending cost. This is
a diagnostic budget, not a universal lower bound: useful correction motion,
an interrupted injury, or acquisition before an already-tied earlier section
would change the accounting. All such claims need their actual route evidence.

The existing 64-frame nominal screen-edge ending reduction cannot simply be
reused as a damage payoff either; E043's powered offset audit already charges
the shrinking movement restrictions. A genuinely different ground/flag contact
must be established first, then measured through clock conversion, fireworks,
interval waits and correct 4-2 control. No affordable new contact has been
established here, so no input family or retry of donor retrieval is proposed.

Exact source/trace identities and the selected measured rows are in
`evidence.json`. This compact audit is committed; original trace data remains ignored and local.
