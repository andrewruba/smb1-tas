-- E015-specific heuristic input beam. No RAM writes; full savestate branches.
assert(emu and emu.nesl)
local j=dofile(assert(os.getenv('SMB1_STARTUP_JOB')));local r=memory.readbyte
local function ram()local a={};for n=0,2047 do a[#a+1]=string.char(r(n)) end;return table.concat(a) end
local function x()return r(0x6d)*256+r(0x86)+r(0x400)/256 end
local function step(f,m)local a=j.inputs[f];joypad.set(1,m==nil and a[2] or m);joypad.set(2,a[3]);if a[1]==1 then emu.softreset() elseif a[1]==2 then emu.poweron() end;emu.frameadvance() end
local function snapshot()local s=savestate.create();savestate.save(s);return s end
emu.loadrom(j.rom);for f=1,j.branch do step(f) end
local initial=snapshot();local ir=ram();local count=emu.framecount()
local baseline_nodes={};local baseline_path=''
for f=j.branch+1,j.last do
 step(f);baseline_path=baseline_path..string.char(j.inputs[f][2]);local vx=r(0x57);if vx>=128 then vx=vx-256 end
 baseline_nodes[f]={state=snapshot(),path=baseline_path,x=x(),score=x()+vx*j.speed_weight/16,bucket='baseline'}
end
local baseline_x=x();local baseline_ram=ram()
savestate.load(initial);assert(ram()==ir and emu.framecount()==count)
local nodes={{state=initial,path='',x=x(),score=0}};local expanded=0
local log=assert(io.open(j.out..'/layers.csv','w'));log:write('frame,expanded,unique,retained,best_x\n')
for f=j.branch+1,j.last do
 local candidates,seen={},{}
 for _,parent in ipairs(nodes) do
  for _,mask in ipairs(j.actions) do
   savestate.load(parent.state);step(f,mask);expanded=expanded+1
   if r(0x770)==1 and r(0xe)==8 and r(0xb5)==1 then
    local key=ram()
    if not seen[key] then
     seen[key]=true
     local px=x();local vx=r(0x57);if vx>=128 then vx=vx-256 end
     candidates[#candidates+1]={state=snapshot(),path=parent.path..string.char(mask),x=px,score=px+vx*j.speed_weight/16,bucket=table.concat({r(0x1d),r(0x33),r(0x45),r(0xce),r(0x9f),r(0x433),r(0x416),r(0x709),r(0x57),r(0x705),r(0x783)},':')}
    end
   end
  end
 end
 table.sort(candidates,function(a,b)if a.score~=b.score then return a.score>b.score end;return a.path<b.path end)
 nodes={};local bins={}
 for _,n in ipairs(candidates) do
  local k=bins[n.bucket] or 0
  if k<j.per_bucket and #nodes<j.width then nodes[#nodes+1]=n;bins[n.bucket]=k+1 end
 end
 local have=false;for _,n in ipairs(nodes) do if n.path==baseline_nodes[f].path then have=true;break end end
 if not have then if #nodes>=j.width then nodes[#nodes]=baseline_nodes[f] else nodes[#nodes+1]=baseline_nodes[f] end end
 assert(#nodes>0,'All beam states lost')
 local best=-1;for _,n in ipairs(nodes) do best=math.max(best,n.x) end
 log:write(f,',',expanded,',',#candidates,',',#nodes,',',best,'\n');log:flush()
 candidates=nil;seen=nil;collectgarbage('collect')
end
log:close();table.sort(nodes,function(a,b)if a.x~=b.x then return a.x>b.x end;return a.path<b.path end)
local out=assert(io.open(j.out..'/paths.csv','w'));out:write('rank,x,masks\n')
for i=1,math.min(j.keep,#nodes) do local n=nodes[i];local a={};for c in n.path:gmatch('.') do a[#a+1]=string.byte(c) end;out:write(i,',',n.x,',',table.concat(a,' '),'\n') end;out:close()
savestate.load(initial);assert(ram()==ir and emu.framecount()==count);for f=j.branch+1,j.last do step(f) end;assert(ram()==baseline_ram,'Baseline restore diverged')
local done=assert(io.open(j.out..'/complete.txt','w'));done:write(expanded,'\n',baseline_x,'\n');done:close();print('Beam complete',expanded,'baseline X',baseline_x,'best X',nodes[1].x)
