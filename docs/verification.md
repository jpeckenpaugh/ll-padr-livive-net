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
- floats are stored in PACT as the raw Python `repr` token, so the restorer
  reproduces Python's float formatting exactly

The canonical fixture `examples/commit_event/commit_event.min.json` has a single
trailing newline; canonical output does **not**. Golden checks compare against
the fixture with that trailing newline stripped.

## Reduce / Restore / Verify

- **Reduce:** `source -> pack + manifest (+ sidecars/deltas)`
- **Restore:** `pack + sidecars/manifest -> canonical source`
- **Verify:** restored output is byte-for-byte identical to canonical source; manifest hashes match.

Restore is performed by the PACT `no_std` crate
`ll-pact-livive-net/codec/pact-core` (wasm shim: `codec/pact-wasm`). See
`docs/wire-contract-ref.md`.

## Minimum manifest checks

PACT/0.1 (`commit_event`):
- `sha_count` / `cold_count` matches sidecar entries
- sidecar SHA-256 matches manifest
- canonical input SHA-256 (and size) matches manifest
- rebuilt canonical output SHA-256/bytes match canonical input

PACT/0.2 (`grail.full.pact`, multi-table `PAMT`):
- `format == "PACT/0.2"`, `magic == "PAMT"`, `version == 2`
- `sha_count` matches sidecar (`20 bytes × count`) and `sha_sidecar_sha256`
- per-table `rows` / `cols` match the pack
- `pact_sha256` / `pact_bytes` match `grail.full.pact`
- `origin_sha256` matches the canonical origin JSON
- round-trip: `decode(grail.full.pact, sidecar) == grail.full.origin.json`

The PACT pack also embeds `sha256(sidecar)`, so a client verifies the sidecar
before emitting any output even if `manifest.json` is absent.

## Golden case — commit_event (PACT/0.1)

See `examples/commit_event/manifest.json` and `tools/reduce_restore.py`.

Expected:
- `ROUND_TRIP_OK=True`
- `BYTE_EQUAL_REBUILT_CANONICAL=True`
- sidecar SHA-256 `fa26bb0d5f04c34cf9dbeb7459379b4f9e77fcede308bf3cc3a7729319b717b5`

## Golden case — full grail.db (PACT/0.2)

See `tools/grail_full_pact.py`; outputs are generated, not committed.

| Item | Value |
|---|---:|
| origin JSON | 3,367,699 B |
| cold JSON | 3,081,660 B |
| `grail.full.pact` | 609,796 B |
| sidecar | 106,480 B / 5,324 SHAs |
| manifest | 1,576 B |

Checks:
- `COLD_ROUND_TRIP_OK=True`
- `PACT_ROUND_TRIP_OK=True`
- sidecar sha256 `210a1f515447d12b18a405c6574c4b611d53b96da4805978ab635d24e6d8273d`
- origin sha256 `2e2f59e3033848d04c98a7d0343f97210f7ff830375f846d6e608180d017afc8`
- pack sha256 `4fbc6002afc79653b3388e05e8cd0f04a9067da5c507b83eb3f2febb62a3c6cf`
- PACT restore: `CANONICAL_BYTES=3367699`, `MATCH=true`
