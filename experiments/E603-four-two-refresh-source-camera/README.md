# E603 · Refresh the camera hold on the early 4-2 source-pipe body

R000 is the displayed-axe reference. E599 retains the camera
at X1210 through 7160, one sixteenth short of separation
130. The stock side timer is one on that update. It expires
before scrolling on 7161. A new side correction can restart
the timer before the fast left-facing rehop. Measure how much
position and jump timing that extra hold costs. E512's Y133
descent has room for two subsequent east corrections before
body support. It gives a second, farther-east starting shape
if the same left-facing preparation survives the longer jump.

`ScrollHandler` runs before `DoFootCheck` and the side
checks. `ImpedePlayerMove` sets a fresh 16-update timer only
on a sign-compatible correction. A shallow foot may support
the next A edge even if a subsequent side correction moves
the cached sample's supporting foot off the tile. Preserve
that case separately and check the actual fresh-jump state.

## Bounds

1. Authenticate E599's force-252 original-start replay,
   E512's Y133 first stop and first two east corrections, the
   source pipe tiles, and the verified physics and scroll
   code. Compare E599's actual last held separation, first
   shallow foot and direction/force after the first mask.
2. From E599 on 7145, compare fresh A on 7146, 7147 or 7148
   with all eight horizontal/B masks, keeping A one update.
   For the later starts, independently choose one repeated
   preparation from Right+B, Left+B, Left+Right+B, B-only or
   neutral. Follow with Right+B until 7182. Allow 88 changed
   movies and 11,000 native advances. Count actual resets,
   launch, last held gap, shallow foot and the safe mouth.
3. From E512's A29/A21 route, set left facing on 7054
   as in E599 and omit Right for 0, 16 or 29 updates from
   7056, preserving A/B. Hold the original remaining
   approach. Try Left, Right, both or no horizontal during
   the two deep-foot updates 7146–7147, using one repeated
   pad with B. Independently choose Right+B, Left+B or
   B-only on 7148. Allow 36 movies and 12,000 native
   advances. Retain up to four actual left-facing body
   supports on 7147–7149. Try A1 or A2 on the next update
   with Left+B, Left+A without B, or B-only underneath A,
   and Right+B afterward. Allow 24 movies and 11,000
   native advances. Compare frame, gap and pace of the
   final body, last held update and shallow support with
   E512 and E599. Require useful joint improvement for one
   original-start replay per shape.
4. A physical shallow mouth within the safe camera earns
   a real Down check through descent and intended room.
   Score the objective only with valid World 8 by 7710,
   playable 8-1 by 7912 and calibrated original-start axe.

Preserve commands, both controllers and simultaneous
direction bits. Keep bulk files in ignored `local/experiments/E603/`.
