# E190 · Retune the next 8-1 Koopa stomp on the earlier warp route

R000 starts playable 8-1 on 7933, playable 8-2 on 10979 and finishes
at 17,868 displayed frames. E186's [far-floor movie](../E186-eight-one-pipe-continuation/candidates/far-floor.fm2)
uses an earlier 4-2 warp and ties the 8-1 start. Its pinned FCEUX trace
matches R000's position, height and speed from 8590 to 8717. It dies
on 8718 at X1960.4375 while R000 bounces. A usable continuation can
help carry a faster warp with this enemy phase. Only the next playable
section and the calibrated displayed finish establish timing gains.

## Hypothesis and starting state

The retained R000 trace from E025 has the Koopa at X1966/Y184 on
8717. Its enemy state changes to 4 and Mario receives vertical speed
−4 while still at Y173. The next update rises to Y169. In the verified
game code, `PlayerEnemyCollision` skips alternate `FrameCounter`
updates. The ground collision step sets vertical speed to zero if
the feet land first. E048 shows how an earlier 4-2 warp can shift the
collision phase at the same playable 8-1 start. The death one update
after R000's stomp is consistent with this mechanism. Confirm the
changed movement and, where observable, the enemy's actual state.

Use the E186 movie from power-on through 8689. The original jump
launches on 8695 with A held for three updates. A slightly later
takeoff or a longer hold may keep Mario above the floor while moving
downward at the delayed contact. Correcting a subsequent bounce or
landing requires the correct active level and useful running pace.

## Bounded controller comparison

Test a fresh A on 8691–8699, held for one through twelve updates.
Compare the inherited horizontal inputs, Right+B from 8690 through
launch, and Right+B from 8690 through the end of the A hold. Strip
the original A edge in this window before applying the new one and
leave the rest of the movie, controller 2 and commands unchanged.
Observe through 8900. The screen includes 314 distinct changed schedules,
one unchanged parent and one restored comparison, with at most 75,365
emulator updates. Score the possible
stomp, passage beyond the same Koopa and the inherited tail's live
position. R000 is X2000.4375/Y176 at raw 40 on 8734 and X2415.4375/Y144
at raw 40 on 8900.

A live full-speed route to the later checkpoint earns a no-change
replay of its inherited suffix to measure the actual 8-2 split. A
nearby obstacle needing a further input change gets a separately
defined bound before trial. Replay the best new history from the
original start in pinned FCEUX. Verify earlier splits through the
calibrated displayed axe and ending.

```sh
python3 experiments/E190-eight-one-late-koopa/scout.py
python3 scripts/try_inputs_v2.py \
  --movie experiments/E186-eight-one-pipe-continuation/candidates/far-floor.fm2 \
  --config local/experiments/E190/scout.json --out local/experiments/E190/scout-001
```

The run logs, generated configs and unselected movies stay under
ignored `local/experiments/E190/`.

### Diagnostic correction

The first run completed the entire input set. Its event filters used
the original entrance pointer 48/0, but the local parser had already
selected 66/2 as a possible pipe destination while Mario was still
playing 8-1. The filters therefore missed real contacts. Score the
same controller rows with the current World 8-1 and control state
and without a filter on that prospective destination. The raw trace
from the first run already shows a longer hold stomping the Koopa
on 8718. The second run collects the corrected event counts.

```sh
python3 experiments/E190-eight-one-late-koopa/scout.py \
  --config local/experiments/E190/scout-002.json
python3 scripts/try_inputs_v2.py \
  --movie experiments/E186-eight-one-pipe-continuation/candidates/far-floor.fm2 \
  --config local/experiments/E190/scout-002.json --out local/experiments/E190/scout-002
```

## Next jump from the delayed stomp or higher bypass

With the corrected filters, the first screen observes 82 changed
bounce candidates and 76 grounded running passages beyond the Koopa.
Holding A for four updates on the original launch gives X1960.4375
and Y170 on 8718, with the Koopa in state 4 and Mario's vertical
speed −4. It lands one update later than R000, so the inherited
8735 A arrives before Mario can make a fresh grounded jump.

The running 8696 launch with A held three updates instead gives the
delayed stomp on 8718 and the same X2000.4375/Y176/raw 40 as R000 on
8734. Its inherited tail dies near X2240. A higher launch on the
same frame with A held eleven updates bypasses the first Koopa
entirely. It is the live positional leader of the original screen,
X2404.875 and raw 39 on 8900, 10.5625 pixels behind R000.

Use those three exact original-start exported movies through 8734.
Set the following A edge on 8735–8741, held for 1, 3, 5, 8, 12, 16,
22 or 30 updates. Compare unchanged horizontal inputs, which are
neutral through this window, with Right+B through 8778. Resume all
inherited inputs from 8779 and evaluate on 8900 and 9050. This is at
most 112 new controller histories per starting movie, one unchanged
parent and one restored comparison. Rank successful live running
states by progress at 9050. Replay a leading candidate that survives
at useful pace through the actual 8-2 split from power-on.

```sh
for seed in stomp late-landing bypass; do
  python3 experiments/E190-eight-one-late-koopa/second.py "$seed" --check
  python3 experiments/E190-eight-one-late-koopa/second.py "$seed"
done
```

## Verified continuation

The [delayed-stomp movie](candidates/delayed-stomp.fm2) reaches
X1960.4375/Y173 at raw 40 on 8718. Pinned FCEUX observes the Koopa at
X1966/Y184 in state 4 and a −4 vertical speed for Mario. The ordinary
engine is still active. At the corresponding update of the unchanged
E186 parent it enters the death routine at X1960.4375/Y176 with the
Koopa still active. The repaired route returns to X2000.4375/Y176
in running state on 8734, matching the baseline position and speed.

The three follow-up groups complete 333 distinct changed histories.
Sixteen have useful running position on 8900. The selected
[longer route](candidates/longer-route.fm2) launches on 8736, holds
A for eight updates and uses Right+B through 8778. It reaches
X2408.0625/Y156 at raw 39 on 8900, 7.375 pixels short of R000's X.
It remains near X2430 on 9050. None of the follow-ups qualifies at
the 9050 pace checkpoint, so there is no 8-2 timing candidate.
The two pinned replays match all 23 overlapping native RAM snapshots.
[Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E190-eight-one-late-koopa/candidates/delayed-stomp.fm2 \
  --out local/experiments/E190/fceux-stomp-001 --start 8714 --end 8900
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E190-eight-one-late-koopa/candidates/longer-route.fm2 \
  --out local/experiments/E190/fceux-longer-001 --start 8734 --end 9050
python3 experiments/E190-eight-one-late-koopa/catalog.py \
  | diff -u experiments/E190-eight-one-late-koopa/evidence.json -
```
