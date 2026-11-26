# E031 source selection audit

All facts below come from the byte-identical local Japan/USA PRG0 disassembly,
SHA256 `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`.
Comments are interpreted against instructions. This audit runs no emulator and
makes no new controller-reachability or timing claim.

## Position/scroll writers reviewed

| Path | Source | Decision |
| --- | --- | --- |
| Ordinary movement |6487–6537|Direction/fraction/cap paths heavily tested in E017/E018; no unrestricted speed inference|
| Screen-edge clamp |4165–4243|E019–E024 already establish large vine rewrites and next-frame correction; do not rerun|
| Vine placement |4810–4850,11427–11457|Existing exhaustive local work, no new accepted setup|
| Platform carry/position |10020–10185,11035–11082|E027 establishes ordinary carry and high support. Different platform identity alone does not supply a useful route|
| Whirlpool force |5367–5457|E028 unchanged R000 water recon has no active whirlpool records; absent on current final water route|
| Castle loopback |6759–6792|Moves player/camera/current page back together by4 and resets parser; no positive-displacement setup demonstrated|
| Side collision |11547–11589|Known1px ejection/speed reset/16-frame scroll suppression; E026 covers new coin-adjacent foothold. No new affordable contact identified here|
| Vertical pipe scrolling |4495–4520|Saved displacement can scroll during entry, but player rendering updates scroll-relativeX each frame through `RenderPlayerSub`13893–13896. No stale-relativeX bypass established|
| Jumpspring early return |6487–6491 with4742–4743/4788–4789|Distinct eligible lead: nonzero phase returns as scroll displacement despite skipped horizontal motion|

## Jumpspring reachability evidence already available

R000's E025 full trace has one active jumpspring ID`$32`, slot2, in world7/level1.
It appears11166 atX704/Y176 and disappears after11335, remaining atY176 throughout.
R000 jumps at11250 with A held4frames. Descending samples are:

| Frame | MarioX | MarioY | State | Camera |
| --- | ---: | ---: | ---: | ---: |
|11245|663.0625|176|0|551|
|11250|675.5625|171|1|563|
|11260|700.5625|138|1|588|
|11266|715.5625|143|1|603|
|11267|718.0625|146|1|606|
|11275|738.0625|176|0|626|

Small Mario's left foot adds3 toX and32 toY. At11266 the foot is above the
spring top; at11267 it has passed the right edge of its16px column. Changing
jump phase/hold is a concrete contact hypothesis. The exact tile/call path and
spring-control/camera behavior need new recorded observation.

## Bound and potential value

Spring compression has an opportunity cost: ordinary capped motion would move
Mario2.5px/frame. Camera-only advance cannot be scored as equivalent progress.
The camera threshold at relativeX80 limits the prediction; if player/control,
collision or rendering changes, record those separately. The first pilot uses
the full8-3 target horizon, and any later repair must have a measured reason.
The purpose is to identify a real controller-reachable interaction and test its
route consequence, not assume the effect is globally new or useful.

## Posttrial lifetime and pause follow-up

The selected contact confirms the early-return mechanism, but does not identify
a reachable way to keep its handler inactive while useful scrolling continues.
This follow-up is a bounded source audit, with no new controller trials.

- **Ordinary pause:** NMI lines 186–190 skip the operation-mode execution tree
  while paused. This stops both spring handling and normal gameplay scrolling.
- **Timer-control freeze:** `JumpspringHandler` 5519–5568 skips the bounce/motion
  body when `TimerControl` is nonzero, but still executes its draw, offscreen and
  timer tail. NMI 122–139 also stops frame/interval timer decrements while this
  control remains nonzero. Thus freezing the bounce does not let its phase timer
  run freely. If the timer is already zero, the tail can increment the phase
  once and set the timer to four; it then stays there until timers resume.
  `PlayerInjuryBlink` 4562–4568 can run player control during part of the injury
  freeze, but that is a conditional code path, not a demonstrated small-Mario
  setup here. It still supplies no bypass of the relative-position scroll gate.
- **Active-object dispatch:** `EnemiesAndLoopsCore` 6727–6733 dispatches active
  ordinary slots, and `RunEnemyObjectsCore` 8037–8084 dispatches ID `$32` to the
  spring handler. Merely being visually offscreen does not skip that handler.
- **Object lifetime:** `OffscreenBoundsCheck` 10169–10216 erases objects far to
  the left, but explicitly preserves springs far to the right. `ScrollHandler`
  4165–4189 stops camera advance when saved player-relative X is below 80;
  `RenderPlayerSub` 13893–13896 refreshes that saved position. For the selected
  spring at X704 and stationary Mario at X693.0625, this cap leaves the spring
  roughly 90 pixels right of the camera's left edge, far from its left erase
  boundary. The observed 18-pixel advance only reaches camera X599.
- **Erasure and replacement:** `EraseEnemyObject` 8208–8218 does not clear the
  global spring phase, so disappearance during compression is a conditional
  source concern worth retaining. The current spring occupies slot 2;
  `FindEmptyEnemySlot` 3472–3483 searches for empty slots, while `SetupPowerUp`
  6050–6066 writes slot 5. Neither gives this observed spring an affordable
  replacement path. Area initialization 2135–2143 clears the phase along with
  the corresponding low RAM, so an ordinary area transition does not preserve
  it. No different allocation or erasure setup has been demonstrated here.

Even if a future setup could hold the phase without its handler, fixed player X
still consumes the approximately 32-pixel margin between the normal relative
position near 112 and the scroll gate near 80. A useful continuation would need
measured player movement, a changed gate, or a specific loading/collision payoff.
The present 44 entries supply none. This closes this finite geometry gate and
does not claim every possible spring, injury or object-lifetime interaction is
impossible.
