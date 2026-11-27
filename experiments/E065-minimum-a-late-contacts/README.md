# E065 — Observe the minimum-A 8-2 and 8-4 contact routes

Parent record R000, 17,868 displayed axe frames. The
[minimum-A authors](https://tasvideos.org/7094S#L169-L218) describe a two-Bullet
full flagpole ending in 8-2 and a rising-Cheep clip followed by Cheep-assisted
return to the 8-4 water pipe. This observation locates their actual contacts,
compares the timing and setup costs, and identifies a concrete starting state
for any later transfer experiment. The original donor is a different category.

## Fixed observation

Use the exact original 37,525-row FM2 and its ZIP from
[E064](../E064-minimum-a-ground-clip/README.md). E064's original-start observation
completed the first 15,000 rows in the pinned emulator. E065 allows exactly one
unchanged original-start FCEUX playback through completed frame 37,525, with a
240-second wall limit. It creates zero new input histories. The movie retains
its disconnected second controller, original startup and all pause inputs.
There is no ROM or game-state modification. The launcher uses pinned FCEUX
2.8.0 with NTSC and the original PPU and an isolated config.

Keep one complete after-frame 2 KiB RAM snapshot per frame in world 8, levels
8-2 through 8-4. A sequence log owns every frame and labels instruction hooks
only when an actual after-frame callback can be associated with their owner.
Hook RAM includes CPU A/X/Y/P and preserves the observed order when two events
share a completed frame. The instruction cap is 14,000 rows. Raw snapshots,
movies and runtime logs stay under ignored `local/experiments/E065/official-001/`.

- **8-2.** Record cannon allocation separately from accepted flight. Pair the
  actual Bill stomp and applied bounce, then trace flag attach, engine 4/5,
  castle-walk/timer conversion, fireworks, and first 8-3 control. Keep actor
  slot/cannon, Mario's horizontal and vertical state, and the position of the
  two Bill contacts. No specific number of contacts is assumed by the checker.
- **8-4 fish room.** Record rising-Cheep births, exact stomp and bounce
  instructions, nearby terrain impedance/landing, loaded castle/water resources
  and accepted pipe entry. The retained actor, player pose, Y speed and fractions
  distinguish an actual rising support from mere proximity. Keep both the
  outbound tall-pipe contact and the incoming pipe-top route. Keep the global
  water control and internal axe separately.
- **Timing.** Compare donor elapsed 8-2 control to 8-3 control against R000's
  10,979 to 13,122, and donor fish-room control to water control against R000's
  16,354 to 16,719. A measured donor route, relative split or internal axe
  event does not establish an R000 saving. Keep prospective pipe destinations
  separate from area initialization and loaded resource addresses. The observed
  sample is not a displayed-finish calibration or record promotion.

The shared native harness is unsuitable for observing this movie's exact
original-start FCEUX state. The Lua observer follows E064's before/after and
read-only execute-hook implementation. The Python catalog crops contact
neighborhoods from the saved trace and validates owner assignments, source
pins and raw output hashes. Compact results can be selected afterward.

## Commands

```sh
python3 experiments/E065-minimum-a-late-contacts/observe.py --check
python3 experiments/E065-minimum-a-late-contacts/observe.py \
  --out local/experiments/E065/official-001
python3 experiments/E065-minimum-a-late-contacts/observe.py \
  --catalog local/experiments/E065/official-001
```

The result is pending. No changed input, transfer or timing gain has been
measured at definition time.

## Observed routes

The unchanged donor replay completed37,525 frames in pinned FCEUX. It
produced16,274 late-game RAM samples and1,812 instruction snapshots, with
zero unowned hook rows. It reached the internal axe at37,524. That event
checks the donor's playback through the finale.

In 8-2 an upper rightward Bill is stomped at donor24,501, with Mario at
X3388.9375/Y139. Twenty frames later a lower rightward Bill is stomped at
X3438.9375/Y173. Both contacts occur at horizontal speed40. The second
stomp leads to the pole at24,524/Y165 and immediate ending task2.
The donor has Fire Mario and one firework. Elapsed 8-2 control to 8-3
is3,720 frames, versus2,143 in R000.

The two-Bill setup yields concrete actor deadlines for an unchanged
approach to the flag. Pair the two final cannon acceptances at X3056.5
with the observed upper and lower stomps. Their travel times are213 and246
frames. With the conditional E050 flag deadline of12,455, the same
trajectories would require rightward upper acceptance by12,219 and lower
acceptance by12,206. On12,206 R000 is only X3056.4375, short of the rightward
acceptance threshold X3097. R000 is already moving at full speed over the
preceding main-section approach. A transfer would need a different Bill
trajectory/contact location, an earlier approach from upstream, or a different
ending path. The arithmetic does not assume that every two-Bill ending
must use these coordinates or the E050 timer path.

In the flying-fish room the replay observes11 Cheep Cheep spawns and nine
actual stomps. The last three contacts land at player Y128,112,96, all with
rising Cheeps. The final fish is at X3429.25/Y110, and Mario subsequently
enters the water pipe at34,260, X3404.9375/Y80 with destination2/0. The
donor takes1,310 elapsed frames from fish-room control to water control,
versus365 in R000. It has315 paused frames before the pipe. The measured
three-contact ascent identifies real support geometry for a shorter route,
whose prerequisite is an earlier low or intermediate fish on a competitive
approach. The published setup is much slower over the measured horizon.

`python3 experiments/E065-minimum-a-late-contacts/review.py` checks the
saved observations and [selected evidence](evidence.json). The original
preflight pins this README at definition commit `e406df5` and precedes the
observations appended here. Both routes remain observations of external
inputs. There was no R000-start transfer or verified improvement this round.
