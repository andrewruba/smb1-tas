# E326 · Rebound from the earliest upstream pipe support in 4-2

The E311 remake reaches the correct source pipe on 7161, the World 8
pipe on 7711, and playable 8-1 on 7933. Test a different upstream
position and camera setup for source entry by 7160. Compare the correct
warp destination and playable split, then use the calibrated displayed
axe to time any improvement from power-on.

## Archived starting states and hypothesis

Use E130's original-start `fast-far-floor.fm2` after 7038 at X1103.0625,
Y176, raw and cached speed 40, force 124 and camera X991. Read its
pinned FCEUX observations and the E136 native near-pipe comparisons.
E136 retained a fast 7069 pipe landing for its second jump. Its saved
`j7039-a08-pre0` trial also lands on the west lip at **7056** at
X1148.0625/Y128/raw 40. In that trial Right+B on 7057 runs into the
plant at X1160/Y136 and the game enters the death state.

With a fresh A on 7057, Mario rises five pixels. His small bounding box
still extends to Y155, with the plant box starting at Y150. Stock player
collision runs only on alternating updates. If an earlier brake makes
Mario's integer X at most 1149 on 7057, the right edge is at most 1162,
west of the plant box at 1163. A running jump then gets three updates
to rise above the plant before its next collision check. Check actual
plant survival and the new position/height on the ledge at X1216. This
would change the ledge setup tested in E192, where the first deep foot
was on 7090 and its relaxed projection fell one pixel short of the
source pace. It also predates the tall-pipe body support tested in E086.
Review `PlayerEnemyCollision`, `BoundBoxCtrlData`, `DoFootCheck` and
`ScrollHandler`. [E136](../E136-four-two-fast-pipe-crossing/README.md) ·
[E192](../E192-four-two-pipe-ledge-offset/README.md)

## Bounded native comparison

1. From 7038, start fresh A on 7039–7041, with A held 7–11 updates.
   Use Right+B outside an optional 1–5 update Left+B or Left+Right+B
   brake starting on 7048, 7050, 7052 or 7054. Keep A independent.
   Run at most 615 changed histories and 22,000 native advances through
   7060. Compare exact archived E136 7056 support and 7057 failure with
   the recreated straight control. Keep up to four distinct first live
   Y128 supports at X1140–1149.9375 with A released and speed at least
   25. Prefer earlier or farther-east safe launch positions. On an odd
   collision update require that the provisional takeoff can stay west
   of integer X1150. Record any still unsafe original-pipe support.
2. From each selected support, jump on its next update with A held
   1, 2, 3, 4, 5, 7, 9, 11, 13, 16, 19 or 22 updates. Try each
   Left/Right combination with B on launch. Use Right+B otherwise,
   optionally braking with Left+B or Left+Right+B on 7071–7074 or
   Left+B on 7074–7077. Run up to 768 changed histories and 70,000
   advances through 7090. Score actual plant clearance at X1171 and
   earlier Y112 floor or Y117–131 side timer on the ledge, plus useful
   launch state for the next pipe. Compare the first usable support
   and active position against E136 and E192 with the original clocks.
3. A ledge contact rooted by 7089 that passes the ordinary X1336.625
   bound on 7152 earns a fixed recovery grid from up to two exact
   histories. Use an optional Left+B or Left+Right+B pulse on the
   next one or two frames, coast with B until relative update 4, 6
   or 8, then run Right+B. Compare no jump and a fresh 8-, 16- or
   24-update jump on 7102, 7106 or 7110. Keep at most 300 histories
   and 45,000 native advances. An actual pose at X1336.625 with 132
   integer camera pixels or a different ready source state earns a
   separate early latch and calibrated timing check.

Always preserve both controller ports, commands, and simultaneous
directions. Pin the strongest changed plant/ledge witness from power-on
in FCEUX, along with native checkpoints. Keep bulk evidence and
unselected movies in `local/experiments/E326/`.
