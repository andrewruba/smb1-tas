# E170 — Vary individual steering updates at the low 8-2 column

R000 starts playable 8-3 on 13122 and finishes at 17,868 displayed
frames. The earlier comparable split is 13101 if the ending timer
is ready by 12828. Test an upstream foothold and an actual fresh
jump first. A section gain requires playable 8-3, followed by a
calibrated full run replayed from power-on in pinned FCEUX.

## Starting state and hypothesis

The pinned [E169 descent](../E169-eight-two-west-gap-recovery/README.md)
reaches X3234.875 with raw speed 9 on 12296. On 12297 its right
side stops it after reaching X3235.5, half a pixel short of the
right-foot check. Under the ordinary acceleration cap, changing
the last input is insufficient from the measured 12296 state.
The earlier continuous brake and exit into Right+B still leave
open individual direction and coast choices earlier in the fall.

`X_Physics` doubles friction when facing and moving differ.
`JumpSwimSub` preserves facing and skips friction on airborne
neutral. `PlayerBGCollision` samples the descending foot before
the side, using small-Mario offsets X+12 and X+13. On the column
at X3248, Y192–196 permits the foot to ground Mario at Y192.
`ImpedePlayerMove` can then push him one pixel west. Judge a
ground flag by testing if the next fresh A really starts a jump.

## Bounded calculation and playback

1. Replay the exact E169 `descent-low-band.fm2` from power-on in
   pinned FCEUX and record frames 12279–12304. Compare the shared
   observation window with E169's pinned result.
2. Start the arithmetic after frames 12280 and 12284 of that
   replay. Use the E127 source movement recurrence with the
   already observed 8-2 block-buffer columns 200–203. Check it
   against every matching consecutive parent state in the model's
   X/Y scope before searching. Treat any mismatch as a failed
   validation. This model covers local terrain and movement.
   Enemies and real controller eligibility are replay checks.
3. Independently vary neutral, Left, Right, and Left+Right each
   update until 12302. Also vary B independently on any grounded
   approach. Once the fall passes Y196, stop that path. Discard
   paths leaving X3200–3255 or launching a different jump before
   the candidate Y192 support. Merge only equal modeled movement
   states on the same frame. Stop at 350,000 retained states or
   8,000,000 modeled transitions per branch and record whether the
   bound completed. At the first Y192 ground, test one fresh A
   with each horizontal mask on the next update in the model.
4. Replay up to six leads from each branch using the exact parent
   and their actual input rows, keeping the original commands and
   controller 2. Native horizon 12304. Score pre-side X, actual
   ground, and the fresh A outcome. Verify at least one distinct
   useful contact from the original start in pinned FCEUX.
   Only a live lower foothold plus a useful fresh jump earns a
   separately bounded continuation across the next gap and 8-3.

The budgets apply to the specified local falls, not every route to
the column. Keep generated configs and full traces in ignored
`local/experiments/E170/`.

```sh
python3 experiments/E170-eight-two-low-column-steering/screen.py --check
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E169-eight-two-west-gap-recovery/candidates/descent-low-band.fm2 \
  --out local/experiments/E170/fceux-parent-001 --start 12279 --end 12304
python3 experiments/E170-eight-two-low-column-steering/screen.py --model
python3 experiments/E170-eight-two-low-column-steering/screen.py --replay
```

## Completed movement calculation

The original-start FCEUX parent replay reaches 12304. The movement
recurrence matches 18 consecutive parent updates in scope. The two
branches complete 231,312 modeled updates within their declared bounds.
Neither reaches a low ground pose. The strongest modeled position
before the side response is X3235.5625 in the low band, 7/16 pixel
short of the X3236 foot threshold. That modeled position is 1/16 pixel
farther than E169's reconstructed replay position.

The independent controller replays of the modeled leaders are pending.
The result covers the two exact fall starts only. No new stable support,
playable 8-3 split, or displayed finish was measured. [Compact model
evidence](model-evidence.json) records the completed parent and model
checks. The full model output stays under ignored `local/experiments/E170/`.
