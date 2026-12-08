# Full `grail.db` pipeline eval

Input: `grail.db` (SQLite, 2,338,816 B; 15 tables). SHA fields handled as COLD_ID sidecar: `commit_event.sha/tree_sha`, `anchor.sha/tree_sha`, `burst.first_sha/last_sha`, `edge.src_sha` (9,651 occurrences, 5,324 unique SHAs).

Script: `tools/grail_full_pact.py` (deterministic JSON export, COLD replacement, sidecar, round-trip verification).

## SQLite DB file (binary)

| Artifact | Raw | System `zip -9` | NSC5 balanced | NSC5 max_combined |
|---|---:|---:|---:|---:|
| `grail.db` | 2,338,816 | 758,275 | 958,132 | 1,120,974 |

## Full DB exported as JSON (raw vs COLD_ID)

| Artifact | Raw | System `zip -9` | NSC5 balanced |
|---|---:|---:|---:|
| Full raw JSON | 3,367,699 | 429,889 | 506,304 |
| Full COLD JSON (`sha` -> `$cold_sha`) | 3,081,660 | 253,214 | 299,279 |
| SHA sidecar (20B/SHA, unique) | 106,480 | 106,680 | 106,554 |
| Manifest | 186 | 319 | 147 |

Round-trip (COLD JSON + sidecar -> rebuilt JSON == original JSON): **byte-equal true**.

## Bundles

| Bundle | Raw total | System `zip -9` |
|---|---:|---:|
| COLD JSON + sidecar + manifest | 3,188,326 | 360,385 |
| COLD_ID-only (no sidecar) | 3,081,846 | 253,512 |
| Origin JSON + sidecar + manifest (redundant) | 3,474,365 | 536,719 |

## Takeaways

- Semantic SHA stripping reduces full DB JSON raw 3,367,699 -> 3,081,660 and zipped 429,889 -> 253,214.
- SHA sidecar remains incompressible; keep it lazy.
- COLD_ID-only transport is the key win when SHAs can be rehydrated.
- NSC5 is valid/ZIP-compatible but trails `zip -9` on this workload; configurable max mode regressed due fixed block-split hash reset.
