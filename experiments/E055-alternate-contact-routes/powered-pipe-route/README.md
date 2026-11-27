# Powered pipe-route audit

Source/retained-terrain audit,2026-11-26. Required workflow/current progress and
the E053 powered geometry/results were read first. No new controller histories,
emulator launches, ROM/RAM edits or external retrievals. Parked bonus-roof and
blocked independent-review work remain excluded. `audit.py` pins11 inputs and
checks332 loaded8-4 columns plus selected normal4-2 terrain and R000 states.

## Conclusion and cost scope

No concrete powered pipe route with demonstrated payoff above acquisition cost
was found. Retain the exact brick-breaking distinction below, but do not spend
a generic powered steering grid on unchanged pipe probes. This is not a claim
that a different powered setup or route is impossible.

E053's actual8-2 catch cannot fund later geometry with the assumed free Bill
wait: even instant running after growth delays useful cannon flight by80 frames,
and the ordinary Bill/contact bound misses the favorable ending opportunity.
Any proposed8-4 saving must include that upstream route cost. A different early
acquisition needs its own measured next-section cost;59 growth updates alone
are not a complete net cost, nor free time by assumption.

## Crouch/jump does not change the pipe thresholds

Crouched big Mario selects the same background probes as small Mario:
headX+8/Y+18, feetX+3/+12/Y+32, sidesX+2/+13/Y+24
(`prg.asm`11131–11151,12295–12308). Standing big changes head toY+4 and upper
sides toY+8, while feet and lower sides remain unchanged. The grounded Down
filter clears directional bits if horizontal input is also held
(4379–4390); crouch is selected on ground and retained in air (4702–4712).
It cannot be freely toggled mid-jump to alternate collision heights. Jump
physics are shared (4910–4990).

| Actual obstacle | Required ordinary geometry, either size |
| --- | --- |
|normal4-2 pipe1152–1183, top160|lower-side clearanceY<=135; top supportY128|
|normal4-2 pipe1248–1279, top96|lower-side clearanceY<=71; top supportY64|
|normal4-2 entrance1344–1375, top160|top supportY128; foot entry integerX1348–1356|
|8-4 raised entrance2432–2463, top96|lower-side clearanceY<=71; top supportY64; entryX2436–2444|

Power does not remove the lower-side reset or create a higher foot support at
these walls. Standing adds upper contacts; crouching removes those additional
contacts back to the small geometry. The enemy box still gains one horizontal
pixel per side, including crouched, but E053 already audited its actual
paratroopa-contact prerequisite. It is not a free pipe-clearance change.

## Real difference: crouched brick breaking in normal4-2

`PlayerHeadCollision` chooses breakable state from **PlayerSize**, regardless of
crouch. Crouch only affects its head/block-position offset (6149–6223).
Therefore crouched big Mario can hit the same ordinary brick as small Mario
but remove it. `BrickShatter` sets player vertical speed−2, whereas an ordinary
small bump sets0 (6251–6264,6320–6338). Item/hidden blocks override this with
unbreakable block behavior for both sizes. This is a source-supported new
terrain change, not an observed powered route.

The retained direct-recovery small route hits ordinary brick82 at
X640–655/Y80 on6857: MarioX641.8125/Y77, headX649/Y95. Substituting a crouched
powered pose would shatter that one brick. It does not remove the continuous
ceiling: the next column656–671 still contains82, and BlockBounceTimer16
prevents another immediate block action (11166–11170,6202). With unchanged
2.5px/update motion, the head reaches the next column in three updates. Even
granting two upward pixels per update after shatter, headY remains at least89,
still in row80. A simple uninterrupted jump through this interior ceiling is
therefore not established by the first shatter.

The last ceiling brick752–767 before gap768–799 is a geometrically different
place where breaking one block could preserve upward movement into open space.
However it does not remove the **current measured bottleneck**: small Mario's
existing `upper-a6901` already crosses that gap, lands6921 at
X801.8125/Y112/raw40, and preserves47.875px of lead over E017 through7055.
The later ordinary second-pipe continuation also clears the higher pipe and
lands7111 atX1276.75/Y64/raw40, retaining47.8125px. Its remaining camera
separation112.75 is insufficient for the intended wrong warp. Brick breaking
at the earlier gap has no demonstrated additional payoff over these states.

R000 already reveals the mushroom atX448/Y144 in this normal4-2 section;
`facts.json` retains its first active/first state6/last active rows. That is an
available acquisition lead, not a catch or an affordable powered route. The
subsequent pipes themselves are solid, not breakable bricks. A useful new route
would need a specific powered contact that preserves the required camera
separation through actual pipe loading, then beats playable8-1 at7933.

## 8-4 support and finish limits

The inspected332 loaded columns contain no ordinary breakable-brick rows.
The hidden coin atX2400/Y144 is the only relevant candidate new support. Big
Mario can meet its head-height condition14 pixels earlier vertically, but a
head bump does not put Mario on top: both sizes still need feet atY144
(playerY112) and the same horizontal approach to use the activated block.
The E044 saved16114/16163 states retain hidden5f, which supplies no support.
An affordable activation-and-landing route has not been demonstrated.

Standing height also introduces ceiling contacts on existing R000 trajectories,
such as first-room positions15274/X117/Y43 and15719/X1230/Y104. These are
counterfactual probe comparisons against retained terrain, not powered replay.
They do not show an earlier useful landing; crouch restores the small head
path. Ordinary pipe arrival still clears movement state, and the final axe
uses the shared foot probes (11208–11214). No earlier axe threshold follows
from size alone.

Reopen only with a concrete powered-only contact/terrain sequence, its native
controller-produced setup, the correct loaded-room continuation and a payoff
large enough to cover the actual acquisition route. No trial is proposed by
this bounded audit.
