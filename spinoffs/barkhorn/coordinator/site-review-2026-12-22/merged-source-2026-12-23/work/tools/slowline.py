# Summary of a throttled opening: when the frames came, when it flew and landed, whether the handover kept the pose.
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from analyze import load, header_pose
d, rows = load(sys.argv[1]); tag = sys.argv[2]
first = next((r['t'] for r in rows if r['fk'] is not None), None)
move = next((r['t'] for r in rows if r['fbox'] and abs(r['fbox'][2] - rows[0]['fbox'][2]) > 0.05), None) if rows[0]['fbox'] else None
land = next((r['t'] for r in rows if r['fbox'] and r['splash'] is None), None)
gone = next((r['t'] for r in rows if land and r['t'] > land and r['fbox'] is None), None)
mono = next((r['t'] for r in rows if (header_pose(r) or ('',))[0] == 'mono'), None)
both = [(r['fk'], header_pose(r)) for r in rows if r['fk'] is not None and header_pose(r)]
bad = [b for b in both if b[1][0] == 'mono' and (b[0] - b[1][1]) % 40 or b[1][0] == 'still']
still_after = sum(1 for r in rows if land and r['t'] > land and r['fbox'] is None and (header_pose(r) or ('',))[0] == 'still')
flew_still = sum(1 for r in rows if move and land and move <= r['t'] <= land and r['fstill'])
f = lambda v: 'never' if v is None else '%.0f' % v
print(f'{tag}: first frame drawn {f(first)} ms, flight starts {f(move)}, lands {f(land)}, header turning from {f(mono)}, flyer gone {f(gone)}; '
      f'frames flown as the still {flew_still}; frames with both globes {len(both)}, mismatched {len(bad)}; still header after landing {still_after} frames')
