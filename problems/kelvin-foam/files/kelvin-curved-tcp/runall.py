"""Run curved.py on one structure at mesh levels m (each level 2m is
warm-started from level m); one JSON line per run.  An optional last
argument fixlat=M keeps the lattice at its warm-start value for m >= M.
usage: python runall.py FLAT_DIR NAME m [m ...] [fixlat=M]"""
import json
import sys

import curved

P, name, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
fixfrom = 10 ** 9
if rest and rest[-1].startswith('fixlat='):
    fixfrom = int(rest.pop()[7:])
ms = [int(x) for x in rest]
prev = None
with open(f'runs_{name}.jsonl', 'a') as f:
    for m in ms:
        warm = prev if prev is not None and prev[0].m['mlev'] * 2 == m else None
        out, foam, y = curved.run(f'{P}/{name}_flat.json', m, verbose=False, coarse=warm, fix_lat=m >= fixfrom)
        prev = (foam, y)
        f.write(json.dumps(out) + '\n')
        f.flush()
