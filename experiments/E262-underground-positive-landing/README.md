# E262 — Preserve positive speed on two underground wall landings

R000 starts playable 4-1 on 3981 and 8-1 on 7933 and reaches the displayed
axe on 17,868. Compare a local collision technique in both underground clips.
Speed on the landing is a diagnostic. Any route gain requires a correct
earlier playable split and original-start displayed-axe verification.

## Matched starts and hypothesis

Use the pinned [E099 early crossing](../E099-one-two-wall-contact-search/candidates/early-crossing.fm2)
through 3585 and [E254 force-252 clip](../E254-four-two-compensated-clip-approach/candidates/late-phase-4.fm2)
through 6795. The first is X2686.3125/Y62 and the second is X478.3125/Y127.
Both have raw speed zero, force 252, leftward facing and movement, and the
left side masked by the wall. Their inherited neutral update lands at Y64
and Y128 respectively, receives a one-pixel east correction and leaves
raw speed zero.

`DoFootCheck` uses the shallow Y range to land, then the first side sample
can see the solid tile to Mario's left. `ImpedePlayerMove` preserves
positive speed on that side. A Right+B update during the landing could
reach raw +1 with the same grounded state. This exchanges the eastward
one-pixel correction for earlier acceleration and may change the next
grounded or fresh-jump update. E097 observes positive movement on a later
1-2 update. E254 and E255 do not vary 6796 on the selected force-252 setup.

## Fixed input comparison

At each site, independently use either the inherited neutral or Right+B
for the first landing update, and the inherited input, Right+B or
Right+B+A for the next update. Keep every other row unchanged, including
commands and controller 2. These are six policies per site including the
unchanged controls. Replay from power-on in pinned FCEUX, using complete
RAM from 3585 through 3643 and 6795 through 6843. If a batch needs a
single-emulator fallback, use each unchanged original-start movie to
establish the exact branch, compare complete restored RAM and validate a
selected changed path with a direct fresh playback. Restore each area
from its own controller prefix.

Compare actual signed speed, force, side timer, facing, landing, first
full running speed, net position and camera offset. Preserve any new
positive landing even if its fixed follow-up is slower. A result that
improves the inherited phase at the end of a passage earns a separately
scoped downstream pipe trial. Keep exhaustive state and trial movies
under `local/experiments/E262/`.

## Verified result

The first-frame Right+B preserves raw speed +1 on both ground contacts.
The wall still masks the same input direction, and the camera stays at
its inherited position. The changed landing retains force 204, avoids
the one-pixel east correction, and lets the side timer count down to 15.
The inherited neutral landing has raw speed zero and refreshes the timer
to 16. A second Right+B reaches raw +3 and timer 14 on both sites.

| Site | Landing | Inherited neutral | Right+B on the landing | Camera |
| --- | ---: | --- | --- | ---: |
| 1-2 | 3586 | X2687.3125/Y64, speed 0 | X2686.375/Y64, speed +1 | 2563 |
| 4-2 | 6796 | X479.3125/Y128, speed 0 | X478.375/Y128, speed +1 | 361 |

- **1-2.** The [positive-landing witness](candidates/one-two-positive-landing.fm2)
  keeps the inherited next input. That neutral input receives the
  one-pixel east correction and refreshes the timer on 3587. On 3643 Mario
  reaches X2778.375/camera 2647 with 131 pixels of separation. The parent
  reaches X2780.25/camera 2646 with 134. Both first reach raw speed 40 on
  3628. The changed route trades 1.875 pixels of pace for a three-pixel
  smaller separation, still seven pixels wider than E191's supported
  Warp Zone activation target.
- **4-2.** The [positive-landing jump](candidates/four-two-positive-landing-jump.fm2)
  uses fresh Right+B+A on 6797 and keeps speed +3. It reaches the Y112
  platform on 6813 at X493.375/raw 24/camera 366. The parent reaches it
  on the same frame at X493.1875/raw 24/camera 361, with one update left
  on the scroll hold. At 6843 the changed line is 0.4375 pixels ahead
  at X561.1875, with separation 127 instead of 132. It misses the
  projected pace cutoff of X564.125 and the required 132-pixel separation.

All six policies per site and the restored controls completed in pinned
FCEUX. For 1-2, a fresh unchanged replay supplied the full RAM anchor and
matched the archived E099 movement fields through 3605. For 4-2, E254's
unchanged pinned trace already supplied the full RAM anchor. Every branch
restored all 2,048 game RAM bytes exactly. The unchanged and final restored
controls match all 108 archived or fresh anchor observations. The two
selected direct power-on replays also match all 108 corresponding batch
observations byte for byte. The local contact transfers between passages
within these inputs. Neither continuation earned a pipe or full-run timing
trial.

Run from the repository root with pinned FCEUX, `QT_QPA_PLATFORM=offscreen`
and `SDL_VIDEODRIVER=dummy`. The playback commands create their output paths
under ignored `local/experiments/E262`. The [compact evidence](evidence.json)
contains the exact inputs, root and trace hashes, and all six outcomes
for each site.

```sh
python3 -B experiments/E262-underground-positive-landing/compare.py 1-2 check
python3 -B experiments/E262-underground-positive-landing/compare.py 4-2 check
python3 -B experiments/E262-underground-positive-landing/compare.py 1-2 anchor
python3 -B experiments/E262-underground-positive-landing/compare.py 1-2 batch
python3 -B experiments/E262-underground-positive-landing/compare.py 4-2 batch
python3 -B experiments/E262-underground-positive-landing/compare.py 1-2 direct run-inherit
python3 -B experiments/E262-underground-positive-landing/compare.py 4-2 direct run-jump
python3 -B experiments/E262-underground-positive-landing/compare.py all report \
  | diff -u experiments/E262-underground-positive-landing/evidence.json -
```
