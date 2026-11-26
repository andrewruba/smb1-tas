# E021 original-start FCEUX verification

Four completed controller-input movies reproduce the placement and a stable
landing in pinned FCEUX 2.8.0, NTSC, old PPU. All **1,901 overlapping frames
match all 45 common fields** (including the frame number) in the selected
native traces, with zero mismatches. This checks the observed state fields,
not every byte of emulator state. These are four validation replays, not four
additional input-search entries.

| Movie | FCEUX observation frames | Native overlap | Teleport frame | Verified continuation |
| --- | --- | ---: | ---: | --- |
| [2-1](../two-one/candidates/fast-obstacle-jump.fm2) | 8717–8890 | 172 | 8722 | X1466/Y48 lands on the raised bridge at 8723; ordinary jump passes X1536 at 8773 and lands on later floor at 8852, X1734.3125/Y176. |
| [3-1](../three-one/candidates/staircase-placement.fm2) | 18600–18670 | 70 | 18604 | X2234.5625/Y35 lands on the staircase at 18621, X2244.1875/Y80; reaches far-side floor at 18665, X2339.9375/Y176. **Small Mario**, size 1/status 0. |
| [5-2](../five-two/candidates/gap-landing.fm2) | 35630–35700 | 69 | 35635 | X1498.25/Y47 is over the floor gap 1472–1535; ordinary rightward falling movement lands on the far bank at 35672, X1537.25/Y176. |
| [6-2](../six-two/candidates/published-setup-extra-b.fm2) | 42809–44400 | 1590 | 42812 | X1434.375/Y46 is beyond both solid pipes; lands on floor at 42846, X1471.9375/Y176. Playable 6-3 begins 44322, tying the unchanged published parent. |

The other three replays have big/fire Mario (size 0/status 2). The windows retain
the player size/status throughout. All four remain in active engine 8 from
placement through first landing, without returning left to the original vine.
The ending/next-section check is present only for 6-2 in these four windows.
No full-run record or R000 improvement is established here. The 6-2 L+D+R vine
technique already appears in HappyLee/Mars608's published warpless route; the
selected movie adds B on the existing trigger frame. See the
[6-2 attribution and search results](../six-two/README.md).

The 2-1 teleport itself ends 6px before the floor gap; the raised bridge catches
Mario's foot, and subsequent ordinary jumping crosses the remaining geometry.
The 5-2 teleport itself ends over the gap; the later landing, rather than the
instantaneous destination alone, proves successful passage. The 3-1 target is
within the staircase. Source geometry is recorded in
[the four-vine inventory](../three-one/SOURCE.md); loaded 6-2 pipe metatiles are
recorded in [the arm's terrain evidence](../six-two/README.md).

## Exact placement evidence

The [retained instruction hooks](evidence/hooks.csv) capture `vine_attach`
($DE88), `vine_offset` ($DEA1, before the placement write), and `vine_exit`
($DEBC) on each trigger. Facing is 0 and the block-buffer pointers are 05d3,
0503,05d5,05d1 for 2-1,3-1,5-2,6-2 respectively. Each trigger changes the
integer position by 131px between the offset and exit hooks; the preceding
normal side swap adds 14px, producing a 145px frame-to-frame displacement.
Subpixels are preserved. These nonzero pointers do not use the separate page
rewrite branch. See `PutPlayerOnVine` in the verified disassembly,
`external/smb1-disassembly/src/prg.asm`:11427–11457.

[Checkpoints](evidence/checkpoints.csv) contain the complete observed position,
camera, mode, engine, size/status and entrance fields at each listed event.
World X is derived as `x_page*256+x+x_sub/256`. The observer's preexisting
`x_absolute` column reads $0700, an absolute horizontal movement value; it is
**not world position** and is not used as position here. Likewise FCEUX
`scroll` ($06ff) matches native `player_scroll`, not native `scroll_amount`
($0775). The other field-name correspondences appear in
[the summary](evidence/summary.json).

## Provenance and checks

`trace.py` invoked each full FM2 from its original start using `--playmov`;
`trace.lua` only begins collecting observations at the listed start frame.
The movies contain no embedded savestate and the invocation loads none.
The observer uses read-only memory/instruction callbacks. No emulator is
launched by `summarize.py`, and it changes no game memory or inputs.

The summary retains movie, ROM, pinned emulator, observer/driver, native
manifest, native trace/results, and FCEUX validation/trace/hooks hashes.
The script verifies each retained movie equals its exported native candidate,
the native baseline/noop traces and final RAM agree, every captured PNG matches
its validation hash, and the shared observed fields match. Observation begins
before the native branch in several replays, so only actual overlapping frames
are compared. The 6-3 comparison uses mode 1/task 3/engine 8 at world 5/level 2,
not earlier flag contact or a loading frame.

The full traces and 146 PNGs remain ignored under
`local/experiments/E021/fceux-*-001/`. Their compact screenshot hash inventory
is [screenshots.csv](evidence/screenshots.csv). Run from the repository root:

```sh
python3 experiments/E021-other-vines/verification/summarize.py --write
python3 experiments/E021-other-vines/verification/summarize.py
```

`--write` is for first creation only and refuses an existing evidence directory.
The default recomputes and checks exact bytes without rewriting artifacts.
It needs the retained local traces, movies, media and pinned toolchain files.
Later replays should receive a separate evidence bundle.

## Local demonstration video

`local/experiments/E021/fceux-five-two-gap-001/gap-teleport.mp4` is a 4.55-second,
415405-byte silent H.264/yuv420p demonstration derived from all 71 captured
frames 35630–35700. It presents source frames at 20fps, outputs 60fps, scales 3x
by nearest neighbor to 768×720, and holds each endpoint for 0.5 seconds.
SHA256: `370292e091214119e668b284ecfc5a0bed6e4fc5948cc9893a2ce6fb40d646ef`.
The format was inspected with `ffprobe`; the root researcher visually checked
the captured output. This slowed video is presentation evidence, not timing
evidence. The 35635 screenshot still renders the prior position; 35636 shows
the teleport, consistent with the captured image lagging the RAM observation
by one frame. The raw trace and instruction hooks establish the event frame.

## Appended repaired 6-2 replay

The separate [repaired-fraction-lead movie](../six-two/candidates/repaired-fraction-lead.fm2)
also completed original-start FCEUX verification over 42809–44400. Its
[appended evidence](evidence/six-two-repaired/summary.json) preserves the initial
four-run bundle unchanged. It matches all 45 common fields on all 1,370 native
overlap frames 43031–44400, with zero mismatches. The original-start replay also
captures the same valid 145px placement at 42812 and the floor landing at 42846.

The modified descent lands at X1472.0625, 1/8 px ahead of the known route, and
retains that lead at 43044. Left+B at 43045 relinquishes the lead; Right+B at 43046
allows the narrow floor landing and the original jump at 43047. Playable 6-3
still begins 44322. This independently verifies the recovered completion and
the lost intermediate lead, without claiming a section-time gain.

The immutable addition was created with
`python3 experiments/E021-other-vines/verification/summarize.py --repair --write`.
The default check now checks both bundles; `--repair` checks only the addition.
There are five original-start validation replays in total, comprising 3,500
observed frames and 3,271 overlapping frames checked across 45 common fields.
The 2-1/3-1/5-2 end-of-level timing remains outside these validation windows.
