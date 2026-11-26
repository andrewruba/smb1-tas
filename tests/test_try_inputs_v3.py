"""V3 bounded diagnostic contract; synthetic rows, no game replay."""
import copy
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('harness_v3', ROOT/'scripts/try_inputs_v3.py')
h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)


class ContextTests(unittest.TestCase):
    def config(self):
        return dict(schema_version=3, branch_frame=3, end_frame=10,
            trials=[dict(id='route', edits=[dict(frame=4,length=3,buttons='RLDU..BA')])],
            milestones=[dict(id='contact',kind='diagnostic',start_frame=5,end_frame=10,
                when={'0xe':8},previous={'0x1d':1})], references={}, continuations=[],
            limits=dict(max_episodes=2,max_emulated_frames=24),
            event_context=dict(before_frames=2,after_frames=2,first_failure=True,
                milestones=['contact'],max_snapshots=16))

    def inputs(self):
        return [[0, 128, 48] for _ in range(20)]

    def test_conservative_snapshot_bound_preserves_frame_budget(self):
        config = self.config(); original = copy.deepcopy(config)
        job = h.validate_config(config,self.inputs())
        self.assertEqual(job['bounds'], dict(max_episodes=2,max_control_replays=1,
            max_emulated_frames=24,max_context_snapshots=16))
        self.assertEqual(config, original)
        # Include a possible child whose earliest checkpoint is5, not latest10.
        config['continuations']=[dict(id='tail',from_trial='route',at_milestone='contact',
            end_frame=14,trials=[dict(id='noop',edits=[])])]
        config['limits']=dict(max_episodes=3,max_emulated_frames=44)
        config['event_context']['max_snapshots']=26
        self.assertEqual(h.validate_config(config,self.inputs())['bounds']['max_context_snapshots'],26)

    def test_serialized_job_supports_nested_boolean_options(self):
        job=h.validate_config(self.config(),self.inputs())
        text=h.lua_value(job)
        self.assertIn('=true',text)
        job['event_context']['first_failure']=False
        text=h.lua_value(job)
        self.assertIn('=false',text)
        self.assertEqual(h.lua_value([True,False,0,1]),'{true,false,0,1}')
        with self.assertRaises(ValueError):h.lua_value(None)

    def test_invalid_context_contracts(self):
        cases = [('before_frames',True),('before_frames',121),('after_frames',-1),
            ('first_failure',1),('milestones',['unknown']),('milestones',['contact','contact']),
            ('milestones',{}),('max_snapshots',15),('max_snapshots',100001)]
        for key,value in cases:
            config=self.config();config['event_context'][key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):
                h.validate_config(config,self.inputs())
        config=self.config();config['event_context'].update(first_failure=False,milestones=[])
        with self.assertRaises(ValueError):h.validate_config(config,self.inputs())
        config=self.config();config['schema_version']=2
        with self.assertRaises(ValueError):h.validate_config(config,self.inputs())

    def fixture(self):
        config=self.config();job=h.validate_config(config,self.inputs())
        data=bytearray(2048);data[0xe]=8;data[0x770]=1;data[0x772]=3
        ram=bytes(data).hex()
        failure=bytearray(data);failure[0xe]=11;failure[0x1d]=1;failure=bytes(failure).hex()
        episode=dict(episode_id='baseline',parent_episode='',checkpoint_id='',branch_frame='3',end_frame='10',
            first_failure_frame='9',first_failure_engine='11',history_branch_failure_frame='',
            history_terminal_failure_frame='9',terminal_ram_hex=ram)
        events=[dict(episode_id='baseline',milestone_id='contact',frame='10',ram_hex=ram)]
        links=[dict(episode_id='baseline',event_kind=kind,event_id=eid,frame=str(f),
            start_frame=str(f-2),end_frame='10',history_first_failure_frame='9',failure_phase=phase)
            for kind,eid,f,phase in [('first_failure','first_failure',9,'at_first_observed_failure'),
                ('milestone','contact',10,'after_first_observed_failure')]]
        rows=[dict(episode_id='baseline',frame=str(f),command='0',p1='128',p2='48',ram_hex=failure if f==9 else ram)
            for f in range(7,11)]
        return [job,self.inputs(),[episode],events,rows,links,{'baseline':{}},
                dict(context_snapshots=4,context_events=2)]

    def test_overlap_terminal_and_missed_milestone(self):
        fixture=self.fixture()
        self.assertEqual(set(h.validate_context(*fixture)),{('baseline',f) for f in range(7,11)})
        fixture[3]=[];fixture[5]=fixture[5][:1];fixture[-1]['context_events']=1
        self.assertEqual(len(h.validate_context(*fixture)),4)
        fixture[2][0].update(first_failure_frame='',history_terminal_failure_frame='')
        fixture[4]=[];fixture[5]=[];fixture[-1]=dict(context_snapshots=0,context_events=0)
        self.assertEqual(h.validate_context(*fixture),{})

    def test_incomplete_corrupt_duplicate_or_wrong_input_rows_fail(self):
        for change in ('missing','extra','duplicate','ram','input','event','history','count','failure_engine','predicate','previous','watch'):
            f=self.fixture()
            if change=='missing':f[4].pop()
            elif change=='extra':f[4].append(dict(f[4][0],frame='6'))
            elif change=='duplicate':f[4].append(f[4][0])
            elif change=='ram':f[4][-1]['ram_hex']='ff'*2048
            elif change=='input':f[4][0]['p2']='0'
            elif change=='event':f[5].pop()
            elif change=='history':f[5][-1].update(history_first_failure_frame='8')
            elif change=='count':f[-1]['context_snapshots']=5
            elif change=='failure_engine':f[2][0]['first_failure_engine']='6'
            elif change=='predicate':f[0]['milestones'][0]['when']=[[14,7,7]]
            elif change=='previous':f[0]['milestones'][0]['previous']=[[29,2,2]]
            else:f[3][0]['engine']='7'
            with self.subTest(change=change),self.assertRaises(ValueError):h.validate_context(*f)

    def test_opposite_masks_and_parent_input_inheritance(self):
        config=self.config()
        config['continuations']=[dict(id='tail',from_trial='route',at_milestone='contact',
            end_frame=15,trials=[dict(id='child',edits=[dict(frame=11,length=2,buttons='RLDU....')])])]
        masks=h.episode_overrides(config)
        self.assertEqual(masks['route'][4],243)
        self.assertEqual(masks['route--tail--child'][4],243)
        self.assertEqual(masks['route--tail--child'][11],240)
        self.assertNotIn(11,masks['route'])

    def test_inherited_failure_is_distinct_from_episode_local_signal(self):
        f=self.fixture();episode=f[2][0]
        episode.update(history_branch_failure_frame='2',history_terminal_failure_frame='2')
        for link in f[5]:link.update(history_first_failure_frame='2',failure_phase='after_first_observed_failure')
        self.assertEqual(len(h.validate_context(*f)),4)
        f[5][0].update(history_first_failure_frame='9',failure_phase='at_first_observed_failure')
        with self.assertRaises(ValueError):h.validate_context(*f)

    def test_reported_episode_boundaries_and_checkpoint_are_not_trusted(self):
        config=self.config()
        config['continuations']=[dict(id='tail',from_trial='route',at_milestone='contact',
            end_frame=14,trials=[dict(id='child',edits=[])])]
        config['limits']=dict(max_episodes=3,max_emulated_frames=44)
        config['event_context']['max_snapshots']=26
        job=h.validate_config(config,self.inputs())
        episodes=[dict(episode_id=e,parent_episode=p,checkpoint_id=c,branch_frame=str(b),end_frame=str(l))
            for e,p,c,b,l in [('baseline','','',3,10),('route','baseline','',3,10),
                ('route--tail--child','route','contact',5,14)]]
        events=[dict(episode_id='route',milestone_id='contact',frame='5')]
        families=[dict(family_id='tail',parent_episode='route',milestone_id='contact',
            status='hit',checkpoint_frame='5',children='1')]
        h.validate_episode_schedule(job,episodes,events,families)
        for key,value in [('branch_frame','6'),('end_frame','13'),('parent_episode','baseline')]:
            wrong=copy.deepcopy(episodes);wrong[-1][key]=value
            with self.assertRaises(ValueError):h.validate_episode_schedule(job,wrong,events,families)
        wrong=copy.deepcopy(families);wrong[0].update(status='skipped',checkpoint_frame='',children='0')
        with self.assertRaises(ValueError):h.validate_episode_schedule(job,episodes[:2],events,wrong)
        h.validate_episode_schedule(job,episodes[:2],[],wrong)

    def test_exact_runtime_update_counts_include_controls_but_no_capture_cost(self):
        job=h.validate_config(self.config(),self.inputs())
        counters=dict(emulated_frames=24,comparison_frames=7)
        h.validate_update_counts(job,[],counters)
        for key in counters:
            wrong=dict(counters);wrong[key]-=1
            with self.assertRaises(ValueError):h.validate_update_counts(job,[],wrong)
        job['bounds']['max_emulated_frames']=44
        child=dict(checkpoint_id='contact',branch_frame='5',end_frame='14')
        h.validate_update_counts(job,[child],dict(emulated_frames=44,comparison_frames=16))

    def test_checkpoint_inherits_only_failure_already_observed(self):
        f=self.fixture()
        child=dict(f[2][0],episode_id='baseline--tail--child',parent_episode='baseline',
            checkpoint_id='contact',branch_frame='8',end_frame='10',first_failure_frame='',
            history_branch_failure_frame='',history_terminal_failure_frame='')
        f[2].append(child);f[6][child['episode_id']]={}
        # Parent first fails9, after this child's checkpoint8.
        h.validate_context(*f)
        child.update(history_branch_failure_frame='9',history_terminal_failure_frame='9')
        with self.assertRaises(ValueError):h.validate_context(*f)
        # A checkpoint at9 must copy the observed signal even if its child never
        # has an episode-local signal (e.g. a changed recovery input).
        child['branch_frame']='9'
        h.validate_context(*f)
        child.update(history_branch_failure_frame='',history_terminal_failure_frame='')
        with self.assertRaises(ValueError):h.validate_context(*f)

    @unittest.skipUnless((ROOT/'external/nesl/build/nesl').is_file(), 'local Lua host unavailable')
    def test_lua_ring_union_clipping_and_terminal_trigger_without_emulation(self):
        # The native executable hosts Lua only; no ROM or emulator methods called.
        script='''local m=dofile(arg_path)
assert(options.enabled==true and options.disabled==false)
local n=0
local c=m.new(3,10,2,2,function()n=n+1 end)
for f=3,10 do
 c.advance(f,string.rep(string.char(f),2048))
 if f==4 then c.trigger('milestone','early',f,nil) end
 if f==9 then c.trigger('first_failure','first_failure',f,9) end
 if f==10 then c.trigger('milestone','terminal',f,9) end
end
assert(n==8 and #c.events==3)
assert(c.events[1][4]==3 and c.events[1][5]==6)
assert(c.events[3][4]==8 and c.events[3][5]==10)
assert(c.frames[10]:byte()==10)
local empty=m.new(3,10,0,0,function()error('missed event stored rows')end)
for f=3,10 do empty.advance(f,'x')end
assert(next(empty.frames)==nil)
local exact=m.new(0,1,0,0,function()end)
exact.advance(0,'a');exact.advance(1,'b');exact.trigger('milestone','last',1,nil)
assert(exact.frames[1]=='b' and exact.frames[0]==nil)
print('synthetic context tests passed; zero emulator updates')
'''
        import json
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.lua'
            path.write_text('local arg_path='+json.dumps(str(ROOT/'scripts/event_context_v3.lua'))+'\nlocal options='+h.lua_value(dict(enabled=True,disabled=False))+'\n'+script)
            result=subprocess.run([str(ROOT/'external/nesl/build/nesl'),str(path)],capture_output=True,text=True,timeout=10)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            self.assertIn('zero emulator updates',result.stdout)


if __name__=='__main__':unittest.main()
