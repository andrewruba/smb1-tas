# R000 validation at adoption

Status: **full playback passed; exact finish-timing calibration pending**.

## Identity

The original movie contains 17,868 input rows and has SHA-256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
The supplied ROM's full-file SHA-256 is
`f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de`.
Its PRG+CHR MD5, `8e3630186e35d477231bf8fd50e54cdd`, matches the movie header.

The local validation scripts and setup were committed as
`c7bff41933c51845f8927c75fe5af8b74eca68c1`. The snapshot manifest records the
FCEUX executable hash, NTSC setting, original PPU setting, and nesl revision.

## Observed replays

| Emulator | Observation | Timing interpretation |
| --- | --- | --- |
| FCEUX 2.8.0, native Homebrew build | Full original movie played read-only; `ending_reached=true`; final ending observed at emulator frame 18,757. | Completion proof only. |
| nesl / QuickNES | All 17,868 input rows replayed; final ending observed at input-frame checkpoint 18,757. | Completion proof only; frame-counter conventions need independent calibration. |

Both saved screenshots show the final World 8-4 ending. The detector checks
world index 7, level index 3, victory mode 2, mode task 4, and expired ending timer.
This checkpoint deliberately occurs after the run's timing endpoint. Equal ending
checkpoint numbers do not prove frame-by-frame identity between emulator cores.

The score of 17,868 timing frames is taken from the published TASVideos baseline,
not inferred from these ending traces. No project timing gain is claimed here.

## Reproduce

From the repository root, with the matching local ROM and reference movie:

```sh
SMB1_TAS_ROOT="$PWD" ./scripts/fceux.sh --sound 0 --no-config 1 \
  --playmov "$PWD/movies/reference/happylee-smb-warps-1715M.fm2" \
  --loadlua "$PWD/scripts/verify_fceux.lua" \
  "$PWD/roms/Super Mario Bros. (Japan, USA).nes"
cat local/fceux-baseline-result.txt

SMB1_TAS_ROOT="$PWD" ./external/nesl/build/nesl "$PWD/scripts/replay_nesl.lua"
```

These commands overwrite the corresponding ignored local logs and screenshots.
The checksums in [artifacts.json](artifacts.json) identify the original adoption
evidence. Use the pinned script commit when reproducing that evidence after scripts
change, and retain new checksums in the experiment that performs the rerun.

Before accepting a faster record, calibrate an explicit finish event and frame
counting convention against this reference, then compare baseline and candidate
under that same convention. Shorter input-file length or earlier ending-screen
display alone is insufficient.
