# E082 — Second-room Piranha removal in 8-4

## Hypothesis and objective

Asumeh reports removing a Piranha Plant in the second 8-4 room of his 2018 zero-coin movie. If the plant is physically absent during a fast approach, the distinction may expose a pipe approach unavailable with R000's enemy timing. In verified PRG0, `VerticalPipe` tests carry after `FindEmptyEnemySlot` at `$9902` and skips planting if all five normal enemy slots are used. An allocated plant can later be erased on the left side or can remain active while retracted. These alternatives have different replay signatures. [Public movie and notes](https://tasvideos.org/UserFiles/Info/49264598218034495)

Score the second room from playable X1848 to playable X3128 in the intended fish room. R000 reaches these on frames 15917 and 16354, an elapsed 437 frames. Its pipe latch is 16184. A distinct plant condition is diagnostic. A transferable route must reach the fish room earlier with R000's upstream start and ultimately improve the calibrated displayed axe endpoint.

## Reproduction and bounds

- Pinned original ROM and FCEUX 2.8.0, NTSC, old PPU. Both full movies start at power-on. No state or input interventions.
- Raw Asumeh movie from the public download is decompressed into ignored `local/reference/asumeh-zero-coins-49264598218034495.fm2` with SHA-256 `c48ed443117a484fb065fa450a5a2a8b247c28f6558560d51a20dc72b8e9abb3`. The download's SHA-256 is `71b6c6ef47dec0213d0cdf47b1790e0018cdde7c51371fee7027f95581d27eb6`. FCEUX reads the original one-controller header directly.
- Two fixed histories, no changed trials or search. Observe post-update frames 15000 through 17200 and instruction snapshots at the plant allocation check, initialization, and erasure.
- `QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E082-eight-four-plant-donor/observe.py r000`
- `QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E082-eight-four-plant-donor/observe.py asumeh`
- `python3 experiments/E082-eight-four-plant-donor/catalog.py` reproduces the compact evidence.

Logs and validation are ignored under `local/experiments/E082/`. Trial outputs are separate from compact committed findings.

## Results

| Movie | Playable second room | Raised-pipe latch | Playable fish room | Second-room elapsed |
| --- | ---: | ---: | ---: | ---: |
| R000 | 15917 | 16184 | 16354 | 437 |
| Asumeh | 16085 | 16352 | 16522 | 437 |

At the aligned room start, both movies have live plants at X1848, X1960, and X2120. At the later pipe centers X2280 and X2440, `FindEmptyEnemySlot` returned carry set with X register 5. All five ordinary slots were occupied both times, so both movies skipped the plant allocations while rendering the pipes. Each movie also erased the X2120 plant at camera X2139 after passing it. All 11 aligned allocation and erasure instruction snapshots and 550 pairs of per-frame enemy snapshots matched. [Compact replay evidence](evidence.json)

The inputs differ on 39 aligned second-room controller rows. At the update before pipe entry the donor reaches X2435.25/Y64, 0.75 pixel short of X2436. The published zero-coin note describes a plant removal already present in R000. Both routes take 267 updates from room readiness to pipe latch and 437 to the fish room. The donor also ties the elapsed time to playable water. This comparison produced no distinct plant setup or earlier transition to transfer.
