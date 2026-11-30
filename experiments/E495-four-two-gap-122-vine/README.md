# E495 · Preserve the fast 4-2 shore while suppressing the source plant

R000 is the full-run benchmark. E493 carries E492's 61/16-pixel
lead over E489 through the shore at running speed with camera
gap 122. Its X1352 Piranha first appears on 7058 and hits Mario
on 7149. Test whether a short change by the lift creates a real
vine setup that fills the last ordinary slot at that one-time
allocation, while keeping the running lead. Any source-time
claim requires an actual 47/0 latch by 7160, the World 8 pipe
by 7710 and playable 8-1 by 7912 from original-start replay.

## Starting state and mechanism

Use the original-start [E493 movie](../E493-four-two-fast-gap-122-source/candidates/fast-gap-122-source.fm2)
and its pinned `fceux-fast-source` trace, plus E492's `fceux-restart`
trace where the input prefixes are identical through 7053.
Branch after 6969 and keep the actual platform and actor state.
The inherited jump starts on 6973 and holds A for 17 updates.
The movie stays airborne between 6973 and 7014, so pressing A
around 7005 as in E446 cannot directly reproduce its lift jump.

`CheckForJumping` requires a new A edge from support.
`JumpSwimSub` switches to the heavier falling force after an
early A release, so even one changed input row can expose a
different lift landing. Verify actual support Y against the
descending platform's Y minus 32 and its collision flag. Small
Mario's head probe samples X+8/Y+18. The new jump has to clear
the coin brick at X1008/Y128 and touch the X1024/Y80 vine
while rising. `VineBlock` places the first vine in slot 5.
The E446 continuation shows a later vine in an ordinary slot.
`VerticalPipe` tries `FindEmptyEnemySlot` only on the first
column. Five live ordinary slots deny the X1352 plant even if
the normal source pipe renders. Track both events directly.

## Search bounds

1. Read the authenticated platform and collision code and match
   the restored control samples. Test A on 6970–6976 (up to
   three updates around the inherited launch) for 1, 2, 3 or
   14–20 updates. Separately remove one to three consecutive
   A updates from the original 6973–6989 window, then resume the
   inherited inputs. This is at most 118 edited controllers.
   Read 6970–7008, keeping exact measured lift supports, raw
   speed, position, and A readiness separately. Favor the
   earliest states still on the inherited capped X line.
2. Group raw-40, live lift supports at Y154 or above by date
   and the horizontal/vertical movement state. For at most
   24 distinct early support dates and phases, permit A on the
   very next update. If the previous A bit is set, include a
   one-update release on the same measured support only when
   the following sample still has support. Test 1, 2, 3, 12,
   18, 24 or 30 A updates. Preserve the inherited near and
   tall jump input through 7163. Screen up to 168 movies through
   7098, comparing vine growth and the first 7058 plant check,
   true 7053–7056 footing, X, speed and camera gap. Reuse the
   bounded native harness and keep raw logs under ignored
   `local/experiments/E495/`.
3. A true plant-free vine setup earns a source continuation.
   Keep at most three distinct candidates, favoring capped X
   and >=122 gap. For each, test up to four fresh near-jump
   dates on 7054–7057 with A29, A30, A31 or A32. On measured
   near-pipe footing, allow up to four distinct best fresh
   tall launches with A16, A18, A20, A22 or A24 through 7163.
   Apply the E493 mouth and pace-date diagnostics. Independently
   pin one plant-free full-speed setup, or the greatest measured
   vine/slot gain if no source qualifies. Keep both ports,
   commands and opposing-direction inputs intact.

## Results

The lift grid completes 112 distinct changed movies. It finds 387
supported samples and 12 distinct selected raw-40 lift phases.
Releasing A on **6981** alone gives the earliest capped support on
6995 at X958.4375/Y144. The inherited movie passes the same X
at Y106 in the air. The support remains valid on 6998, at
X965.9375/Y147. Fresh Right+B+A on **6999–7016** creates the
X1024 vine on **7019**, before the one-time source-plant check.
The fixed E493 jumps on 7054 and 7097 remain usable.

Fourteen of 84 vine continuations both activate the vine and
preserve **X1108.4375/raw 40/gap 122** on 7055, the entire
61/16-pixel advance over E489. All fourteen have five occupied
ordinary slots at the original 7058 plant allocation. The selected
movie's ordinary slot 1 contains vine ID 47 while slot 5 contains
the visible X1024 vine. The original has four occupied ordinary
slots on 7057 and adds its X1352 Piranha to slot 4 on 7058. The
two movies visit the same camera X993 and parser task on 7058.

Original-start FCEUX matches all 48 sampled native states on
the [plant-free cap movie](candidates/plant-free-cap.fm2),
with no X1352 plant through frame 7163. Its horizontal line matches
E493 on every update through 7148. It stays at running cap after
the original's 7149 plant collision, reaching **X1348.4375/Y128
on 7151**. Its camera has already crossed 1216 on 7148, and the
destination becomes 66/8 on 7149.

Sixteen near-jump variations supply four tested fresh launch dates
on 7095–7098. All 20 tall-jump continuations stay plant-free and
ten remain live at raw 40 on 7160. The best intended-destination
position remains X1338.4375 at camera X1216 on 7147, 9.5625 pixels
short of the mouth. No mouth with intended 47/0 earns a Down
replay, and this experiment establishes no earlier 8-1 split.

```sh
experiment=experiments/E495-four-two-gap-122-vine
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie "$experiment/candidates/plant-free-cap.fm2" \
  --out local/experiments/E495/fceux-plant-free-cap --start 6969 --end 7163
set -o pipefail
python3 -B "$experiment/vine.py" | diff -u "$experiment/evidence.json" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
