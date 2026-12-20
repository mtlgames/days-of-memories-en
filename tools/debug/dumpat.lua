-- RAM dump probe: --var "DUMPAT={1000,1250}" writes OUT/ram_<frame>.bin (4 MB main RAM) at each listed frame.
local want = {}
for _, f in ipairs(DUMPAT or {}) do want[f] = true end
L.on_frame(function(n)
  if want[n] then L.dump_ram(string.format("ram_%06d.bin", n)); L.shot(string.format("d%06d.png", n)) end
end)
