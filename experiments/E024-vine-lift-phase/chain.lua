-- E024 finite phase/return recurrence. Gameplay changes are joypad inputs only.
assert(emu and emu.nesl)
local j = dofile(assert(os.getenv('SMB1_E024_CHAIN_JOB')))
local r = memory.readbyte
local function ram()
 local t={}; for n=0,2047 do t[#t+1]=string.char(r(n)) end; return table.concat(t)
end
local function hex(s) return (s:gsub('.',function(c)return string.format('%02x',c:byte())end)) end
local function write(name,s)
 local f=assert(io.open(j.out..'/'..name,'w'));f:write(s);f:close()
end
local function json(v)
 local t=type(v)
 if t=='number' or t=='boolean' then return tostring(v) end
 if t=='string' then return '"'..v:gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n','\\n')..'"' end
 assert(t=='table')
 local a={}
 if #v>0 then for _,x in ipairs(v) do a[#a+1]=json(x) end;return '['..table.concat(a,',')..']' end
 for k,x in pairs(v) do a[#a+1]=json(k)..':'..json(x) end
 table.sort(a);return '{'..table.concat(a,',')..'}'
end
local function xi() return r(0x6d)*256+r(0x86) end
local function camera() return r(0x71a)*256+r(0x71c) end
local function area()
 return r(0x75f)==j.world and r(0x75c)==j.level and r(0x74e)==j.area_type
  and r(0x770)==1 and r(0x772)==3 and r(0xe)==8
end
local function same() return area() and r(0xb5)==1 end
local function normal()
 return same() and r(0x1d)==3 and r(0x33)==1 and xi()==1017
  and r(0xce)>=32 and r(0x6ff)>=1 and r(0x6ff)<=3
end
local function fields()
 return {x=xi(),xsub=r(0x400),y=r(0xce),y_high=r(0xb5),state=r(0x1d),facing=r(0x33),
  camera=camera(),scroll=r(0x6ff),timer=r(0x789),lift_y=r(0xd2),lift_dummy=r(0x41a),
  player_left=r(0x4ac),lift_right=r(0x4be),lift_collision=r(0x3a5)}
end
local function step(frame,mask)
 local row=assert(j.inputs[frame]);if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,mask==nil and row[2] or mask);joypad.set(2,row[3]);emu.frameadvance()
end
local function node(path)
 local s=savestate.create();savestate.save(s)
 return {state=s,ram=ram(),counter=emu.framecount(),path=path,frame=j.branch+#path,info=fields()}
end
local function restore(n)
 savestate.load(n.state);assert(emu.framecount()==n.counter and ram()==n.ram,'Full-state restore check failed')
end
local function stable(n)
 return normal() and camera()==n.info.camera and r(0xce)==n.info.y and r(0x6ff)==n.info.scroll
  and r(0x400)==n.info.xsub
end
local function lift_landing()
 return same() and r(0x12)~=0 and r(0x19)==39 and r(0xb9)==1
  and r(0x3a5)==3 and r(0x1d)==0 and r(0xce)==r(0xd2)-32
end
local artifacts={}
local function artifact(stem,n,kind,round)
 write(stem..'.path.hex',hex(n.path)..'\n');write(stem..'.ram.hex',hex(n.ram)..'\n')
 local a={stem=stem,frame=n.frame,kind=kind,round=round}
 for k,v in pairs(n.info) do a[k]=v end
 artifacts[#artifacts+1]=a
 return a
end
local function csv(f,values)
 local a={};for i,v in ipairs(values) do a[i]=tostring(v) end;f:write(table.concat(a,','),'\n')
end
local function landing_rank(target,a,b)
 local da,db=math.abs(a.info.y-target),math.abs(b.info.y-target)
 if da~=db then return da<db end
 if a.frame~=b.frame then return a.frame<b.frame end
 return a.wait<b.wait
end
local function return_rank(a,b)
 if a.info.scroll~=b.info.scroll then return a.info.scroll<b.info.scroll end
 if a.frame~=b.frame then return a.frame<b.frame end
 local da,db=math.abs(a.info.y-48),math.abs(b.info.y-48)
 if da~=db then return da<db end
 if a.wait~=b.wait then return a.wait<b.wait end
 if a.path~=b.path then return a.path<b.path end
 return a.id<b.id
end

emu.loadrom(j.rom)
for frame=1,j.branch do step(frame) end
assert(normal() and r(0xce)==j.branch_y and camera()==j.branch_camera and r(0x6ff)==j.branch_scroll
 and r(0x789)==j.branch_timer,'Pinned initial state mismatch')
local initial=node('');write('branch-ram.hex',hex(initial.ram)..'\n')
for frame=j.branch+1,j.last do step(frame) end
local baseline=ram();local baseline_counter=emu.framecount();write('baseline-ram.hex',hex(baseline)..'\n')
restore(initial)
local waits=assert(io.open(j.out..'/waits.csv','w'))
waits:write('round,wait,branch_frame,start_camera,start_y,start_scroll,wait_valid,placement_frame,placement_x,placement_y,placement_camera,placement_scroll,placement_facing,correction_frame,correction_x,correction_y,correction_camera,camera_delta,landing_frame,landing_y,lift_y,lift_dummy,player_left,lift_right,end_frame,end_x,end_y,end_state,end_camera,reason\n')
local returns=assert(io.open(j.out..'/returns.raw.csv','w'))
returns:write('round,landing_stem,target,wait,branch_frame,lead,hold,duration,horizontal,id,goal,first_contact_frame,end_frame,x,y,y_high,state,facing,camera,scroll,climb_timer,reason,input_hex,ram_hex\n')
local result={rounds={},artifacts=artifacts,wait_entries=0,return_entries=0,rounds_completed=0,
 automatic_controls=2,restoration_control_passed=false,stop_reason='round_limit'}
local current=initial;local final=current
for round=1,j.rounds do
 restore(current);assert(normal())
 local report={round=round,branch_frame=current.frame,start=current.info,wait_entries=0,
  positive_corrections=0,valid_waits=0,valid_landing_entries=0,selected_landings={},return_entries=0,return_goals=0}
 result.rounds[#result.rounds+1]=report
 local landings={};local fallback=nil
 for wait=j.wait_min,j.wait_max do
  restore(current)
  local path=current.path;local valid=true;local reason='wait_drift'
  for k=1,wait do
   step(j.branch+#path+1,j.neutral);path=path..string.char(j.neutral)
   if not stable(current) then valid=false;break end
  end
  local p={frame=-1,x=-1,y=-1,camera=-1,scroll=-1,facing=-1}
  local c={frame=-1,x=-1,y=-1,camera=-1};local delta=0;local landing=nil
  if valid then
   report.valid_waits=report.valid_waits+1
   step(j.branch+#path+1,j.lr);path=path..string.char(j.lr)
   p=fields();p.frame=j.branch+#path
   if same() and r(0x6d)>8 then
    reason='no_landing'
    for k=1,j.landing_horizon do
     step(j.branch+#path+1,j.neutral);path=path..string.char(j.neutral)
     if k==1 then
      c=fields();c.frame=j.branch+#path;delta=c.camera-p.camera
      if not same() or c.x<c.camera or c.x>c.camera+2 or delta<=0 then reason='bad_correction';break end
      report.positive_corrections=report.positive_corrections+1
     end
     if not same() then reason='area_or_height_exit';break end
     if lift_landing() then
      if r(0xce)>=32 and r(0xce)<=176 then
       landing=node(path);landing.wait=wait;landing.placement=p;landing.correction=c;landing.delta=delta
       landings[#landings+1]=landing;reason='landing'
      else reason='landing_outside_height_bounds' end
      break
     end
    end
   else reason='no_large_placement' end
  end
  local endinfo=fields();local endframe=j.branch+#path
  if wait==j.wait_min then fallback=node(path);fallback.reason=reason end
  csv(waits,{round,wait,current.frame,current.info.camera,current.info.y,current.info.scroll,valid and 1 or 0,
   p.frame,p.x,p.y,p.camera,p.scroll,p.facing,c.frame,c.x,c.y,c.camera,delta,
   landing and landing.frame or -1,landing and landing.info.y or -1,
   endinfo.lift_y,endinfo.lift_dummy,endinfo.player_left,endinfo.lift_right,
   endframe,endinfo.x,endinfo.y,endinfo.state,endinfo.camera,reason})
  report.wait_entries=report.wait_entries+1;result.wait_entries=result.wait_entries+1
 end
 waits:flush();report.valid_landing_entries=#landings
 if #landings==0 then
  result.stop_reason='no_valid_lift_landing';report.stop_reason=result.stop_reason
  final=fallback;report.failure_selection='first wait trial bounded endpoint';break
 end
 local selected={};local used={}
 for _,target in ipairs(j.targets) do
  table.sort(landings,function(a,b)return landing_rank(target,a,b)end)
  local chosen=nil;for _,n in ipairs(landings) do if not used[n.wait] then chosen=n;break end end
  if chosen then
   used[chosen.wait]=true;chosen.target=target
   chosen.stem=string.format('round-%02d-landing-%03d',round,target)
   local a=artifact(chosen.stem,chosen,'landing',round)
   a.wait=chosen.wait;a.target=target;a.placement=chosen.placement;a.correction=chosen.correction;a.camera_delta=chosen.delta
   report.selected_landings[#report.selected_landings+1]=a;selected[#selected+1]=chosen
  end
 end
 local goals={}
 for _,landing in ipairs(selected) do
  for _,lead in ipairs(j.leads) do for _,hold in ipairs(j.holds) do for _,duration in ipairs(j.holds) do for _,horizontal in ipairs(j.horizontals) do
   restore(landing)
   local path=landing.path;local suffix='';local goal=nil;local contact=-1;local reason='horizon'
   local id=string.format('l%02d-a%02d-r%02d-%s',lead,hold,duration,horizontal==128 and 'r' or 'rb')
   for offset=1,j.return_horizon do
    local mask=offset<=lead+duration and horizontal or 0
    if offset>lead and offset<=lead+hold then mask=mask+1 end
    step(j.branch+#path+1,mask);path=path..string.char(mask);suffix=suffix..string.char(mask)
    if not area() then reason='area_exit';break end
    if r(0x6d)>8 then reason='unexpected_large_placement';break end
    if normal() then
     contact=j.branch+#path;local candidate=node(path);local confirmed=true
     for k=1,j.confirmation_frames do
      step(j.branch+#path+1,0);path=path..string.char(0);suffix=suffix..string.char(0)
      if not stable(candidate) then confirmed=false;break end
     end
     if confirmed and r(0x789)==0 then
      goal=node(path);goal.wait=landing.wait;goal.id=id;goal.target=landing.target;goal.landing_stem=landing.stem
      goal.contact_frame=contact;goal.lead=lead;goal.hold=hold;goal.duration=duration;goal.horizontal=horizontal
      goals[#goals+1]=goal;reason='confirmed_normal'
     else reason='contact_not_stable' end
     break
    end
   end
   local info=fields()
   csv(returns,{round,landing.stem,landing.target,landing.wait,landing.frame,lead,hold,duration,horizontal,id,
    goal and 1 or 0,contact,j.branch+#path,info.x,info.y,info.y_high,info.state,info.facing,info.camera,info.scroll,
    info.timer,reason,hex(suffix),hex(ram())})
   report.return_entries=report.return_entries+1;result.return_entries=result.return_entries+1
  end end end end
 end
 returns:flush();report.return_goals=#goals
 if #goals==0 then
  table.sort(landings,function(a,b)return landing_rank(80,a,b)end)
  final=landings[1];report.failure_selection='first lift landing closest to Y80'
  report.stop_reason='no_confirmed_normal_return';result.stop_reason=report.stop_reason;break
 end
 table.sort(goals,return_rank);current=goals[1];final=current
 local chosen=artifact(string.format('round-%02d-normal',round),current,'normal',round)
 chosen.wait=current.wait;chosen.target=current.target;chosen.landing_stem=current.landing_stem
 chosen.id=current.id;chosen.contact_frame=current.contact_frame;chosen.lead=current.lead
 chosen.hold=current.hold;chosen.duration=current.duration;chosen.horizontal=current.horizontal
 report.chosen=chosen;result.rounds_completed=result.rounds_completed+1
 print('Round',round,'camera',current.info.camera,'frame',current.frame,'wait',current.wait,'return',current.id)
 landings=nil;selected=nil;goals=nil;collectgarbage('collect')
end
waits:close();returns:close()
artifact('candidate',final,'final',#result.rounds)
result.final_frame=final.frame;result.final_camera=final.info.camera;result.final_state=final.info
restore(initial)
for frame=j.branch+1,j.last do step(frame) end
assert(ram()==baseline and emu.framecount()==baseline_counter,'Baseline replay/restoration mismatch')
result.restoration_control_passed=true
write('rounds.json',json(result)..'\n');write('complete.txt','ok\n')
print('Complete',result.rounds_completed,result.wait_entries,result.return_entries,result.stop_reason,result.final_camera)
