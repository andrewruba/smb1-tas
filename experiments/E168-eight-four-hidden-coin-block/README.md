# E168 · Reveal the hidden block before the raised 8-4 pipe

R000 enters the raised pipe on 16184, reaches the playable fish room
on 16354 and finishes on displayed frame 17,868. The target is actual
pipe entry on or before 16183 and playable fish-room control by 16353.
Pinned FCEUX playback from power-on and the calibrated axe and ending
checks decide any proposed run gain.

## Starting evidence and hypothesis

Use E044's [running floor witness](../E044-upstream-paratroopa/recovery/candidates/jump-16090-h6.fm2)
through 16131. At that frame Mario is at X2341.0625/Y176, grounded,
with raw and cached speed 40. The hidden tile at X2400/Y144 is `$5f`
at `$0646`. The [E055 source audit](../E055-alternate-contact-routes/revealed-block-route/README.md)
found no activation in saved observations and bounds the ordinary
activation, floor landing, block-top landing and pipe sequence at
16184 or later. This experiment measures actual activation and checks
for a different contact after the bump.

In the pinned game, the small-player head probe is X+8/Y+18 while the
feet are X+3 and X+12 at Y+32. A rising head can activate the tile when
integer X is 2392–2407 and Y is 126–127 or 132–141. `PlayerHeadCollision`
installs `$23` before `DoFootCheck` runs and sets vertical speed to
zero. At Y126–127 the feet can sample the just-installed tile and
trigger an invalid-foot correction in the same update. This case
could change the horizontal contact state or constrain the recovery.
The near-miss ground and walljump searches started without this tile
state. The source gives a specific testable collision, while the
position and timing of any useful support require playback.

## Bounded controller test

Branch from the exact E044 movie on 16131. Use Right+B before the jump,
with Right+B, Left+B or Left+Right+B on the last preparation update.
Launch with Right+B+A on 16137–16151 and hold A for 1–12 updates. Continue
Right+B, use one Right+B+Down pulse on 16183 and Down alone on 16184–16185.
Preserve original movie commands and controller 2. This family has at
most 540 changed schedules and one direct and one restoration control.
End on 16189, with no more than 47,567 native advances. Keep full RAM
observations on 16151–16189 under ignored local storage.

Record installation of `$23`, any X correction on the activation
update, first revealed-block support or raised-pipe support, and actual
pipe entry. If a new contact gives a clear way to reach the deadline,
define its controller continuation before trials. Keep the original
15917 start of room two. On an early latch independently verify the
correct fish-room arrival and attempt the full calibrated finish.

```sh
python3 experiments/E168-eight-four-hidden-coin-block/scout.py --check
python3 experiments/E168-eight-four-hidden-coin-block/scout.py
```

## Verified outcome

All 540 changed histories and the native restoration control completed.
256 histories reveal the block and increase the coin tally. The first
activation is on 16152 in 80 histories. On the activation update,
64 histories also stop horizontal speed. They include 29 stops at
Y126–127, the range where both head and foot can use the same tile.

Pinned FCEUX confirms that order in [the foot-contact movie](candidates/reveal-and-foot.fm2).
On 16152, the head sees the original hidden tile. The right foot then
sees the newly solid `$23` at X2393.5625/Y126 with nibble 14 and raw
speed 40. The invalid-foot response leaves Mario at X2392.5625/Y126
with zero horizontal speed and grounded state still unset. A later
frame first reaches the Y176 floor on 16168, when the revealed tile
has settled to `$c4`.

[The running approach](candidates/reveal-and-pass.fm2) reveals the
block on 16157 without losing running speed. At the first horizontal
overlap for the right foot, Mario is X2421.0625/Y149 on 16163. His foot
probe passes below the last solid pipe row. He first grounds at Y176 on 16170. Both
original-start FCEUX replays match all 39 overlapping native RAM
samples each. The offscreen backend timed out during the running
approach replay. The successful replay uses the same pinned FCEUX and
movie with the minimal Qt backend.

All 256 activated paths first ground at Y176. The earliest such
grounding is 16164. Even granting the 13-update floor-to-block and
10-update block-to-pipe floors from E055 would reach 16187 from that
state, outside the 16183 deadline. There is no changed early pipe or
block-top support in this family. An alternative continuation needs
another source of vertical support after the bump.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E168-eight-four-hidden-coin-block/candidates/reveal-and-foot.fm2 \
  --out local/experiments/E168/fceux-foot-001 --start 16150 --end 16189
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E168-eight-four-hidden-coin-block/candidates/reveal-and-pass.fm2 \
  --out local/experiments/E168/fceux-pass-002 --start 16150 --end 16189
python3 experiments/E168-eight-four-hidden-coin-block/catalog.py
```
