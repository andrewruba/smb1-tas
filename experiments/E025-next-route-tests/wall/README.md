# E025 — Earlier 8-4 wall contact: 14-entry pilot

## Exact family before trials

Parent R000: `movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Branch after16070 consumed frames; horizon16420. The14 entries comprise12 new
controller histories plus R000 and the E018 higher-arc near-miss control,
SHA256 `be832ddd28086a5444d3cbd5ebaf65b611d9ceedaffb9ced78929644ee4d0640`.
`generate.py` verifies that both generated controls equal their full source FM2s
byte-for-byte and pins all14 output hashes in `plan.json`. No new trials have run
at the plan stage. The exact generated config is `pilot.json`.

For every pair of first/second jump starts `(16073,16131)`, `(16074,16132)` or
`(16075,16133)`, independently select second A hold24/26 and facing preparation
L/LR. First A hold is32. Thus3×2×2=12 new entries.

Complete masks are built in this order:

1. Copy R000 rows16071–16188 and clear all inherited A in that window.
2. Clear both horizontal bits at old facing16134, old brake16157, and the old
   Right launch segment16135–16145. This happens before any new overlay.
3. Set Right from second-jump through second-jump+10; L/LR on second-jump−1;
   Left on second-jump+22. Preserve independent A/B and other button bits.
4. Set Right recovery16165–16174. Overlay A at the first jump for32 frames,
   second jump for24/26, and fresh walljump16163 for3 frames. Thus16162 has no A,
   16163–16165 have A, and16165 is Right+A. Inherited LR16175–16179 remains.
5. Set exact RB16180–16182, Down-only16183, and neutral16184–16188. Resume
   R000's untouched later input. Opposite directions, controller2, reset commands
   and the original prefix are preserved; no rows are inserted or removed.

This changes earlier launch/facing/contact geometry. E007's initial approach
grid changed only A; its later adaptive walljump holds were1/2. E017's repaired
facing family only moved second jumps to16134/16135. E018's conditional four-prefix
family kept walljump16164. This pilot jointly moves the earlier Right segment,
facing pulse, brake, approach jump and fresh walljump instead of repeating the
late one-sixteenth-pixel ground grid.

## Hypothesis and decisive observations

Existing E007 evidence has first-hop16075 landing16131, supporting a possible
grounded facing pulse16132 and fresh jump16133. The analogous earlier pairs and
useful earlier wall contact are hypotheses. Existing E018 holds3–8 all have Y72
at16168; small-player side probes add24 and sample row96, so Y≤71 is needed to
move that probe to the preceding row at the known contact.

Verified source: input/movement4357–4420; fresh-edge jump/grounding4910–4933;
foot landing11180–11233; side ejection11547–11589; side sample adders and block
row masking12295–12345 in `external/smb1-disassembly/src/prg.asm`.

The unchanged E018 read-only observer records before-frame state, input masks,
vertical state, speed, collision bits and side timer for all relevant frames.
It can establish whether each facing pulse starts grounded and whether16163
changes grounded state0 to jumping state1 with rising speed on a fresh A edge.
Its end-of-frame LR field has already been cleared by `SaveAB`; do not label
that field a direct input-filter observation. Exact instruction ordering and
any decisive jump/ejection claim require root's original-start FCEUX check.

GO requires a real raised-wall grounded state by16162, accepted fresh jump16163,
Y≤71 at16168 and no extra side ejection. Native screening checks grounding near
the raised wall (X≥2400, Y≤112, normal engine), the before/after jump state, and
the16165–16168 collision bits/side-timer/speed sequence. Keep these components
separate: a partial gate is not success. If no entry passes, stop at14. Only a
passing state may earn the separately committed recovery allocation of≤256.

Primary timing target is the complete correct next-room predicate before16354:
world7, level3, mode1, task3, engine8, castle type3, area pointer101, entrance12,
Mario page12. Destination fields alone can already match in the old room.
Earlier contact or X is diagnostic, not a timing saving. Later repair must compare
water readiness16719 and calibrated displayed finish17868 from original start.

## Reproduction after plan commit and root GO

```sh
python3 experiments/E025-next-route-tests/wall/generate.py
python3 scripts/try_inputs.py --movie movies/reference/happylee-smb-warps-1715M.fm2 --config experiments/E025-next-route-tests/wall/pilot.json --out local/experiments/E025/wall-pilot-001 --timeout 180
python3 experiments/E018-transition-gains/wall/observe.py --run local/experiments/E025/wall-pilot-001 --out local/experiments/E025/wall-pilot-001-observed
```

The shared harness and E018 observer remain unchanged. Every branch restores
complete emulator state; explicit no-op and automatic repeated-baseline controls
remain separately counted. This observer replays the same14 inputs and does not
add new trial variants. Bulk evidence stays in ignored local E025 directories;
selected FM2s, compact checkpoints and honest bounded conclusions stay here.
