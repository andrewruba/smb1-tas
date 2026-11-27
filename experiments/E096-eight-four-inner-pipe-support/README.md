# E096 — Jump from the deeper 8-4 raised-pipe contact

R000 enters the raised pipe on 16184, begins playable fish-room control
on 16354, and finishes in 17868 displayed frames. The E017 near miss
reaches X2435.9375 on Down at 16183. The pipe needs at least X2436
with a valid two-foot contact. E018 verified that Right+Down can steer
on the actual landing update when Mario begins it airborne. The ground
filter otherwise removes Down when it is pressed with horizontal input.

In the archived E038 traces, a distinct contact has Mario at
X2420.0625/Y95 with raw speed zero and cached speed 40 on 16163.
Pressing Left during the airborne approach can leave a small raw left
speed before the foot check. An invalid foot height can then push Mario
right. The archived chain reaches X2423/Y94 on 16166. A different
history grounds at X2422.125/Y96 on 16167, deeper than the usual first
wall support. E081 verified a two-update support at X2420 and tested
delayed launches after neutral, Left+B or Right+B. A grounded
Left+Right may keep Mario inside the wall and set facing 3. That
facing still differs from his direction when speed reverses. The later
low-speed launch needs a useful change in the wall contact or recovery
to repay the delay.

Source anchors in the verified PRG0 listing are `X_Physics`,
`ImposeFriction`, `LandPlyr`, `ImpedePlayerMove`, `JumpSwimSub` and
`HandlePipeEntry`. The foot collision chooses its correction using
Mario's movement direction. The correction clears actual speed without
itself resetting the cached absolute speed. The fresh jump reads the
cache before the new horizontal input. Score actual footing, applied
motion and destination.

## Fixed continuations

[The fixtures](seeds.json) pin four exact archived E038 input prefixes
and observed poses after 16163, 16166 and 16167. The second 16166
fixture is still at Y93 and vertical speed zero. Its saved fraction
and falling force predict enough time before Y96 for two more
rightward corrections. Reconstruct each Controller 1 prefix from
R000. The fifth parent is the original-start E081 delayed-jump movie
after 16163. Use the unmodified NES game and preserve Controller 2
and the original commands.

Try a fresh A on the first, second or third update after each fixture.
For a delayed launch, use neutral, Left+Right or Right while waiting.
Choose A alone, Left+A, Right+A or Left+Right+A for the first jump
update, and hold A for one, three or six updates. Start Right+B one,
three or five updates after the first A and coast before that steering
starts. Try Down alone or Right+Down+B on 16183, with Down alone on
16184 and 16185. Also continue without a fresh A, separately using
neutral, Right+B or Left+Right through 16182 to observe the foot
corrections. Inherit all rows after 16185. The five batches have 507
changed histories each and a combined ceiling of 729,800 native
updates including the direct and restored controls.

Record upper ground, first clean Y71 or higher clearance, first
raised-pipe entry and actual playable fish-room control through 16420.
An actual earlier room earns a complete original-start continuation,
with the displayed axe and ending verified in pinned FCEUX before
promotion. Full observations remain in ignored `local/experiments/E096/`.

```sh
python3 experiments/E096-eight-four-inner-pipe-support/continue.py --check
for seed in outer inner-air inner-floor early-ground long-air; do
  python3 experiments/E096-eight-four-inner-pipe-support/continue.py "$seed"
done
```

## Verified contacts

All 2,535 changed histories completed. The inner-floor batch's first
launch was rejected because the grounded milestone already matched
at the branch. Moving the observation window one update later let
the same controller histories run. No changed history entered the
raised pipe by 16190 or reached playable fish-room control by 16420.

Pinned FCEUX verifies the [long airborne contact](candidates/inner-wall.fm2).
Right+A on 16165 produces a one-pixel rightward correction. Neutral
on 16166–16168 repeats it, reaching X2424/Y95 with actual and cached
horizontal speed zero.
On 16169 the foot check grounds him at Y96 and the side correction
returns him to X2423. The furthest rightward pose is still airborne.
The landing loses the depth and starts with a walking-speed jump cache.

The [best tested launch](candidates/late-jump.fm2) uses Left+Right on
16164 from the earlier E081 wall support, then Right+A on 16165.
It reaches X2431.6875/Y64 on the 16183 Down update, 4.3125 pixels
short of the pipe. The two original-start FCEUX observations agree
with all 490 compared native values. Playback ends in the tested
section. [Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie experiments/E096-eight-four-inner-pipe-support/candidates/inner-wall.fm2 \
  --out local/experiments/E096/fceux-inner-001 --start 16162 --end 16420
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie experiments/E096-eight-four-inner-pipe-support/candidates/late-jump.fm2 \
  --out local/experiments/E096/fceux-jump-001 --start 16162 --end 16420
python3 experiments/E096-eight-four-inner-pipe-support/catalog.py
```
