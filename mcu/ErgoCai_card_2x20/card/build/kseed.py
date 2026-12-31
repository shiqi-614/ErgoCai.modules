"""kseed (round 17): seed KiCad's UUID generator from the script name and its first argument.
KiCad 9 saves footprints sorted by UUID and the router walks them in file order, so with random UUIDs two builds of
the same spec route differently. Import it right after pcbnew."""
import os
import sys
import zlib

import pcbnew

_tag = os.path.basename(sys.argv[0]) + " " + os.path.basename(sys.argv[1] if len(sys.argv) > 1 else "")
pcbnew.KIID.SeedGenerator(zlib.crc32(_tag.encode()))
