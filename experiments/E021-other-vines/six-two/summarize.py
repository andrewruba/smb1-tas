#!/usr/bin/env python3
"""Verify existing 6-2 native trials and retain compact per-movie evidence."""
import csv, hashlib, itertools, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
LOCAL=ROOT/'local/experiments/E021'
FIELDS=['frame','world','level','mode','task','engine','state','x_page','x','x_sub','y','y_speed','speed','force','facing','camera_page','camera_x','climb_timer','destination','entrance','saved_pad','player_size','player_status']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def xpos(r):return int(r['x_page'])*256+int(r['x'])+int(r['x_sub'])/256

def main():
    records=[];checkpoints=[];runs=[]
    for family in ['contact','height','earlier','fall-a','fall-b','continue','repair','align-h07','align-h11','align-h12','brake']:
        d=LOCAL/f'six-two-{family}-001'
        if not (d/'run.json').exists():continue
        m=json.loads((d/'run.json').read_text());assert m['status']=='complete'
        assert (d/'complete.txt').read_text()=='ok\n'
        assert sha(d/'trace.csv')==m['trace_sha256'] and sha(d/'results.csv')==m['results_sha256']
        config=LOCAL/f'six-two-{family}.json';assert sha(config)==m['hashes']['config']
        c=json.loads(config.read_text())
        assert sha(Path(m['movie']))==m['hashes']['movie']
        with (d/'results.csv').open() as f:ends={r['id']:r for r in csv.DictReader(f)}
        assert ends['noop']['ram_hex']==ends['baseline']['ram_hex']
        assert sha(d/'candidates/noop.fm2')==m['hashes']['movie']
        if family.startswith('align-'):
            assert sha(d/'candidates'/f'{family}-p0.fm2')==m['hashes']['movie']
        seen=[]
        with (d/'trace.csv').open() as f:
            for ident,group in itertools.groupby(csv.DictReader(f),key=lambda r:r['id']):
                rs=list(group);seen.append(ident)
                assert [int(r['frame']) for r in rs]==list(range(m['branch_frame']+1,m['end_frame']+1))
                place=next((r for r in rs if r['world']=='5' and r['level']=='1' and r['state']=='3' and r['facing']=='0' and r['x_page']=='5' and r['x']=='154'),None)
                release_frame=int(place['frame']) if place else 42812 if family in ['fall-a','fall-b','continue'] else None
                land=next((r for r in rs if release_frame is not None and int(r['frame'])>release_frame and r['state']=='0' and r['engine']=='8' and r['world']=='5' and r['level']=='1' and xpos(r)>1423),None)
                auto=next((r for r in rs if r['engine']=='1'),None)
                ready=next((r for r in rs if all(r[k]==v for k,v in dict(world='5',level='2',mode='1',task='3',engine='8',area_type='1',destination='45',entrance='6').items())),None)
                rec=dict(family=family,id=ident,movie_sha256=m['hashes']['movie'] if ident=='baseline' else sha(d/'candidates'/f'{ident}.fm2'),placement_frame=place['frame'] if place else '',placement_y=place['y'] if place else '',landing_frame=land['frame'] if land else '',landing_x=xpos(land) if land else '',landing_y=land['y'] if land else '',autoclimb_frame=auto['frame'] if auto else '',first_6_3_ready=ready['frame'] if ready else '')
                for limit in [1470,1500,1550]:
                    hit=next((r for r in rs if r['engine']=='8' and r['world']=='5' and r['level']=='1' and xpos(r)>=limit),None)
                    rec['first_x'+str(limit)]=hit['frame'] if hit else ''
                rec.update(final_x=xpos(rs[-1]),final_y=rs[-1]['y'],final_world=rs[-1]['world'],final_level=rs[-1]['level'],final_engine=rs[-1]['engine'],terminal_ram_sha256=hashlib.sha256(bytes.fromhex(ends[ident]['ram_hex'])).hexdigest())
                records.append(rec)
                selected=[('first',rs[0]),('placement',place),('landing',land),('autoclimb',auto),('next_level',ready),('last',rs[-1])]
                for event,r in selected:
                    if r:checkpoints.append(dict(family=family,id=ident,event=event,**{k:r[k] for k in FIELDS}))
        assert seen==['baseline']+[t['id'] for t in c['trials']]
        runs.append(dict(family=family,manifest=m,config_path=str(config.relative_to(ROOT)),branch_ram_sha256=sha(d/'branch-ram.hex'),branch_screenshot_sha256=sha(d/'branch.png'),controls='Restored baseline and inherited noop match direct baseline.'))
    out=HERE/'evidence';out.mkdir(exist_ok=True)
    for path,data in [(HERE/'results.csv',records),(out/'checkpoints.csv',checkpoints)]:
        with path.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
    explicit=[r for r in records if r['id']!='baseline']
    summary=dict(status='native_screening',explicit_entries=len(explicit),distinct_explicit_movie_hashes=len({r['movie_sha256'] for r in explicit}),runs=runs,summarizer_sha256=sha(Path(__file__)),limitations='Original-start native prefixes and full savestate controls; selected effects require independent FCEUX verification. Early X thresholds do not establish next-level or full-run gain.')
    (out/'native-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ['explicit_entries','distinct_explicit_movie_hashes']}))
if __name__=='__main__':main()
