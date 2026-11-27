# E102 — Shift the first 8-4 wall landing by one frame

R000 enters the raised pipe on 16184, starts playable fish-room control
on 16354, and finishes at 17,868 displayed frames. E017's closest Down
input on 16183 reaches X2435.9375. The mouth needs X2436–2444 with a
valid foot landing. The goal is actual earlier fish-room control and a
full original-start FCEUX replay with an earlier displayed axe.

E018 verifies that Right+Down survives the input filter if the update
starts airborne. A five-update walljump from the usual 16164 takeoff
starts descending early enough to ground on 16182. Six A updates can
stay airborne through the 16184 pipe latch. Shift the first actual
Y96 wall support from 16163 to 16164 and use a fresh A on 16165. This
could shift the five-update arc onto the 16183 landing. The original
horizontal recovery first presses Right on 16166, leaving room to
shift the A press without necessarily losing a Right update.

Waiting an extra update after the ordinary wall support can erase its
running jump cache. Instead tune the preceding coast and brake. The
verified `DoFootCheck` uses the feet at X+3 and X+12, and `LandPlyr`
accepts the low four bits of Y below 5 on a descending update.
`ImpedePlayerMove` may clear actual speed while preserving cached speed.
Score the actual first support, not just the time of a pressed A.

Branch after 16134 of the [E017 near-miss movie](../E017-acceleration-physics/wall/candidates/pipe-one-sixteenth-short.fm2).
Start the usual jump on 16135 and hold A for 23–29 updates. End the first
Right phase on 16144, 16145, 16146 or 16147, using neutral from that row.
Separately apply one to four Left updates starting 16154–16160. Preserve
scheduled A until its chosen release. Observe through 16165. The 784
controller histories use the unmodified PRG0 ROM, inherit the original
power-on and controller 2, and read emulator state for scoring. Retain
an original-start movie and exact state for each viable first 16164
Y96 support. Keep the normal baseline and restore controls.

```sh
python3 experiments/E102-eight-four-delayed-wall-landing/support.py
```

Raw observations and unselected replays stay in `local/experiments/E102/`.

## Results

The first 784 histories completed with no milestone rows because the
measurement expected entrance page 1. The full observations show the
parser has already loaded entrance 12 at the raised pipe. Those rows
show 72 grounded Y96 supports with running cache on 16164. Repeat the
same rows with the corrected watcher and keep the two archives. The
experiment still distinguishes the current room by Mario's page 9.

[Selected measurements](results.csv).

The corrected scout finds 72 delayed running-cache supports. In all 72,
Mario is still airborne on 16163 and grounds at Y96 on 16164. There are
24 distinct combinations of X, force, cache, facing and collision fields.
Actual speed is zero and cached speed ranges from 33 to 36. The westernmost
pose is X2419.1875 and the deepest reaches X2420.1875.

### Fresh jump and the pipe latch

Use one original-input representative for each of those 24 measured
states. Jump on 16165 using A alone or A with Right, Left, or Left+Right.
Hold A for four, five or six updates, starting continuous Right on
16166–16169. Follow the usual Left+Right on 16175–16179 and Right+B on
16180–16182. Try Down alone or Right+Down+B on 16183, then Down alone
on 16184–16185. Three 768-history batches verify the actual pipe and
fish-room transitions through 16420. Read before and after the 16183
update to identify an airborne landing independently of timing.

```sh
python3 experiments/E102-eight-four-delayed-wall-landing/landing.py 0
python3 experiments/E102-eight-four-delayed-wall-landing/landing.py 1
python3 experiments/E102-eight-four-delayed-wall-landing/landing.py 2
```

### Joint ground-state check

E017 tested its changed force residues with a fixed early recovery or a
four-update late ground grid. E018 enumerated all four earliest ground
updates from its stock 16174 landing and then modeled their late tails.
Use the archived alternative force, facing and landing observations
from both studies as additional ground starts. Select live, grounded
Y64 with collision mask 255 on each archived frame 16174–16178.
`model.py` uses the previously validated E017 movement step and tries
all eight horizontal/B masks through 16182, then Down alone on 16183.
Merge only identical model movement and X states within each frame.
Discard states outside X2420–2444.9375 or those whose remaining maximum
speed gain cannot reach the known near miss. This mathematical screen
retains its input provenance and does not simulate new collision paths.
Any prediction at X2436 or farther earns real emulator input verification.

```sh
python3 experiments/E102-eight-four-delayed-wall-landing/model.py
```

The landing batches run 2,304 changed histories. Seventy-three enter
on 16185 and start the fish room on 16355. Pinned FCEUX confirms that
the selected [delayed jump](candidates/delayed-airborne-landing.fm2)
is airborne at X2432.3125/Y61 on 16182. On the next update it lands
with Down still set at X2433.8125/Y64, 2.1875 pixels short of the mouth.
The same movie enters on 16185 and starts the fish room on 16355.

The arithmetic check selects 265 movement states from 2,001 real
archive rows. Twelve starts can match the known near miss. None of the
34,622 model updates leads to a Down position at the mouth. These
comparisons cover flat ground and the chosen controller alphabet.

The delayed jump's unshifted full-run replay fails to reach the ending.
For one continuation check, retain all of its original input rows
through 16355. Copy R000's rows after its own 16354 readiness, starting
on the first corresponding control update. This shifts the remaining
input by one frame. Use the same independent timing measurement through
19000 to see whether the later fish start can still complete the run.

```sh
python3 experiments/E102-eight-four-delayed-wall-landing/align_suffix.py
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 scripts/measure_timing.py --movie local/experiments/E102/fish-inputs-aligned.fm2 --out local/experiments/E102/fceux-aligned-001 --limit 19000
```

The aligned run reaches the underwater area on 16720, one update after
R000. It matches R000's one-frame-shifted position and movement through
17231. Engine 11 begins on 17232 at X800.3125/Y38 with horizontal speed
zero. The aligned replay does not reach the axe or the ending by 19000.

There are 3,088 distinct fixed controller histories across the support
and landing batches. The 784-history observation repeat matches the
original raw trace exactly. The [evidence](evidence.json) lists all batch
hashes, model bounds, selected power-on FCEUX observations and both
full-run timing checks. R000 remains the verified benchmark.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie experiments/E102-eight-four-delayed-wall-landing/candidates/delayed-airborne-landing.fm2 --out local/experiments/E102/fceux-delayed-001 --start 16161 --end 16420
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 scripts/measure_timing.py --movie experiments/E102-eight-four-delayed-wall-landing/candidates/delayed-airborne-landing.fm2 --out local/experiments/E102/fceux-timing-001 --limit 19000
```
