#!/usr/bin/env python3
"""End-to-end PACT/0.2 eval.

1. Run the full-DB producer (PADR `tools/grail_full_pact.py`) -> grail.full.pact.
2. Restore it with the PACT no_std core (`codec/pact-core/examples/restore`).
3. Assert `MATCH=true` and report sizes/hashes.

Usage:
  python3 evals/run_full_pact_eval.py [--db PATH] [--out DIR] [--pact-repo PATH] [--skip-restore]

All outputs stay under `evals/out/` (gitignored). Exit code 0 = pass.
"""
import argparse, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))            # .../ll-padr-livive-net/evals
REPO = os.path.dirname(ROOT)                                  # .../ll-padr-livive-net


def parse_kv(text):
    """Parse `KEY=value` and `KEY value` lines from a tool's stdout."""
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if '=' in line:
            k, v = line.split('=', 1)
        else:
            parts = line.split(None, 1)
            if len(parts) != 2:
                continue
            k, v = parts
        out[k.strip()] = v.strip()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', default=os.path.join(REPO, '..', 'grail.db'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'full'))
    ap.add_argument('--pact-repo', default=os.path.join(REPO, '..', 'll-pact-livive-net'))
    ap.add_argument('--skip-restore', action='store_true')
    args = ap.parse_args()

    result = {'db': os.path.abspath(args.db), 'out': os.path.abspath(args.out)}
    os.makedirs(args.out, exist_ok=True)

    producer = os.path.join(REPO, 'tools', 'grail_full_pact.py')
    p = subprocess.run([sys.executable, producer, args.db, '--out', args.out],
                       capture_output=True, text=True)
    pkv = parse_kv(p.stdout)
    result['producer_rc'] = p.returncode
    result['producer'] = pkv
    if p.returncode != 0:
        print(p.stdout)
        print(p.stderr, file=sys.stderr)
        print(json.dumps(result, indent=2))
        return 1
    if pkv.get('PACT_ROUND_TRIP_OK') != 'True':
        print('PACT_ROUND_TRIP_OK was not True', file=sys.stderr)
        print(json.dumps(result, indent=2))
        return 1

    pack = os.path.join(args.out, 'grail.full.pact')
    side = os.path.join(args.out, 'grail.full.sha_sidecar.bin')
    origin = os.path.join(args.out, 'grail.full.origin.json')
    result['artifacts'] = {
        name: os.path.getsize(os.path.join(args.out, name))
        for name in ('grail.full.pact', 'grail.full.sha_sidecar.bin',
                     'grail.full.origin.json', 'grail.full.cold.json', 'manifest.json')
        if os.path.exists(os.path.join(args.out, name))
    }

    ok = True
    core = os.path.join(args.pact_repo, 'codec', 'pact-core')
    if args.skip_restore:
        result['restore_skipped'] = True
    elif not os.path.isdir(core):
        result['restore_skipped'] = f'PACT core not found at {core}'
    else:
        r = subprocess.run(
            ['cargo', 'run', '--quiet', '--example', 'restore', '--', pack, side, '--expect', origin],
            cwd=core, capture_output=True, text=True,
        )
        rkv = parse_kv(r.stdout)
        result['restore_rc'] = r.returncode
        result['restore'] = rkv
        if r.returncode != 0 or rkv.get('MATCH') != 'true':
            ok = False
            print(r.stdout)
            print(r.stderr, file=sys.stderr)

    result['ok'] = ok
    print(json.dumps(result, indent=2))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
