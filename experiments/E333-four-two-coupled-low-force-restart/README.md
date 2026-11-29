# E333 · Couple steering and release at the first 4-2 shelf jump

E311 reaches X563.5 with raw speed 40 and 132 camera pixels on
6843. It takes the correct source pipe on 7161 and World 8 on 7711.
E332 bounds the later brake at 5/8 pixel short, giving the earlier
route an approach screen of X564.125 with the same speed and camera
gap on 6843. The timed goal is source entry by 7160 with destination
47/0 through descent, World 8 by 7710, playable 8-1 by 7912, and an
earlier calibrated axe from the original start.

## Starting states and hypothesis

Use three original-start movies and their pinned full-RAM samples
after 6796. E311's remake is X479.5625/Y128 at raw zero and force
96. E318's early wall jump has the same X and Y at force 28 and
can charge its first one-pixel correction while jumping on 6797.
E294's fast recovery is X478.4375/Y128 with raw 1 and force 184.
All three start with camera X361. Compare the actual terrain and
collision masks at each root. E318's two corrections are followed
by sustained Right+B and yield X493.3125/Y112 on 6813. E323 bounds
that fixed correction and acceleration family. E294 releases its
camera earlier and reaches X564.0 on 6843 with 129 camera pixels.

Steering, the transition to air and the first A release together
can choose when to spend a correction for speed. The ground input
filter and the raw input seen by the skid logic also differ on some
rows. Earlier work couples first or second airborne steering with
mostly fixed acceleration afterward. Test all direction, B and
grounded filter classes on four consecutive recovery updates,
including after a first-update jump. Permit a later one- or
two-update coast before upper support so capped speed can reach the
shelf with a different force. Check `PlayerPhysicsSub`, `LRAir`,
`GetPlayerAnimSpeed`, `ImpedePlayerMove` and `ScrollHandler` in the
verified game source. Keep both controller ports and all commands.

## Bounded comparison

Validate E155's masked movement and vertical/contact order against
all three pinned movies through their first open Y112 support.
Use the true loaded tiles and compare camera and hold timer on every
control update. On 6797–6800, vary Left, Right, both or neither and B.
On ground also compare Up and Down, including simultaneous inputs.
Start at most one fresh jump, on any grounded update in that window,
with a continuous A hold of one to four updates. After 6800 use
Right+B or B alone, allowing up to two B-only rows through first open
Y112 support or 6820. Continue the chosen A hold across the window
boundary. Preserve complete distinct model states, including camera,
collision masks, absolute speed cache and the vertical phase. Set
limits of 400,000 states per layer and 12 million movement updates
total across the three roots.

At each open Y112 support, compare the E200 ordinary acceleration
envelope through 6843 and the greatest integer camera separation
attainable before the remaining hold expires. Apply the exact E200
ordinary recurrence to up to 32 distinct states passing both relaxed
gates, prioritizing position then separation. Keep each root's best
joint camera and pace result. Test up to eight distinct support
histories with native playback and recovery through 6843, comparing
the E311 recovery on the original dates or relative to the support,
and continuous Right+B. Use at most 30,000 native advances and retain
up to two distinct support/pace witnesses from original-start pinned
FCEUX. Preserve simultaneous directional masks. A pace-qualified
state merits a separately defined source-pipe and split continuation.

Keep bulk model and replay evidence in `local/experiments/E333/`.

## Verified result

The model matches 52 inherited movement, collision and camera
updates through the first shelf landing in the three pinned
controls. The coupled comparison completes 1,745,348 movement
advances, with 49,301 states in the widest layer. It finds 126,250
distinct shelf states. Ten pass the relaxed pace and camera cuts.
The exact ordinary movement continuation for those ten gives at
most X563.5 at 6843 with the required camera gap.

The native experiment uses 21,798 advances, including the three
original-start controls and their restoration checks. All 423
compared movement updates in the 24 changed movies match the
model through upper support. Pinned FCEUX matches all 48 native
full-RAM samples for each of the two retained routes.

| Route | First upper support | X on 6843 | Integer camera gap |
| --- | --- | ---: | ---: |
| E311 control | 6814, X496 | 563.5 | 132 |
| [Best pace](candidates/best-pace.fm2) | 6813, X494.625 | **564.125** | 129 |
| [Closer camera](candidates/closer-camera.fm2) | 6813, X493.8125 | **563.625** | 131 |
| Best changed run with 132 pixels | 6814, X496 | 563.5 | 132 |

Both pinned changes use Right+A without B on 6797 and Right alone
on 6798–6800. The best pace comes from the moving E294 floor. Two
capped coasts on 6812–6813 leave force 24 for the 6814 release.
The full recovery improves E294 by 1/8 pixel on 6843. Its camera already
moves on 6811. The closer-camera route starts at raw zero on the
E318 floor, keeps the correction on 6797, and starts accelerating
on 6798. Its hold expires just after X492.3125 on 6812. At camera
X361 the route needs X493 by then to keep 132 pixels once scrolling
resumes, putting the missing integer gap 11/16 pixel away at that
point. The strongest joint timing and camera state still needs more
pace or another hold before the source pipe. No trial qualifies for
the 7160 source-pipe continuation.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
mkdir -p local/experiments/E333
python3 -B experiments/E333-four-two-coupled-low-force-restart/restart.py model \
  > local/experiments/E333/model.json
python3 -B experiments/E333-four-two-coupled-low-force-restart/restart.py native
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E333-four-two-coupled-low-force-restart/restart.py pin
python3 -B experiments/E333-four-two-coupled-low-force-restart/restart.py report \
  | diff -u experiments/E333-four-two-coupled-low-force-restart/evidence.json -
```
