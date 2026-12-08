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
the fixture with that trailing newline stripped (canonical bytes: 841,437).

## Reduce / Restore / Verify

- **Reduce:** `source -> pack + manifest (+ sidecars/deltas)`
- **Restore:** `pack + sidecars/manifest -> canonical source`
- **Verify:** restored output is byte-for-byte identical to canonical source; manifest hashes match.

Restore is performed by the PACT `no_std` crate
`../../ll-pact-livive-net/codec/pact-core` (wasm shim:
`../../ll-pact-livive-net/codec/pact-wasm`). See
[`wire-contract-ref.md`](wire-contract-ref.md).

## Minimum manifest checks

PACT/0.1 (`commit_event.pact`):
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

| Artifact | Bytes |
|---|---:|
| origin JSON (minified) | 841,438 |
| canonical (trailing newline stripped) | 841,437 |
| `commit_event.pact` | 176,822 |
| `sha_sidecar.bin` | 106,480 |
| `manifest.json` | 514 |
| vanilla JSON ZIP (`zip -9`) | 241,647 |
| PACT ZIP (main+sidecar+manifest) | 207,266 |
| COLD_ID-only ZIP (main+manifest) | 100,645 |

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
- cold sha256 `308dc141fdf05e89221793a391eb6f56154c0ecb0e9573cec6b6b7a2023678b3`
- pack sha256 `4fbc6002afc79653b3388e05e8cd0f04a9067da5c507b83eb3f2febb62a3c6cf`
- PACT restore: `SCRATCH_SLOTS=4487`, `CANONICAL_BYTES=3367699`, `MATCH=true`

## Reproducing the evidence

Run from the PADR repo root unless a step changes directory. The full-DB steps
need `grail.db`; the default eval path is `../grail.db`.

```bash
# 1) PACT/0.1 single-table pack + producer self-check
python3 tools/reduce_restore.py examples/commit_event/commit_event.min.json --out /tmp/pact_out
# expect:
# ROUND_TRIP_OK= True
# PACT main (commit_event.pact): 176822
# PACT SHA sidecar (bin):      106480
# PACT ZIP (main+sidecar+manifest): 207266
# COLD_ID-only ZIP (main+manifest, no sidecar): 100645
# Manifest SHA256 sidecar: fa26bb0d5f04c34cf9dbeb7459379b4f9e77fcede308bf3cc3a7729319b717b5
# Byte-for-byte rebuilt == canonical input: True

# 2) PACT/0.2 full-DB pack + in-script round-trip
python3 tools/grail_full_pact.py ../grail.db --out /tmp/grail_full_out
# expect:
# TABLES 15
# SHA_COUNT 5324
# ORIGIN_JSON_BYTES 3367699
# COLD_JSON_BYTES 3081660
# SIDECAR_BYTES 106480
# PACT_BYTES 609796
# COLD_ROUND_TRIP_OK True
# PACT_ROUND_TRIP_OK True

# 3) independent restore through the PACT no_std core (subshell: cwd stays root)
(cd ../ll-pact-livive-net/codec/pact-core && \
  cargo run --quiet --example restore -- \
    /tmp/grail_full_out/grail.full.pact \
    /tmp/grail_full_out/grail.full.sha_sidecar.bin \
    --expect /tmp/grail_full_out/grail.full.origin.json)
# expect:
# SCRATCH_SLOTS=4487
# CANONICAL_BYTES=3367699
# MATCH=true

# 4) full end-to-end eval (runs 2+3, prints JSON, exits non-zero on failure)
python3 evals/run_full_pact_eval.py
# expected keys: "producer_rc": 0, "restore_rc": 0,
# "restore": {"SCRATCH_SLOTS": "4487", "CANONICAL_BYTES": "3367699", "MATCH": "true"},
# "ok": true

# 5) NSC/ZIP interop eval (needs the PACT nsc binary built)
python3 evals/run_codec_eval.py

# 6) producer drift guard
python3 tools/check_producer_sync.py
# expect: OK: producer in sync (sha256 <hash>)
```

Cross-checks after a run:

```bash
shasum -a 256 /tmp/grail_full_out/grail.full.pact \
              /tmp/grail_full_out/grail.full.sha_sidecar.bin \
              /tmp/grail_full_out/grail.full.origin.json
# 4fbc6002afc79653b3388e05e8cd0f04a9067da5c507b83eb3f2febb62a3c6cf  grail.full.pact
# 210a1f515447d12b18a405c6574c4b611d53b96da4805978ab635d24e6d8273d  grail.full.sha_sidecar.bin
# 2e2f59e3033848d04c98a7d0343f97210f7ff830375f846d6e608180d017afc8  grail.full.origin.json
```

wasm32 restore (both packs, raw or ZIP):

```bash
cd ../ll-pact-livive-net/codec/pact-wasm
cargo build --release --target wasm32-unknown-unknown
node examples/verify.mjs                       # golden commit_event
node examples/verify.mjs --pack /tmp/grail_full_out/grail.full.pact \
  --sidecar /tmp/grail_full_out/grail.full.sha_sidecar.bin \
  --expected /tmp/grail_full_out/grail.full.origin.json
```
