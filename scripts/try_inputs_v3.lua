-- Controller-only milestone screening. Complete live savestates, no RAM merging.
assert(emu and emu.nesl, 'Run with the pinned native nesl build')
local j=dofile(assert(os.getenv('SMB1_V3_JOB')))
local context_module=dofile(j.context_module)
local r=memory.readbyte
local count={episodes=0,control_replays=0,emulated_frames=0,comparison_frames=0,context_snapshots=0,context_events=0}
local function ram()
 local bytes={};for a=0,2047 do bytes[#bytes+1]=string.char(r(a))end
 return table.concat(bytes)
end
local function hex(bytes)
 return (bytes:gsub('.',function(b)return string.format('%02x',b:byte())end))
end
local function snapshot()
 local state=savestate.create();savestate.save(state)
 return {state=state,bytes=ram(),counter=emu.framecount()}
end
local function restore(point)
 savestate.load(point.state)
 assert(ram()==point.bytes and emu.framecount()==point.counter,'Checkpoint restore mismatch')
end
local function step(f,mask)
 count.emulated_frames=count.emulated_frames+1
 assert(count.emulated_frames<=j.limits.max_emulated_frames,'Aggregate frame budget exceeded')
 local row=j.inputs[f]or{0,0,0}
 if row[1]==1 then emu.softreset()elseif row[1]==2 then emu.poweron()end
 joypad.set(1,mask==nil and row[2]or mask);joypad.set(2,row[3]);emu.frameadvance()
end
local function masks(edits,parent)
 local result={};if parent then for f,mask in pairs(parent)do result[f]=mask end end
 for _,edit in ipairs(edits)do
  for f=edit.frame,edit.frame+edit.length-1 do result[f]=edit.mask end
 end
 return result
end
local function conditions(bytes,items)
 for _,p in ipairs(items)do local value=bytes:byte(p[1]+1)
  if value<p[2]or value>p[3]then return false end
 end
 return true
end
local function matches(event,f,before,after)
 return f>=event.start_frame and f<=event.end_frame and conditions(after,event.when)and conditions(before,event.previous)
end
local function failure(bytes)
 local engine=bytes:byte(0xe+1)
 return bytes:byte(0x770+1)==1 and bytes:byte(0x772+1)==3 and(engine==6 or engine==11)
end
local function traced(f)
 for _,window in ipairs(j.trace_windows)do if f>=window[1]and f<=window[2]then return true end end
 return false
end
local function watched(bytes)
 local values={};for _,watch in ipairs(j.watches)do values[#values+1]=bytes:byte(watch[2]+1)end
 return table.concat(values,',')
end
local watch_header={};for _,watch in ipairs(j.watches)do watch_header[#watch_header+1]=watch[1]end
watch_header=table.concat(watch_header,',')
local function output(name,header)
 local stream=assert(io.open(j.out..'/'..name,'w'));stream:write(header,'\n');return stream
end
local episodes=output('episodes.csv','episode_id,parent_episode,checkpoint_id,branch_frame,end_frame,first_failure_frame,first_failure_engine,history_branch_failure_frame,history_terminal_failure_frame,terminal_ram_hex,'..watch_header)
local events=output('milestones-raw.csv','episode_id,milestone_id,frame,ram_hex,'..watch_header)
local traces=output('trace.csv','episode_id,frame,ram_hex')
local families=output('families.csv','family_id,parent_episode,milestone_id,status,checkpoint_frame,children')
local context_rows=output('context.csv','episode_id,frame,command,p1,p2,ram_hex')
local context_events=output('context-events.csv','episode_id,event_kind,event_id,frame,start_frame,end_frame,history_first_failure_frame,failure_phase')
local context_selected={}
for _,id in ipairs(j.event_context.milestones)do context_selected[id]=true end
local needed={}
for _,family in ipairs(j.continuations)do
 needed[family.from_trial]=needed[family.from_trial]or{}
 needed[family.from_trial][family.at_milestone]=true
end

emu.loadrom(j.rom)
local prefix_failure=nil
for f=1,j.branch_frame do
 step(f)
 if not prefix_failure and failure(ram())then prefix_failure=f end
end
local initial=snapshot();initial.history_failure=prefix_failure

local function evaluate(id,parent,checkpoint,point,first,last,overrides,keep_frames,direct)
 count.episodes=count.episodes+1
 assert(count.episodes<=j.limits.max_episodes,'Logical episode budget exceeded')
 if not direct then restore(point)end
 assert(ram()==point.bytes and emu.framecount()==point.counter)
 local result={events={},checkpoints={},frames={},overrides=overrides,first=first,last=last,
  failure_frame='',failure_engine='',counter=point.counter}
 local previous=ram()
 local history_failure=point.history_failure
 local context=context_module.new(first,last,j.event_context.before_frames,j.event_context.after_frames,
  function(f,bytes)
   count.context_snapshots=count.context_snapshots+1
   assert(count.context_snapshots<=j.bounds.max_context_snapshots and count.context_snapshots<=j.event_context.max_snapshots,'Context snapshot budget exceeded')
  end)
 context.advance(first,previous)
 for _,event in ipairs(j.milestones)do
  if event.start_frame<=first+1 and event.end_frame>first and #event.previous==0 then
   assert(not conditions(previous,event.when),
    'Milestone already true at episode branch; delay or edge-qualify '..event.id)
  end
 end
 if traced(first)then traces:write(id,',',first,',',hex(previous),'\n')end
 for f=first+1,last do
  step(f,overrides[f])
  assert(emu.framecount()==point.counter+f-first,'Frame counter did not advance by one')
  local bytes=ram()
  context.advance(f,bytes)
  if not history_failure and failure(bytes)then history_failure=f end
  if keep_frames then result.frames[f]=bytes end
  if traced(f)then traces:write(id,',',f,',',hex(bytes),'\n')end
  if result.failure_frame==''and failure(bytes)then
   result.failure_frame=f;result.failure_engine=bytes:byte(0xe+1)
   if j.event_context.first_failure then context.trigger('first_failure','first_failure',f,history_failure)end
  end
  for _,event in ipairs(j.milestones)do
   if not result.events[event.id]and matches(event,f,previous,bytes)then
    result.events[event.id]={frame=f,bytes=bytes}
    if context_selected[event.id]then context.trigger('milestone',event.id,f,history_failure)end
    events:write(id,',',event.id,',',f,',',hex(bytes),',',watched(bytes),'\n')
    if needed[id]and needed[id][event.id]then
     local saved=snapshot();saved.frame=f;saved.history_failure=history_failure;result.checkpoints[event.id]=saved
    end
   end
  end
  previous=bytes
 end
 result.bytes=previous;result.counter=emu.framecount();result.history_failure=history_failure
 result.context=context
 local ordered={};for f,_ in pairs(context.frames)do ordered[#ordered+1]=f end;table.sort(ordered)
 for _,f in ipairs(ordered)do
  local input=j.inputs[f]or{0,0,0}
  local p1=overrides[f];if p1==nil then p1=input[2]end
  context_rows:write(id,',',f,',',input[1],',',p1,',',input[3],',',hex(context.frames[f]),'\n')
 end
 for _,event in ipairs(context.events)do
  count.context_events=count.context_events+1
  context_events:write(id,',',table.concat(event,','),'\n')
 end
 context_rows:flush();context_events:flush()
 episodes:write(table.concat({id,parent,checkpoint,first,last,result.failure_frame,result.failure_engine,point.history_failure or '',history_failure or '',hex(result.bytes),watched(result.bytes)},','),'\n')
 episodes:flush();events:flush();traces:flush()
 return result
end

-- Independent replay uses the original branch and complete composed inputs,
-- rather than starting from the child checkpoint under test.
local function replay_check(result,point)
 count.control_replays=count.control_replays+1
 assert(count.control_replays<=j.bounds.max_control_replays,'Replay control budget exceeded')
 restore(initial)
 local found,previous={},ram()
 local failure_frame,failure_engine='',''
 local history_failure=initial.history_failure
 if result.first==j.branch_frame then
  assert(previous==point.bytes and emu.framecount()==point.counter)
 end
 for f=j.branch_frame+1,result.last do
  step(f,result.overrides[f])
  local bytes=ram()
  if not history_failure and failure(bytes)then history_failure=f end
  assert(emu.framecount()==initial.counter+f-j.branch_frame,'Replay frame counter mismatch')
  if f==result.first then
   assert(bytes==point.bytes and emu.framecount()==point.counter,'Composed prefix did not reproduce checkpoint')
   assert(history_failure==point.history_failure,'Checkpoint history mismatch')
  end
  if f>result.first then
   assert(bytes==result.frames[f],'Independent replay RAM mismatch at '..f)
   count.comparison_frames=count.comparison_frames+1
   if failure_frame==''and failure(bytes)then failure_frame=f;failure_engine=bytes:byte(0xe+1)end
   for _,event in ipairs(j.milestones)do
    if not found[event.id]and matches(event,f,previous,bytes)then
     local expected=result.events[event.id]
     assert(expected and expected.frame==f and expected.bytes==bytes,'Independent replay event mismatch')
     found[event.id]=true
    end
   end
  end
  previous=bytes
 end
 for id,_ in pairs(result.events)do assert(found[id],'Independent replay missing event')end
 assert(previous==result.bytes and emu.framecount()==result.counter,'Independent replay terminal mismatch')
 assert(history_failure==result.history_failure,'Independent failure history mismatch')
 assert(failure_frame==result.failure_frame and failure_engine==result.failure_engine,'Independent failure signal mismatch')
end

local roots={}
roots.baseline=evaluate('baseline','','',initial,j.branch_frame,j.end_frame,{},true,true)
for _,trial in ipairs(j.trials)do
 roots[trial.id]=evaluate(trial.id,'baseline','',initial,j.branch_frame,j.end_frame,masks(trial.edits),false,false)
end
for _,family in ipairs(j.continuations)do
 local parent=assert(roots[family.from_trial])
 local point=parent.checkpoints[family.at_milestone]
 if not point then
  families:write(family.id,',',family.from_trial,',',family.at_milestone,',skipped,,0\n')
 else
  families:write(family.id,',',family.from_trial,',',family.at_milestone,',hit,',point.frame,',',#family.trials,'\n')
  for _,trial in ipairs(family.trials)do
   local changes=masks(trial.edits,parent.overrides)
   local child=evaluate(trial.episode_id,family.from_trial,family.at_milestone,point,point.frame,family.end_frame,changes,true,false)
   replay_check(child,point)
  end
 end
 families:flush()
end
replay_check(roots.baseline,initial)
assert(count.episodes<=j.bounds.max_episodes and count.control_replays<=j.bounds.max_control_replays)
assert(count.emulated_frames<=j.bounds.max_emulated_frames)
episodes:close();events:close();traces:close();families:close();context_rows:close();context_events:close()
local complete=output('complete.txt','status=ok')
for _,key in ipairs({'episodes','control_replays','emulated_frames','comparison_frames','context_snapshots','context_events'})do
 complete:write(key,'=',count[key],'\n')
end
complete:close()
print('V3 complete: '..count.episodes..' logical episodes, '..count.control_replays..' controls, '..count.emulated_frames..' updates')
