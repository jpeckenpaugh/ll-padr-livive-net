# Architecture — end-to-end PADR → PACT pipeline

PADR turns a source dataset into a small, verifiable artifact set; PACT turns
those artifacts back into the exact canonical source bytes. The split is
deliberate: the producer and the decoder can evolve independently as long as
both honour the [wire contract](../../ll-pact-livive-net/docs/WIRE-CONTRACT.md).

## Pipeline

```text
  SOURCE
  ├─ SQLite dump ......... grail.db (15 tables)
  └─ canonical JSON ...... commit_event.min.json / grail.full.origin.json
          │
          │  PADR producer  (this repo, tools/)
          │    reduce: tokens, typed cells, COLD_ID, multi-table pack
          ▼
  ┌──────────────────────────────────────────────────────────┐
  │ PACT artifacts                                           │
  │   pack      commit_event.pact      grail.full.pact       │  PACT/0.1 / PACT/0.2
  │   sidecar   sha_sidecar.bin        grail.full.sha_sidecar.bin
  │   manifest  manifest.json          manifest.json         │  audit record
  └──────────────────────────────────────────────────────────┘
          │
          │  ZIP -9  (transport only; not part of the format)
          ▼
  bundle.zip  ──► store / ship ──► client
          │
          │  unzip     (nsc::zip,      no_std)
          │  inflate   (nsc::inflate,  no_std)
          │  decode    (pact-core,     no_std)  ← PACT repo
          ▼
  canonical JSON bytes
  {"tables":{"anchor":[...], ...}}  /  [ {...}, ... ]
          │
          │  verify gates
          ▼
  ACCEPT  (MATCH=true, hashes equal)  |  REJECT
```

## Two-repo split

| Stage | Repo | Code |
|---|---|---|
| reduce | PADR | `tools/reduce_restore.py` (PACT/0.1), `tools/grail_full_pact.py` (PACT/0.2) |
| drift guard | PADR | `tools/check_producer_sync.py` (vendored producer vs PACT) |
| transport | PACT | `codec/nsc` (deflate + ZIP, `no_std`) |
| decode | PACT | `codec/pact-core` (`no_std`, allocation-free, v1/v2 auto-detect) |
| wasm bridge | PACT | `codec/pact-wasm` (`pact_alloc` / `pact_restore_pack` / `pact_restore_zip`) |
| canonical contract | PACT | [`docs/WIRE-CONTRACT.md`](../../ll-pact-livive-net/docs/WIRE-CONTRACT.md) |

PADR never re-implements the decoder for acceptance. Its in-script round-trip
is a producer self-check; the independent gate is
`codec/pact-core/examples/restore.rs` (or `pact-wasm/examples/verify.mjs`).

## Lazy-sidecar rule

The pack stores SHA cells as `tag 2 + local_id`; the 20-byte SHA values live in
the sidecar at `sidecar[local_id*20 .. +20]`.

- A client that only needs local handles (graph/UI) can use the pack **without
  the sidecar** — the pack still references the IDs.
- A client that needs canonical SHA strings must fetch the sidecar and
  materialize them.
- The pack embeds `sha256(sidecar)`. `pact-core` checks
  `sidecar.len() == n_shas * 20` and the embedded hash **before emitting any
  output**, so a tampered or truncated sidecar fails closed even if
  `manifest.json` is missing.

## Verification gates

| Gate | Where | Check |
|---|---|---|
| G1 producer round-trip | `tools/*` | rebuild cold/origin JSON in-process (`ROUND_TRIP_OK`, `PACT_ROUND_TRIP_OK`) |
| G2 sidecar size | `pact-core` | `sidecar.len() == n_shas * 20` |
| G3 sidecar commitment | `pact-core` | `sha256(sidecar)` == hash embedded in pack |
| G4 manifest hashes | `manifest.json` / audit | `sha_sidecar_sha256`, `pact_sha256`, `pact_bytes`, `origin_sha256`, `cold_sha256`, per-table `rows`/`cols` |
| G5 canonical byte equality | `pact-core` / eval | `restore(pack, sidecar)` == canonical origin JSON, `MATCH=true` |
| G6 canonicalization | producer + decoder | `json.dumps(obj, ensure_ascii=False, separators=(",",":"))`, no trailing newline |
| G7 producer drift | `tools/check_producer_sync.py` | vendored `grail_full_pact.py` byte-identical to PACT copy |

Canonicalization is pinned, so `\n`, escaping, key order (PACT column order),
and float formatting (raw Python `repr` token) round-trip exactly.

## Artifact naming

| Dataset | Pack | Sidecar | Manifest | canonical source |
|---|---|---|---|---|
| `commit_event` (PACT/0.1) | `commit_event.pact` | `sha_sidecar.bin` | `manifest.json` | `commit_event.min.json` |
| full `grail.db` (PACT/0.2) | `grail.full.pact` | `grail.full.sha_sidecar.bin` | `manifest.json` | `grail.full.origin.json` |

The wasm `pact_restore_zip` resolves ZIP entries by these known names first,
then falls back to the first `*.pact` / `*.bin` entry.

## Related docs

- [`PADR.md`](PADR.md) — process contract, artifacts, 0.1 vs 0.2, CLI.
- [`verification.md`](verification.md) — manifest checks + reproduction commands.
- [`interop.md`](interop.md) — ZIP/NSC/PACT interop.
- [`wire-contract-ref.md`](wire-contract-ref.md) — pointer to the canonical contract.
- [`evals/end-to-end.md`](evals/end-to-end.md), [`evals/grail-full-db.md`](evals/grail-full-db.md) — measured evidence.
