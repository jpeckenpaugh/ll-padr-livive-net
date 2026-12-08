# PADR Verification

## Canonicalization (pinned)

For byte-for-byte checks, canonical JSON is:

```python
json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
```

Rules:
- no insignificant whitespace
- no trailing newline
- object/array/value ordering must be deterministic before canonicalization
- JSON strings may contain escaped `\n` etc. (JSON encoding), but the serialized artifact itself has no trailing newline

## Reduce / Restore / Verify

- **Reduce:** `source -> pack + manifest (+ sidecars/deltas)`
- **Restore:** `pack + sidecars/manifest -> canonical source`
- **Verify:** restored output is byte-for-byte identical to canonical source; manifest hashes match.

## Minimum manifest checks

- `sha_count` / `cold_count` matches sidecar entries
- sidecar SHA-256 matches manifest
- canonical input SHA-256 (and size) matches manifest
- rebuilt canonical output SHA-256/bytes match canonical input

## Golden case (commit_event)

See `examples/commit_event/manifest.json` and `tools/reduce_restore.py`.

Expected:
- `ROUND_TRIP_OK=True`
- `BYTE_EQUAL_REBUILT_CANONICAL=True`
- sidecar SHA-256 `fa26bb0d5f04c34cf9dbeb7459379b4f9e77fcede308bf3cc3a7729319b717b5`
