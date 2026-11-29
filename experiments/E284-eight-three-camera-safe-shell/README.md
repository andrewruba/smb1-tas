# E284 · Prepare the 8-3 shell turn before crossing the gap

The earlier 8-3 ending needs a no-fireworks flag grab by 14658 and the
ending timer write by 14929. E283 verifies a lower-floor entry from the
X2048–2079 gap, using Fire Mario and a low Koopa bounce. It shows that
Small Mario needs a deeper shell or a different Mario height to make
the corresponding contact. R000 starts playable 8-4 on 15223.

E282 kicks the Koopa west on 13996 with camera X2062, but the camera
continues to X2075 while the falling shell reaches X2051/Y203 on 14039.
The strongest E282 chase already moving west when it kicks is still
29.4375 pixels east of the shell at its first low sample. This scout
changes the earlier jump and reversal to keep the shell on screen and
reduce the separation when it falls.

## Measured starting states and game code

Use the exact R000 original-start movie and compare the unchanged
control with the pinned E025 trace. On 13898 Mario is grounded at
X1938.0625/Y112, raw +40 and facing Right. The original launch is on
13900. It reaches X2043.0625/Y112 at raw +40 on 13940, immediately
before the gap-crossing jump on 13941. The original Koopa stomp on
13984 occurs at X2153.0625/Y174 with raw +40.

`OnGroundStateSub` stores Left or Left+Right as facing on 13899.
`ImposeFriction` treats Left+Right as Right when both directions survive
collision filtering. `CheckForJumping` changes the state before
dispatching movement, and a dry airborne update keeps the stored
facing. When facing and positive horizontal motion differ,
`X_Physics` doubles friction. Check whether stronger in-air braking
can retain an actual stomp while shortening the eastward travel before
reversal. The alternate short-hop comparison gives Mario an earlier
grounded chance to prepare the next east-side contact. Relevant code
is in `prg.asm:4713–4789`, `4910–4944`, `4991–5048`, `5091–5135` and
`10468–10549`.

## First comparison

Branch after 13898. Set 13899 to Left+Right, Left followed by Right+A
on 13900, or Left with the original 13900 input. Inherit the other
inputs through the gap jump. For each preparation, either leave its
inherited suffix as a control, begin continuous Left+B on each update
13972–13985, or use 2 or 4 updates of Left starting on 13968, 13972,
or 13976 before continuous Left+B on 13982 or 13985. Between those
edits inherit the original inputs. These are 81 changed histories,
with one unchanged and one restored control and an inclusive horizon
of 14125. The native update ceiling is 32,739. Preserve controller 2,
movie commands and both original jump holds in this comparison.

## Conditional earlier ground turn

If the first comparison yields no accessible depth-203 shell, branch
after 13940 with the original approach. Shorten the 13941 crossing
jump to 1, 2, 3 or 4 A updates. Try a second A on 13966, 13970, 13974,
13978, 13982, or 13986, held for 1 or 3 updates. Start Left+B one
update before the second A, retain it thereafter, and use the
original rows outside those edits. Some jump attempts may still be
airborne. The comparison records actual accepted launches. This arm
has 48 changed histories, the same horizon and a ceiling of 23,190
native updates including controls.

## Local gates and timing

Measure the actual facing during the launch and landing, original
slot-1 Koopa stomp, west kick, shell depths 194, 196–202, 203 and 210, and
Mario's movement and box separation. A low-shell screen requires
camera at or west of both X2062 and the shell's integer X plus 11,
an active shell collision box, and live playable Mario. Keep the
stricter camera at or west of the shell's integer X as a separate
observation. Separately
record an actual same-slot moving-shell-to-state-4 contact with a
−4 Mario bounce, including both precise positions. For the donor's
Y204 Mario height, a Small Mario contact needs shell Y203–227.
Mario can also make a shallower contact if he descends to Y197–199
with enough room for the rebound and its subsequent foot corrections.

Any plausible caught shell must also support a lower-row continuation.
E283's optimistic timing gives a middle-gap stomp deadline of 14104,
then 19 updates to interior footing and 535 at cap to the flag shaft.
A competitive local witness earns original-start pinned FCEUX. A
scored gain requires an earlier playable 8-4 and calibrated axe.

## Results

All 81 changed facing histories launch over the gap facing Left or
Left+Right. Five preserve the stomp and four kick the shell west.
The strongest facing route uses Left on 13899, Right+A on 13900 and
Left+B from 13982. It kicks on 13996 with camera X2057. The camera
settles at X2060, 15 pixels west of E282's earliest kick comparison.
Two facing histories have a visible shell in the Y196–202 band. In the
best of those, the shell is X2052.5/Y200 on 14038 with offscreen mask
zero. Mario is X2128.1875/Y176 at raw −35, 75.6875 pixels east. No
facing history keeps the shell accessible at Y203 or deeper.

The 48 short-hop histories produce 11 accepted additional jumps and
two west kicks. The strongest route holds A only on 13941, presses
Left+B from 13981, and uses one fresh A on 13982. The [retained
movie](candidates/visible-deep-shell.fm2) kicks on 14014 at Mario
X2164.375/Y166, raw −10, with camera X2056. The shell subsequently
holds a collision box at Y203 and Y206. At the last visible sample
Mario is still grounded and 42.0625 pixels east of the shell.

| Update | Mario X/Y | Raw X speed | Camera X | Shell X/Y | Offscreen mask |
| --- | --- | ---: | ---: | --- | ---: |
| 14014 west kick | 2164.375 / 166 | −10 | 2056 | 2153.5 / 184 | 0 |
| 14055 | 2093.0625 / 176 | −40 | 2056 | 2050 / 203 | 0 |
| 14056 last visible | 2090.5625 / 176 | −40 | 2056 | 2048.5 / 206 | 0 |
| 14057 | 2088.0625 / 176 | −40 | 2056 | 2047 / 209 | 4 |
| 14062 | 2075.5625 / 176 | −40 | 2056 | 2039.5 / 225 | 4 |

The second short-hop kick, from fresh A on 13978, brings Mario within
23.8125 pixels at shell Y203. Its camera stops at X2075 and the shell
has offscreen mask 4 on that update. Neither arm produces a same-slot
low bounce. Original-start pinned FCEUX matches all 186 native full-RAM
observations for the retained movie. The camera and low-shell result
qualifies as a local setup observation. No 8-4 split was attempted.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E284-eight-three-camera-safe-shell/scout.py facing check
python3 -B experiments/E284-eight-three-camera-safe-shell/scout.py facing run
python3 -B experiments/E284-eight-three-camera-safe-shell/scout.py short run
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E284-eight-three-camera-safe-shell/candidates/visible-deep-shell.fm2 \
  --out local/experiments/E284/fceux-visible-deep-001 --start 13940 --end 14125
python3 -B experiments/E284-eight-three-camera-safe-shell/scout.py all report \
  | diff -u experiments/E284-eight-three-camera-safe-shell/evidence.json -
```

Use `short` in place of `facing` for the conditional comparison. Keep
generated movies and replay output under `local/experiments/E284/`.
