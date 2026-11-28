# E155 · Combine measured 8-4 wall footholds with different steering

R000 enters the raised pipe on 16184, starts the fish room
on 16354 and finishes in 17,868 displayed frames. The old
Power-on near miss reaches X2435.9375/Y64 with effective
Down on 16183. An earlier pipe needs X2436–2444 with both
mouth tiles under the feet, then playable fish-room control
on 16353. Any successful route needs a pinned original-start
replay to the displayed axe event and the full ending.

E119 and E129 test different steering on selected wall
footholds. E153 adds two distinct full-cache footholds,
including a right-facing position. Test all early steering
combinations on the measured foothold set. A release can
change when Mario clears the right side of the pipe and
when each jump lands. The side probe can still touch the
pipe at Y72 with integer X2419, and a correction clears raw
speed while retaining the acceleration remainder. Score the
actual contact sequence and the eventual Down position.

## Finite screen

Collect live 16163 Y96 supports from the pinned E129 near
miss and archived E081, E088, E102, E109 and E153 replays.
Use the exact measured positions, speed, acceleration phase,
cached speed, facing, movement and side bits. Each qualifying
start has fresh A available and cached speed of at least 25.
Keep one motion-equivalent representative after the fresh
jump resets the vertical bytes. No game state is edited.

Reuse E129's masked horizontal step and E125's vertical sum
and collision order. Use the loaded E025 geometry for columns
148–154 and the small-player probes from `BlockBufferCollision`.
Check the result against original-start E129, E119 and E153
observations before using it to rank new controller histories.

Press A on 16164 for one through six updates. Independently
test no direction, Left, Right or Left+Right on 16164–16169.
Afterward use Right while Mario is airborne. Use all ground
direction and B masks, plus Up and direction with grounded
Down, after the first Y64 support. On 16183 try Down, or try
Right+B+Down as well if still airborne. Motion-equivalent
states within the same frame are merged, and an optimistic
two raw speed units per remaining update prunes paths that
cannot reach the old near miss. Stop at 15 million modeled
advances or 350,000 retained states in a frame. A model
candidate must still latch in the real game from its exact
controller prefix. Keep raw output in ignored local storage.

```sh
python3 experiments/E155-eight-four-wall-contact-model/screen.py
```
