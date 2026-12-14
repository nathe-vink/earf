"""Write the lamps lane's commit (the checkout at LAMPS_ROOT, or the one given) into a render's report.json, so each
frame says which Hemisphere and Core it shows (the coordinator, 14 Dec: every room picture names its lamps commit).

    python3 stamp_lamps.py REPORT.json [...]          (LAMPS_ROOT set, or --root PATH)
"""
import json, os, subprocess, sys


def main(argv):
    root = os.environ.get('LAMPS_ROOT')
    if '--root' in argv:
        i = argv.index('--root'); root = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    sha = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=root, capture_output=True, text=True, check=True).stdout.strip()
    for p in argv:
        r = json.load(open(p)); r['lamps_commit'] = sha; r['lamps_root'] = root
        json.dump(r, open(p, 'w'), indent=1)
        print('STAMPED', p, sha)


if __name__ == '__main__':
    main(sys.argv[1:])
