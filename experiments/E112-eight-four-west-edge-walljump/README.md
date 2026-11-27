# E112 — Jump left of the raised pipe's side probe in 8-4

Parent R000 enters the raised pipe on 16184 and starts playable
fish-room control on 16354. E017's earliest attempted Down
reaches X2435.9375 on 16183, 1/16 pixel short of the mouth.
Score an actual earlier fish-room start, then a full original-start
pinned FCEUX replay with an earlier displayed axe and the ending.

The usual 16163 grounding is X2419.1875/Y96. It keeps a
running-speed cache when the side collision clears actual speed.
A fresh A uses that cache. A neutral launch on 16164 takes a
second one-pixel correction. With Left+A the usual launch can
avoid the displacement but remain at integer X2419, so its
next Right input still encounters the side bit. In verified
PRG0 the right-side probe adds 13 pixels and the pipe begins
at X2432. Landing at X2419.0 or X2419.0625 with a suitable
force can make the first leftward A update reach X2418.9375
or farther west and clear the mask immediately. The leftward
motion also flips the direction used in the next friction
calculation. Only the game can establish whether the saved
position repays that acceleration cost.

## West-edge scout

Use six exact archived original-start controller histories
through 16163. The measured starting states all have Y96,
actual speed zero, facing left, moving direction right, and
collision mask 254. E088 supplies X2419/force72. E102
supplies X2419/forces48 and 160 and X2419.0625/forces48,
104 and 192. Pin each full movie and trace source.

Use Left+A on 16164, A held for one to six updates. On
16165 and 16166 independently test neutral, Right, Left
and Left+Right. On 16167 and 16168 test neutral or Right.
Use Right on 16169–16174. Preserve the scheduled A hold
in each case. Then use the E017 near-miss tail through
16182. On 16183 use Right+Down+B for direct airborne
landings, followed by Down alone on 16184 and 16185.
This test uses 384 changed histories per seed through
16185, plus direct and restored controls. The original
ROM, second controller and commands remain intact.

Capture each early side mask, the first clean clearance
and each actual Y64 landing. A possible earlier engine-3
entry gets a full native continuation to check the fish
room. Otherwise, screen the observed early Y64 states
using E017's verified-by-observation flat-pipe recurrence.
It tries arbitrary horizontal/B choices until the final
Down, with a generous arithmetic position cut before
expansion. A predicted X2436 earns a real emulator trial.
This second screen covers ordinary ground on the pipe.
Score the scheduled airborne pulse separately.

```sh
python3 experiments/E112-eight-four-west-edge-walljump/scout.py --check
for seed in west48 west72 west160 lip48 lip104 lip192; do
  python3 experiments/E112-eight-four-west-edge-walljump/scout.py "$seed"
done
```

Bulk trial output stays under ignored `local/experiments/E112/`.
