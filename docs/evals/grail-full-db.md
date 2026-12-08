# Full `grail.db` pipeline eval (PACT/0.2)

Input: `grail.db` (SQLite, 2,338,816 B; 15 tables). SHA fields handled as a
COLD_ID sidecar: `commit_event.sha/tree_sha`, `anchor.sha/tree_sha`,
`burst.first_sha/last_sha`, `edge.src_sha` (9,651 occurrences, 5,324 unique
SHAs).

Script: `tools/grail_full_pact.py` — deterministic export, COLD replacement,
multi-table **PACT/0.2 (`PAMT`, version 2)** pack, SHA sidecar, and in-script
round-trip verification. The vendored copy is drift-checked against the PACT
source of truth by `tools/check_producer_sync.py`.

```bash
python3 tools/grail_full_pact.py /path/to/grail.db --out /tmp/grail_full_out
# TABLES 15
# SHA_COUNT 5324
# PACT_BYTES 609796
# COLD_ROUND_TRIP_OK True
# PACT_ROUND_TRIP_OK True
```

Or run the whole loop (produce + independent PACT restore) in one shot:

```bash
python3 evals/run_full_pact_eval.py --db ../grail.db --out /tmp/grail_full_eval
# "producer_rc": 0, "restore_rc": 0,
# "restore": {"SCRATCH_SLOTS": "4487", "CANONICAL_BYTES": "3367699", "MATCH": "true"},
# "ok": true
```

## Artifacts

| Artifact | Bytes |
|---|---:|
| Full raw/origin JSON (`grail.full.origin.json`) | 3,367,699 |
| Full COLD JSON (`grail.full.cold.json`, `sha` -> `$cold_sha`) | 3,081,660 |
| **PACT/0.2 pack (`grail.full.pact`)** | **609,796** |
| SHA sidecar (`grail.full.sha_sidecar.bin`, 20B/SHA, 5,324 unique) | 106,480 |
| Manifest (`manifest.json`) | 1,576 |

- origin sha256 `2e2f59e3033848d04c98a7d0343f97210f7ff830375f846d6e608180d017afc8`
- cold sha256 `308dc141fdf05e89221793a391eb6f56154c0ecb0e9573cec6b6b7a2023678b3`
- pack sha256 `4fbc6002afc79653b3388e05e8cd0f04a9067da5c507b83eb3f2febb62a3c6cf`
- sidecar sha256 `210a1f515447d12b18a405c6574c4b611d53b96da4805978ab635d24e6d8273d`

## Tables (rows × cols)

| Table | Rows | Cols |
|---|---:|---:|
| anchor | 1,262 | 11 |
| anchor_language | 9,491 | 5 |
| anchor_metric | 1,262 | 20 |
| burst | 1,262 | 10 |
| category | 8 | 5 |
| commit_event | 2,690 | 12 |
| crawl_item | 0 | 0 |
| crawl_run | 1 | 6 |
| edge | 1,223 | 10 |
| edge_span | 819 | 12 |
| meta | 3 | 2 |
| repo | 89 | 12 |
| repo_category | 125 | 5 |
| repo_tag_span | 704 | 9 |
| tag | 30 | 4 |

Cell kinds: int, string, float (stored as raw Python `repr`), sha-string.
`crawl_item` is empty; all-null columns (e.g. `repo.fork_parent_url`) encode as
nullable.

## Restore verification (PACT no_std core)

From the PADR repo root:

```bash
cd ../ll-pact-livive-net/codec/pact-core
cargo run --quiet --example restore -- \
  /tmp/grail_full_out/grail.full.pact \
  /tmp/grail_full_out/grail.full.sha_sidecar.bin \
  --expect /tmp/grail_full_out/grail.full.origin.json
# SCRATCH_SLOTS=4487
# CANONICAL_BYTES=3367699
# MATCH=true
```

## System ZIP vs reduce-only (informative)

| Artifact | Raw | System `zip -9` |
|---|---:|---:|
| Full raw JSON | 3,367,699 | 429,889 |
| Full COLD JSON | 3,081,660 | 253,214 |
| COLD JSON + sidecar + manifest bundle | 3,188,326 | 360,385 |
| Origin JSON + sidecar + manifest (redundant) | 3,474,365 | 536,719 |

## Takeaways

- Semantic SHA stripping reduces full DB JSON raw 3,367,699 -> 3,081,660 and zipped 429,889 -> 253,214.
- The binary PACT/0.2 pack is 609,796 B raw and restores to the exact origin bytes (`CANONICAL_BYTES=3367699`, `MATCH=true`).
- SHA sidecar remains incompressible; keep it lazy.
- COLD_ID-only transport is the key win when SHAs can be rehydrated.
- NSC5 is valid/ZIP-compatible but trails `zip -9` on this workload; configurable max mode regressed due fixed block-split hash reset.

See [`architecture.md`](../architecture.md) for the pipeline and
[`verification.md`](../verification.md#reproducing-the-evidence) for exact
reproduction commands.
