# PADR documentation

Reading order for the PADR side of the LodaLite packing paradigm.

## Start here

| Doc | What it covers |
|---|---|
| [`../README.md`](../README.md) | repo overview, contract, quick checks |
| [`PADR.md`](PADR.md) | PADR process, artifacts, PACT/0.1 vs PACT/0.2, CLI; historical SPEC snapshot below the divider |
| [`architecture.md`](architecture.md) | end-to-end pipeline diagram, two-repo split, lazy sidecar, verification gates |

## Verification and interop

| Doc | What it covers |
|---|---|
| [`verification.md`](verification.md) | canonicalization, manifest checks, golden cases, exact reproduction commands |
| [`interop.md`](interop.md) | ZIP transport, NSC deflate/ZIP interop, PACT restore path |
| [`wire-contract-ref.md`](wire-contract-ref.md) | pointer to the canonical wire contract in the PACT repo |

## Evidence

| Doc | What it covers |
|---|---|
| [`evals/end-to-end.md`](evals/end-to-end.md) | `commit_event` PACT/0.1 sizes, ZIP comparison, checks |
| [`evals/grail-full-db.md`](evals/grail-full-db.md) | full 15-table `grail.db` PACT/0.2 sizes, table shapes, restore check |
| [`experiments/weekly-diff.md`](experiments/weekly-diff.md) | historical weekly snapshot vs delta transfer evidence |

## Canonical sources (companion PACT repo)

PADR docs are deliberately thin where PACT already owns the contract. These are
the authoritative files:

- [`../../ll-pact-livive-net/docs/WIRE-CONTRACT.md`](../../ll-pact-livive-net/docs/WIRE-CONTRACT.md) — byte layouts, cell kinds, canonicalization, wasm ABI
- [`../../ll-pact-livive-net/docs/SPEC.md`](../../ll-pact-livive-net/docs/SPEC.md) — original PACT/PADR spec (source of the historical snapshot in `PADR.md`)
- [`../../ll-pact-livive-net/docs/experiments/commit-event-ablation.md`](../../ll-pact-livive-net/docs/experiments/commit-event-ablation.md) — ablation evidence
- [`../../ll-pact-livive-net/docs/experiments/weekly-delta.md`](../../ll-pact-livive-net/docs/experiments/weekly-delta.md) — weekly delta evidence
- [`../../ll-pact-livive-net/docs/evals/codec-results.md`](../../ll-pact-livive-net/docs/evals/codec-results.md) — NSC codec results
- [`../../ll-pact-livive-net/codec/pact-core/`](../../ll-pact-livive-net/codec/pact-core/) — `no_std` decoder + `examples/restore.rs`
- [`../../ll-pact-livive-net/codec/pact-wasm/`](../../ll-pact-livive-net/codec/pact-wasm/) — wasm32 shim + `examples/verify.mjs`

Paths are relative to this `docs/` directory. The companion repo must be
checked out as a sibling directory (`../ll-pact-livive-net` from the PADR repo
root) for these links and the reproduction commands to resolve.
