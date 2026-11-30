# E411 · Brake on the first 4-2 roof landing

E311 takes the World 8 pipe on 7711 and starts playable 8-1 on
7933. A correct latch on 7710 can start playable 8-1 on 7912.
E407 covers X756 through X757.0625 on 7546 at raw speed 40.
A brake on the last airborne update may land on the same date
with a different raw speed and preserve the zero fall signature.

## Pinned starting states and controller changes

Both [E400](../E400-four-two-west-pipe-lip-jump/candidates/west-lip-zero-roof.fm2)
and [E402](../E402-four-two-left-facing-zero-roof/candidates/left-facing-zero-roof.fm2)
are at X754.5625/Y32 on 7545. They are still airborne with raw
and cached speed 40, eastward movement, Y fraction 104, vertical
speed −1, vertical move force 208, fall force 144 and side mask
255. E400 faces east with horizontal force 168. E402 faces west
with force 220. Both use Right+B on 7546 and land at X757.0625/Y32
with stored Y fraction 56.

In the verified PRG0 listing, `X_Physics` at `$B51C` selects the
airborne force. `LRAir` at `$B3AC` applies the input before
horizontal movement. Left uses the subtraction at `$B5FC` with
debit 228 facing east or 456 facing west while moving east. The
background collision call at `$B15A` follows that movement.
With either slower position below, the inward foot remains at
X768 or beyond in the E025 loaded roof. E371 places the normal
Y32 support threshold at X756.

| Parent | Controller 1 changes | Predicted X on 7546 | Raw speed | Force | Facing |
| --- | --- | ---: | ---: | ---: | --- |
| E400 | 7546 Left+B | 757.0 | 39 | 196 | East |
| E402 | 7546 Left+B | 757.0 | 39 | 20 | West |
| E402 | 7545 B alone, 7546 Left+B | 756.9375 | 38 | 76 | West |

The E402 coast on 7545 leaves force 20 at full speed, then
7546 Left+B borrows two raw speed units. All three paths should
retain Y32, stored Y fraction 56, zero vertical speed and move
force, and fall force 144. The east-facing raw-39 root also
predicts a distinct first ground state. B alone on 7547 would
reach X759.375 at raw 38, force 244, still facing east. E407's
east-facing raw-40 entries can reach raw 39 or 40 with B alone.
Its west-facing entries can switch east with an effective Right,
which produces raw 24 or 40 on that update.

## Minimal native and pinned checks

1. Authenticate the pinned E400 and E402 movie and trace receipts
   and the E025 loaded roof. Check the cap line through 7545 and
   both foot and side probes at the two predicted positions.
2. Run the three stated controller recipes as one bounded native
   batch starting from E400 before 7535. Retain E402's checked
   7535 Left+B row in its two variants. Keep controller 2 and all
   FM2 commands. Use the direct and restored E400 control and at
   most 10,000 native advances through 7546. Independently replay
   each changed movie from the original start in pinned FCEUX
   through 7546, within 23,000 combined advances. Check the
   overlapping RAM samples for exact agreement and verify the
   predicted support, speed, force, facing, side mask, camera and
   fall signature. Carry only verified arms into the phase check.

## Bounded phase and release comparison

1. Reuse E401's cap-preserving Right/coast options for the east
   arm and E402's options before and after its grounded turn for
   the west arms. End the preparations on 7545 at X754.5625
   and raw 40. Verify each compatible preparation against the
   authenticated cap line, vertical path and motion fields. Keep
   one button sequence per attained force on 7545. Apply
   Left+B on 7546 with the observed contact order. The expected
   compatible groups are east raw 39 with 57 forces from 28 to
   252, west raw 39 with 14 forces from 0 to 52, and west raw 38
   with 50 forces from 56 to 252, all in steps of four. Record
   any unsupported residues separately. Allow up to 38,000
   represented preparation and landing updates.
2. Reproduce the 56 E364 exact zero-signature release states on
   7630 under the original 18-million-update backward fall cap.
   Seed E397's exact position bitsets with the three verified
   slower groups. Follow ordinary roof steering through the
   first fall, preserving simultaneous direction pairs. Check
   the successor of the east raw-39 example against a first
   ground layer from E407's full-speed union. Allow up to 18
   million represented forward advances, 225,000 states per layer
   and 120 seconds. Record any interruption by date and cause.
3. An exact gate from a controller-supported preparation earns
   recovery of its prefix, steering, fall and separate Down
   timing. Allow up to two native continuations through 7935
   at 10,000 native advances per distinct prefix. Verify warp
   control 6 and camera X770 before departure, then the actual
   7710 World 8 latch and playable 8-1. Independently verify the
   earliest successful movie from the original start in pinned
   FCEUX through the calibrated displayed axe. Store bulk data
   under `local/experiments/E411/`.

This comparison covers a single last-air brake after full pace
through 7545 and continuous steering after the first landing.
Earlier brakes, larger raw speed losses and fresh roof jumps
remain separate.

## Pinned landings

All three original-start FCEUX replays match the native captures
on all 13 RAM samples per movie. The native batch uses 7,594
advances including its restored control. Both raw-39 arrivals
keep camera X645. The west raw-38 arrival lands one integer
pixel farther left and keeps camera X644. Every landing has
Y32, side mask 255, Y fraction 56 and fall force 144.

| Pinned movie | X on 7546 | Raw and cached speed | Force | Camera |
| --- | ---: | ---: | ---: | ---: |
| [East raw 39](candidates/east-39.fm2) | 757.0 | 39 | 196 | 645 |
| [West raw 39](candidates/west-39.fm2) | 757.0 | 39 | 20 | 645 |
| [West raw 38](candidates/west-38.fm2) | 756.9375 | 38 | 76 | 644 |

## Exact phase result

The stock movement and collision checks reproduce all 64 force
phases per facing on 7545. Applying the last-air brake gives 57
east raw-39, 14 west raw-39 and 50 west raw-38 preparations.
The prefix model checks 24,330 movement updates and the release
comparison admits all 121 slower poses. The east raw-39 example's
first B-only ground update reaches X759.375 with raw 38 and force
244. The 576 movement classes from E407's full-speed starting
motions leave that successor outside E407's first layer.

The union completes 5,923,822 moves through 7630, peaking at
17,972 states. It reaches none of the 56 exact zero-signature
release states. The verified World 8 latch stays on 7711, with
playable 8-1 on 7933.

[Evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E411-four-two-slower-first-roof-support/brake.py compare
```
