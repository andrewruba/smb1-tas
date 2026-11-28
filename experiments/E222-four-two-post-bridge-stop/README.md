# E222 · Bound an ordinary camera stop after the 4-2 bridge

The [E218 running transfer](../E218-four-two-first-strip-coast/candidates/running-transfer-coast.fm2)
reaches X915.8125 at raw speed 40 on 6982. Camera X784 gives 131
integer pixels of separation. The observed ordinary source route
needs 132 to reach the pipe mouth at X1348 with camera at most 1216.
The target is a correct 47/0 source latch by 7160. Actual World 8 pipe,
playable 8-1, and displayed axe timing would determine a time gain.

## Saved approaches

The pinned [E128 lift crossing](../E128-four-two-clip-steering/candidates/early-lift-crossing.fm2)
reaches X1072.25 with 131 camera pixels on 7045. The lift at X940 is
the descending platform, ID `$27`. Its horizontal scroll contribution
stays zero. The separate [vine-bearing approach](../E128-four-two-clip-steering/candidates/plant-free-approach.fm2)
reaches X1339.6875/Y128 at speed 40 on 7152 and retains the same
131-pixel separation. E128's zero-scroll control enters on 7160
at camera X1217 and changes from 47/0 to 66/8 on the latch update.
These are independently replayed E128 routes. The pinned E218
observation ends at 6982.

[E192](../E192-four-two-pipe-ledge-offset/README.md) already produced
a deeper Y117 foot correction on the ledge between the earlier pipes.
Its earlier-start relaxed recovery falls one pixel short of X1336.625
on 7152. [E148](../E148-four-two-far-brick-recontact/README.md) covers
returning to the X1280 strip. The six-slot destination stall studied
in [E054](../E054-route-prerequisite-audit/normal-four-two-slots/README.md)
is a separate source-parser mechanism.

## Optimistic stopping comparison

Use the exact pinned E218 state on 6982, then grant cap speed until
one ordinary collision sets raw speed to zero. The arithmetic uses
sixteenth-pixel units. Grant 2.5 pixels of movement and the subsequent
one-pixel west correction on that first update, for a net advance of
1.5 pixels. This also bounds an ordinary east correction, which
requires nonpositive raw speed and gives at most one pixel east.

For the remaining updates through 7160, grant any sequence of
rightward acceleration by two raw units up to 40, east corrections
of one pixel with a reset, or running steps followed by a one-pixel
west correction and a reset. Retain only the greatest forward
displacement per raw speed. This screen grants the effective Down,
feet and destination required to latch. Its position bound permits
the full ordinary movement on the latch update before any correction.
The modeled corridor allows a single stopping correction per update
and no horizontal displacement from a platform or a vine.

At uninterrupted cap, E218 would reach at most **X1340.8125 on 7152**.
That leaves 4.1875 pixels above the relaxed ordinary approach threshold
of X1336.625 from [E210](../E210-four-two-airborne-source-entry/README.md).
Even with the extra allowances for repeated corrections, a first
stop on **7152** reaches at most **X1347.8125 by 7160**, short of
X1348. Every earlier first-stop frame also falls short. Only first
stops on 7153–7160 reach the mouth in the horizontal relaxation.

### First eastward correction

An eastward `ImpedePlayerMove` correction requires raw speed zero
or leftward. In ordinary dry 4-2 movement `X_Physics` selects right
caps of 40 or 24. The greatest doubled friction is 456/256, so
`ImposeFriction` changes raw speed by at most two units per update.
`GetPlayerAnimSpeed` can zero raw speed during a skid when the
cached absolute speed is below 11. E218 begins with raw and cached
speed 40. Before the first reset, normal movement preserves their
agreement while moving right.

Grant an immediate drop from 40 to 24, two units of braking on
every following update, and a free skid from raw 10 to zero. The
fastest braking speeds under these allowances are 24, 22, 20, 18,
16, 14, 12, 10 and 0. They lose 14 pixels relative to cap. Credit
a one-pixel east correction and instant cap speed afterward. Even
then the 13-pixel net cost exceeds the 12.8125-pixel margin from
the cap projection to X1348 on 7160. A first eastward correction
can reach at most **X1347.8125 on 7160**, at any height. This
calculation assumes no prior speed reset or outside displacement.

## Source geometry and same-update limits

With at most seven updates left after a late stop, the model needs
post-stop X1341 or farther east. The pinned source buffer has empty
space at Y144 across X1312–1375. In this corridor the source pipe
has top metatiles `$10/$11` at X1344/1360 and Y160. Its body is at
Y176 and Y192. The floor is Y208, and the overhead row is Y32.

The small-player feet sample X+3 and X+12 at Y+32. Both pipe-top
metatiles are in range together at integer X1348–1356. A normal
landing samples the top at Y128–132 and can call `HandlePipeEntry`
with effective Down. The deep descending foot branch at Y133–143
returns through `ImpedePlayerMove` before the pipe-entry call. In
the saved terrain, continuing down from there reaches no new
support that can get Mario back to the pipe top in seven updates.

The side sample at Y+24 can meet the pipe top from Y136, including
during a rise. `ScrollHandler` runs before the background samples.
A normal top support can call `HandlePipeEntry` before the same
update's side checks, so a correction after the latch cannot undo
camera movement that has already happened.

### Follow-up on a rising westward contact

While Y speed is negative at the foot check, `DoFootCheck` skips
the ordinary landing and deep foot correction. For small Mario,
`DoPlayerSideCheck` tests X+2 first with collision kind 2. Both
small-player side probes use Y+24. A solid source-pipe tile at
X+2 ends this check. With rightward speed, `ImpedePlayerMove`
then preserves X and raw speed and clears the left collision bit.
The X+13 probe, which can push Mario west and reset his speed, is
tested only when the X+2 probe finds air at this pipe face.

For the saved source pipe, the X+13 probe meets the west face while
X+2 is still in air only at pre-collision integer X**1331–1341**,
inclusive. The rightmost fractional position is X1341.9375.
The one-pixel west correction leaves X**1340.9375** or less.
The pinned source tables and block buffer reproduce the same
range on the pipe's top and both body rows.

The earliest first reset still allowed by the horizontal comparison
is 7153. From raw speed zero, seven ordinary updates at the relaxed
acceleration limit of two raw units reach raw 14, still below one
pixel per update. Grant one full pixel east on every update,
including an ideal pipe landing with Down on 7160. The result
reaches at most **X1347.9375**, **1/16 pixel short** of the mouth.
Later contacts leave fewer updates. Even a return to the required
Y128–132 band with the correct destination would lack the position
to latch. A sample whose vertical speed has reached zero uses the
earlier descending foot geometry.

The actual E128 plant-free route is grounded at Y128 from 7150
and reaches X1339.6875 at raw 40 on 7152. Its next normal cap step
would reach X1342.1875, and a two-unit brake would still reach
X1342.0625. Either position is already in the X+2 probe's range
if the side sample is low enough. An earlier brake could get into
the west-face interval, whose recovery bound still applies. The
conclusion applies to a single ordinary correction per update at
the saved small-player source-pipe face and the two measured approach
budgets.

This reads existing pinned observations and the verified
disassembly. It runs no controller histories and claims no earlier
split. The [compact evidence](evidence.json) records the terrain,
archive hashes and per-frame late position limits.

```sh
python3 experiments/E222-four-two-post-bridge-stop/audit.py \
  | diff -u experiments/E222-four-two-post-bridge-stop/evidence.json -
```

### Ordinary attachment to the vine at X1024

The pinned E218 transfer at X915.8125 on 6982 cannot reach the
X1016 head-probe threshold for the X1024 vine block before 7023
at ordinary running cap. Grant the vine a growth update on the same
frame as the first possible bump. `VineObjectHandler` writes a climb
tile only at height 32 or greater, and grows on at most two updates in
each four-update cycle. The earliest 32nd growth update is 61
updates after the first, so a climb tile cannot exist by 7083
on this approach even if it survives.

Grant an immediate ordinary attachment, a favorable side placement
as far east as X1035, and full running speed. From 7084 that reaches
X1225 on 7160, still 123 pixels before the source mouth. The last
useful attachment at X1035 would have to occur by 7034. This checks
the direct vine attachment as a camera-offset setup for the
existing bridge and source pipe, with ordinary movement afterward.

The separate original-start E128 plant-free trace starts the vine
on 7024, grows first on 7025, and clears it after a maximum height
of 28. It never writes a climb tile in the X1024 buffer column
through 7152. This explains why that route keeps its running pace
without a vine contact. The E218 and E128 trace hashes are
`21faf713d30db815989fad4e86128cf4e5c6dcc484a7685b6731ed541bf90e4c`
and `e694898d47fc8fbe6f17e845b3bcd17450a4bd3e9f6b77a5756037ee6aab83bf`.
No new gameplay was run.
