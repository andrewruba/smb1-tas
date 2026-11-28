# E227 · Carry the early 1-2 lift landing through the lower seam

R000 reaches the intended World 4 pipe on 3766, playable 4-1 on 3981, and the displayed axe on 17,868. Under the measured loading path, the earlier pipe deadline is 3758 and the earlier playable target is 3960. The experiment measures those events only after an earlier roof approach qualifies.

## Starting state and distinct approach

Replay the unchanged [E225 direct-roof movie](../E225-one-two-earlier-lift-landing/candidates/direct-roof.fm2) through frame 3522. The saved pinned FCEUX landing is X2558/Y128, grounded at raw and cached speed 40 with force 232, camera X2446, and no side timer. This branch replaces the E225 takeoff to the Y48 wall shelf and its slower Y32 roof continuation.

With Right+B and a fresh A on 3538–3542, the dry movement calculation predicts a descending Y96 landing on the side-pipe lip at X2645.5 on 3557, still running. E099's lip grid starts after 3540 and its measured lip ground is on 3558. Its fixed second-jump grid begins on 3559 with 7–12 A updates and finds Y48 but no Y64 support. E075 and E087 test other lower contacts and rebounds from the upper-lift opening. E097 tunes lower-roof acceleration from a later inherited first approach. This test composes the new lower-lift opening with an earlier side-pipe landing and a shorter second jump.

The verified terrain puts the first side probe at Mario X2675, the first right foot at X2676, and the first inward side probe at X2686. Releasing A early on the second jump can match the Y64 floor or use invalid-foot corrections during its descent before two short rebounds. The recurrence matches 25 updates of the saved E184 lower contact. The selected model witness predicts X2686.25/Y62 on 3584, X2686.375/Y64 at raw speed 2 on 3585, and X2834.1875/Y65 at raw speed 40 on 3662. That is 3.8125 pixels ahead of E188 on 3662, just past the end of the floor. Camera and actual gameplay are measured in the scout.

[E099 side-pipe lip](../E099-one-two-wall-contact-search/README.md) · [E184 lower wall](../E184-one-two-entrance-acceleration/README.md) · [E188 earlier roof departure](../E188-one-two-roof-launch/README.md)

## Fixed native comparison

Use Right+B after frame 3522 and A on 3538–3542. Compare second A at 3558 held two or five updates, or at 3559 held five updates. Cross those with Left+B on 3560–3563, 3561–3564, or 3562–3564, keeping A during the overlap.

Compare three seam continuations. Use simultaneous Left+Right on 3571 with A pulses on 3578 and 3582, advance those A pulses by one update, or take the early ground directly with A on 3571, 3575 and 3579. Use neutral between the named pulses. Restart on 3585, 3584, or 3582 respectively. From each seam continuation, compare uninterrupted Right+B, E184's observed restart, and two fixed source-modeled Right and Left+Right preparations. The [driver](seam.py) lists the exact masks and uses Right+B after the acceleration window.

The 108 changed histories and the automatic parent and restored comparison have a ceiling of 18,922 updates through 3662. Preserve both directions where present, controller 2, the original movie commands, and inputs outside the changed window. Record Y96 lip support, first wall overlap, actual grounded Y64, first X2688 crossing, and X, Y, camera, speed and support on 3659–3662. Keep the earliest or strongest new Y64 movement in a pinned FCEUX replay from power-on if it survives the wall.

## Correct pipe timing

The E188 comparison on 3662 is X2830.375 at camera X2700. Require grounded Y64 on 3659 and Y64–68 with raw speed at least 24 and camera at least X2700 on 3662. Test either a body position at least X2830.375 with one of the two coordinates strictly ahead, or integer body-to-camera separation at most 124 pixels. E098 verified that separation 124 can allow the camera to load the warp while Mario still has middle-pipe support. Reserve one slot for the closest qualifying camera separation. Fill the remaining slots with distinct terminal RAM states in order of farther camera, farther X and episode ID.

From up to four distinct qualifying movies, branch on 3659, before the floor ends. Compare the existing E087 and E188 pipe approaches at their original timing or one, two, or three updates earlier. Within the edited return, use one Down-only input at 3758 or 3766 and continue through 4010. This gives 16 changed histories and a parent and restored comparison per selected movie, with a ceiling of 9,977 native updates per branch. Verify any earlier playable 4-1 and calibrated finish from power-on in pinned FCEUX. Report intermediate gains independently if no route reaches the earlier boundary.

```sh
python3 -B experiments/E227-one-two-lower-seam/seam.py scout --check
python3 -B experiments/E227-one-two-lower-seam/seam.py scout
python3 -B experiments/E227-one-two-lower-seam/seam.py timing PATH_TO_QUALIFYING_FM2 --check
python3 -B experiments/E227-one-two-lower-seam/seam.py timing PATH_TO_QUALIFYING_FM2
```

Keep bulk traces and unselected movies under `local/experiments/E227/`.

## Verified result

The 108 scout histories and all four selected timing batches completed. The [lower-roof witness](candidates/faster-lower-roof.fm2) lands on the side-pipe lip on 3557 at X2645.5/Y96 and raw speed 40. It reaches Y64 inside the wall on 3577 and accelerates to running speed after crossing. On 3659 it is still grounded at X2826.6875/Y64. By 3662 it reaches X2834.1875/Y65 at camera X2704, 3.8125 player pixels and four camera pixels ahead of E188. Pinned FCEUX from power-on matches all 51 sampled full RAM states. The route runs beyond the supported roof before the old takeoff on 3662.

Four movies qualified by forward pace. Each was tested with 16 pipe continuations. The 64 changed histories produced no correct warp activation, intended pipe entry or playable 4-1. Twenty-four enter the death engine. In the leading scout's shifted E188 comparison, Mario grounds on the middle pipe on 3698 at X2924.1875/Y128, raw speed 40 and camera X2794. On 3699 the player's bottom and the middle Piranha's top both reach Y160, and the death engine starts. The saved ground state has A released. The movement and collision calculation projects Y123 and a player bottom of Y155 if a fresh A is used on 3699, five pixels of clearance from the measured plant box. That input was outside these timing batches. No earlier section or calibrated finish was observed.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E227-one-two-lower-seam/candidates/faster-lower-roof.fm2 \
  --out local/experiments/E227/fceux-lower-roof-001 --start 3522 --end 3662
python3 -B experiments/E227-one-two-lower-seam/catalog.py \
  | diff -u experiments/E227-one-two-lower-seam/evidence.json -
```
