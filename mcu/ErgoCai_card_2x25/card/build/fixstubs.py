"""fixstubs.py in.kicad_pcb out.kicad_pcb: keep the unlocked GND stubs (locked now), drop the other unlocked routing."""
import sys, pcbnew
import kseed  # noqa: F401  (deterministic UUIDs)
b = pcbnew.LoadBoard(sys.argv[1])
drop = [t for t in b.GetTracks() if not t.IsLocked() and t.GetNetname() != "GND"]
keep = [t for t in b.GetTracks() if not t.IsLocked() and t.GetNetname() == "GND"]
for t in keep:
    t.SetLocked(True)
for t in drop:
    b.Remove(t)
pcbnew.SaveBoard(sys.argv[2], b)
print("locked", len(keep), "dropped", len(drop))
