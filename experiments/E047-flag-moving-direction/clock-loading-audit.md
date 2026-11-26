# Clock diversity and ordinary bonus-pipe loading

This read-only audit adds **zero input histories and zero emulator runs**. It
joins saved E012 entry observations with terminal RAM, then checks E028's
per-frame clock traces and the verified source. It does not change either
experiment's original definition or evidence.

## Measured E012 outcomes

The two 1-1 batches contain 868 successful surface matches including their two
automatic baselines (866 explicit successes). Joining each run's
`observations.csv` to its corrected `effects-002/one-N/effects.csv` gives:

| First side-pipe entry | Surface control | Count | Clock at 1120 | Clock-control timer at 1120 |
| ---: | ---: | ---: | ---: | ---: |
|766|1048|836|376|24|
|768|1050|8|377|2|
|769|1051|8|377|3|
|771|1053|4|377|5|
|772|1054|8|377|6|
|773|1055|4|377|7|

Every successful duration is 282 frames. All 836 rows tied at 1048 have identical
complete 2048-byte RAM at 1120, SHA256
`31638e0bab05017baca302e1b0afeb0fc12205ccd10b296b523b13c30a2a4f6e`.
Thus no clock or other RAM diversity survives to 1120 among these tied histories.
This is RAM equality, not a claim of complete machine-state equality.

E012 did **not** record entry or surface-control RAM: the effect observer stores
first-entry frame/X/timer, and the original harness stores full RAM only at its
1120 horizon. Consequently its entry/control clock values are not directly
measured here. The table's clocks are decoded from the saved terminal RAM.
The corrected effect manifests' source-run and effect-file hashes pass.

## Measured E028 clock events

`bonus-observed-001/checkpoints.csv` records every frame and both clock display
and clock-control timer. Its 14 successful entry/control pairs comprise baseline,
inherited no-op and 12 changed histories. Every pair again has duration 282.

- Baseline/no-op: entry 766 with clock 380/timer 9; control 1048 with 379/timer 24.
- Changed histories: entries 1133–1152 with clock 364 or 365; control 1415–1434
  with 363 or 364/timer 24. These lower clocks come with the full later arrival;
  none ties the original control frame.

Only baseline and no-op reach the scored 1-2 control 2486 in that observation.
There is no saved later-entry/same-control/lower-clock candidate to promote or
repair from these two experiments.

## Source interpretation and scope

All source references below are `external/smb1-disassembly/src/prg.asm` at the
hash listed below. `SideExitPipeEntry`/`ChgAreaPipe` at lines 4517–4528 decrement
`ChangeAreaTimer` every update; successful E012 entries use 160. Initialization
at lines 2135–2145 clears $0780–$07a1, including `GameTimerCtrlTimer` ($0787). In
`DisplayIntermediate` at lines 950–981, nonzero `AltEntranceControl` jumps to task 8,
skipping the intermediate screen and its interval-counted `ScreenTimer` wait.
`AreaParserTaskControl` at line 985 onward renders one complete column set per call, with 12
sets initialized at lines 2169–2171. The mode 2 return in `PlayerEntrance` at line 4309 onward moves
up one pixel per update until the control-ready Y threshold.

These branches explain why the observed ordinary side-pipe path has no
21-frame loading bucket that can absorb a later entry. They also explain why
a leftover clock-control phase is reset by area initialization. The original
vertical pipe uses nonzero alternate-entry mode too; its observed 564→655
duration is 91 frames, but this audit has no changed-entry observations for it.
Do not treat that single baseline sample as an exhaustive timing measurement.

Existing R000 clock changes are 556→385 before first-pipe entry 564, and 751→380
before bonus exit 766. The next ordinary ticks would be 580 and 775. Therefore
staying active until those next ticks would require 16 or 9 extra updates. The
saved side-pipe evidence provides no loading slack to repay the latter wait.
This closes the proposed free lower-clock transfer for the observed ordinary
loading path, not different destinations, timer exceptions or new position
mechanisms.

The separate delayed-flag idea has a real ordering premise: `FlagpoleRoutine`
runs before `RunGameTimer` at lines 4113–4114, and the timer routine exits for engine <8
at line 5314 onward. R000 last ticks to 370 on 1264; its 1288 flag contact preempts the next
tick. A source-predicted 1289 grab could instead retain 369. However, a simple
one-frame grounded wait before the low jump resets fractional force via
`GetPlayerAnimSpeed`/`ProcSkid` at lines 5058–5091. It does not preserve the proposed
moving-direction-1 grab. For the checked LR-wait/A-next-frame/Right-at-grab construction,
the source predicts castle 1415 with clock 369: the extra arrival frame and
saved conversion frame cancel, leaving task 4 at 1817. No such delayed history
was run, and this is not a bound on all possible flag setups.

## Evidence identities

Paths are repository-relative; all `local/` evidence remains ignored.

| File | SHA256 |
| --- | --- |
|`external/smb1-disassembly/src/prg.asm`|`01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`|
|`local/experiments/E012/one-0/run.json`|`5b1744e573e611368806800a6c9422d14e4aacf946067d8ecab3c1060101bb62`|
|`local/experiments/E012/one-1/run.json`|`4107da016b879518c2a883e067be3c57445172179af0aea0049665ce8121b953`|
|`local/experiments/E012/one-0/observations.csv`|`fa35cb6609684e850a8a2fe856ba329c23f9da7c7066951d42b10de02ed1316c`|
|`local/experiments/E012/one-1/observations.csv`|`41392a3b92fe596c166226eced5bad7587ecc9bf532ec5ac8ba0a43d5a3fdc69`|
|`local/experiments/E012/effects-002/one-0/effects.csv`|`5f6f208960c7c0f4d2882aba1ce5a33faf12d05d0a223b810f768cef28f99dac`|
|`local/experiments/E012/effects-002/one-1/effects.csv`|`4af247b168e0134f4b020391d902fd1f04d7bedcd5c03cd849ba6a474de6759e`|
|`local/experiments/E028/bonus-observed-001/checkpoints.csv`|`c252cf5ea1934ce054de7c7f8b05d8963b2da38f4751731f000533ca31f26629`|
|`local/experiments/E028/bonus-observed-001/observation.json`|`09f002c2842ad94aa4f2c65fba822178166bb886f54188fcb5d921a79e1f7f84`|
|`local/experiments/E025/fresh-r000-001/trace.csv`|`558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c`|
