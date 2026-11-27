# E082 — Second-room Piranha removal in 8-4

## Hypothesis and objective

Asumeh reports removing a Piranha Plant in the second 8-4 room of his 2018 zero-coin movie. If the plant is physically absent during a fast approach, the distinction may expose a pipe approach unavailable with R000's enemy timing. In verified PRG0, `VerticalPipe` tests carry after `FindEmptyEnemySlot` at `$9902` and skips planting if all five normal enemy slots are used. An allocated plant can later be erased on the left side or can remain active while retracted. These alternatives have different replay signatures. [Public movie and notes](https://tasvideos.org/UserFiles/Info/49264598218034495)

Score the second room from playable X1792 to playable X2560 in the intended fish room. R000 reaches these on frames 15917 and 16354, an elapsed 437 frames. Its pipe latch is 16184. A distinct plant condition is diagnostic. A transferable route must reach the fish room earlier with R000's upstream start and ultimately improve the calibrated displayed axe endpoint.

## Reproduction and bounds

- Pinned original ROM and FCEUX 2.8.0, NTSC, old PPU. Both full movies start at power-on. No state or input interventions.
- Raw Asumeh movie from the public download is decompressed into ignored `local/reference/asumeh-zero-coins-49264598218034495.fm2` with SHA-256 `c48ed443117a484fb065fa450a5a2a8b247c28f6558560d51a20dc72b8e9abb3`. The download's SHA-256 is `71b6c6ef47dec0213d0cdf47b1790e0018cdde7c51371fee7027f95581d27eb6`. FCEUX reads the original one-controller header directly.
- Two fixed histories, no changed trials or search. Observe post-update frames 15000 through 17200 and instruction snapshots at the plant allocation check, initialization, and erasure.
- `python3 experiments/E082-eight-four-plant-donor/observe.py r000`
- `python3 experiments/E082-eight-four-plant-donor/observe.py asumeh`

Logs and validation are ignored under `local/experiments/E082/`. Trial outputs are separate from compact committed findings.

## Results

Pending original-start comparison.
