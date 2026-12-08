#!/usr/bin/env python3
"""Check that PADR's vendored producer matches the PACT source of truth.

PADR vendors `tools/grail_full_pact.py` from the companion PACT repo
(`ll-pact-livive-net`) so it can run standalone. This guard detects drift.

Usage:
  python3 tools/check_producer_sync.py [--pact-repo PATH] [--strict]

Exit codes:
  0  identical, or sibling repo/file not present (skipped unless --strict)
  1  drift detected (or missing under --strict)
"""
import argparse, hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = os.path.join('tools', 'grail_full_pact.py')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pact-repo', default=os.path.join(ROOT, '..', 'll-pact-livive-net'))
    ap.add_argument('--strict', action='store_true')
    args = ap.parse_args()

    mine = os.path.join(ROOT, REL)
    theirs = os.path.join(args.pact_repo, REL)
    if not os.path.exists(theirs):
        msg = f'SKIP: PACT producer not found at {theirs}'
        print(msg, file=sys.stderr)
        sys.exit(1 if args.strict else 0)

    a, b = sha256(mine), sha256(theirs)
    if a == b:
        print(f'OK: producer in sync (sha256 {a})')
        return
    print('DRIFT: vendored producer differs from PACT copy', file=sys.stderr)
    print(f'  PADR {mine}: {a}', file=sys.stderr)
    print(f'  PACT {theirs}: {b}', file=sys.stderr)
    print('  re-copy: cp ll-pact-livive-net/tools/grail_full_pact.py ll-padr-livive-net/tools/', file=sys.stderr)
    sys.exit(1)


if __name__ == '__main__':
    main()
