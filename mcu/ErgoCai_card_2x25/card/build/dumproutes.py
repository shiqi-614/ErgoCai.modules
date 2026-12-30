"""dumproutes.py routed.kicad_pcb out.json: the router's (unlocked) tracks and vias as JSON (board mm)."""
import sys, json, pcbnew
a = pcbnew.LoadBoard(sys.argv[1]); T = pcbnew.ToMM
out = []
for t in a.GetTracks():
    if t.IsLocked() or (len(sys.argv) > 3 and t.GetNetname() == "GND"):
        continue
    if t.Type() == pcbnew.PCB_VIA_T:
        c = t.GetPosition()
        out.append(dict(net=t.GetNetname(), via=1, x=T(c.x), y=T(c.y)))
    else:
        s, e = t.GetStart(), t.GetEnd()
        out.append(dict(net=t.GetNetname(), layer=a.GetLayerName(t.GetLayer()), x0=T(s.x), y0=T(s.y), x1=T(e.x), y1=T(e.y), w=T(t.GetWidth())))
json.dump(out, open(sys.argv[2], "w"))
print("dumped", len(out))
