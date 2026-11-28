# E181 · Bound a later Paratroopa bounce in 8-4

An earlier raised-pipe entry needs both feet on the mouth with Down by
16183. The first playable fish-room update must advance from 16354 to
16353 or earlier. This read-only check tests whether loading the nearer
later Paratroopa earlier could bring the existing bounce geometry inside
that deadline. It adds zero controller histories and emulator launches.

## Existing observations

In the [pinned R000 trace](../E025-next-route-tests/README.md), the later
Paratroopa first appears on 16112 in slot 2 at X2480/Y184, with leftward
speed 0.5 pixel per update and camera X2181. Applying the running cap to
the existing approach, [E055](../E055-alternate-contact-routes/shell-pipe-route/README.md)
places the first possible body overlap at 16171 with that enemy history.

[E070's archived minimum-A comparison](../E070-second-room-pipe-departure/evidence.json)
confirms an actual bounce with this enemy near the raised pipe. Slot 2 is
at X2435.5/Y142 on donor frame 32915. On 32916 it changes from Paratroopa
to Koopa with Mario at X2423.0625/Y123 and vertical speed −4. It takes
34 more updates to enter the pipe. The same continuation would need a
stomp by 16149 under R000's timing. A fully different bounce phase or
continuation could have a shorter debt, so the calculation below tests
whether a faster version can even reach landing height.

## Generous timing bound

1. Grant Mario [E129's room-two startup envelope](../E129-eight-four-raised-side-clearance/entrance-evidence.json)
   of X1887.3125 on 15949 and uninterrupted 2.5-pixel travel thereafter.
   That is already 1.25 pixels ahead of the observed line. Ignore terrain,
   enemy interference and the return steering.
2. For the X2480 object, the ordinary enemy loader requires camera X2177.
   Grant the camera a full three-pixel step with the minimum prior distance
   of 80 pixels between Mario and the camera. These conditions need at
   least X2254 on the preceding update and give a hypothetical birth on
   **16097**, 15 updates ahead of the observed birth. The verified scrolling
   routine normally subtracts one pixel in the 80–111 separation band.
   Ignore that subtraction, other parser tasks and slot occupancy.
3. Move the Paratroopa left at its full 0.5 pixel per update all the way
   from birth. Give it movement on the birth update and on the update of
   possible contact, even though the normal collision check occurs before
   its movement. Ignore alternating collision parity. Mario's right box
   edge first overlaps the enemy's left edge on **16168**. One update
   earlier the two edges are X2445 and X2446.
4. Give the Paratroopa the best ordinary floor-jump height, Y141, exactly
   at that earliest overlap and independent of the phase needed to reach
   that position. Its box top is Y150. Grant Mario the maximum useful
   overlap at Y118 with a −4 stomp and zero movement and position
   fractions. Use the smallest dry jump force, 30/256 per update, for the
   whole ascent. Ignore the stronger falling force, head contacts and
   the need to reverse or descend at the pipe.

The earliest possible bounce then has 15 movement updates. Its highest
position by the 16183 gate is **Y70** in game coordinates. The raised pipe
needs Y64–68 during the landing check, so this route still misses the
height window by two pixels even before requiring nonnegative vertical
speed. Giving the enemy an earlier birth through ordinary scrolling
cannot make this bounce a one-frame save from the observed entrance.
An earlier room entry, an elevated enemy origin, or a different player or
camera position change would need separate evidence.

Source anchors in the verified `prg.asm` are `ScrollHandler`,
`RenderPlayerSub`, `CheckRightBounds`, `InitJumpGPTroopa`, `MoveJumpingEnemy`,
`PlayerEnemyCollision`, `JumpMForceData`, `JumpSwimSub`, `ImposeGravity`,
`BoundBoxCtrlData` and `DoFootCheck`.

## Reproduction

[The compact result](evidence.json) records the input hashes, overlap edges
and exact vertical calculation. Run from the repository root with the
archived E025 baseline trace available.

```sh
python3 experiments/E181-eight-four-later-paratroopa/bound.py \
  | diff -u experiments/E181-eight-four-later-paratroopa/evidence.json -
```
