# E225 · Land sooner from the lower 1-2 lift

R000 reaches the World 4 pipe on 3766, playable 4-1 on 3981 and the displayed axe on 17,868. The earlier pipe target is 3758 and playable 4-1 target is 3960 under the measured loading phase. An earlier lift or roof contact is a setup measurement. The section score is actual playable 4-1.

E027's one-update A launch on 3508 lands on Y128 at X2557.9375 on 3523, 25 updates before R000. Its neutral continuation crosses X2560 on 3524 and slows to raw 26 by 3540. E075's upper-lift runoff lands on 3540, at X2600.4375 and raw 40. E100 starts from that runoff and reaches X2676.4375/Y48 at raw 0 with cached speed 40 on 3571. The immediate running jump reaches Y32 on 3578, but the best roof continuation reaches only X2793.8125 at camera X2663 on 3662. E099 reaches X2806.1875 and camera X2676 on that same update.

[E027 lift trials](../E027-object-discovery/README.md) · [E075 upper lift](../E075-one-two-upper-lift/README.md) · [E100 upper seam](../E100-one-two-running-roof-hop/README.md)

## Exact early landing and seam inputs

Start from the pinned E184 original-start `startup-floor-composite.fm2` after 3506 at X2518/Y148, grounded on the lower moving lift with raw and cached speed 40 and horizontal force 168. Keep the existing A edge on 3507 for one update and hold Right+B after it. `JumpSwimSub` switches to the falling force on release. The ordinary terrain calculation places the right foot beyond the X2560 floor edge and predicts X2558/Y128 on 3522 with raw speed 40. The same calculation matches the final three saved E100 seam updates. Applying the early lift landing to E184 preserves a route that was measured 2.5625 pixels ahead of R000 before the wall approach.

The seam needs the 3569 side probe west of X2688, so Mario must be at X2674.9375 or less. The following right foot can sample the wall at X≥2676 and descend through Y48–52. Use each opening below. A listed release or brake preserves any scheduled A.

- **Direct.** Right+B except for Left+B on 3562–3564. Use fresh A on 3544 through 3567.
- **Match E100’s movement.** Use B alone on 3510–3513 and 3550–3553. Use Left+B on 3558–3561. Use fresh A on 3543 through 3565 and Right+B on other updates.

Both approaches project X2676.4375/Y48 on 3570 with raw speed 0, cached speed 40, moving right and collision mask 254. The second approach matches E100's observed horizontal force of 104. Its vertical remainder is 32 instead of 16. The next fresh A clears that remainder. These are source projections from saved observations.

## Bounded native replay

Pair each opening with the exact E100 `early-upper-entry` and `best-roof-approach` rows 3572–3663, shifted one update earlier. The first fresh A is then on 3571. Replay four changed inputs, one automatic E184 parent comparison and its restore check, through 3662. The ceiling is 4,442 native updates. Preserve all original movie commands, controller 2 and inputs outside the edited window. Record first chamber Y128 ground, Y48 seam support and cache, Y32 ground, first X2688 crossing and X/Y, raw speed, camera position and side timer on 3662. The meaningful local checks are ground at Y128 by 3522 with running speed, and a live Y32 or Y64 exit approach with earlier loaded ground or pace. A useful changed local contact earns an original-start pinned FCEUX observation.

Check all distinct terminal poses that reach the E099 Y32 pace at 3662 (X2806.1875 and camera X2676) or the E188 lower-roof pace (X2830.375 and camera X2700) at Y64 or during its fresh jump at Y59. Require raw speed at least 24 and X or camera strictly ahead of the corresponding observed comparator. For each of at most four such movies, begin at 3662 and continue with either the E087 verified full-run-tie inputs or the E188 activation-leader inputs through 3778. Compare each suffix at its original timing or one update earlier. Override Down on exactly 3758 or 3766 and keep the original later rows through 4010. This gives eight entries per branch and at most 32 changed timing continuations, with one parent and restored check per branch. The cap is 7,142 native updates per branch and 28,568 for the timing stage. Score correct World 4 pipe entry and playable 4-1. Verify an earlier boundary and calibrated finish from power-on in pinned FCEUX before claiming time saved.

```sh
python3 -B experiments/E225-one-two-earlier-lift-landing/landing.py scout --check
python3 -B experiments/E225-one-two-earlier-lift-landing/landing.py scout
python3 -B experiments/E225-one-two-earlier-lift-landing/landing.py timing PATH_TO_QUALIFYING_FM2 --check
python3 -B experiments/E225-one-two-earlier-lift-landing/landing.py timing PATH_TO_QUALIFYING_FM2
```

Exhaustive traces and unselected movies stay under `local/experiments/E225/`.

## Verified result

All four changed movies complete the native comparison with an unchanged parent and one restoration check. The run uses 4,442 updates and compares 156 restored parent frames. The generated controller inputs and limits match definition commit `578e4c5` exactly. The worktree includes uncommitted validation changes that leave the generated scout and timing configurations unchanged.

The selected [direct roof movie](candidates/direct-roof.fm2) reaches the chamber floor at X2558/Y128 on 3522, one update before E027's saved lift landing. Mario's right foot has crossed the X2560 floor edge while his own X is still west of it. At X2560.5 on 3523 the chamber-floor milestone registers. Raw speed stays at 40. The shallow wall landing on 3570 and Y32 support on 3577 each precede the equivalent E100 contact by one update. The direct and matched roof cases cross X2688 on 3603. Both reach X2796.3125/Y32 at raw speed 40 on 3662. The direct opening leaves the camera three pixels farther east, at X2669.

Pinned original-start FCEUX matches all 78 sampled full RAM snapshots for the direct roof movie. On 3662 it is 2.5 player pixels and six camera pixels ahead of the saved E100 roof comparison. It remains 9.875 player pixels and seven camera pixels behind E099. Both early-entry suffixes fall back to the chamber floor. No movie passes the roof cutoff for a World 4 timing replay. The verified improvement is local to the lift and roof movement. [Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E225-one-two-earlier-lift-landing/candidates/direct-roof.fm2 \
  --out local/experiments/E225/fceux-direct-roof-001 --start 3506 --end 3662
python3 -B experiments/E225-one-two-earlier-lift-landing/catalog.py \
  | diff -u experiments/E225-one-two-earlier-lift-landing/evidence.json -
```
