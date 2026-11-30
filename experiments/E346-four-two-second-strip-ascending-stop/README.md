# E346 · Screen an ascending side stop at the second 4-2 brick strip

E311 enters the intended source pipe on 7161, the World 8 pipe on
7711 and starts playable 8-1 on 7933. A bridge continuation needs
132 camera pixels and at least X911.625 on 6982 to test an earlier
intended source pipe. The goal remains source latch by 7160,
World 8 pipe by 7710 and actual playable 8-1 by 7912, followed by
a calibrated original-start check of the displayed axe.

## Starting point and hypothesis

Use the original-start pinned E130 fast descent at X810.5625/Y176,
raw speed 40, camera X698 on 6921. E154's rising side stop sets
the camera timer early enough to make its first invalid descending
foot response east. The verified witness stops at X852.0625
with camera 741 and makes seven inward foot responses, but
misses the inner X862 side threshold. A deeper or longer-lived
floating-strip contact could change this. E340 sampled fixed
launch steering and ran 24 selected exact recoveries from
different geometries. Keep every admitted continuous dry approach
from this measured floor in a relaxed precontact screen and
rank the actual held-offset and pace bounds jointly.

Read the verified PRG0 `JumpSwimSub`, `LRAir`, `ScrollHandler`,
`DoFootCheck`, `DoPlayerSideCheck` and `ImpedePlayerMove`. The right
side probes X+13/Y+24 and stops a rightward mover. The right foot
probes X+12/Y+32, skips an upward obstruction and can correct east
after motion switches left. The next west side probe at X+2
needs integer X862. The later forced camera hold is the claimed
mechanism. No projection alone earns a timing claim.

## Bounded comparison

1. Reproduce the relevant pinned E130 and E154 probe orders,
   vertical traces and camera movement. From 6921 compare takeoffs
   on 6922–6928, all distinct continuous A holds up to 32 updates
   and each ordinary dry launch class. Grant up to raw 40 forward
   ground movement before launch and any nonnegative horizontal
   increment up to the class cap before first contact, holding
   the measured unimpeded 112-pixel camera offset. Stop precontact
   arms at a solid head or foot, or at the first side stop. The
   target is an ascending right-side stop with one or more deep
   descending foot samples left in the same dry arc.
2. Grant any raw acceleration of at most two units per update
   after the side stop, real correction/reset order and sign
   restrictions, a continued camera hold or a refresh at a valid
   correction. End branches that change the vertical arc or leave
   the measured corridor and report this scope. After the last
   possible brick response, grant two raw acceleration units
   per update up to 40 and compare X minus camera on the retained
   hold and forward X on 6982. Use at most 18 million relaxed
   movement attempts and 150,000 states per layer.
3. If a profile passes, retain up to four distinct actual
   stop geometries. Run at most 1,000 native changed inputs and
   75,000 advances to scout the qualifying launch date and A
   hold, with zero or one ground preparation (Left+B or
   Left+Right+B), zero or one independent airborne coast/brake
   pulse of one to six updates, and the E154 inward foot policy.
   Compare full native and pinned control RAM. Apply E340's exact
   post-stop movement and recovery recurrence to up to 12 actual
   promising starts, with at most four million further modeled
   moves and 160,000 states per layer. Native-replay up to six
   improved holds through 6982 and pin the strongest useful new
   observation from the original start. Any measured bridge pass
   earns a separately bounded source pipe test. Preserve the
   original commands, simultaneous directions and controller 2.

Retain only compact evidence and selected FM2s here. Keep full
trial dumps and inactive exports under ignored `local/experiments/E346/`.

## Results

The vertical recurrence and probe order match 59 airborne updates,
14 deep resets and five side resets in the two pinned approaches.
The relaxed screen reaches its **18-million-move cap** during the
running-class 6926 launch with A held for 26 updates. Its 672 distinct
relaxed side-stop positions include five joint projections from A11
launches using cameras 740 or 741. These projections grant acceleration
and imply no controller-reachable bridge. The later running profiles
and both walking classes remain outside the completed screen.

The native scout compares **580 changed inputs** in 42,423 advances
including prefix and restoration. All three overlapping control RAM
snapshots match the pinned fast descent. Of 348 observed ascending
side stops, 31 distinct movement and vertical states match two of the
selected projected groups. Both measured groups stop on 6938 at Y121.
The modeled 6926 geometries do not have matching stops in these
scout inputs. Three changed histories reach the 6982 position cutoff.
None also keeps the 132 camera pixels.

The exact recovery starts from 12 of those observed stops and
completes **786,728** advances. Its recurrence matches 72 held
updates in the three pinned controls. No modeled recovery from
these roots reaches the 126-pixel reporting threshold under the
fixed vertical arc and actual side contacts. No earlier source
approach earns a replay.

Original-start pinned FCEUX confirms the
[west stop](candidates/west-stop.fm2) at X851.9375/Y121 with camera
X740 on 6938, matching all 47 native full-RAM observations. Its
scout recovery makes no inward reset and reaches X881.625 with
112 camera pixels on 6982. This verifies the farther-west stop
and the limit of its fixed recovery. The frame-rule target remains
open, and no changed input earned a pipe timing test.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E346
python3 -B experiments/E346-four-two-second-strip-ascending-stop/approach.py screen \
  > local/experiments/E346/screen.json
python3 -B experiments/E346-four-two-second-strip-ascending-stop/scout.py scout
python3 -B experiments/E346-four-two-second-strip-ascending-stop/scout.py exact
python3 -B experiments/E346-four-two-second-strip-ascending-stop/scout.py west-witness
python3 -B experiments/E346-four-two-second-strip-ascending-stop/scout.py report \
  | diff -u experiments/E346-four-two-second-strip-ascending-stop/evidence.json -
```
