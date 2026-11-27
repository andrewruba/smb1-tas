# E114 — Bound the 8-2 lower Bullet Bill's bounce into the flag

Parent R000 finishes at 17,868 displayed frames and reaches playable
8-3 on 13122. The same no-fireworks ending can catch an earlier
interval if the six-interval timer is written by 12828. At the
observed clock-339 phase, that path needs the rising low flag
attachment by 12455. See the [ending timing](../E050-eight-two-screen-edge/timeline-review/README.md).

E016's earlier departure reached the existing lower Bill sooner
but grabbed the pole too high to skip the castle walk. E065's
two-Bill donor also uses the lower Bill for the final upward
contact. Test the strongest distinct same-Bill proposal first.
A stomp on ascent can keep the old jump's weaker upward gravity
when A remains held. It may permit a longer horizontal approach
from the Bill than the four updates used in R000.

## Finite source and replay check

Use the pinned PRG0 `JumpSwimSub`, `EnemyStompedPts` and
`ImposeGravity`. The stomp writes signed vertical speed −3 and
keeps both vertical fractions. While rising, normal dry jump
physics retains its current gravity or sets the paired falling
gravity. Holding A later preserves the force already selected.

Grant the last airborne stomp any starting Y up to the ordinary
floor at Y176, both fractional bytes, and each of the three dry
jump profiles. For each profile permit the falling gravity from
the outset or from any later update, including never releasing A.
Keep the greatest height coordinate for each identical upward
velocity and gravity phase. Follow only still-rising states because
the feet at Y165–167 are inside solid terrain and the nonnegative
vertical-speed path exits before the side probe. Stop after 26
updates or after all states cease rising. Test the byte recurrence
against R000's final bounce and both E065 donor contacts in the
existing original-start pinned FCEUX traces.

Combine the last possible rising attachment update with the exact
small-Mario and Bill horizontal box offsets, the lower Bill's
maximum inherited fraction, its 1.5-pixel per-update motion, and
Mario's immediate 2.5-pixel pace from the stomp. Also report the
sensitivity to one extra capped movement update without changing Y.
Compare the latest permissible launch with the earliest player
position at the cannon's rightward acceptance threshold. Give Mario
two raw speed units per update from the measured 8-2 start
and the cap of 40 thereafter, ignoring all terrain and enemy costs.
The earlier gate and the local cannon threshold are separate checks.

This bounds the final airborne bounce from the normal lower cannon
on the cited ending path. A different launch origin, powered
collision box, lower-floor route, later bounce or other position
writer requires its own check. The arithmetic uses existing
controller-only replay observations and adds zero gameplay trials
or emulator invocations. If the relaxed launch is reachable, a
controller experiment needs a separate committed definition.

```sh
python3 experiments/E114-eight-two-lower-bill-bounce-bound/check.py
```

## Result

The byte recurrence matches all 18 checked updates across R000's
lower bounce and the two E065 donor bounces. The relaxed model
allows at most eight updates between an airborne stomp starting
at or above Y176 and a still-rising Y165–167 attachment. At nine
updates the highest still-rising Y coordinate is 164.

For an attachment on 12455, eight updates of full running speed
require the stomp on 12447 or earlier, with the Bill at integer
X3416 or farther right. Even with the maximum launch fraction,
this requires rightward flight by 12208. On that frame ordinary
Mario is bounded at X3088.75, 8.25 pixels short of the cannon's
X3097 acceptance threshold. The earliest possible qualifying X
under the generous movement bound is 12212.

Granting one additional capped movement update while holding Y
fixed permits a shot on 12209. The corresponding Mario position
still falls 5.75 pixels short. This leaves the earlier ordinary
lower-Bill route without a viable launch under the modeled
conditions. An earlier or farther-right actor, different low
contact, or different ending would change the calculation.
No new input movie, timing split, or finish was produced.

[Compact evidence](evidence.json)
