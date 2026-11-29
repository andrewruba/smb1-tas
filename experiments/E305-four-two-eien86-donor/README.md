# E305 · Measure eien86’s public 4-2 route against the current leaders

R000 enters the correct 4-2 source pipe on 7172, takes the World 8
pipe on 7723, and starts playable 8-1 on 7933. E122 and E289 move
those pipe latches to 7161 and 7711. The measured earlier interval
needs the World 8 pipe by 7710 or a shorter subsequent transition.

[eien86’s public 2022 upload](https://tasvideos.org/UserFiles/Info/637974469177028364)
reports a three-frame local improvement with the same next-level
interval. Measure which part of 4-2 actually advances and whether a
different roof departure, return, or source-pipe contact could be
carried into the current faster route. The author's quoted gain is
relative to the run compared in that upload.

## Fixed comparison

Use the author-uploaded 7,955-row BizHawk 2.7 NesHawk archive. Check
its checksum, header and expected NES NTSC pad layout. Its comments
identify a FCEUX 9828 FM2 origin. Require both controller streams to
match R000 through row 6619, with the only source system command
in the first row. Carry R000's original FCEUX start and first 6619
rows intact, then use the exact donor controller rows 6620–7955.
No pad input or row positions are changed from the source. This
compares the donor input path from stock R000's original start in
pinned FCEUX, using the already measured R000/BizHawk shared pad
prefix and original R000 FCEUX command.

Replay this one movie in pinned FCEUX 2.8 with original PPU and
the verified NTSC PRG0 ROM. Compare against the saved R000 and
E122 pinned traces. Observe the correct source latch, warp room,
roof approach, intended World 8 latch and first playable 8-1.
Record the approach at 6843, 7100, and 7152 and compare the roof
and right-pipe states at matched elapsed time from warp-room
control. If a state is faster than the corresponding E122 state,
retain it for a separately bounded controller continuation. Check
the actual playable split before claiming any time saving. The
fixed comparison ends on 7955 and has no full-run finish target.

Keep the decompressed official archive at
`local/reference/eien86-four-two-637974469177028364.bk2`. All
adapted inputs and traces stay under ignored `local/experiments/E305/`.

```sh
python3 -B experiments/E305-four-two-eien86-donor/compare.py prepare
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 -B scripts/measure_timing.py \
  --movie local/experiments/E305/eien86.fm2 --out local/experiments/E305/observe-001 --limit 7955
python3 -B experiments/E305-four-two-eien86-donor/compare.py report
```
