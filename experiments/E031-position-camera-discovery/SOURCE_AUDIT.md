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
