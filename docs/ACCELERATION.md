# Acceleration and collision setup reference

Use this alongside [frame rules](FRAME_RULES.md) and [game-code provenance](GAME_CODE.md).
The mechanisms below come from the byte-identical Japan/USA PRG0 disassembly and
[E017's input experiments](../experiments/E017-acceleration-physics/README.md).
They are useful state interactions, not claims of newly discovered game-wide
glitches or a faster complete TAS.

## The state matters more than the visible speed

Horizontal speed `$0057` is signed, in 1/16 pixel per frame. `$0705` is the
fractional acceleration remainder; it is different from positional subpixel
`$0400`. `$0700` caches absolute speed and can lag collision changes. Also watch
facing `$0033`, moving direction `$0045`, player state `$001D`, running timer
`$0783`, running-speed flag `$0703`, and collision bits `$0490`.

The relevant update order in `PlayerCtrlRoutine` / `PlayerMovementSubs` is:

1. Filter controller directions, then process a possible fresh jump.
2. `X_Physics` chooses speed limits and friction using the existing movement,
   facing, cached speed and running state.
3. Ground movement runs animation/skid logic and updates facing; land-air
   movement normally leaves facing unchanged.
4. Apply friction where requested, move Mario, and update moving direction.
5. Scroll, then resolve background collisions, which may change speed, position
   and grounded state again.

Thus an after-frame RAM snapshot contains values from several stages. A facing
value seen after a frame need not be the one that selected that frame's friction.
E017's read-only instruction snapshots distinguish these stages.

## Prepare facing, then leave the ground

`X_Physics` doubles friction when facing differs from moving direction, including
unusual Left+Right-facing value 3. Running friction is 228/256 raw speed units
per frame, or 456/256 when doubled. Airborne cached speed at least 25 selects the
running limit of 40; jumping too early below 25 selects the walking limit of 24.

A useful sequence after a clip is: reach the threshold on ground, use a brief
Left input to face backward while still moving right, then jump with Right.
The leftward braking branch checks the left speed limit; it does not automatically
clamp positive speed to the walking limit. With a favorable fractional remainder,
Left can leave integer speed 25 intact. The following airborne Right then keeps
the running limit and doubled acceleration.

E017 verifies this application in 4-2: the retained E008 route has speed 25 and
force 200 after frame 6817. Left at 6818 leaves speed 25, force 48 and facing left;
Right+A at 6819 accelerates with 456/256. Full speed arrives at 6827 rather than
6833, yielding 2.4375 pixels at 6843. The extra jump must fit the level geometry;
late recovery hops in 1-2 hit the ceiling/side wall and lose substantial time.

A short Left+Right input is not interchangeable with Left here. Its effective
rightward acceleration can clamp speed to 24, losing the airborne running gate.
Likewise, jumping on the same frame as the intended facing change may skip the
ground-facing update entirely.

## Prepare fractional force while coasting

While airborne at capped speed, holding Right still advances `$0705`, even when
the integer-speed cap discards the carry. Neutral input skips friction and
preserves the remainder. These can produce identical visible motion but different
future braking, boost and collision outcomes.

- At the final 8-4 startup, R000's neutral landing frame preserves force 240.
  Adding Right wraps it to 32 at the walking cap. The next grounded running
  boost then produces speed 25 instead of 26; the tested route loses 0.5 pixels.
- In the 1-2 approach, nine extra Right frames during capped coasting change
  force 196 to 200 without changing X, Y or camera through frame 3548. Different
  later collision ejections produce a 1.9375-pixel local lead. Repairing the roof
  crossing, Piranha timing and return hop preserves a complete route: the
  `coast-threshold-return` movie reaches 4-1 at frame 3981 and independently
  completes in FCEUX at 17,868 displayed frames. Both remain baseline ties.
- In 4-2, force preparation during the last airborne approach, combined with
  earlier landing and retuned braking, advances valid wrong-warp arrival beyond
  E008's result. Measured 8-1 readiness remains 7933, so no frame rule was crossed.

Do not assume that more directional input gives better acceleration. Select the
remainder for the next cap change or collision, rather than maximizing it blindly.

## Collisions preserve useful—and misleading—state

`ImpedePlayerMove` can clear integer speed, eject Mario by one pixel and set
`SideCollisionTimer` to 16, suppressing scrolling. It leaves fractional force and
cached absolute speed intact. For example, R000's 8-4 wall contact has actual
speed 0 but cached absolute speed 38. The next A-only jump uses that cached value
for its high-speed jump profile; neutral airborne input also leaves it cached.
This behavior is already part of the baseline walljump, not automatically a save.

The side-collision bits also mask the next friction input. Left+Right may apply
only the unblocked direction. Avoiding a second ejection can save position while
flipping moving direction and losing the later acceleration multiplier; E017
observed precisely that tradeoff at the raised pipe.

The tested raised-pipe setup comes within 1/16 pixel of entering one frame
earlier. Its 59,616-case ground model reproduces the measured states but finds
no better final alignment in that bounded family. This is a setup-specific
limit, not proof that the missing frame is recoverable or globally impossible.

Changing contact height can be more valuable than changing the final steering
pulse. The grounded state must exist when the fresh A edge is processed, and a
higher jump may avoid the side collision that would otherwise clear speed.

## Filters and limits

Grounded Down combined with a horizontal direction clears the effective horizontal
and vertical direction bits. Raw saved input still reaches the skid/animation
checks, so this differs from ordinary neutral input. E017 exhaustively tested
three-frame combinations in one final-room landing window; these unusual states
did not improve that startup. This is a bounded result, not a general exclusion.

Ordinary land acceleration and the tested baseline stay within raw speed ±40.
The directional clamp branches prevent a simple repeated-input overflow from a
normal starting state. Faster movement would require a different position update,
state transition or glitch—not merely retaining a larger fractional remainder.
Area initialization also clears the final-room speed, force and positional
fraction; ordinary pipe travel does not carry water acceleration into that start.

## How to evaluate a candidate

Keep full starting state and unrestricted masks. Record first full-speed frame,
position, force, facing/moving direction, contact height, camera offset and actual
destination. Check later jump edges, enemy timing and pipe entry instead of
rejecting a lead solely because the inherited suffix fails. Bound each repair.
For pre-final levels, score the correct next playable section. For 8-4, score
and independently verify the calibrated displayed finish. Distinguish an earlier
local arrival, a useful changed state and a full-run improvement.

Source anchors in `external/smb1-disassembly/src/prg.asm`: input/update order
4357–4420; ground/air movement 4735–4802; jump and `X_Physics` 4886–5048;
skid/friction 5058–5135; horizontal movement 6487–6537; collision ejection
11547–11589. The pinned build and source hashes are in `toolchain.json`.

The [post-E017 test plan](../experiments/E017-acceleration-physics/NEXT_TESTS.md)
separates tested bounds from the next landing/input-filter, force-phase and
return-geometry hypotheses. Its 4-2 timing target is conditional on the observed
loading path; no earlier frame rule has yet been achieved.

## E018 follow-up: verified mechanisms without a transition gain

[E018](../experiments/E018-transition-gains/README.md) tested the delayed payoffs
of these states. Omitting Right on 7067 changes force by 28 for the next 43 frames
without changing the other recorded movement/camera/timer fields; the deliberate
input byte differs on 7067. The new residue class still ties playable 8-1 at 7933.

Grounded Down+Right clears LR and UD before movement. When the input frame starts
airborne, both survive to physics; landing can then call pipe entry before setting
the grounded state. FCEUX instruction snapshots confirm this path at 16184, but
the selected movie ties the next room at 16354. End-of-frame LR is cleared by the
engine, so an after-frame zero does not prove input filtering occurred earlier.

The short-hop reversal preserves RunningSpeed 40 through a grounded skid reset,
then uses walking acceleration416/256 in air. All144 tested second jumps qualify
for the running cap, but return-pipe collisions erase the advantage; best changed
water readiness is16740, versus 16719. Geometry remains part of the setup.

At the raised-pipe side collision on16168, holds 3–8 all give Y72; the small-player
side probe adds24 and samples tile row96. More A holding cannot reach the needed
Y≤71 in time. Change the earlier launch/contact state before repeating that idea.
The joint early/late ground model also closes only its explicit flat-ground
prefixes and masks; it does not establish global optimality.
