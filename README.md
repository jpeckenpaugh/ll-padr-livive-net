# ll-padr-livive-net (LodaLite PADR)

**PADR** = *Packed Ablation Dimensional Reducer/Restorer*.

PADR is the process/workflow side of the LodaLite packing paradigm: reduce
source data to PACT artifacts, restore canonical source, and verify
byte-for-byte with manifests/hashes. It is the zip/unzip-style role for PACT.

PACT (artifact/contract/codec spec) lives in the companion repo:
[`../ll-pact-livive-net`](../ll-pact-livive-net/README.md). PADR **produces**
packs; PACT **defines and decodes** them.

## PADR contract

- **Reduce:** `source -> pack + sidecar + manifest`
- **Restore:** `pack + sidecar (+ manifest) -> canonical source`
- **Verify:** `restore(pack, sidecar) == canonical source` (byte-for-byte) and
  hashes/signatures match

Two containers are in use:

| Format | Magic | Scope | Pack / sidecar |
|---|---|---|---|
| PACT/0.1 | `PACT` | single table (`commit_event`) | `commit_event.pact` / `sha_sidecar.bin` |
| PACT/0.2 | `PAMT` v2 | multi-table (full `grail.db`, 15 tables) | `grail.full.pact` / `grail.full.sha_sidecar.bin` |

## Documentation index

- [`docs/README.md`](docs/README.md) — doc index / reading order.
- [`docs/PADR.md`](docs/PADR.md) — PADR process, artifacts, 0.1 vs 0.2, CLI;
  original PACT/PADR SPEC preserved below a historical divider.
- [`docs/architecture.md`](docs/architecture.md) — end-to-end pipeline, two-repo
  split, lazy-sidecar rule, verification gates.
- [`docs/verification.md`](docs/verification.md) — canonicalization, manifest
  checks, golden cases, exact reproduction commands.
- [`docs/interop.md`](docs/interop.md) — ZIP / NSC / PACT interop notes.
- [`docs/wire-contract-ref.md`](docs/wire-contract-ref.md) — pointer to the
  canonical wire contract in PACT.
- [`docs/evals/end-to-end.md`](docs/evals/end-to-end.md) — `commit_event`
  end-to-end PACT/0.1 measurements.
- [`docs/evals/grail-full-db.md`](docs/evals/grail-full-db.md) — full `grail.db`
  pipeline measurements (PACT/0.2).
- [`docs/experiments/weekly-diff.md`](docs/experiments/weekly-diff.md) —
  historical weekly snapshot/delta evidence.

## What is in this repo

- `examples/commit_event/` — golden input + manifest (`.pact` / `.bin` generated, not committed).
- `fixtures/` — deterministic random fixtures.
- `tools/reduce_restore.py` — single-table reduce/restore/verify tool (`commit_event`, PACT/0.1).
- `tools/grail_full_pact.py` — full `grail.db` -> multi-table **PACT/0.2 (`PAMT`)** pack + SHA sidecar + byte-identical verify.
- `tools/check_producer_sync.py` — drift guard: vendored producer vs PACT source of truth.
- `evals/run_codec_eval.py` — NSC/ZIP interop eval runner.
- `evals/run_full_pact_eval.py` — produce PACT/0.2, restore via PACT `no_std` core, assert match.

## Wire contract (source of truth)

The byte-level contract is pinned in
[`../ll-pact-livive-net/docs/WIRE-CONTRACT.md`](../ll-pact-livive-net/docs/WIRE-CONTRACT.md):
ZIP is outer transport, PACT is the inner payload, and the SHA sidecar is lazy.
Client restore is enforced by the `no_std` Rust crate
`../ll-pact-livive-net/codec/pact-core` (wasm shim
`../ll-pact-livive-net/codec/pact-wasm`). See
[`docs/wire-contract-ref.md`](docs/wire-contract-ref.md) and
[`docs/architecture.md`](docs/architecture.md).

## Quick checks

```bash
# single-table (PACT/0.1, commit_event)
python3 tools/reduce_restore.py examples/commit_event/commit_event.min.json --out /tmp/pact_out
# expect: ROUND_TRIP_OK= True, Byte-for-byte rebuilt == canonical input: True
# pack 176,822 B; sidecar 106,480 B; manifest 514 B

# full DB (PACT/0.2 / PAMT)
python3 tools/grail_full_pact.py /path/to/grail.db --out /tmp/grail_full_out
# expect: TABLES 15, SHA_COUNT 5324, PACT_BYTES 609796,
#         COLD_ROUND_TRIP_OK True, PACT_ROUND_TRIP_OK True

# produce + restore via the PACT no_std core, assert MATCH
python3 evals/run_full_pact_eval.py
# expect: "restore": {"SCRATCH_SLOTS": "4487", "CANONICAL_BYTES": "3367699", "MATCH": "true"}, "ok": true

# producer drift guard (requires the sibling PACT checkout)
python3 tools/check_producer_sync.py
# expect: OK: producer in sync (sha256 <hash>)
```

Full reproduction commands and expected output lines:
[`docs/verification.md#reproducing-the-evidence`](docs/verification.md#reproducing-the-evidence).
