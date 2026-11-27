# E087 — Rebound immediately from the early 1-2 exit-wall support

R000 crosses X2688 on 3594, enters the World 4 warp pipe on 3766, and starts
playable 4-1 on 3981. Under the measured E011 loading phase, a pipe by 3758
could reach play on 3960. Compare actual playable 4-1 and require the calibrated
original-start displayed finish below 17868 for promotion.

E075's upper-lift route supplies a Y64 wall support on 3571, seven updates
before the stock Y64 support at 3578. It is 4.875 pixels farther left than
that later stock support, and the earlier test let it slip back out of the
wall. The tested single rebound began on 3577 or later from different
near-apex approaches. Other archived E075 contacts ground at X2678.375 on
3575 and X2681.375 on 3578. The latter is 1/16 pixel farther right than
R000 at the same frame and carries a different horizontal force and facing.
Unlike the prior routes, the present family can jump on the first update
after each actual support and use a second fresh A if the first head bump
returns Mario to the footing.

In verified PRG0, `LandPlyr` creates the grounded state needed by
`CheckForJumping`, and a fresh A clears the vertical fractions and picks
a jump profile from cached horizontal speed. Moving direction and actual
speed determine whether `ImpedePlayerMove` rewrites X, while the head probe
may end the upward arc. A jump from the westernmost foothold starts farther
from the ceiling contact and may preserve a different set of positive
corrections. Test which part of the wall can actually be crossed and
retain the movement state and camera through the following platform.

## Fixed native search

Each branch replays its exact stock-ROM parent from power-on. The seed hashes
are checked in `rebound.py`, and the source rows are under the ignored E075
run directories.

| Seed | Completed branch frame | X/Y | Raw/cache speed | Force |
| --- | ---: | --- | --- | ---: |
| `early` | 3571 | 2676.4375/64 | 0/40 | 104 |
| `middle` | 3575 | 2678.375/64 | 0/1 | 132 |
| `stock-clock` | 3578 | 2681.375/64 | 0/1 | 132 |

- Use the four starting updates after each branch for the first takeoff.
  On its first update, use A alone or A with Right, Left, or Left+Right.
  Before the jump and on the remaining jump/hold updates use no steering.
- For two rebounds use a first A hold of one, two or four updates. Try
  the second fresh A alone three to seven updates after the first, with
  at least one released-A update between them. Three updates after the
  second press, start either two or four Left+Right updates, then hold
  Right+B through 3635.
- For a longer single rebound use a first A hold of four, six, eight or
  twelve updates, coast for one or five updates after the hold, then hold
  Right+B through 3635.
- This gives 544 changed histories per seed and two automatic controls per
  batch. The update ceilings are 38,515, 36,335 and 34,700 respectively.
  Observe any earlier X2688 crossing, first raw speed40 beyond it, and
  X/camera position on 3635. Record actual complete warp timing only if a
  surviving contact is competitive with R000's later setup.

```sh
python3 experiments/E087-one-two-early-seam-rebound/rebound.py
python3 experiments/E087-one-two-early-seam-rebound/rebound.py --run early
python3 experiments/E087-one-two-early-seam-rebound/rebound.py --run middle
python3 experiments/E087-one-two-early-seam-rebound/rebound.py --run stock-clock
```

Only controller 1 changes inside the fixed windows. Reset rows and controller
2 are inherited. Trial movies and exhaustive logs stay under ignored
`local/experiments/E087/`.

## Results

All three batches completed 544 changed histories and their automatic
controls. Neither earlier support produced an X2688 crossing by 3635. The
3578 seed produced 16 crossings by 3592. Four crossed on 3590, four frames
before R000. The [retained movie](candidates/stock-clock-early-crossing.fm2)
replayed from power-on in pinned FCEUX 2.8.0. On 3587 its landing produces
one rightward collision correction, from X2686.5 to X2687.5, and clears raw
speed from 2 to 0. R000 is at X2686.4375 on that update. Both traces are at
X2688.0625 on their first crossing. The selected variant is 1.5625 pixels
ahead on 3594, then reaches raw speed 40 on the same update as R000, 3630.
On 3635 it trails by 1.5 pixels and camera position trails by six pixels.

### Retiming running acceleration

In the FCEUX trace, the fixed Right+B suffix adds friction 228/256 per
update after 3588. R000 has a stronger Right+B update on 3603 as it leaves
an LR-induced facing mismatch. The disassembly's `GetXPhy2` doubles the
friction adder while facing differs from movement direction, and
`GetPlayerAnimSpeed` can zero both speed and force on a mismatch below
cached speed 11. `ImposeFriction` also checks the frame's collision mask.
Try short LR pulses from the retained early crossing as raw speed and the
wall timer clear. Watch the acceleration and camera together because the
wall timer suppresses scrolling even on updates with positive movement.

Branch after 3587 of the selected movie. Use one or two LR updates in each
pulse, starting at 3597–3609 for the first window and 3607–3616 for the
second. Try both windows independently and in pairs with at least one
Right+B update between pulses. Hold Right+B on all other updates through
3662. Observe the collision timer, raw speed, X and camera at 3605, 3616,
3635 and 3662. R000 is at X2824.9375/Y64 on 3662. Check actual pipe timing
only if there is a surviving new roof approach that leads R000 at the
same frame. `retime.py` defines the complete 510-history batch (41,987
native updates including controls).

The two-frame LR pulses on 3599 and 3607 produced the best X and tied for
the best camera at 3662. This [roof approach](candidates/retimed-roof-approach.fm2)
reaches X2826.1875/Y64, 1.25 pixels beyond R000, with camera 2694 versus
2696. On 3635 the camera deficit is three pixels (2626 versus 2629).
An integer pixel of lead can change the takeoff when the foot probes
leave the platform.

### Roof transfer and return setup

From the retimed approach through 3653, jump on 3661–3665 holding A for one,
two or three updates. Use Right+B before the jump, Right+A during the hold,
one Right update after it, and neutral through 3703. Try the direct jump
and every one- to three-update Left or neutral brake beginning 3658–3662
that ends before the jump. Record actual Y128 landings on the rightmost
warp pipe, including arrival time, X speed and camera. The baseline lands
at X2924.9375/Y128 on 3702 at raw speed 40 and camera 2796. A return from
the western part of this pipe might be faster if the rightward brake is
done on the ground instead of during the first hop. Choose landing seeds
before defining that continuation. Use both the first playable 4-1 frame
and the correct warp-load state to score the result.

```sh
python3 experiments/E087-one-two-early-seam-rebound/roof.py
python3 experiments/E087-one-two-early-seam-rebound/roof.py --run
```

The roof batch completed 351 changed histories and 116 right-pipe
contacts. Thirteen first land on 3698 and 73 on 3700. The unsteered
continuations from these early contacts die at the exposed plant on the
next update. The retained test seeds include the first update on each
of those landings, plus the 3702 alternative that survives the plant.
For the early contacts, pressing A on the very next update could leave
the plant's collision box before its collision check. A short first hop
might then recover more quickly than R000's turnaround hop. The grounded
brake is also tested from all three states.

`turn.py` uses the 3698, 3700, and 3702 contacts with verified source movie
hashes. Through 3740, each trial starts Right+B until its chosen action.
For each of the first eleven possible updates test a grounded Left+B
turn, with either zero or one preliminary update of Left, neutral or
Left+Right. For an airborne turn, jump on any of the same eleven updates,
using one, three or five frames of A with a brake starting zero, two,
four or six frames after takeoff. Test preceding Right+B, Left or
Left+Right. Steering is initially neutral after takeoff until the
Left+B brake begins. Score the correct warp-control activation and the
first viable leftward, grounded return with raw speed at least 24.
Any usable landing will get a separate Down-entry test.

The 3698 and 3700 contacts each admit an immediate hop that survives the
plant. The first 3698 route loads warp control 4 on 3713, seven frames
before R000, then descends too far east. Among the three initial sets,
the best grounded return at 3740 is X2933.6875/Y128 and moving left at
raw speed 27. A pipe entry on 3758 requires X2860.9375 or farther left.
Even immediate full running speed for all 18 updates would reach only
X2888.6875 from that state.

The roof-transfer scout also supplies two early landings with left-facing
Mario still moving right at raw speed 40. A one-frame Left input on 3661
sets facing before either takeoff. The two landings differ by just 1/16
pixel from the initial same-frame seeds, and their cameras match. In
`GetXPhy2`, the facing/movement mismatch doubles the friction used to
brake during the immediate airborne hop. Repeat `turn.py`'s same 413
histories from each left-facing landing to test whether the faster brake
can reach the required camera boundary and turn before the available
return window closes.

In parallel, check the best first-set return with actual pipe inputs rather
than inferring a section tie. Branch at 3737 of `jump3709-both-h5-d0` from
the 3702 landing. Apply Left+B until and during a jump on 3738–3745. Try
A holds of one, two, four, six or eight updates, with the previous update
unchanged or set to Right or Left+Right if it is inside the editable
window. Keep Left+B through the remaining airborne approach and replace
it with Down alone beginning on one of 3758, 3762, 3766, 3770, 3774 or
3778. Hold Down through 3787. Observe the destination-latching entry
and normal playable 4-1 through 4010. This scores the actual loading
boundary. The bounded grid is in `entry.py`.

## Verified outcomes

The two left-facing batches added 826 histories. Their immediate hops
survive and generate different reversal states, but no tested state
combines warp control 4, Y128 ground, and raw leftward speed of at least
24 before the 3740 horizon. The narrower braking path reaches X2942.1875
at 3740 on the chamber floor at Y176. The camera prerequisite alone
does not put Mario on the pipe tops for the return.

Of 660 changed Down-entry histories, 304 latch World 4 and reach playable
4-1 on 3981. Their pipe entries are 3771–3774. Four representative movies,
one per pipe-entry timestamp, replayed from power-on in pinned FCEUX.
The [earliest entry](candidates/earliest-world-four-entry.fm2) ties the
4-1 start and dies in 4-1 on frame 4731 with the inherited inputs. The
3773 entry has the same outcome. The [3772 entry](candidates/full-run-tie.fm2)
and the tested 3774 entry finish at the benchmark. For the retained
full-run tie, the captured 17867–17869 images confirm the sprite
disappearance on 17868 and reappearance on 17869. The internal axe is
17867 and the ending completes on 18757.

In all, 5,218 changed histories ran across 11 bounded batches. The
[early plant hop](candidates/early-plant-hop.fm2) carries the new clip
through the 3698 pipe landing, four frames before R000, and loads the
correct warp on 3713 in the native trace. Its motion and later ground pose
replay in pinned FCEUX. The earlier contact and warp load do not advance
the World 4 loading boundary in any of the measured returns. R000 remains
at 17,868 displayed frames.

The two full-run ties also replayed with E013's read-only FCEUX observer
from frame 12080 through 12445, covering the late 8-2 cannon history.
Their 366-row traces are byte-identical to R000 across position, camera,
enemy slots, cannon cooldowns and RNG bytes. These World 4 entries offer
the same observed late Bill setup as the published route.

`rebound.py`, `retime.py`, `roof.py`, `turn.py` and `entry.py` reproduce the
fixed native runs. Run `catalog.py` after replays to rebuild the compact
[evidence](evidence.json) from the ignored `local/experiments/E087/` logs.
