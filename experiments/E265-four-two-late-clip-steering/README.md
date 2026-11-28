# E265 · Preserve pace and camera separation across the final 4-2 wall landing

R000 reaches playable 8-1 on 7933 and the displayed axe on 17,868. E122
and the public E236 remake enter the correct source pipe on 7161 and the
World 8 pipe on 7711. E260 moves Down to 7160, which latches, but its
one pixel of saved scroll permits a destination rewrite during descent.
Test a late clip setup that could allow a zero-scroll source latch on
7160. Playable 8-1 and the displayed axe are the timing scores.

## Starting states and hypothesis

Use the exact pinned E236 remake and E254 force-252 movie through 6793.
The two roots are X476.5625 and X476.3125 at Y122, camera X361, zero
raw speed, side timer 16 and Left blocked. Their horizontal force bytes
are 96 and 252. The inherited descent receives eastward corrections from
the left-side collision while raw speed is nonpositive. Right during
movement can exchange a correction for horizontal speed and avoid a
timer refresh, as verified on the first landing by E262. `LRAir`,
`ImposeFriction` and `ImpedePlayerMove` use input, the prior collision
mask, and the current raw speed in that order. A delayed or intermittent
exchange can change the force and speed without spending the last held
camera update. E242 and E255 start after this landing. E254 stopped its
independent steering at 6790, and E262 varied only the initial two
landing inputs at the force-252 root.

## Bounded replay

Independently choose None, Left, Right or Left+Right on each frame
6794–6798. Keep each parent's A and B pattern except that B on the landing
frame 6796 is also independently chosen. From 6799 through 6843 inherit
the exact parent rows. Keep both controller ports and movie commands;
edits apply only to the specified player-one inputs. This is 2,048
distinct histories per root including its unchanged control. Run the
unchanged controller sequence first and last in pinned FCEUX. Restore
the original-start 6793 state for each branch and compare complete RAM
at the restore and all control checkpoints. Keep exhaustive observations
in ignored `local/experiments/E265/`.

Compare all contacts through 6799, the upper shelf on 6812–6816, and
position, speed and integer camera separation on 6843. At 6843, the
ordinary source route needs X564.125 and at least 132 camera pixels, under
the E210 and E236 approach bounds. Rank new supports by the measured
position and camera pair and replay the strongest distinct result from
power-on. An eligible early support with slower inherited continuation
may be evaluated with the existing relaxed acceleration calculation.
A qualifying score earns a source trial through the intended playable
room, followed by the World 8 pipe and a calibrated complete replay if
the split advances. No gameplay memory writes are part of the search.
