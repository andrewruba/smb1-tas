# E169 — Rebuild eastward speed before the low 8-2 column contact

Parent R000 reaches playable 8-3 on 13122 and finishes in 17,868
displayed frames. The earlier 13101 split needs the six-interval
ending timer by 12828 on the matched path. This experiment tests
an upstream foothold for a later underfloor route. Any earlier split
needs the actual transition and a pinned original-start finish replay.

## Starting state and hypothesis

The verified [E143 west-gap movie](../E143-eight-two-west-ledge-drop/README.md)
steps off the upper stair at X3229.5/Y128 with raw speed 16 on
12280. It takes three separate eastward side stops during its fall.
At X3234.9375/Y192 on 12300, raw speed is only 6. The next movement
reaches X3235.4375 before the side response and misses the right foot.
The E135 and E160 alternate approaches enter a separate gap east of
this column. The published [minimum-A route](https://tasvideos.org/7094S)
uses enemy-assisted 8-2 stair contacts and two Bills at the ending.
This test uses a fall from the west and aims to open a different
takeoff through the last gap.

In the pinned PRG0 source, `PlayerBGCollision` samples the descending
foot before the side checks. The small right foot uses X+12 and the
side uses X+13. At the isolated column starting X3248, Y192–196 gives
the legal descending-foot band. `LandPlyr` snaps Y to 192, while a
following `ImpedePlayerMove` can still clear speed and eject Mario.
A raw speed of at least 33 from X3234.9375 would retain foot overlap
even after a one-pixel ejection. A slower hit may still leave the
grounded flag for one update. A fresh A can distinguish a true
usable jump from a transient flag without a usable support.

The E143 drop profiles continued east as soon as their brake or
fixed coast ended. Split that approach into independently timed
brake and coast intervals. Aim to delay the first wall contact
until the lower band while retaining more raw speed. Ground facing,
airborne cache and side masking make the exact progression a replay
question. A descent below the control area gives no route credit.

## Controller bounds

Use two stocks of exact original-start inputs, with all commands and
controller 2 preserved. Change only controller 1 in the windows below.

- **Variable descent.** Begin after R000 frame 12240. Start running A
  on 12244–12250 for 4, 7, 9 or 13 updates, with Left on the preceding
  update. Begin Left at 12260, 12263, 12266 or 12269 for 12, 15, 17 or
  19 updates, then coast 0 or 3 updates before returning to Right+B.
  Preserve the chosen A hold. Evaluate 896 schedules through 12318.
- **Late recovery.** Begin after frame 12279 of E143's west-gap movie.
  Continue Left through 12282–12293, then coast for 0–7 updates before
  Right or Right+B through 12318. Evaluate 192 schedules. This tests
  the actual start of the fall without changing the earlier jump.

Each batch includes automatic reference and restoration playback. The
combined ceiling is 102,129 native frame advances. Watch first low-band
position, pre/post-contact X and speed, and grounded Y192 at X3235–3244.
Keep fixed per-frame traces in the low band only. Select at most one
distinct apparent grounding per parent for a separate 12-update check
with a fresh A and Left, Right or neutral, holding A for 1 or 3 updates.
Run only when a scout produces an actual ground pose on the west
ledge. Pin any distinct contact from original start in FCEUX, even
when the following jump fails. Keep bulk artifacts under ignored
`local/experiments/E169/`.

```sh
python3 experiments/E169-eight-two-west-gap-recovery/scout.py descent --check
python3 experiments/E169-eight-two-west-gap-recovery/scout.py late --check
python3 experiments/E169-eight-two-west-gap-recovery/scout.py descent
python3 experiments/E169-eight-two-west-gap-recovery/scout.py late
```

## Verified results

The descent and late batches completed 896 and 192 explicit
histories, including one explicit match to the late reference.
All 102,129 native updates and both restoration checks completed.
Neither batch produced even a one-update ground state in the
target low band. No fresh-A continuation qualified.

The [new descent](candidates/descent-low-band.fm2) reaches
X3234.875/Y188 with raw speed 9 on 12296. On the next update its
cached speed becomes 10 and the right side response records
X3234.5/Y192, actual speed zero, and side timer 16. The source
reconstructs X3235.5 before the one-pixel ejection, still **half
a pixel short of the right foot**. The same reconstruction uses
the preceding X plus the positive cached travel. This response
comes four updates before E143's lower-band wall response and
moves 1/16 pixel farther inward before ejection. From the measured
12296 pose, even adding two raw speed units for the last movement
reaches only X3235.5625. A different preparation has to improve
the earlier incoming position or speed.

The [late recovery](candidates/late-low-band.fm2) reaches the same
Y192 side response on 12300, one update before E143's, at inferred
X3235.4375. Neither pose retains foot contact. Pinned FCEUX 2.8.0
matches all 44 overlapping full RAM samples from the original start
across the two movies. The observations end before the flag, with
no earlier 8-3 or calibrated finish measured. [Compact evidence](evidence.json)

The first descent replay timed out before capturing the observation
window. Replaying the same movie in a fresh output directory supplied
the retained observation. Both original-start replays use the pinned
NTSC toolchain and read-only observer.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E169-eight-two-west-gap-recovery/candidates/descent-low-band.fm2 \
  --out local/experiments/E169/fceux-descent-002 --start 12289 --end 12310
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E169-eight-two-west-gap-recovery/candidates/late-low-band.fm2 \
  --out local/experiments/E169/fceux-late-001 --start 12289 --end 12310
python3 experiments/E169-eight-two-west-gap-recovery/catalog.py
```
