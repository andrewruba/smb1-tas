# E341 · Screen an earlier side stop at the first 4-2 brick strip

The E311 World 8 pipe entry on 7711 reaches playable 8-1 on 7933.
The earlier interval needs the World 8 pipe by 7710 for an equivalent
loader. A first-strip route needs 132 camera pixels and X911.625 on
6982 before testing source entry by 7160. E337 varies steering from
the existing first deep foot. E329 bounds uninterrupted precontact
running arcs with an initial westward foot ejection. An upper side
stop preceding a descending deep foot can let the first foot
correction go east and could change the hold and pace together.

## Starting point and bounds

Use the pinned E218 upper-shelf control at X748.0625/Y112, raw 40
and camera X636 on 6896. Verify the actual X800 terrain and the
E329 running-jump controls. Compare launch dates 6897–6903 and
continuous A holds of 1–32 updates, including the raw running and
two walking vertical classes in the verified PRG0 source. A walking
jump may use at most 24 raw speed in ordinary movement from the
walk-class cache. Grant any horizontal progress from zero to the
class cap before the first stopped side. Keep the ordinary moving
camera gap of 112 before the stop. Apply actual head, feet and side
probes in their game order from the loaded map. Reject head bumps,
normal lands and terrain departures before the first stop.

A stop needs to be a right-side collision, reached with nonnegative
velocity. Apply its one-pixel west correction and grant the full
raw-speed reset. During the ensuing foot window, grant up to two raw
units of horizontal acceleration in either direction, at most the
walking cap after the reset, and keep the moving direction when
raw speed is zero.
Apply each subsequent deep foot and side response in probe order.
End the modeled handoff on the last upper contact band before lower
support or when the root leaves the bounded terrain. As a necessary
screen, allow two more raw units of eastward speed per update, up to
40, to the last held frame and then through 6982, ignoring vertical
support conditions in that projection. Record X/camera, latest hold,
and closest pace. An ordinary deep-foot stop followed by the known
inward sequence is a positive control for the collision calculations.
Use at most five million modeled advances and 250,000 live states.

Up to four distinct pre-stop vertical profiles that pass the joint
screen qualify for a native comparison. Retain the archived E218
prefix through 6896, varying the measured launch date, hold and one
Left+B or Left+Right+B preparation on either of the preceding two
updates. Use Right+B before one one- to six-update Left+B brake
during the approach, varying its start from the four updates before
the modeled stop through the stop. Use Left+B once after the first
stop and B alone through the upper contacts, then Right+B with the
E220 bridge. Cap this arm at 640 histories and 80,000 native advances.
Pin any actual new leading hold in original-start FCEUX. Store full
trial output under ignored `local/experiments/E341/`.

## Complete the ascending-side pass

The five-million-update screen stopped before completing the
ascending roots. The descending-only pass is small because a
first descending side probe is possible only at integer X787.
It ejects Mario to X786 or less and resets raw speed. When at
most eight deep-foot updates remain, a generous two raw units
per update cannot skip the repeated X787 side stop to reach the
first deep foot at X788.

Retain that bound and compare the ascending roots with one
additive budget of up to 60 million model advances. Share
identical remaining vertical samples and first-stop positions
across dates, measuring bridge pace on their original dates.
At identical X, raw speed, moving direction and prior inward
contact, keep the latest timer reset in this optimistic screen.
End coverage explicitly at the advance cap if reached. Candidate
admission and gameplay limits stay as defined above.

## Exact restart from the measured ascending side

The native trial found a matching running-class side stop at
X787.9375/Y57 with camera X676 on 6913 and raw speed zero.
Its fixed continuation does not perform an inward deep foot.
Test the restart as a separate, exact input comparison. Use every
distinct measured native state matching the ascent, camera X676,
and pre-correction X788–788.9375 on 6913–6914. Verify the grounded
and airborne movement against the native inherited suffix and the
exact dry vertical profile. Keep simultaneous directions, commands
and controller 2.

Try all eight Left/Right/B classes through the upper collision bands.
Use the actual movement cache, stored force, collision mask, and
moving and facing directions. Check feet before sides, tracking each
timer reset. End branches that change the fixed arc by hitting the
head or getting an ordinary upper-row landing. Through the Y112
lower-strip support and remaining hold, use E220's exact dry
horizontal and ground-input choices, permitting a single grounded
fresh A only in the last four held updates. Verify whether the
new approach keeps 132 camera pixels and has enough remaining
movement for X911.625 on 6982. At most eight million modeled
advances and 120,000 states per layer. Replay at most eight leading
histories through 6982, with bridge A on 6944, 6945, or 6946, and pin
the strongest changed useful result from original start. Only an
actual pace and separation pass earns a 7160 source continuation.

## Results

The completed comparison evaluates **639** distinct dry profiles in
**5,003,765** modeled advances. The descending first-stop case
never reaches an inward foot. Two eleven-update running jumps pass
the relaxed screen from an ascending Y57 stop. Their best optimistic
projection reaches X915.3125 on 6982 with 133.0625 camera pixels.

The native harness tests 160 changed inputs in 20,828 advances
including the prefix and restoration check. Two distinct states
reproduce the projected starting geometry. The
[rising side stop](candidates/rising-side-stop.fm2) reaches
**X787.9375/Y57 at camera X676** on 6913. Pinned FCEUX matches all
87 native full-RAM samples from the original start. No native
history meets the 6982 pace and camera cutoffs.

The exact restart matches all 30 in-scope native control updates.
Across 181,392 advances from the two measured starts, it finds
no inward deep-foot sample and no candidate for a source-pipe
continuation. Its best-case later horizontal filter eliminates the
remaining states before their camera holds expire.

An independent complete E311 replay confirms source pipe **7161**,
World 8 pipe **7711**, playable 8-1 **7933**, and the displayed axe
at **17,868**. The earlier timing interval remains open.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
mkdir -p local/experiments/E341
python3 -B experiments/E341-four-two-first-strip-prestop/prestop.py \
  > local/experiments/E341/screen.json
python3 -B experiments/E341-four-two-first-strip-prestop/prestop.py --descending \
  > local/experiments/E341/descending.json
python3 -B experiments/E341-four-two-first-strip-prestop/prestop.py --scout \
  > local/experiments/E341/native.log
python3 -B experiments/E341-four-two-first-strip-prestop/recovery.py screen \
  > local/experiments/E341/exact.json
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E341-four-two-first-strip-prestop/candidates/rising-side-stop.fm2 \
  --out local/experiments/E341/fceux-stop-001 --start 6896 --end 6982
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B scripts/measure_timing.py \
  --movie experiments/E311-four-two-native-remake-start/candidates/remake-from-r000.fm2 \
  --out local/experiments/E341/timing-e311-001
python3 -B experiments/E341-four-two-first-strip-prestop/report.py \
  | diff -u experiments/E341-four-two-first-strip-prestop/evidence.json -
```
