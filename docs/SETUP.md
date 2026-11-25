# Local TAS setup

Prepared on 2026-11-25 for Apple Silicon macOS. All commands below run from the
repository root. Downloaded assets and third-party source stay in ignored folders;
their licenses and provenance are separate from this project's MIT license.

## Installed files

| Item | Local path |
| --- | --- |
| FCEUX 2.8.0 (native Homebrew build) | `/opt/homebrew/Cellar/fceux/2.8.0/bin/fceux` |
| HappyLee's record input movie | `movies/reference/happylee-smb-warps-1715M.fm2` |
| Original movie archive | `movies/reference/happylee-smb-warps-1715M.zip` |
| Author's submission notes | `local/reference/happylee-submission-2964S.html` |
| SMB mechanics reference | `local/reference/smb-mechanics.html` |
| nesl source and native build | `external/nesl/`, `external/nesl/build/nesl` |
| Local CMake 3.31.10 environment | `.venv/` |

Exact sources and checksums are in [toolchain.json](../toolchain.json).
Python 3 and Apple Clang were already available on this Mac. The local build
environment uses Python 3.9.6.

Homebrew's native 2.8.0 package works on this Mac's macOS 15.7.3. Upstream disk
images were incompatible or incomplete, so the launcher uses the Homebrew package.
Homebrew installed FCEUX's required libraries and updated some existing dependencies;
the installation log is saved in `local/fceux-homebrew-install.log`.

## Open the editor and replay the record

```sh
./scripts/fceux.sh
./scripts/replay_baseline.sh "$PWD/roms/Super Mario Bros. (Japan, USA).nes"
```

The launcher uses `FCEUX_CONFIG_DIR` for emulator data in `local/fceux-config/`
and `XDG_CONFIG_HOME` for Qt preferences in `local/qt-config/`. It pins the installed
2.8.0 path. Set `SMB1_FCEUX_BIN` to an alternate executable after intentionally
changing versions and revalidating the baseline.

The reference is [HappyLee's NTSC warps TAS](https://tasvideos.org/1715M):
17,868 input frames / 4:57.310 TAS timing (4:54.032 RTA timing). It is an input
sequence, not a video or game ROM. The extracted file is unmodified, including its
initial reset command. The [publication notes](https://tasvideos.org/2964S) list
FCEUX 2.2.3 for replay; the downloaded movie retains its original `emuVersion`
header value of 9828. Confirm complete-run sync on the chosen version before trusting edits.

Use the standalone Japan/USA PRG0 game identified by the publication, not a
compilation cartridge. The supplied ROM was verified against both the TASVideos
whole-file hashes and the movie's PRG+CHR checksum and copied to ignored
`roms/Super Mario Bros. (Japan, USA).nes`. It is not included in Git.

The movie's ROM checksum and the TASVideos database's whole-file identifiers use
different hashing conventions; do not compare them as if they were interchangeable.

## Verified baseline

The supplied ROM's full-file MD5 is `811b027eaf99c2def7b933c5208636de` and its
PRG+CHR MD5 is `8e3630186e35d477231bf8fd50e54cdd`; these match the database and
movie respectively. The original movie has exactly 17,868 input rows.

Both FCEUX 2.8.0 and nesl completed playback and reached the final World 8-4 ending.
The saved screenshots show "YOUR QUEST IS OVER." The ending checkpoint is later
than the TAS timing endpoint; it is not a new speedrun time or proof that every
intermediate frame is identical between emulators.
FCEUX used NTSC timing and its original PPU (`SDL.PAL=0`, `SDL.NewPPU=0`).
[E001 subsequently calibrated](TIMING.md) the internal axe event (17,867),
published display endpoint (17,868), and 8-4 underwater readiness (16,719).
The completion check reads the final victory state described in the
[SMB disassembly](https://6502disassembly.com/nes-smb/SuperMarioBros.html).

Evidence stays local: `local/fceux-baseline.csv`, `local/fceux-baseline-result.txt`,
`local/fceux-baseline-ending.png`, `local/nesl-baseline.csv`, and
`local/nesl-baseline-ending.png`.

Repeat the FCEUX check (it closes the emulator when finished):

```sh
SMB1_TAS_ROOT="$PWD" ./scripts/fceux.sh --sound 0 --no-config 1 \
  --playmov "$PWD/movies/reference/happylee-smb-warps-1715M.fm2" \
  --loadlua "$PWD/scripts/verify_fceux.lua" \
  "$PWD/roms/Super Mario Bros. (Japan, USA).nes"
cat local/fceux-baseline-result.txt
```

## Iterate

1. Follow the [iteration workflow](WORKFLOW.md): allocate an `E###` folder from
   `templates/experiment/`, define the hypothesis and evaluation horizon, and
   preserve `movies/reference/` unchanged. Keep selected edited FM2s under
   `experiments/E###-problem/candidates/`.
2. Open the movie in FCEUX's TAS Editor, branch at a known frame, and edit inputs.
3. Use Lua for memory watches, savestate branches, and short input searches.
   FCEUX includes sample scripts in
   `/opt/homebrew/Cellar/fceux/2.8.0/share/fceux/luaScripts/`, including
   `SMB-HitBoxes.lua`. Inspect samples before use; some modify game state.
4. Record the exact version, settings, start state, inputs, and result in that
   experiment. Measure the next-section start and calibrated finish; replay
   promising movies from the beginning before promoting a record bundle.
   Regenerate `PROGRESS.md` and the README graph after catalog changes.

Launch a movie with your own Lua script:

```sh
./scripts/fceux.sh \
  --playmov "$PWD/movies/reference/happylee-smb-warps-1715M.fm2" \
  --loadlua "$PWD/experiments/E###-problem/search.lua" \
  '/absolute/path/to/Super Mario Bros.nes'
```

References: [Lua API](https://fceux.com/web/help/LuaFunctionsList.html),
[FM2 format](https://fceux.com/web/help/fm2.html),
[TAS Editor](https://fceux.com/web/help/taseditor/),
[SMB mechanics](https://tasvideos.org/GameResources/NES/SuperMarioBros),
[FCEUX configuration](https://github.com/TASEmulators/fceux/blob/v2.8.0/src/drivers/Qt/readme.md).

## Local game-code reference

A pinned, commented SMB1 disassembly is cloned at `external/smb1-disassembly/`.
It was assembled and verified byte for byte against the supplied ROM. See the
[game-code guide](GAME_CODE.md) for source locations, generated symbols, restoration,
and concrete input-search ideas. The assembler is local at `external/asm6f/`;
these references do not change the emulator harness.

## Headless experiments

For bounded input batches and candidate exports, use the [small harness](HARNESS.md).
The scripts below remain the original toolchain compatibility checks.

nesl was built locally from upstream commit
`e6c483f7a803894bcbeb21e1bc4904617959fae6`. Its Lua API resembles FCEUX but is
incomplete, and it uses QuickNES. The included `replay_nesl.lua` implements the
baseline's FM2 input playback, including reset commands. Use nesl for candidate
searches and verify resulting movies in FCEUX.

```sh
python3 scripts/smoke_nesl.py
SMB1_TAS_ROOT="$PWD" ./external/nesl/build/nesl "$PWD/scripts/replay_nesl.lua"
./external/nesl/build/nesl "$PWD/experiments/E###-problem/search.lua" '/absolute/path/to/game.nes'
```

The smoke check generates an original tiny test ROM, verifies CPU execution,
memory reads, frame stepping, and deterministic savestate replay, then deletes
the temporary files. It does not verify SMB compatibility. nesl changes its working
directory to the Lua script's directory; use absolute paths in scripts.

To rebuild the pinned checkout:

```sh
.venv/bin/cmake -S external/nesl -B external/nesl/build -DCMAKE_BUILD_TYPE=Release
.venv/bin/cmake --build external/nesl/build --parallel 4
```

## Restore the downloads on another Mac

Install FCEUX with `brew install fceux`. Check its version and update
`SMB1_FCEUX_BIN` if Homebrew supplies a newer release than this checkout's pinned
2.8.0, then revalidate playback before starting experiments.
Download the FM2 archive from the [TASVideos publication](https://tasvideos.org/1715M),
extract its single FM2 under the path above, and verify the movie checksum.

```sh
mkdir -p external
git clone https://github.com/threecreepio/nesl.git external/nesl
git -C external/nesl checkout e6c483f7a803894bcbeb21e1bc4904617959fae6
python3 -m venv .venv
.venv/bin/python -m pip install cmake==3.31.10
```

Then run the build and smoke-check commands above. A fresh Git clone of this
project contains the guide and launchers; it does not contain ignored downloads.
