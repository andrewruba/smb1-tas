# E559 · Retune the tall-pipe rehop on the 7161 source route

R000 is the displayed-axe reference. E289 and E311 land
the last source-pipe jump on 7151 and accept zero-scroll
Down in the intended 47/0 pipe on 7161. The E557 brake
uses their original tall-pipe jump and the existing
source footing. E529 moves the first foot off the source
by a sixteenth at the original falling height, which
causes a deep stop. E306 and E332 bound the ordinary
7160 brake from the same capped approach, including
arbitrary movement dispatch and force. A new measured
Y128 shallow foot one update later could carry a distinct
capped airborne force into the camera-reserved recovery.
Only an actual earlier intended entry advances timing.

## Bounds

1. Authenticate E289's later entry and E286's matching
   early prefix, plus E311's original-start transfer. Match
   the actual first tall-pipe footing on 7114 at X1240.5
   or X1241, Y64 and raw 40. Check `CheckForJumping`,
   `JumpSwimSub`, `DoFootCheck` and `ScrollHandler`.
   From that support, use Right+B and a fresh A on
   7115–7117, held for 6–14 or 26 updates. Keep the
   inherited forward direction and omit B after 7140
   where the parent does. Compare genuine shallow
   source-foot dates, X, speed, camera and actors
   through 7155. Allow 60 changed movies and 19,000
   NES advances. Verify the restored controls.
2. Select at most two physically distinct source
   approaches with first dry Y128 footing on 7150–7152,
   raw 39 or 40, and gap at least 132. Prefer a new
   landing date or an altered airborne vertical state
   at better X. Vary the last two airborne input rows,
   including the landing update, with all eight
   horizontal/B masks. Leave A as recorded. Require
   real shallow support and two matching dry updates
   after landing. Allow 128 changed movies and 16,000
   advances. Preserve the first observed ground phase
   and its untouched original input prefix.
3. Reuse E557's exact measured-support brake through
   7160 and 7161 on each distinct new floor phase.
   Score at camera X1216 and X1215 where the gap
   permits. Compare the best exact 7159 and 7160
   fractions that still reach valid Down against E557's
   strongest bound for the same camera gap and ceiling.
   Allow two million model checks. A new qualifying position,
   earlier latch or a distinct later shallow contact
   that retains the 7161 entry earns at most two
   native final tapes through 7240 and one pinned
   original-start FCEUX selection. Verify 47/0
   throughout descent and playable intended room.
   A frame-rule gain requires source by 7160, World 8
   by 7710, playable 8-1 by 7912 and an improved
   calibrated displayed axe.

Preserve the second port, FM2 commands and opposing
directions. Keep bulk output under ignored
`local/experiments/E559/`.

### Restore the wider route on the native-compatible start

The first wider-route batch stays in 1-1 on the
public-remake title input, as already observed in
E311. Score no trials from it. Apply E311's
controller-transfer procedure to the wider movie
after the shared 6584 playable 4-2 update. Verify
one original-start FCEUX control through 7155.
Compare its physical tall-pipe and source movement,
footing, actors and destination with the original
wider replay. The native batch must match the new
original-start control in full before scoring it.
Allow the two original native comparisons plus
this one retry within 28,000 total rehop advances,
including the desynchronized batch.

### Verify the earlier Down on the new brake

Copy the retained original-start E559 source movie.
Move its Down from 7161 to 7160, leaving 7161
neutral. Compare one matched original-start FCEUX
replay on 7158–7172. Confirm the shared lead-in,
actual 7160 speed and whole-pixel scroll, first
camera X1217, and first changed destination. Keep
the diagnostic movie and bulk trace in ignored
output unless it reaches the intended entry.

## Results

The original wider control stays in 1-1 in its
8,426-advance diagnostic batch. The controller
transfer matches 43 physical samples against the
pinned wider route. Both restored native controls
then match all 42 samples from their own original
starts.

The 60 tall-pipe rehop tapes test 7115 through
7117. Only the 7115 launches reach qualifying source
support. The later launches enter the death routine
at X1248–1248.5. Each of the 20 qualifying launches
still lands on 7151. Holding A for seven updates
changes the airborne Y on 7150 from 126 to 128
while keeping running pace. This gives a different
shallow descent into the same source-foot date.

The 128 final-air pairs produce 12 distinct usable
ground states and match 244 dry updates. The
256,695 modeled movements compare both camera
ceilings for the wider route and X1216 for the
remake. The wider route ties E557's X1215 brake
and leaves E435's larger X1216 position intact.
No new phase accepts zero-scroll Down by 7160.

The [retained replay](candidates/tall-rehop-source.fm2)
uses A7 on 7115, Left on 7150 and Right on 7151.
It spends one sixteenth before landing, from
X1333.5 to X1333.4375, and stays at raw 40 at the
foot. This fractional phase lets it brake to
**X1347.125/raw17 on 7159**, **1/16** farther east
than E557's exact E311 comparison at the same
camera gap. The E311 movie also reaches
X1348.0625 on 7160, with raw 16. E559 reaches
that same X with raw 15. It still crosses an
integer column on that update.

| Frame | X | Y | Camera | Raw speed | Saved scroll |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 7150 | 1330.9375 | 128 | 1198 | 39 | 2 |
| 7151 | 1333.4375 | 128 | 1201 | 40 | 3 |
| 7159 | 1347.125 | 128 | 1215 | 17 | 1 |
| 7160 | 1348.0625 | 128 | 1216 | 15 | 1 |
| 7161 | 1348.9375 | 128 | 1216 | 14 | 0 |

Original-start FCEUX matches all 90 final native
observations and the preceding changed rehop and
landing. The movie accepts Down on **7161** and
holds **47/0** through descent. Intended room
control starts on **7236**, tying E311. The
successful native stages use 39,360 advances.

The matched original-start replay with Down on
7160 accepts the pipe at raw 15. Mario moves
15/16 pixel from X1347.125 to X1348.0625, so the
latch saves **+1 whole pixel** of scroll. The
camera reaches **X1217 on 7161** with destination
47/0. On **7162** it reaches X1218 and selects
66/8. This is an earlier latch to the wrong room,
and the frame rule remains open.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E559-four-two-tall-rehop-source-phase
python3 -B "$experiment/rehop.py" | diff -u "$experiment/evidence.json" -
```
