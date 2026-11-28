# E225 · Land sooner from the lower 1-2 lift

R000 reaches the World 4 pipe on 3766, playable 4-1 on 3981 and the displayed axe on 17,868. The earlier pipe target is 3758 and playable 4-1 target is 3960 under the measured loading phase. An earlier lift or roof contact is a setup measurement. The section score is actual playable 4-1.

E027's one-update A launch on 3508 lands on Y128 at X2560.375 on 3524, 24 updates before R000. Its neutral continuation slows to raw 26 by 3540. E075's upper-lift runoff lands on 3540, at X2600.4375 and raw 40. E100 starts from that runoff and reaches X2676.4375/Y48 at raw 0 with cached speed 40 on 3571. The immediate running jump reaches Y32 on 3578, but the best roof continuation reaches only X2793.8125 at camera X2663 on 3662. E099 reaches X2806.1875 and camera X2676 on that same update.

[E027 lift trials](../E027-object-discovery/README.md) · [E075 upper lift](../E075-one-two-upper-lift/README.md) · [E100 upper seam](../E100-one-two-running-roof-hop/README.md)

## Exact early landing and seam inputs

Start from the pinned E184 original-start `startup-floor-composite.fm2` after 3506 at X2518/Y148, grounded on the lower moving lift with raw and cached speed 40 and horizontal force 168. Keep the existing A edge on 3507 for one update and hold Right+B after it. `JumpSwimSub` switches to the falling force on release. The ordinary terrain calculation places the right foot beyond the X2560 floor edge and predicts X2558/Y128 on 3522 with raw speed 40. The same calculation matches the final three saved E100 seam updates. Applying the early lift landing to E184 preserves a route that was measured 2.5625 pixels ahead of R000 before the wall approach.

The seam needs the 3569 side probe west of X2688, so Mario must be at X2674.9375 or less. The following right foot can sample the wall at X≥2676 and descend through Y48–52. Use each opening below. A listed release or brake preserves any scheduled A.

- **Direct.** Right+B except for Left+B on 3562–3564. Use fresh A on 3544 through 3567.
- **Match E100’s movement.** Use B alone on 3510–3513 and 3550–3553. Use Left+B on 3558–3561. Use fresh A on 3543 through 3565 and Right+B on other updates.

Both approaches project X2676.4375/Y48 on 3570 with raw speed 0, cached speed 40, moving right and collision mask 254. The second approach matches E100's observed horizontal force of 104. Its vertical remainder is 32 instead of 16. The next fresh A clears that remainder. These are source projections from saved observations.

## Bounded native replay

Pair each opening with the exact E100 `early-upper-entry` and `best-roof-approach` rows 3572–3663, shifted one update earlier. The first fresh A is then on 3571. Replay four changed inputs, one automatic E184 parent comparison and its restore check, through 3662. The ceiling is 4,442 native updates. Preserve all original movie commands, controller 2 and inputs outside the edited window. Record first chamber Y128 ground, Y48 seam support and cache, Y32 ground, first X2688 crossing and X/Y, raw speed, camera position and side timer on 3662. The meaningful local checks are ground at Y128 by 3522 with running speed, and a live Y32 or Y64 exit approach with earlier loaded ground or pace. A useful changed local contact earns an original-start pinned FCEUX observation.

Check all distinct terminal poses that reach the E099 Y32 pace at 3662 (X2806.1875 and camera X2676) or the E188 lower-roof pace (X2830.375 and camera X2700). Require raw speed at least 24 and X or camera strictly ahead of the corresponding observed comparator. For each of at most four such movies, begin at 3662 and continue with either the E087 verified full-run-tie inputs or the E188 activation-leader inputs through 3778. Compare each suffix at its original timing or one update earlier. Override Down on exactly 3758 or 3766 and keep the original later rows through 4010. This gives eight entries per branch and at most 32 changed timing continuations, with one parent and restored check per branch. Score correct World 4 pipe entry and playable 4-1. Verify an earlier boundary and calibrated finish from power-on in pinned FCEUX before claiming time saved.

```sh
python3 -B experiments/E225-one-two-earlier-lift-landing/landing.py scout --check
python3 -B experiments/E225-one-two-earlier-lift-landing/landing.py scout
python3 -B experiments/E225-one-two-earlier-lift-landing/landing.py timing PATH_TO_QUALIFYING_FM2 --check
```

Exhaustive traces and unselected movies stay under `local/experiments/E225/`.
