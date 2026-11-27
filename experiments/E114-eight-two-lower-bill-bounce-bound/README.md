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
