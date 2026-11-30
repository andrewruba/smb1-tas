# E494 · Measure the 4-2 gap-122 source contact and restart

R000 is the timing reference. E493's pinned movie stands on
the near-pipe exit at X1205.9375/Y112/raw 40 on 7094. Its A20
jump on 7097 reaches the source top with gap 122 and full
speed, but the camera passes X1216 on 7148. A west-side or
deep-foot reset could start a 16-update camera hold. E493's
single-reset allowance of two raw units each frame gives only
7146–7147. An actual restart must use byte-verified dry motion.

## Bounds

1. Authenticate the retained E493 power-on FCEUX replay and
   its traced support, source and parser status. Use verified
   `X_Physics`, `ImposeFriction`, `ImpedePlayerMove`,
   `DoFootCheck`, and `ScrollHandler`. Bound an isolated west
   correction from the pinned cap line through 7160. Give it
   the full running step before collision, initial force 255,
   maximum doubled friction each update, and no speed loss
   from walking caps or a final Down. Check the limit first
   with and then without the one update where collision masks
   Right. A separate repeat-correction or actor route is outside
   this arithmetic comparison.
2. From the measured Y112 support on 7094, replay fresh
   Right+B+A on 7095–7100 with each duration 1–40 previously
   omitted from E493's six durations. Use Right+B elsewhere
   through 7163. Compare 204 changed histories with their
   restored original-start control, using at most 22,000
   emulated updates. Inspect every early Y64 footing, source
   plant clearance, source stop and live camera-safe shallow
   pose. Retain actual coordinates as sixteenths and identify
   moves where scrolling, correction and destination diverge.
3. If a short launch creates a new live Y64 footing at full
   speed, select at most four distinct capped tall-pipe contacts.
   Test a fresh rehop one or two updates after an observed
   support, using A for 1, 2, 3, 4, 6, 8 or 12 updates.
   Cap this at 56 distinct histories and 12,000 additional
   emulated moves. Inspect live 7146/47 contacts and whether a
   real second correction or useful new approach survives.
4. Pin up to one novel useful candidate from power-on. Any
   real safe source mouth by 7160 earns Down and verification
   of 47/0 through descent, World 8 by 7710, playable 8-1 by
   7912 and calibrated displayed axe. Preserve commands,
   controller 2 and opposing directions. Keep bulk observations
   under ignored `local/experiments/E494/`.

## Results

All 54 measured updates from 7094 to 7148 advance 40
sixteenths. In the isolated-stop comparison, continuous
maximum doubled friction is 456 force units per update. Only
the 7147 stop could reach X1348 with that favorable recurrence
and immediate acceleration. `ImpedePlayerMove` also clears the
right collision bit. `ImposeFriction` consumes that bit before
the next `PlayerBGCollision` refreshes it. With the first
update blocked, the best of 104 dates ends at **X1346.5** on
7160, even with initial force 255 and full allowed acceleration
after the block. This comparison covers a single dry west stop.

The 204 omitted A holds and 56 tall-pipe rehops complete in
32,404 native moves. Fifty-eight of the former and fourteen
of the latter pass X1339 alive. None reaches a live safe mouth.
The short-jump group finds capped Y64 footing on 7108–7110;
its best safe shallow pose still ties X1338.4375 on 7147.

Thirteen changed tall jumps first stop on 7145. Their 26
stops on 7146–7147 are repeat corrections after the first
reset. In the [pinned A17 movie](candidates/source-window-contact.fm2)
the first deep-foot correction on 7145 leaves X1332.4375/Y137
at camera X1211, raw zero. Two repeated one-pixel west
corrections reach X1330.4375/Y145 on 7147. The right mask
clears on 7148 and rightward acceleration returns on 7149.
Original-start FCEUX matches all 51 sampled native frames.

[Compact evidence](evidence.json)

```sh
set -o pipefail
python3 -B experiments/E494-four-two-gap-122-contact-window/window.py \
  | diff -u experiments/E494-four-two-gap-122-contact-window/evidence.json -
```
