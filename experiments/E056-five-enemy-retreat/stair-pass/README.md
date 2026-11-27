# E056 early jump over the approaching stair Spiny

Parent: active-brake-001, committed definition0a1f32f. Preserve its original-start
movie except replace neutral7776–7823 with A only (48frames). All horizontal
inputs remain absent during the jump. Original suffix resumes7982 beyond the
fixed7900 horizon. Commands, header and disconnected P2 remain byte-identical.

Actual parent checkpoint has MarioX3372.25/Y112 stopped. Oldslot4 approaches
from the right and killsMario7793 if he stays still. An early held jump may let
it pass underneath. At7776 the actual horizontal boxes are5pixels apart. The
single source vertical calculation leaves horizontal separation while their
heights overlap, then vertical separation before their X boxes meet. Nearby
Lakitu and the new slot2 egg are farther left. The minimum ordinary rest-jump
height from112 is46, above the source's minimum44 spawn-height gate numerically;
the jump should not suppress births solely by being too high. These are scoped
predictions, not a complete enemy/landing simulation.

Measure original-life passage, landing, slot3's projected retirement7870 and
possible replacement7880, and all actual enemy positions. Five slots somewhere
is not success at castle loading. No end-to-end saving is allocated to this
slower donor fixture, and no castle overwrite or safe ending is assumed.

Exactly one original-start pinned FCEUX replay to7900:633 fullRAM snapshots,
508 shared-prefix pairs through7775. Same immutable observer behavior and
runtime as prior E056 arms; custom driver retains the verified canonical donor
startup. No state writes, adaptive controller logic or automatic retry. Root
launches from a clean committed tree with the established desktop permission.

```sh
python3 experiments/E056-five-enemy-retreat/stair-pass/observe.py --check
python3 experiments/E056-five-enemy-retreat/stair-pass/observe.py --wait 512 --out local/experiments/E056/stair-pass-001
```

Completed7900frames with633snapshots and508exactcontrolpairs. Mario passes
oldslot4 and lands7828, survives slot3 retirement7870/replacement7880, and
remains groundedX3372.25/Y112 with five slots at7900. No death or castle object
is observed. Oldslot0 isX3240 movingleft, already16px behind the earlieststar
retention requirement3256. This particular departure therefore needs a new turn
or replacement mechanism. See evidence.json/check_results.py. The selected full
movie is validated only through7900; its later suffix is unverified. No ending
or timing gain has been shown. Any further history needs a new definition.
