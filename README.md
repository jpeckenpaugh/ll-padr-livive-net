# ll-padr-livive-net (LodaLite PADR)

**PADR** = *Packed Ablation Dimensional Reducer/Restorer*.

PADR is the process/workflow side of the LodaLite packing paradigm: reduce source data to PACT artifacts, restore canonical source, and verify byte-for-byte with manifests/hashes. It is the zip/unzip-style role for PACT.

PACT (artifact/contract/codec spec) lives in the companion repo: `ll-pact-livive-net`.

## What is in this repo

- `docs/PADR.md` — PADR process/spec snapshot (copied from source experiment doc).
- `docs/verification.md` — canonicalization + verification rules.
- `docs/interop.md` — ZIP/NSC interop notes.
- `docs/evals/end-to-end.md` — commit_event end-to-end PACT/PADR measurements.
- `docs/evals/grail-full-db.md` — full `grail.db` pipeline measurements.
- `examples/commit_event/` — golden input + PACT outputs + manifest.
- `fixtures/` — deterministic random fixtures.
- `tools/reduce_restore.py` — reference reduce/restore/verify tool (commit_event PACT).
- `tools/grail_full_pact.py` — full-grail DB export -> COLD SHA sidecar -> verify script.
- `evals/run_codec_eval.py` — codec/ZIP interop eval runner.

## PADR contract

- **Reduce:** `source -> pack + manifest (+ sidecars/deltas)`
- **Restore:** `pack + sidecars/manifest -> canonical source`
- **Verify:** `restore(pack) == canonical source` (byte-for-byte) and hashes/signatures match

## Quick check

```bash
python3 tools/reduce_restore.py examples/commit_event/commit_event.min.json --out /tmp/pact_out
# expect: ROUND_TRIP_OK=True, BYTE_EQUAL_REBUILT_CANONICAL=True
```
