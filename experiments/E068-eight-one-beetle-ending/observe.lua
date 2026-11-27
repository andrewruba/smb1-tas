-- Original-start observation of one unchanged FM2.
local out=assert(os.getenv("SMB1_E068_OUT"))
local first,last=14942,21440
local trace=assert(io.open(out.."/trace.csv","w"))
local contacts=assert(io.open(out.."/contacts.csv","w"))
trace:write("frame,ram_hex\n")
contacts:write("frame,counter,kind,slot,ram_hex\n")
local read=memory.readbyte
local completed,active,hook_count,trace_count=0,nil,0,0
local sites={
    {0xd969,"stomp"},
    {0xdd44,"land"},
    {0xdf4b,"impede"},
    {0xde54,"flag"},
}
local function snapshot()
    local hex={}
    for address=0,2047 do
        hex[address+1]=string.format("%02x",read(address))
    end
    return table.concat(hex)
end
emu.setreadonly(true)
emu.speedmode("maximum")
emu.registerbefore(function()
    assert(active==nil,"overlapping before callbacks")
    active=completed+1
end)
emu.registerafter(function()
    local counter=emu.framecount()
    if counter==0 then
        assert(completed==0,"unexpected reset")
        active=nil
        return
    end
    assert(counter==active and active==completed+1,"missing or inconsistent after callback")
    completed=counter
    if completed>=first then
        trace:write(completed,",",snapshot(),"\n")
        trace_count=trace_count+1
    end
    active=nil
end)
for _,site in ipairs(sites) do
    local address,name=site[1],site[2]
    memory.registerexec(address,function()
        if emu.framecount()>=first and read(0x075f)==7 and read(0x075c)==0 and read(0x0770)==1 then
            assert(active~=nil and active>=first and active<=last,"unowned 8-1 hook")
            hook_count=hook_count+1
            assert(hook_count<=18000,"contact limit")
            contacts:write(active,",",emu.framecount(),",",name,",",
                memory.getregister("x"),",",snapshot(),"\n")
        end
    end)
end
assert(rom.gethash("md5"):lower()=="8e3630186e35d477231bf8fd50e54cdd","game mismatch")
assert(emu.framecount()==0,"expected original start")
local yields=0
while completed<last do
    assert(movie.playing(),"movie ended early")
    yields=yields+1
    assert(yields<=last+8,"frame advance limit")
    emu.frameadvance()
end
assert(active==nil and emu.framecount()==last and trace_count==last-first+1,"incomplete observation")
trace:close()
contacts:close()
local done=assert(io.open(out.."/complete.txt","w"))
done:write(last,",",trace_count,",",hook_count,"\n")
done:close()
emu.exit()
