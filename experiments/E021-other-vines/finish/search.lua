-- Bounded ordinary-controller route repair with full emulator savestates.
assert(emu and emu.nesl)
local j=dofile(assert(os.getenv('SMB1_E021_FINISH_JOB')));local r=memory.readbyte
local function ram()local a={};for n=0,2047 do a[#a+1]=string.char(r(n)) end;return table.concat(a) end
local function px()return r(0x6d)*256+r(0x86)+r(0x400)/256 end
local function step(f,m)local a=j.inputs[f] or {0,0,0};if a[1]==1 then emu.softreset() elseif a[1]==2 then emu.poweron() end;joypad.set(1,m==nil and a[2] or m);joypad.set(2,a[3]);emu.frameadvance() end
local function snapshot()local s=savestate.create();savestate.save(s);return s end
local function ready()return r(0x75f)==j.world and r(0x75c)==j.level+1 and r(0x770)==1 and r(0x772)==3 and r(0xe)==8 end
emu.loadrom(j.rom);for f=1,j.branch do step(f) end
assert(r(0x75f)==j.world and r(0x75c)==j.level and r(0xe)==8)
local initial=snapshot();local ir=ram();local counter=emu.framecount()
for f=j.branch+1,j.last do step(f) end;local baseline=ram();local baseline_x=px()
savestate.load(initial);assert(ram()==ir and emu.framecount()==counter)
local nodes={{state=initial,path='',x=px(),score=px()}};local expanded=0;local goal=nil;local completed_layer=0
local log=assert(io.open(j.out..'/layers.csv','w'));log:write('layer,frame,expanded,unique,retained,best_x\n')
for layer=1,j.layers do
 local candidates,seen,goals={},{},{}
 for _,parent in ipairs(nodes) do
  for _,mask in ipairs(j.actions) do
   savestate.load(parent.state);local path=parent.path;local dead=false;local reached=false
   for k=1,j.chunk do
    local f=j.branch+(layer-1)*j.chunk+k;step(f,mask);path=path..string.char(mask)
    if r(0x75f)==j.world and r(0x75c)==j.level and (r(0xe)==4 or r(0xe)==5) then
     goals[#goals+1]={state=snapshot(),path=path,x=px(),frame=f};reached=true;break
    end
    local gy=r(0xce)+(r(0xb5)-1)*256
    if r(0x770)~=1 or r(0x75f)~=j.world or r(0x75c)~=j.level or r(0xe)==11 or r(0xe)==6 or gy>208 then dead=true;break end
   end
   expanded=expanded+1
   if not dead and not reached and r(0xe)==8 then
    local key=ram()
    if not seen[key] then
     seen[key]=true;local vx=r(0x57);if vx>=128 then vx=vx-256 end
     local gy=r(0xce)+(r(0xb5)-1)*256
     candidates[#candidates+1]={state=snapshot(),path=path,x=px(),score=px()+vx/8-math.max(0,gy-176)*2,bucket=table.concat({r(0x1d),math.floor(gy/8),math.floor(r(0x9f)/2),r(0x754),mask%2},':')}
    end
   end
  end
 end
 completed_layer=layer
 if #goals>0 then table.sort(goals,function(a,b)if a.frame~=b.frame then return a.frame<b.frame end;return a.path<b.path end);goal=goals[1];break end
 table.sort(candidates,function(a,b)if a.score~=b.score then return a.score>b.score end;return a.path<b.path end)
 nodes={};local bins={}
 for _,n in ipairs(candidates) do local k=bins[n.bucket] or 0;if k<j.per_bucket and #nodes<j.width then nodes[#nodes+1]=n;bins[n.bucket]=k+1 end end
 if #nodes==0 then break end
 log:write(layer,',',j.branch+layer*j.chunk,',',expanded,',',#candidates,',',#nodes,',',nodes[1].x,'\n');log:flush()
 candidates=nil;seen=nil;collectgarbage('collect')
end
log:close()
local result={expanded=expanded,layer=completed_layer,baseline_x=baseline_x,ending_frame=-1,ready_frame=-1,last_frame=j.branch,best_x=-1}
local path=nil
if goal then
 result.ending_frame=goal.frame;result.best_x=goal.x;path=goal.path;savestate.load(goal.state)
 result.last_frame=goal.frame
 for f=goal.frame+1,goal.frame+j.neutral_tail do step(f,0);path=path..string.char(0);result.last_frame=f;if ready() then result.ready_frame=f;break end end
elseif #nodes>0 then table.sort(nodes,function(a,b)return a.x>b.x end);path=nodes[1].path;result.best_x=nodes[1].x;result.last_frame=j.branch+#path end
if path then local out=assert(io.open(j.out..'/path.txt','w'));for i=1,#path do out:write(path:byte(i),' ') end;out:write('\n');out:close() end
savestate.load(initial);assert(ram()==ir and emu.framecount()==counter);for f=j.branch+1,j.last do step(f) end;assert(ram()==baseline,'Baseline restoration mismatch')
local out=assert(io.open(j.out..'/result.json','w'));out:write('{');local first=true;for _,key in ipairs({'expanded','layer','baseline_x','ending_frame','ready_frame','last_frame','best_x'}) do if not first then out:write(',') end;first=false;out:write('"',key,'":',result[key]) end;out:write('}\n');out:close()
local done=assert(io.open(j.out..'/complete.txt','w'));done:write('ok\n');done:close();print('Complete',expanded,result.ending_frame,result.ready_frame,result.best_x)
