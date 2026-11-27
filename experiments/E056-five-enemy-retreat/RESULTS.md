# E056 fixed retreat results

One new controller history completed an original-start7900-frame FCEUX replay.
633 full-RAM snapshots and402 historical prefix pairs pass independent checks.
The first display-initialization failure is preserved separately; it supplies no
gameplay observations. The explicit retry uses byte-identical inputs and settings.

The retreat avoids the E051 death at7697. Mario remains alive with five ordinary
slots at7697 and7770. Slot2's old right-moving Spiny clears7741; Lakitu fills it
with a new egg on7752 atX3322. These two source projections are now observed.

Neutral is not a brake while falling. At7717 Mario is X3382.8125/Y91 with raw
speed−24. On7723 he briefly lands atX3373.8125/Y112, then continues down the
stairs, finally stopping atX3308.6875/Y176. Camera remains3188. Slot2 lands7845
atY168 and moves left. At7858/internalcounter59 the collision boxes still have a
one-pixel vertical gap; at7859/counter60 they overlap and Mario enters death11.
The previous neutral wait died7697, so survival is162 frames longer. This does
not measure a faster route.

No EndFrenzy, pole flag, castle star or missing-flag ending occurs in the living
prefix. The old far-left Spiny cannot be counted as usable at castle loading.
The post-death state is explicitly excluded from inventory objectives.

`check_results.py` reconstructs evidence.json and20 checkpoint rows from pinned
local artifacts, validates the complete callback/frame sequence and402 RAM
pairs, and checks source/movie identity. The full selected FM2 is a diagnostic:
its living7770 prefix is useful, but the frozen continuation still dies7859.

The next distinct intervention is Right braking during the descent, to avoid
coasting to the floor and influence where later eggs are born. A static stair
hold alone is not proved safe: the original Spiny continues down the stairs.
Freeze any next schedule separately after inspecting its exact living prefix.

```sh
python3 experiments/E056-five-enemy-retreat/check_results.py
```
