#!/usr/bin/env python3
"""Archive a latent early landing and its bounded ordinary-motion limitation."""
import json
from pathlib import Path
import archive
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def main():
    archive.SPECS['camera_return']=('E018','fceux-camera-return-001',7543,7718,'ebc40ddbff680f074b17dda016c1837c50decf57c50fd4e70dccb043135f6fca')
    run=archive.load('camera_return',json.loads((ROOT/'toolchain.json').read_text()))
    rows=run['trace']
    landing=archive.first(rows,lambda r:r['engine']==8 and r['state']==0 and r['y']==128,7620)
    assert landing==7660 and archive.position(rows[7660])==942.0625
    assert rows[7662]['x_speed']==231 and rows[7662]['x_absolute']==25
    assert rows[7663]['state']==1 and rows[7663]['cap_right']==40 and archive.friction(rows[7663])==456
    first40=archive.first(rows,lambda r:r['x_speed']==216,7660)
    assert first40==7687
    assert archive.position(rows[7710])==823.375 and rows[7710]['y']==125
    assert not any(r['engine'] in [3,11] for r in rows.values())
    bound=archive.position(rows[7660])-(7710-7660)*2.5
    assert bound==817.0625 and bound>812.9375
    frames={7543,7544,7659,7660,7661,7662,7663,7670,7671,7686,7687,7688,7710,7713,7714,7715,7718}
    archive.write_csv(HERE/'camera-return-checkpoints.csv',[rows[f] for f in sorted(frames)])
    report=dict(status='complete',scope='Original-start FCEUX section observation, not a completed route or full-run timing.',evidence=run['evidence'],measured=dict(first_floor_landing=landing,landing_x=942.0625,qualified_jump=7663,first_left_speed40=first40,x_at7710=823.375,y_at7710=125,pipe_entries_through7718=0),conditional_bound=dict(target_pipe_frame=7710,optimistic_instant_left_speed_pixels_per_frame=2.5,best_possible_x_from_measured_landing=bound,required_x_at_or_left_of=812.9375,assumptions='Ordinary capped horizontal movement from this exact landing, with no extra collision displacement or new route. This does not exclude earlier setup changes or other glitches.'),full_run_gain=None,compact_output_sha256=archive.sha(HERE/'camera-return-checkpoints.csv'),archive_sha256=archive.sha(Path(__file__)))
    (HERE/'camera-return-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print('FCEUX: landing7660/X942.0625, runningjump7663, fullspeed7687; insufficient alignment at7710')
if __name__=='__main__':main()
