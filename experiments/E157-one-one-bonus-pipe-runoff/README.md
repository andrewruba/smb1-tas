# E157 · Carry more speed away from the 1-1 bonus pipe

R000 starts playable 1-2 on 2486 and finishes in 17,868
displayed frames. The known ending needs the six-interval
timer by 1816 for the earlier 2465 split. The full timing
score is the displayed axe verified from power-on in pinned
FCEUX 2.8.0, with the ending checked separately.

The E116 faster surface route carries a 5/8-pixel lead to
the first flag-base contact on 1281. It stops at a deeper
height but does not retain the right-foot overlap on the
next update. The stock foot probe adds 12 pixels. An
ordinary first rightward collision pushes Mario one pixel
west. Pre-contact X3157 would retain X3156 and keep the
right foot over the base. On the stock capped line 1281 is
X3155.9375. A gain of 1.0625 pixels permits the retained
foothold if the earlier-drop height also survives. Neither
retained overlap nor an earlier end is assumed from X alone.

Test a different hop or grounded run from the bonus pipe
exit. R000 is X2616/Y144, raw zero on 1048. It hops from
the pipe on 1050, lands on the same top on 1070, and
uses Left on 1072 to carry an opposite facing into the
airborne acceleration off the east lip. Earlier ground or
a different facing transition could advance the crown of
the running profile. In the verified source, `CheckForJumping`
selects jump height from the cached speed, `GetXPhy2` can
double friction, and `LandPlyr` sets the grounded state.

## Fixed first batch

Use the exact R000 prefix through 1048. Try a jump on
1049–1055 and hold A one, two or three updates, or omit
A. If the planned launch is after 1049, use one of neutral,
Right+B, Left, Left+B, Left+Right or Left+Right+B on the
preceding frame. Use Right+B before that preparation.
Use Right from launch onward, except for Left on one of
1070–1074 and Right+B the update before it, and use
Right+B again from 1086. Preserve controller 2 and every
original movie command. Add one comparison with only the
measured E090 surface edits through 1083.

Deduplicate the at most 840 configured inputs and run
through 1088 with an automatic replay comparison. Observe
actual pipe-lip support, first running cap and final floor.
The stock full-speed pose on 1086 is X2668.5/Y176. A
full-speed floor at X2669.5625 or a new useful position
or motion phase earns a separate measured flag approach.
The earlier timing gate needs a real 1-2 split. Keep all
exhaustive results under ignored `local/experiments/E157/`.

```sh
python3 experiments/E157-one-one-bonus-pipe-runoff/runoff.py
```
