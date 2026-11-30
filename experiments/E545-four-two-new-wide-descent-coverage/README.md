# E545 · Check the new wide vine descents against the source mouth

R000 is the full-run reference. E540 measures a plant-free
gap-131 source descent at X1324.5625/Y120 on 7146. Its
ordered comparison reaches X1347.9375 but stays one
sixteenth before the safe mouth. E542 keeps the X line
and varies the final brick support, which changes the
actual descent from Y123 through Y139. E541 offers a
small, separately measured X lead from the earlier lift.
The first deep foot can occur on a later frame when the
phase of the descent changes. A favorable model result
needs the actual source by 7160 and 47/0 through descent.

## Bounds

1. Authenticate the E542 native job and original-start
   pinned source branches, and the E541 retained lead if
   it carries through the source. Keep distinct actual
   7146 descent states that are at raw 40, gap 131 and
   destination 47/0, with no side timer and with enough
   cap pace to reach the mouth. Exclude starts already
   tested in E540. Compare loaded tiles, player state
   and actor clearance near the source.
2. Reuse E351's ordered head, feet and side probes and
   the E450 favorable preterminal correction allowance.
   Grant all compatible dry actions, applying scroll
   before contact with the pipe. Keep the camera at
   X1216 or earlier. Compare each changed root as a
   union, bounded to 18 million movements by 7160.
   Report failures to finish and retain the earliest
   modeled corrections and best shallow support.
3. Only an actual measured start with a favorable
   mouth earns a separate terminal controller search
   and original-start FCEUX pin. Actual entry needs
   47/0 through descent, then World 8 by 7710, playable
   8-1 by 7912 and the calibrated displayed axe.
   Preserve ports, commands and simultaneous directions.
   Keep full traces under ignored `local/experiments/E545/`.

## Results

The four native E542 archives contain 96 trials. The
camera, position and dry-state screen admits 67 changed
samples before deduplicating identical motion states.
Adding the independently pinned E541 cap lead makes
**31 distinct 7146 origins**. Three E542 representatives
match original-start FCEUX on their starting row. The
E541 control matches all 14 ordered movement updates.

The union completes **6,696,906** movement comparisons.
It grants first westward corrections on 7149–7152. Its
farthest shallow foot is **X1347.9375 on 7156**, at camera
X1216. That ties the E540 bound and remains one sixteenth
before the mouth. None of the distinct later brick
releases, tall-pipe rehops or the earlier lift's 10/16-pixel
lead admits a safe mouth in this dry comparison. No
terminal controller or timing replay qualifies.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E545-four-two-new-wide-descent-coverage
python3 -B "$experiment/descent.py" | diff -u "$experiment/evidence.json" -
```
