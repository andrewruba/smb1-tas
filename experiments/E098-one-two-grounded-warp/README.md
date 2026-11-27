# E098 — Activate the 1-2 warp from the middle pipe

## Hypothesis and objective

R000 activates the correct warp mapping on 3720, enters the World 4 pipe
on 3766, and starts playable 4-1 on 3981. Under the measured E011 loading
phase, entry by 3758 could instead start 4-1 on 3960. Verify the actual
next section and calibrated displayed axe for any potential improvement.

E097 activated the mapping on 3711 at camera X2816, but Mario was east of
the middle pipe and moving farther away. The small-Mario left foot is at
integer X+3. The middle pipe ends at X2943, so Mario can still stand on
its eastern edge at X2940.9375. If he reaches camera X2816 with integer
X at most 2940 while grounded, he can start the return from that support.
R000 carries about 128 integer pixels of separation between Mario and the
camera, and E097's selected approaches carry 130.

In the verified game listing `ScrollHandler` resumes ordinary scroll on
the first frame with zero side timer, then follows positive integer
displacement at relative X at least 112. If Mario holds back some
movement before expiry, camera X2563 can be closer to Mario when it
starts following him. This costs runway time. A different turn from
grounded Y128 might repay it. Check the prerequisite and its timing
before measuring the actual World 4 pipe entry.

## Reproduction and search bounds

Branch after 3587 of E097's [straight release](../E097-one-two-wall-release/candidates/straight-release.fm2).
The verified position is X2686.6875/Y64, raw speed 3, fractional force 8,
facing and moving right, camera X2563, and side timer 14. Preserve the
original prefix, movie commands, and controller 2. Use the unmodified
PRG0 ROM, pinned toolchain and read-only emulator observations.

Use E017's existing grounded movement arithmetic to rank all 16,384
neutral or Right+B sequences over 3588–3601. Keep sequences that predict
positive raw speed throughout and projected integer separation 123–129
when scrolling resumes. Use Right+B through 3662 for initial ranking.
Retain the fastest twelve distinct movement states per separation. For
each, replay the original schedule and four later trims. Use one or two
Left+Right inputs when the model first reaches raw speed 11 or 14;
continue Right+B to 3678. Include the E097 example separation input
and the automatic original and restore controls. This model selects
trials only. The native emulator observes the actual wall and camera.

Compare how soon each state reaches the roof takeoff band while grounded
at Y64 and raw speed 40. Keep actual camera and Mario coordinates on
each observation, including the change on 3601. If a case reaches the
roof with separation 124 or lower, define a separate finite landing and
turn continuation from representative approach phases.

```sh
python3 experiments/E098-one-two-grounded-warp/separation.py
```

The generated input list, ranking and exhaustive replay observations go
under ignored `local/experiments/E098/`.

## Results

The first batch completed 336 changed histories and both controls.
Thirty-six histories carry separation 124 into the grounded roof band.
The fastest is X2823.25 at camera X2699 on 3673, twelve updates after
the straight-release control reaches the band with separation 130.
The E097 example reaches the band on 3674 at separation 124. The
native observations confirm its preceding X2688.0625/camera X2564 and
raw speed 3 on 3601, with the initial side timer expiring as predicted.

### Earlier stock wall support

R000's grounded 3586 state is X2686.375/Y64, raw speed 1, force 204,
facing left, at camera X2563 with side timer 15. The source's skid and
direction checks allow repeated Left+Right to maintain raw speed 1
while preserving the side timer in the movement calculation. That
shifts the start of the slow advance earlier than the E097 release.
It could let Mario accelerate sooner without increasing separation.

Branch after 3586 of R000. Hold Left+Right until the chosen release
on 3594–3599. At release hold Right alone for 0–4 updates, then Right+B
through 3678. Test the base schedules and each added Left+Right pulse
starting 3610–3621 for one or two updates. Observe wall timer expiry,
separation after scrolling, and the same grounded roof band. The 750
histories include release on 3597 with two Right-only inputs from the
movement calculation, which predicts X2688.3125 and camera X2564 on
3601, then X2801.375 at camera X2677 on 3662.

```sh
python3 experiments/E098-one-two-grounded-warp/stock.py
```

[Selected measurements](results.csv).

The stock batch completed 750 changed histories. The selected release on
3597 with two Right-only inputs and Left+Right on 3610–3611 reaches the
same separation on 3601 at X2688.3125 with raw speed 6. This reaches the
roof band on 3670 at X2822.875/camera X2698. It gains three frames over
the fastest separation-124 approach from E097's wall support.

A longer grounded movement calculation from the same release selects a
sequence of Left+Right on 3608, 3610, 3612–3613, 3615 and 3617–3618.
Continuous Right+B on the other updates predicts X2806.5625 at camera
X2682 on 3662. Replay that schedule and the model's tied schedule with
Right alone on 3614. This tests the exact upstream improvement before
using it as a pipe-approach seed.

```sh
python3 experiments/E098-one-two-grounded-warp/stock.py --boost
```

### Middle-pipe approach and brake

From the selected stock approach after 3667, try a roof leap beginning
on 3668–3673 with A holds of zero to eight updates. During the A hold
press Right+A. After it, either take one Right update and coast, or
continue Right+B. The full-speed line would reach camera X2816 on about
3717. Try one Left+Right update to bring the rightward speed to the
walking cap, then hold Left through 3758. The Left+Right can begin on
3712, 3714, 3716, 3718, or 3720. Also test each approach with no brake
as a grounded activation control. This tests whether the plant can be
cleared while preserving middle-pipe support and enough camera motion.
The stock grid contains 618 distinct histories.

Both running continuations reproduce the predicted X2806.5625 on 3662,
and reach X2824.0625/Y64 at camera X2700 on 3669. From the first movie
after 3666, repeat the middle-pipe test with launch on 3667–3671 and A
holds of zero, one, two, three, four, six or eight. Expand the brake to
each update 3710–3721 and retain both no-brake controls. At this phase
full speed can step from X2939 to X2941. The dense brake grid checks
whether a lower forward speed can reach camera X2816 while the foot
probe is still on the pipe.

Observe the first warp mapping change, any grounded mapping state
on Y128 with Mario still above the middle pipe, and the subsequent
leftward return. A viable return still needs both feet in the World 4
mouth and a separate Down-entry and next-section measurement.

```sh
python3 experiments/E098-one-two-grounded-warp/landing.py
python3 experiments/E098-one-two-grounded-warp/landing.py --boost
```
