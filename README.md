# ll-padr-livive-net (LodaLite PADR)

**PADR** = *Packed Ablation Dimensional Reducer/Restorer*.

PADR is the process/workflow side of the LodaLite packing paradigm: reduce source data to PACT artifacts, restore canonical source, and verify byte-for-byte with manifests/hashes. It is the zip/unzip-style role for PACT.

PACT (artifact/contract/codec spec) lives in the companion repo: `ll-pact-livive-net`.

## What is in this repo

- `docs/PADR.md` — historical PADR/PACT process snapshot (banner; current contract lives in PACT).
- `docs/wire-contract-ref.md` — pointer to the canonical wire contract in PACT.
- `docs/verification.md` — canonicalization + verification rules (PACT/0.1 and PACT/0.2).
- `docs/interop.md` — ZIP / NSC / PACT interop notes.
- `docs/evals/end-to-end.md` — commit_event end-to-end PACT/PADR measurements.
- `docs/evals/grail-full-db.md` — full `grail.db` pipeline measurements (PACT/0.2).
- `examples/commit_event/` — golden input + manifest (`.pact` / `.bin` generated, not committed).
- `fixtures/` — deterministic random fixtures.
- `tools/reduce_restore.py` — reference reduce/restore/verify tool (commit_event PACT/0.1).
- `tools/grail_full_pact.py` — full `grail.db` -> multi-table **PACT/0.2 (`PAMT`)** pack + SHA sidecar + byte-identical verify.
- `tools/check_producer_sync.py` — drift guard: vendored producer vs PACT source of truth.
- `evals/run_codec_eval.py` — codec/ZIP interop eval runner.
- `evals/run_full_pact_eval.py` — end-to-end: produce PACT/0.2, restore via PACT no_std core, assert match.

## PADR contract

- **Reduce:** `source -> pack + manifest (+ sidecars/deltas)`
- **Restore:** `pack + sidecars/manifest -> canonical source`
- **Verify:** `restore(pack) == canonical source` (byte-for-byte) and hashes/signatures match

## Wire contract (source of truth)

The byte-level contract is pinned in
`ll-pact-livive-net/docs/WIRE-CONTRACT.md`: ZIP is outer transport, PACT is the
inner payload, and the SHA sidecar is lazy. Client restore is enforced by the
`no_std` Rust crate `ll-pact-livive-net/codec/pact-core` (and its wasm32 shim
`codec/pact-wasm`).

## Quick checks

```bash
# single-table (PACT/0.1, commit_event)
python3 tools/reduce_restore.py examples/commit_event/commit_event.min.json --out /tmp/pact_out
# expect: ROUND_TRIP_OK=True, BYTE_EQUAL_REBUILT_CANONICAL=True

# full DB (PACT/0.2 / PAMT)
python3 tools/grail_full_pact.py /path/to/grail.db --out /tmp/grail_full_out
# expect: PACT_BYTES 609796, COLD_ROUND_TRIP_OK True, PACT_ROUND_TRIP_OK True

# producer drift guard (requires the sibling PACT checkout)
python3 tools/check_producer_sync.py
```
