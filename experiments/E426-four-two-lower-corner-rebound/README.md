# E426 · Re-jump from a lower first-corner landing in 4-2

E311 reaches the intended source pipe on 7161 and the World 8 pipe
on 7711. Playable 8-1 starts on 7933. The comparable earlier route
needs the correct source pipe by 7160, the World 8 pipe by 7710 and
playable 8-1 on 7912. A faster full run needs a pinned original-start
replay through the calibrated displayed axe.

## Starting state and prediction

Use the E311 original-start remake through the normal Y176 floor
on 6766. E137's independently replayed 6771 jump hits the underside
of X448/Y144 on 6778 at X453/Y140. The bump stops vertical rise and
the later foot is already below the first shallow Y144 band when
Mario reaches the X480 wall. E344 tested the isolated X448 brick
with fixed continuation schedules. E317 stops at first head contact.
The distinct question is whether a one-update later bump can create a
normal Y144 footing at X480 with a fresh jump before the low route.

Hold Right+B from 6767 through 6784 and add A on 6772–6782. At the
running cap Mario can sample the same underside on 6779 at about
X455.5625/Y140. If its vertical force and fraction match E137, the
fifth falling sample is Y147 on 6784. At full cap Mario's X would
be 468.0625. The right foot at X+12 then sees the first X480/Y176
tile. Feet can give Y144 support before the right-side probe resets
X speed. That reset may leave the cached running speed available
when a fresh A on 6785 begins a second jump. These are predictions,
including the presence and persistence of the Y144 floor.

## Bounded controller comparison

1. Verify E311 and E137 with pinned original-start FCEUX traces,
   loaded X448/X464/X480 columns and stock `PlayerHeadCollision`,
   `JumpSwimSub`, `DoFootCheck`, `DoPlayerSideCheck` and
   `ImpedePlayerMove` ordering. Check the E137 original-start
   6772 family and relevant E344 evidence for overlap. Play the
   exact schedule and at most 64 changed first-launch schedules
   through 6792 with up to 9,000 native advances. Use fresh A on
   6771–6773 and holds 8–12. Before and after the bump compare
   Right+B, brief coasts, and one- or two-update Left+B brakes
   close to 6783–6784. Retain direct and restored parent controls.
   Score the first post-bump ordinary Y144 support on 6782–6787,
   raw and cached speeds, facing, sides and hold timer. Distinguish
   a head hit without a support, a jump grounded at some other
   height and a support after an earlier horizontal reset.
2. A real distinct Y144 support earns up to 384 second-jump
   schedules from at most four actual starting poses. Try fresh A
   on the first three updates after support for 1–13 updates, with
   Right+B, B only or a brief Left+B, then resume rightward motion.
   Keep both-direction input as an independent grounded or early
   air option. Stop by 6843 and cap this stage at 45,000 native
   advances. Track the next Y112/Y128 foothold, X, camera gap, raw
   and cached speed and exact hold dates. Reuse E375's generous
   running projection only to filter states with no possible late
   carry. The E424 gate on 6843 is X564.125 at raw 40 and 132 or
   more integer camera pixels. Pin the primary support and up to
   one useful new continuation in original-start FCEUX through
   6843 with at most 14,000 advances across the two movies.
3. A timed joint setup earns an ordinary source-pipe continuation
   in a separately documented bounded trial. Require entry to the
   intended 47/0 room, the actual World 8 pipe and playable 8-1.
   Preserve every original FM2 command, player 2 input and both
   opposing direction pairs. Store larger evidence under
   `local/experiments/E426/` and retain useful movies only.

The comparison concerns the first head bump from the original
Y176 running floor and a fresh jump from the resulting Y144
footing. The upper shelf's prior head-contact and no-jump routes
remain outside this scope.

## Results

The opening comparison covers 60 changed schedules and a restored
control in 8,378 native advances. Forty schedules bump the brick
and fifteen reach the Y144 footing. The fifteen group into three
movement states, all on 6784. The stock Right+B opening bumps the
brick on 6779 at X455.5625/Y140 and settles at X467.0625/Y144 on
6784. The side correction drops the raw speed from 40 to 0 and
leaves cached speed 40, camera X356 and hold timer 16. The E137
trace has zero matching landings. Eight archived E344 scout
histories already show the steady footing at identical movement,
camera and block state. The B-only and Left+B preparations yield
two other measured force bytes at that footing.

All three states receive 128 controller schedules through 6843.
Three restored controls bring this stage to 43,362 native
advances. A total of 144 schedules reach Y112 support. The best
position and the widest camera separation come from the Left+B
preparation on 6783 and the fresh Right+B+A tap on 6785. The
pinned [re-jump movie](candidates/lower-corner-rejump.fm2) shows
these samples.

| Frame | X | Y | Raw speed | Cached speed | Camera separation |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 6784 | 467 | 144 | 0 | 40 | 111 |
| 6785 | 466 | 139 | 0 | 0 | 110 |
| 6795 | 468.3125 | 112 | 7 | 7 | 112 |
| 6843 | 552 | 112 | 40 | 40 | 115 |

The two selected movies match pinned original-start FCEUX across
27 and 60 native RAM samples respectively. Their edits affect only
controller 1 in the planned window. The best endpoint trails the
E424 gate by 12.125 position pixels and 17 integer camera pixels.
No schedule qualifies for a source-pipe continuation. The verified
World 8 latch remains 7711 and playable 8-1 remains 7933.

[Opening movie](candidates/lower-corner-footing.fm2) ·
[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E426-four-two-lower-corner-rebound/rebound.py report \
  | diff -u experiments/E426-four-two-lower-corner-rebound/evidence.json -
```

The report reads the ignored E137 and E344 scout archives and
E311/E137 pinned traces. The 384 detailed continuation results
are in `local/experiments/E426/recovery-receipt.json`.
