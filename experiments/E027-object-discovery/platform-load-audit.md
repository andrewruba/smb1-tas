# E027 follow-up — first8-4 platform loading phase

Read-only audit, 2026-11-26. **Zero new controller histories or emulator runs.**
This examines earlier camera/object loading, outside E027's fixed-prefix ride
families. Old trace measurements and source-derived bounds are distinguished;
no global route impossibility or improved completion is claimed.

## What the old families covered

The49-entry carry family branches15666, after the first landing. The21-entry
boundary family branches15642 and changes braking/ride duration. Both inherit
the original platform loading frame15599. Neither tests an earlier loading
phase. The retained `carry-brake15647-h08.fm2` proves long support and positive
carry later in the platform cycle, but includes substantial waiting.

R000 and that retained brake history have identical platform ID/active flag,
integer X, fractional X, primary counter and secondary counter on **all83 common
frames15643–15725** in the old boundary trace. Contact history changes whether
Mario is carried, not this platform's motion phase.

## Actual loading and motion

The fixed enemy record `$6d,$a8` in `E_CastleArea6` creates ID40 (`$28`) atX1120,
Y208. The parser's extended boundary is `floor((camera+303)/16)*16`, so ordinary
loading requires camera≥817. R000 has camera815 on15598 and818 on15599; the
platform first appears15599 in slot4 atX1120. EnemyDataOffset advances7→9.

| Old observation | Frame | State |
| --- | ---: | --- |
| First room control |15223|Mario X40/Y80, raw0, camera0|
| Platform loads |15599|Mario X930.0625/Y155; platform X1120/Y208|
| Baseline landing |15666|Mario X1097.5625/Y176/raw40; platform X1087/fraction0, counters1/13; zero carry|
| Baseline fresh jump |15667|Mario X1100.0625/Y171; platform still moving left|
| Retained ride reaches phase2 |15719|Platform X1067.5, secondary counter0|
| First positive fractional movement |15723|Platform X1067.5625, counters2/1|
| First positive integer carry |15728|Platform X1068, supported Mario advances+1px|
| Baseline one-frame-earlier pipe opportunity |15746|Mario X273.5625/Y96 after the−1024 loopback|
| Actual pipe entry |15747|Mario X276.0625/Y96|

The15746 alignment needs integerX≥276, hence at least**2.4375px** additional
progress at that frame. Baseline landing15666 already receives zero integer
carry, so merely replacing a negative platform step with zero provides no gain
over that landing. Three additional positive integer carry steps would exceed
the position deficit, but must survive the route and cost of obtaining support.

## Source prerequisite and generous camera bound

`InitHoriPlatform` clears `XMoveSecondaryCounter`; its common initialization
calls `InitVStf`, clearing `Enemy_Y_Speed`, which aliases `XMovePrimaryCounter`.
Both motion counters therefore start at0 regardless of the selected enemy slot.
The horizontal fractional accumulator is not explicitly cleared by this routine;
its inherited value may change the individual integer-step schedule, but cannot
make a zero or negative velocity produce positive displacement.

`XMoveCntr_Platform` advances only when global `FrameCounter mod4 ==0`. Starting
from0/0:14 ticks increase the secondary counter to14; the15th enters phase1;
14 more decrease the secondary counter to0; the30th enters phase2; the31st
first produces positive speed. **Even granting a counter tick on the loading
frame**, the31st tick is at least120 frames later. Thus positive carry by15666
requires loading no later than15546. Contact does not change either counter.
The master timer can suppress movement; it cannot accelerate these ticks.

Ordinary scrolling needs Mario at least80px ahead of the camera. Combined with
camera≥817, loading requires MarioX≥897. Grant instantaneous cap40 (2.5px/frame)
from first control15223/X40, ignore all acceleration, terrain and enemy costs,
and allow the most favorable scrolling separation:

`ceil((897−40)/2.5) =343 updates`, so the earliest such loading is15566.

That optimistic spatial bound is already20 frames later than the necessary15546
phase prerequisite. Actual R000 loading is15599. Therefore ordinary earlier
camera loading cannot supply positive carry near the existing15666 landing and
15667 jump. Waiting for the positive phase incurs a separate route cost; the
old long ride demonstrates that phase without a timing gain. Respawning resets
the counters and does not bypass this prerequisite.

This bound assumes the same first-room start and ordinary capped progression
before this first horizontal platform. A separately established earlier position
writer or a different useful contact mechanism would require a fresh audit.
No such prerequisite was supplied here, so no new input pilot was proposed.

## Source and retained evidence

All paths are repository-relative. Local CSVs are retained, ignored evidence.
`prg.asm` anchors:4165–4244 (scrolling),6492–6533 (signed displacement/fraction),
6878–6944 (loading boundary),7211–7216 and7935–7961 (initialization),
8177–8205 (platform update order/type dispatch),8476–8518 (motion counters),
10083–10109 (carry only when supported),10901–11007 (contact flag/state).
`ram.asm`441–442 supplies the counter aliases; `levels/enemies.asm`43–48 contains
the fixed castle enemy records. The retained platform is ID40, not the separate
contact-started `RightPlatform` ID42.

| Evidence | SHA256 |
| --- | --- |
|`movies/reference/happylee-smb-warps-1715M.fm2`|`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`|
|`external/smb1-disassembly/src/prg.asm`|`01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`|
|`external/smb1-disassembly/src/ram.asm`|`c1a7eb70dc551df7a92c03daaad9f0177368a802e34823de39c0f1d3af0ca164`|
|`external/smb1-disassembly/src/levels/enemies.asm`|`6757f4541c62467555302e26135faad42ef2ecc4ae6a267b29ad20c52615efe2`|
|`local/experiments/E025/fresh-r000-001/trace.csv`|`558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c`|
|`local/experiments/E027/carry-boundary-001/trace.csv`|`de45c370f6ba9cc716ac88c1984dfa83056e1d9f9f78cecb2853a14d29934302`|
|`experiments/E027-object-discovery/candidates/carry-brake15647-h08.fm2`|`7ee3c12ceac8346d66ca247b315d5e41c937de3828a02dac05f145dbd2a2256b`|
|`experiments/E027-object-discovery/carry.json`|`56bdb4a292863d2b97c1e1b7b06f410cd9a6a2a7c882a478bb0b786a4c67dd4b`|
|`experiments/E027-object-discovery/carry-boundary.json`|`76c5e72744606dca3b04fac2227b0a09e06992339e384b147a1ab59c3df10382`|

The E025 rows in the table provide baseline position/loading observations. The
E027 full-RAM CSV uses IDs `baseline` and `carry-brake15647-h08`; slot4 fields are
`$0013` flag, `$001a` ID, `$0072/$008b/$0405` X/page/fraction, `$00a4/$005c`
counters, `$03a6` support and `$03a1` saved carry. Compare the two histories only
through15725, before baseline platform erasure/room changes invalidate identity.
