-- Pure bounded RAM-window assembly; never reads or changes the emulator.
local M={}
function M.new(first,last,before,after,store)
 local ring,frames,events={},{},{}
 local active_end=first-1
 local current=first-1
 local function keep(f,bytes)
  if not frames[f] then frames[f]=bytes;store(f,bytes)end
 end
 local capture={frames=frames,events=events}
 function capture.advance(f,bytes)
  assert(f==current+1 and f<=last,'Nonsequential context sample')
  current=f;ring[f]=bytes
  ring[f-before-1]=nil
  if f<=active_end then keep(f,bytes)end
 end
 function capture.trigger(kind,id,f,history_failure)
  assert(f==current,'Context trigger must use current sample')
  local lo,hi=math.max(first,f-before),math.min(last,f+after)
  for n=lo,f do keep(n,assert(ring[n],'Missing context predecessor'))end
  active_end=math.max(active_end,hi)
  local phase='before_first_observed_failure'
  if history_failure then
   assert(history_failure<=f)
   phase=history_failure==f and 'at_first_observed_failure' or 'after_first_observed_failure'
  end
  events[#events+1]={kind,id,f,lo,hi,history_failure or '',phase}
 end
 return capture
end
return M
