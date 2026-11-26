# Final 8-4 lag audit

Read-only audit, 2026-11-26. No new controller histories, emulator runs or timing
gain. Existing R000 evidence shows no missing timer update during active 8-4.
Its five room-initialization overruns have a fixed memory-clear cost that already
exceeds one NTSC frame; reducing ordinary enemy or rendering work cannot remove
that cost from the same initialization path.

## Existing observations

The original-start, unchanged R000 FCEUX 2.8.0 replay is
`local/experiments/E025/fresh-r000-001/` (ignored local evidence). Its
`validation.json` records NTSC/original PPU, zero input interventions and the
observer implementation. See the [E025 observation description](../E025-next-route-tests/fresh/README.md).

Across after-frame samples 15057 through 17868, all 2,811 adjacent transitions
decrement `$077F` (`IntervalTimerControl`) by one modulo 21, except these five
holds. There are no other differences. The corresponding executed
`InitializeArea` hooks occur one frame earlier:

| InitializeArea hook | Held sample | Interval | Task change | Engine change |
| ---: | ---: | ---: | --- | --- |
| 15058 | 15059 | 18 | 0 → 1 | 5 → 0 |
| 15796 | 15797 | 16 | 0 → 1 | 3 → 0 |
| 16233 | 16234 | 0 | 0 → 1 | 3 → 0 |
| 16598 | 16599 | 14 | 0 → 1 | 3 → 0 |
| 17468 | 17469 | 6 | 0 → 1 | 2 → 0 |

The trace contains 1,960 samples with world7/level3/mode1/task3/engine8. Every
adjacent pair within those playable intervals has the normal timer decrement.
Final-room samples 17589 through the calibrated displayed endpoint17868 contain
279 consecutive normal decrements. Thus the evidence supplies no active-gameplay
lag frame to recover by changing enemy load.

These are actual saved timer states and executed initialization hooks, **not**
newly measured `emu.lagged()` flags. The observer did not record that API or
`FrameCounter`; it must not be described as a direct emulator lag-counter audit.

## Source explanation and fixed cycle cost

The verified `external/smb1-disassembly/src/prg.asm` places gameplay inside NMI:
NMI disables further NMIs, polls controllers, updates timers, calls the operation
tree, then reenables NMIs and returns (lines74–195). The timer decrement is at
`$8102`, controller polling at `$8E5C`, operation dispatch at `$8212`, and NMI
entry/RTI at `$8082`/`$8181`. Pause and master-timer suppression are separate
branches at lines119–141; an unchanged interval alone would not identify lag.

`InitializeArea` (`$8FE4`, lines2135–2137) unconditionally calls
`InitializeMemory` with Y=`$4B`. The clear routine (`$90CC–$90E6`, lines2254–2273)
visits 1,868 byte positions: 76 on page7, then all 256 on each lower page.
It skips stores for stack addresses `$0160–$01FF`. Its instruction paths and
branch targets have no page-cross penalties:

| Component | CPU cycles |
| --- | ---: |
| Entry `LDX`, `LDA`, zero-page `STA` | 7 |
| Eight page-pointer `STX` operations | 24 |
| 1,612 ordinary iterations × 18 | 29,016 |
| 96 stack-write iterations × 21 | 2,016 |
| 160 stack-skip iterations × 16 | 2,560 |
| Final byte-loop branch not taken on each of eight pages | −8 |
| Eight `DEX`, seven taken and one untaken page-loop branches | 39 |
| `RTS` | 6 |
| **Total** | **33,660** |

This excludes the caller's `LDY`/`JSR` and all other NMI work. A full NTSC frame
is at most 262 × 341 / 3 = 29,780⅔ CPU cycles. The unconditional clear alone is
longer, regardless of enemies, controller masks or the RAM values being cleared.
Together with the hooks and timer holds, this explains the observed
initialization overruns. It does not prove every alternative route must execute
the same set of initialization calls.

## Provenance and scope

The audit recomputed these SHA-256 hashes and matched them to E025's saved
`validation.json`:

| File | SHA-256 |
| --- | --- |
| `trace.csv` | `558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c` |
| `events.csv` | `ac01cb8ef1df044df6dfb0d7936d60a2d4f9af6092e65875693303885aba44a2` |
| `external/smb1-disassembly/src/prg.asm` | `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137` |
| `local/reference/smb1-disassembly/smb1.lst` | `7632fbed440361dad1e447dbbdc9bd3896b1540e541504e7de195b6a1084eee3` |
| `movies/reference/happylee-smb-warps-1715M.fm2` | `66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b` |

The native nesl wrapper exposes `lagcount`, `lagged` and `setlagflag` as
unimplemented (`external/nesl/src/nesl/emu.cpp`, lines138–140), so its frame count
is not independent lag evidence. Installed FCEUX documentation describes
`lagged`/`lagcount` as input-poll-based measures. If direct confirmation becomes
necessary, an independently defined unchanged FCEUX replay can log those APIs,
NMI/poll/operation counts and initialization entry/return alongside the existing
RAM controls. None was launched for this audit.
