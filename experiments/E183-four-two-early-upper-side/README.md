# E183 · Reach the first 4-2 upper brick side from farther west

R000 finishes in 17,868 displayed frames. E122 uses the correct 47/0
source pipe on 7161 and reaches the World 8 pipe on 7711. A qualifying
route needs 132 integer camera pixels and X911.625 on 6982 before
testing the correct source pipe by 7160, the World 8 pipe by 7710,
and actual playable 8-1 and displayed finish times.

## Hypotheses

E179's pinned [west-camera stop](../E179-four-two-stacked-strip-crest/candidates/west-camera-stop.fm2)
reaches X791.875/Y54 with camera 680. The sixth eastward foot
correction gives X797.8125 on 6920. On the following update the feet
are below the solid row and the left side sample requires integer
X798 to reach the brick at X800. The observed right side instead
pushes Mario west. The observed upper stop and recovery provide the
comparison while new inputs change the approach to that stop.

An observed E179 ten-update running jump contacts the west side
on 6912 at X786.875/Y57. From an X just below 787 on 6912,
a near-cap step on 6913 could first touch at X789 or beyond. A
west correction would leave the right foot inside the upper row
at X788 and freeze the camera earlier. Vary a sustained brake in
the last rise to look for that geometry in actual playback.

The other approach leaves from farther along the shelf with the
walking jump class. The pre-jump Left+Right+B chooses the walking
speed cap, and `CheckForJumping` selects initial Y speed −4 and
fall force 96 when the cache is 16–24. The normal running jump has
initial Y speed −5 and fall force 144. A lower turning speed can
trade travel for more low foot samples before the side takeover.
The projected contact needs an independently measured stop and
running recovery. The upper brick's foot probes use Y+32, the side
probes use Y+24, and the stock correction refreshes the side timer.

## Bounded controller comparison

For `running`, reuse the exact E179 west-camera movie through 6903.
Keep its A on schedule through update 6907, 6908 or 6909. Begin a
Left+B brake on 6904–6909, held for one through six updates, followed
by zero through two B-only updates. Keep the A bit independently
and use Right+B on the rest. This is at most 324 changed schedules.

For `walking`, reuse E130's exact early-shelf-ground movie through
6896. Prepare with Left+Right+B on 6898–6902. Jump on the next or
second update with A held 12–22 updates, using B alone on any
intervening update. Test zero, two or four B-only horizontal inputs
at takeoff while preserving A, then Right+B. This is at most 330
changed schedules. Both scouts preserve original commands and
controller 2, and end at 6933 with one restoration check each.

Collect the first stopped upper-row contact at X785–803, Y53–71,
and a separate contact with the right foot able to reach X800 from
X788 or farther east. Rank one measured state per frame, vertical
phase and camera. Select up to three per approach by lowest camera
then relative X, using X788 or farther right and camera at most
683. Score the resulting camera on the actual next side check.

From each selected exact prefix, press Left+B once on relative
update 1, 2, 4 or 6. Use B alone on the other updates until Right+B
resumes on relative update 7, 9, 11, 13 or 15. Independently try
no extra boost or four Left+Right+B updates starting on contact
plus 18 or 22. Preserve the inherited A until adding a one-update
running bridge hop on 6944, 6948, or 6952. This is at most 180
changed inputs per group with one restoration check through 6982.

Observe the upper side at X798 and the lower support, the last held
camera update, and the actual running position and separation on
6982. A joint pass earns the gap and pipe comparison. Replay new
contacts independently in pinned FCEUX from power-on. Keep bulk
output under ignored `local/experiments/E183/`.

```sh
python3 experiments/E183-four-two-early-upper-side/scout.py check
python3 experiments/E183-four-two-early-upper-side/scout.py running
python3 experiments/E183-four-two-early-upper-side/scout.py walking
python3 experiments/E183-four-two-early-upper-side/scout.py recover
```

## Deeper walking-class stop

The western walking groups stop at camera 677 with X below 789 and fail
to reach the next left side check. The same scout also records a deeper
contact at X791.9375/Y53 on 6924 with camera 680. This uses Left+Right+B
on 6900 and a 17-update A hold from 6902. Its X is 1/16 pixel farther
east and Y is one pixel higher at the same camera than E179's running
contact. Use this exact prefix and the same 180 recovery schedules to
check whether the smaller fall force adds a foot response or keeps the
next side contact. Use the same cutoffs and original-start replay rule.

```sh
python3 experiments/E183-four-two-early-upper-side/scout.py recover-deep
```
