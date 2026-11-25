# smb1-tas

Scripts and experiments to improve the Super Mario Bros. NES tool-assisted speedrun.
Initial target: **NTSC (Japan/USA), any% with warps**.

## Baseline

As checked on 2026-11-25, the current published TASVideos baseline is
[HappyLee's warps run (#1715M)](https://tasvideos.org/1715M):
**17,868 frames / 4:57.310 TAS timing**, or **4:54.032 RTA timing**.
[Submission notes](https://tasvideos.org/2964S) list FCEUX 2.2.3 and the
Japan/USA PRG0 ROM, now catalogued as `Super Mario Bros. (W) [!].nes`.
PAL, warpless, and arbitrary-code-execution runs are separate targets.

Get the original `.fm2` input movie from the publication page's download link.
Check the [game listings](https://tasvideos.org/Games/1) for newer publications
and submissions before beginning a new round of research. Record the source,
movie checksum, ROM checksum, emulator version, and settings for every baseline.

## Recommended tools

- **[FCEUX](https://github.com/TASEmulators/fceux) + TAS Editor +
  [Lua](https://fceux.com/web/help/LuaFunctionsList.html)**: start here for
  frame-by-frame input editing, savestates, memory inspection, and scripted trials.
  The current stable release is **2.8.0**, with an official Apple Silicon macOS
  build. First verify that the original movie syncs on the chosen version;
  the publication's replay version is 2.2.3.
- **Python 3 standard library**: add small FM2 inspection/mutation and CSV analysis
  scripts as needed. Run the actual game trials inside the emulator with Lua.
- **[nesl](https://github.com/threecreepio/nesl)**: consider later for headless Lua
  searches. Its QuickNES core and API differ from FCEUX, so validate every candidate
  in the pinned replay emulator. Mac build compatibility has not been tested here.
- **[BizHawk](https://github.com/TASEmulators/BizHawk) / NesHawk / TAStudio**:
  optional second editor and verifier on Windows or Linux; upstream EmuHawk does
  not currently support native macOS.

Install the official FCEUX binary first. Clone its source only when emulator
changes are needed. Put optional local source clones under ignored `external/`
and record the exact upstream commit used. No tools are installed by this scaffold.

## First experiment

1. Put your own ROM in ignored `roms/` and the downloaded baseline movie in
   ignored `movies/reference/`; retain HappyLee's attribution and source URL.
2. Replay the complete baseline from power-on and record the working environment.
3. Use Lua to log frame, position/subpixel position, speed, and transition state.
4. Branch from a reproducible state, try short input changes, and compare results.
5. Replay promising inputs from power-on and compare complete-run frame counts.

Read the [SMB mechanics notes](https://tasvideos.org/GameResources/NES/SuperMarioBros)
before searching: 21-frame transition boundaries can absorb local savings.
[MrWint's smb-opt](https://github.com/MrWint/smb-opt) is useful historical search
research; review its licensing before incorporating code.

## Layout

- `scripts/`: original Lua/Python tools.
- `movies/`: input movies created by this project; downloaded references stay local.
- `experiments/`: hypotheses, settings, results, and reproducibility notes.
- `roms/`, `external/`, `local/`, `movies/reference/`: ignored local assets.

## License

Original project code is [MIT licensed](LICENSE). External tools, reference movies,
and game assets retain their own terms. The repository contains no game ROM.
