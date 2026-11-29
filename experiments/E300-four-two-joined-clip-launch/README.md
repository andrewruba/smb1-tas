# E300 · Join the falling wall contact and launch in 4-2

R000 reaches playable 8-1 on 7933 and the displayed axe on 17,868.
The exact E236 remake ties both and reaches X563.5 with 132 integer
camera pixels on frame 6843. The ordinary earlier source approach
needs X564.125, at least 132 camera pixels and running speed on
that frame. A source latch by 7160 must keep 47/0 through the
descent. An actual earlier playable 8-1 or displayed finish would
establish a timing gain.

## Starting state and hypothesis

Use the exact E236 remake from power-on through 6790, at
X473.5625/Y118, raw speed zero, horizontal force 96, cached speed
2, camera X361, side timer 16 and Left blocked. E279 tried falling
direction choices on 6791–6793 with the original launch. E265
varied the next five directions from the unchanged 6793 state
with B selectable only on 6796. E286 altered A holds and airborne
steering after the original launch, normally with B pressed.
E297 tested a grounded timer refresh from a different positive
speed root. The controller can change the late fall and the launch
jointly. On a fresh A update, `PlayerPhysicsSub` can choose an
airborne movement path before the grounded direction and skid
update. `X_Physics` then uses the resulting movement state to pick
friction, while `ImpedePlayerMove` renews the camera hold only if
the solid-side response can move Mario. On a grounded preparation
update, B can change the skid or running timer. Compare B on and
off, both directions together, and no direction at those edges.

## Bounded comparison

1. Take one replay path per exact distinct 2 KiB RAM snapshot on
   6793 from E279's original-start pinned archive. Keep the stock
   representative first. The 64 archived paths yield 18 starting
   snapshots. Combine each with all 128 choices of horizontal
   masks on 6794–6796 and B off or on at 6796. Compare every
   inherited 6793 state against the archive. Keep the stock floor
   and up to six distinct movement states in each negative, zero
   or positive raw-speed group that reach grounded Y128 by 6796
   with X at least 477.5 and camera at most 363. Prefer farther X,
   less camera advance, more camera hold, then higher raw speed
   and force. The floor comparison uses at most 2,304 input paths
   plus beginning and ending restored controls.
2. For each retained floor, choose fresh A on 6797 or 6798 and
   hold it for one, two or three updates. Independently vary the
   four directions and B on both 6797 and 6798. Apply Right+B
   on 6799–6820, preserving A according to the chosen hold. This
   is at most 7,296 launch policies. Observe
   the floor and all potential open Y112 supports on 6811–6818.
3. Use the ordinary upper-floor allowance of up to two raw speed
   units per update to prioritize supports that could reach the
   necessary pace. Track how much separation remains and what
   could be gained before the current side timer runs out. Continue
   up to 64 distinct support paths through 6843. Prefer supports
   that meet both relaxed targets, then rank the rest within
   groups that do or do not keep a possible 132-pixel separation.
   Preserve some fast controls even when their camera is worse.
   Report if the 64-path ceiling truncates qualifying starts. Also
   evaluate each distinct support that passes both relaxed cuts
   with E200's ordinary movement recurrence, within two million
   movement advances. That calculation freely chooses ground or
   air movement and does not change a game state.

All three arms use the existing pinned FCEUX replay worker from
E265 because the remake diverges in nesl at the title screen.
Branch immediately after the full 6790 state from the exact movie.
Check both restored controls against every matched archived RAM
sample. The selected floor and launch replays must match their
observed root or support again when continued. Preserve both
controller ports, reset commands and the rest of the movie. The
combined bound is 250,000 emulated advances across three batches,
including the original-start movie prefixes. Exact 2 KiB equality
selects representatives at the same movie frame. It is a bounded
sampling decision because other emulator state can differ.

Replay up to two strongest distinct changed routes from power-on
in pinned FCEUX. An observed pose meeting the necessary pace and
camera conditions earns a separate source-pipe and timing trial.
Keep trial dumps and unselected movies under ignored
`local/experiments/E300/`.

## Verified result

The 2,304 falling schedules reproduce the assigned 6793 RAM state
before applying the combined inputs. Only three grounded movement
states meet the selection cut. The two alternatives are X479.5625
with the absolute speed cache cleared and X478.625 with raw speed
1, force 48 and one fewer update of camera hold. All three states
are carried, including the stock floor.

The 1,152 launch policies produce 401 distinct open shelf states.
Six states from two sequences pass the crude relaxed cuts. The
checked movement recurrence evaluates 157,583 advances from those
six supports. The best reaches at most X563.25, **7/8 pixel short**
of the earlier source target. This is the same bound E242 measured
from X496 on the 6814 floor with force 112. The other sequence has
133 camera pixels and a modeled maximum of X563.0. All 64 selected
replays reach running speed on 6843, with 15 retaining at least
132 camera pixels. Every optimistic qualifier was replayed.

| Pinned playback | X on 6843 | Integer camera separation |
| --- | ---: | ---: |
| E236 control | 563.5 | 132 |
| [Best changed hold](candidates/held-camera.fm2) | 560.9375 | 132 |
| [Fastest changed recovery](candidates/fastest-recovery.fm2) | 562.1875 | 128 |

The fastest changed recovery spends the 6796 correction for positive
speed and jumps on 6797. The best changed hold waits until 6798,
landing on the 6814 shelf without gaining position over E236.
Both witnesses match 11 full-RAM observations in independent pinned
FCEUX playback from power-on. No tested path qualifies for an
earlier source-pipe trial. One launch-batch process stalled before
opening its trace. The unchanged job completed with a new runtime
directory and the offscreen Qt driver. The first startup log stays
in ignored local evidence.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E300-four-two-joined-clip-launch/compare.py check
for stage in floors launch carry verify; do
  QT_QPA_PLATFORM=offscreen python3 -B experiments/E300-four-two-joined-clip-launch/compare.py "$stage"
done
python3 -B experiments/E300-four-two-joined-clip-launch/compare.py report \
  | diff -u experiments/E300-four-two-joined-clip-launch/evidence.json -
```
