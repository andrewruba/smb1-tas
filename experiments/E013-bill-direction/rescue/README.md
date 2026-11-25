# E013 early-left rescue arm

Seed: E010 `early-bill-left.fm2` (SHA256
`fa53280f240339c0a4e6663d490bf10a0707ea7837374089ee58ba89244c658c`).
It initializes a lower-cannon Bill12199, chooses left12200, and dies12219.
Unlike R000, its longer12103 hop stomps slot0 Goomba but leaves Mario atX2914,
zero horizontal speed near a ledge. Its original12168 A pulse precedes the usable
new grounded state. Seek surviving motion and different slot/cannon history.

Plan before trials: branch12120, preserve the seed through that input. Clear the
old12145–48 and12168–74 A pulses. Apply continuous R or RB from one of12121,12135,
12149,12153,12160,12165 through12247, preserving remaining A bits; insert a fresh
A pulse starting12166–12178, held8/16/24. Subsequent inputs remain seed/R000.
There are468 parameter tuples plus no-op. Evaluate through12400 with no score
target; root's all-slot observer measures accepted lower/upper shots, direction,
fraction, death and endpoint. This diagnostic does not claim a level gain.
Shared harness unchanged; no game RAM/ROM writes.

Reproduce with a fresh config/output:

```sh
python3 experiments/E013-bill-direction/rescue/generate.py --out local/experiments/E013/rescue-grid-001.json
python3 scripts/try_inputs.py --movie experiments/E010-cannon-history/candidates/early-bill-left.fm2 --config local/experiments/E013/rescue-grid-001.json --out local/experiments/E013/rescue-001 --timeout 180
python3 experiments/E013-bill-direction/observe.py --run local/experiments/E013/rescue-001 --out local/experiments/E013/rescue-observe-002
```

## Earlier release family and results

A second finite grid branches at12108 and ends12400. It changes the seed's first
A hold, starting12103, to12–26 frames and combines each with continuous R or RB
from12110,12122,12130,12140,12150 or12160 through12247 (180 tuples). Another48
tuples use first holds14/18/20/22, continuous RB from12122, and replace the12145
hop with a jump starting12142/12144/12146/12148 held2/6/10. One no-op brings this
batch to229 entries. `release.py` pins the same E010 seed hash.

The two rescue batches total698 entries. Neither produces a lower leftward Bill
earlier than12199 or a lower rightward Bill earlier than R000's12224. Case
`s12165-r-j12169-h24` retains initialization12199/left12200 and survives the seed's
immediate death, but full-start FCEUX later observes death animation12485 and
LoseLife12700. Case `h13-s12110-rb` makes the lower Bill initialize12231 and fly
right12232. This is32 frames later than the early-left seed and7 later than R000.
It falls below the playfield12334 and enters LoseLife12590. Neither selected
continuation reaches correct8-3 by13250. Both movies and independent measurements
are retained in the parent E013 report. No saved completion time is claimed.

```sh
python3 experiments/E013-bill-direction/rescue/release.py --out local/experiments/E013/rescue-release.json
python3 scripts/try_inputs.py --movie experiments/E010-cannon-history/candidates/early-bill-left.fm2 --config local/experiments/E013/rescue-release.json --out local/experiments/E013/rescue-release-001 --timeout 180
python3 experiments/E013-bill-direction/observe.py --run local/experiments/E013/rescue-release-001 --out local/experiments/E013/rescue-release-observed-002
```

Output paths must be fresh; choose new suffixes when repeating. The authoritative
observer outputs are `rescue-observe-002` and `rescue-release-observed-002`. They
include pit/LoseLife detection: blank `death_frame` alone never proves survival.
