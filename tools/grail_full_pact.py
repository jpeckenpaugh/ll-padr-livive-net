#!/usr/bin/env python3
"""Full grail.db -> JSON (origin vs COLD_ID SHA sidecar) + round-trip verification.

Usage:
  python3 tools/grail_full_pact.py path/to/grail.db --out /tmp/grail_full_out
"""
import argparse, hashlib, json, os, sqlite3

SHA_COLS = {'sha', 'tree_sha', 'src_sha', 'first_sha', 'last_sha'}
HEX = set('0123456789abcdef')
ORDER_BY = {
    'commit_event': 'repo_id, committer_ts, sha',
    'repo': 'id',
    'anchor': 'repo_id, sha, resolution_s',
    'anchor_metric': 'anchor_id, key',
    'anchor_language': 'anchor_id, language',
    'burst': 'repo_id, resolution_s, t_start',
    'edge': 'id',
    'edge_span': 'repo_id, dst_url, edge_type, span_days, dst_repo_id',
    'repo_category': 'repo_id, category_id',
    'repo_tag_span': 'repo_id, tag_id, span_days',
    'category': 'id',
    'tag': 'id',
    'crawl_run': 'id',
    'crawl_item': 'id',
    'meta': 'key',
}


def canon(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def is_sha(v):
    return isinstance(v, str) and len(v) == 40 and all(c in HEX for c in v.lower())


def export_rows(db, replace_sha):
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    raw = {}
    sha_list = []
    sha_index = {}
    for t in tables:
        ob = ORDER_BY.get(t)
        q = f"SELECT * FROM {t}" + (f" ORDER BY {ob}" if ob else "")
        rows = []
        try:
            cur = con.execute(q)
        except Exception:
            cur = con.execute(f"SELECT * FROM {t}")
        for row in cur:
            d = {}
            for k in row.keys():
                v = row[k]
                if replace_sha and k in SHA_COLS and is_sha(v):
                    if v not in sha_index:
                        sha_index[v] = len(sha_list)
                        sha_list.append(v)
                    d[k] = {'$cold_sha': sha_index[v]}
                else:
                    d[k] = v
            rows.append(d)
        raw[t] = rows
    con.close()
    return tables, {'tables': raw}, sha_list


def rebuild(cold_obj, sha_list):
    obj = json.loads(canon(cold_obj))
    for rows in obj['tables'].values():
        for d in rows:
            for k, v in list(d.items()):
                if isinstance(v, dict) and '$cold_sha' in v:
                    d[k] = sha_list[v['$cold_sha']]
    return obj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('db')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    tables, origin_obj, _ = export_rows(args.db, replace_sha=False)
    _, cold_obj, sha_list = export_rows(args.db, replace_sha=True)
    origin_json = canon(origin_obj)
    cold_json = canon(cold_obj)
    rebuilt_json = canon(rebuild(cold_obj, sha_list))
    sidecar = b''.join(bytes.fromhex(s) for s in sha_list)
    manifest = {
        'version': 1,
        'scope': 'grail.db.full',
        'canonicalization': 'json.dumps(obj, ensure_ascii=False, separators=(",",":"))',
        'sha_count': len(sha_list),
        'sha_sidecar_sha256': hashlib.sha256(sidecar).hexdigest(),
        'origin_sha256': hashlib.sha256(origin_json.encode()).hexdigest(),
        'cold_sha256': hashlib.sha256(cold_json.encode()).hexdigest(),
    }

    open(os.path.join(args.out, 'grail.full.origin.json'), 'w').write(origin_json)
    open(os.path.join(args.out, 'grail.full.cold.json'), 'w').write(cold_json)
    open(os.path.join(args.out, 'grail.full.rebuilt.json'), 'w').write(rebuilt_json)
    open(os.path.join(args.out, 'grail.full.sha_sidecar.bin'), 'wb').write(sidecar)
    open(os.path.join(args.out, 'manifest.json'), 'w').write(json.dumps(manifest, indent=2))

    print('TABLES', len(tables))
    print('SHA_COUNT', len(sha_list))
    print('ORIGIN_JSON_BYTES', len(origin_json.encode()))
    print('COLD_JSON_BYTES', len(cold_json.encode()))
    print('SIDECAR_BYTES', len(sidecar))
    print('ROUND_TRIP_OK', rebuilt_json == origin_json)


if __name__ == '__main__':
    main()
