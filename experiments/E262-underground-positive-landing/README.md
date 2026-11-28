# E262 — Preserve positive speed on two underground wall landings

R000 starts playable 4-1 on 3981 and 8-1 on 7933 and reaches the displayed
axe on 17,868. Compare a local collision technique in both underground clips.
Speed on the landing is a diagnostic. Any route gain requires a correct
earlier playable split and original-start displayed-axe verification.

## Matched starts and hypothesis

Use the pinned [E099 early crossing](../E099-one-two-wall-contact-search/candidates/early-crossing.fm2)
through 3585 and [E254 force-252 clip](../E254-four-two-compensated-clip-approach/candidates/late-phase-4.fm2)
through 6795. The first is X2686.3125/Y62 and the second is X478.3125/Y127.
Both have raw speed zero, force 252, leftward facing and movement, and the
left side masked by the wall. Their inherited neutral update lands at Y64
and Y128 respectively, receives a one-pixel east correction and leaves
raw speed zero.

`DoFootCheck` uses the shallow Y range to land, then the first side sample
can see the solid tile to Mario's left. `ImpedePlayerMove` preserves
positive speed on that side. A Right+B update during the landing could
reach raw +1 with the same grounded state. This exchanges the eastward
one-pixel correction for earlier acceleration and may change the next
grounded or fresh-jump update. E097 observes positive movement on a later
1-2 update. E254 and E255 do not vary 6796 on the selected force-252 setup.

## Fixed input comparison

At each site, independently use either the inherited neutral or Right+B
for the first landing update, and the inherited input, Right+B or
Right+B+A for the next update. Keep every other row unchanged, including
commands and controller 2. These are six policies per site including the
unchanged controls. Replay from power-on in pinned FCEUX, using complete
RAM from 3585 through 3643 and 6795 through 6843. If a batch needs a
single-emulator fallback, use each unchanged original-start movie to
establish the exact branch, compare complete restored RAM and validate a
selected changed path with a direct fresh playback. Restore each area
from its own controller prefix.

Compare actual signed speed, force, side timer, facing, landing, first
full running speed, net position and camera offset. Preserve any new
positive landing even if its fixed follow-up is slower. A result that
improves the inherited phase at the end of a passage earns a separately
scoped downstream pipe trial. Keep exhaustive state and trial movies
under `local/experiments/E262/`.
