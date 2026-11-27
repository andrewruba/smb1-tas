# E097 — Release Left before the second 1-2 wall correction

## Hypothesis and objective

R000 crosses X2688 on frame 3594, enters the World 4 warp pipe on 3766,
and starts playable 4-1 on 3981. Under the measured E011 loading phase,
entry by 3758 could start playable 4-1 on 3960. Compare actual 4-1 timing
and the calibrated original-start displayed axe before promoting a record.

E087 crosses X2688 on 3590 but reaches the roof departure with camera
X2694 on 3662, two pixels behind R000. On 3586 Mario is grounded at
X2686.5/Y64 with raw X speed 2, fractional force 36, and side timer 15.
Its second Left+Right update on 3587 corrects him one pixel to the right,
sets raw X speed to zero, and refreshes the side timer to 16.

The [verified game listing](../../docs/GAME_CODE.md) shows that
`ImpedePlayerMove` can clear raw speed and set the timer when it shifts
Mario, while its direction check can skip the shift for positive speed
at the other side of the wall. `ScrollHandler` suppresses camera movement
while the timer is nonzero. Releasing Left for Right+B on 3587 might
preserve positive speed and let the existing timer expire on 3601, two
updates ahead of E087. The earlier batch used two or four Left+Right
updates at this step. E087's later running changes began after 3587.

## Reproduction and search bounds

Branch after input row 3586 of the [E087 early-crossing movie](../E087-one-two-early-seam-rebound/candidates/stock-clock-early-crossing.fm2).
`release.py` checks the FM2 SHA-256. The bounded headless search and
original-start replay use the unmodified US/Japan PRG0 ROM and the
[pinned toolchain](../../docs/SETUP.md). Emulator state is observed read-only.

Try all 216 sequences on 3587–3589 from Right+B, Right, Left+Right,
Left+Right+B, Left, and neutral. Hold Right+B on 3590–3662. Preserve the
original start, all movie commands, and controller 2. Observe crossing,
side timer expiry, and X, speed, and camera through frame 3662, plus the
automatic baseline and restore controls. Compare camera and Mario's
position jointly, since the return path has to both scroll to X2816 and
get back to the correct pipe. An improved roof state earns a bounded
warp-room continuation defined after measuring the approach.

```sh
python3 experiments/E097-one-two-wall-release/release.py
```

Raw results and trial movies go to ignored `local/experiments/E097/release-001/`.

## Results

The native run completed 216 changed histories with both controls. Right+B
from 3587 onward preserves raw speed 3 and fractional force 8 on 3587 at
X2686.6875/Y64. Its timer reaches zero on 3601 and camera X first increases
on that update. The same prefix with the second Left+Right instead has raw
speed 0 at X2687.5/Y64 and does not scroll until 3603. The straight release
crosses on 3592 and reaches X2826/Y64 at camera X2696 on 3662, 1.0625 pixels
ahead of R000 with equal camera progress. E087's earlier retimed approach
reaches X2826.1875 at camera X2694 on that update.

### Running continuation

From the straight-release movie after 3589, test one or two short
Left+Right pulses among Right+B on flat ground. The `GetXPhy2` facing check
can double friction on a running update, and `GetPlayerAnimSpeed` can clear
the same movement state at low speed. The preserved raw speed reaches these
states at different times than E087's reset. Use one- and two-update pulses
starting 3593–3606 and 3605–3616. Test distinct single pulses and pairs with
at least one intervening Right+B. Compare X, speed, camera, and height on
3635 and 3662 against both releases above. Keep the R000 gate at 3758 as
the eventual success condition.

```sh
python3 experiments/E097-one-two-wall-release/approach.py
```

Native observations go to ignored `local/experiments/E097/approach-001/`.
[Selected measurements](results.csv).

The 688 running histories and controls reach as far as X2828.875 at
camera X2698 on 3662. Select X2828/Y64 at the same camera and raw speed 40
as the primary roof approach. It places Mario 0.875 pixel farther west
for the same scroll, and carries 2 extra camera pixels over R000 with
Mario 3.0625 pixels farther east. Keep the straight-release state as a
second launch phase because the floor lip is close to both states.

### Warp-room turn

Branch after 3659 in the selected original-start movies. Try roof jump
starts 3661–3664 and A holds 1–3, then one Right update and coast. Try
turn starts 3699–3708. Two forms of the R000 running-cap preparation use
Right+B for one update, Right for zero or two, and Left+Right immediately
before the turn. Use Left with no jump or with 1, 3, 5 or 7 updates of A
at the turn, then hold Left through 3740.

Score warp control 4 with camera X2816 and the first leftward return to
Y128 with raw speed at least 24. Also retain the full observations of
earlier grounded returns that can still accelerate. The World 4 mouth
requires X2860.9375 or farther left. An optimistic deadline screen uses
2.5 pixels per update through 3758. Any qualifying state needs a separate
Down-entry replay through the actual 4-1 loading boundary.

```sh
python3 experiments/E097-one-two-wall-release/turn.py --seed roof --right-hold 0
python3 experiments/E097-one-two-wall-release/turn.py --seed roof --right-hold 2
python3 experiments/E097-one-two-wall-release/turn.py --seed straight --right-hold 0
python3 experiments/E097-one-two-wall-release/turn.py --seed straight --right-hold 2
```

Each batch has 600 histories and both replay controls. Raw observations
go to ignored `local/experiments/E097/turn-{roof,straight}-r{0,2}-001/`.

The four turn batches completed 2,400 changed histories. Eighty-nine
activate control 4 at camera X2816 by 3740. The earliest do it on
3711, nine frames before R000 and two frames before the early E087 hop.
The selected [early activation](candidates/early-warp-control.fm2) is
still moving east at X2946.25 on that update. The earlier activation
puts Mario beyond the middle pipe before he can turn back onto it.

The [closest grounded return](candidates/closest-return.fm2) approaches
from the straight-release prefix and uses the frame-3708 three-update
turn jump. On 3734 Mario is at X2938.8125/Y128 moving left at raw speed
20. Even if he could move left at 2.5 pixels on all remaining 24 updates,
he would still be 17.875 pixels east of the World 4 mouth at 3758.
No observed grounded return passes that screen, so no Down-entry
continuation was run. The experiment does not measure an earlier playable
4-1 frame or a new full-run time.

All four selected movies replayed from power-on in pinned FCEUX 2.8.0.
The release and roof motion match the native observations. The warp-room
replays confirm the 3711 mapping change and the 3734 grounded return.
See [selected frames and hashes](evidence.json). The full traces and emulator
logs are in the ignored replay directories named in that file.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie experiments/E097-one-two-wall-release/candidates/straight-release.fm2 --out local/experiments/E097/fceux-release-001 --start 3585 --end 3662
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie experiments/E097-one-two-wall-release/candidates/roof-approach.fm2 --out local/experiments/E097/fceux-roof-001 --start 3585 --end 3662
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E097-one-two-wall-release/replay_turn.py early-warp-control --attempt 2
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E097-one-two-wall-release/replay_turn.py closest-return
```

The early activation still needs Mario to reach too far east. At the
middle pipe he can be grounded only through X2940.9375. To reach camera
X2816 on the pipe, his integer X needs to be within 124 pixels of the
camera. R000's warp approach has separation 128 and the selected E097
roof approaches carry separation 130. Reducing that separation before
the roof departure would test a grounded turn. The current work tested
earlier scroll expiry and its launches, with the existing wall approach.

One untested separation control turns Right+B off after 3587 and reapplies
it on 3591, 3593, 3596, 3598 and 3600–3601, then holds it from 3602. The
movement calculation predicts positive raw speed through the remaining side
timer and X2688.0625/camera X2564 on 3601. It also predicts a 12–13-frame
runway delay. This could isolate the grounded warp activation while a
competitive route would still need to avoid most of that delay.
