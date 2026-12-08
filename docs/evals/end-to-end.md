# End-to-end PADR eval (commit_event)

Source input: `examples/commit_event/commit_event.min.json` (841,438 B, minified, deterministic).

## PACT pack (semantic SHA stripping / COLD_ID)

From `tools/reduce_restore.py`:

| Artifact | Bytes |
|---|---:|
| Origin JSON (minified) | 841,438 |
| PACT main (`commit_event.pact`) | 176,822 |
| SHA sidecar (`sha_sidecar.bin`, 20B/SHA) | 106,480 |
| Manifest (`manifest.json`) | 514 |
| Vanilla JSON ZIP (`zip -9`) | 241,647 |
| PACT ZIP (main+sidecar+manifest) | 207,266 |
| COLD_ID-only ZIP (main+manifest, no sidecar) | 100,645 |

Checks:
- `ROUND_TRIP_OK=True`
- `BYTE_EQUAL_REBUILT_CANONICAL=True`
- sidecar SHA-256: `fa26bb0d5f04c34cf9dbeb7459379b4f9e77fcede308bf3cc3a7729319b717b5`

Decoder validation: the same `commit_event.pact` restores byte-identically via
the PACT `no_std` core (`ll-pact-livive-net/codec/pact-core`) and its wasm32
shim (`codec/pact-wasm`).

## Compression comparison (NSC5 balanced, 32 KiB, ZIP-compatible)

| Artifact | Raw | System `zip -9` | NSC5 balanced (raw deflate) |
|---|---:|---:|---:|
| Origin JSON | 841,438 | 243,118 | 251,135 |
| PACT main (SHAs stripped) | 176,822 | 101,396 | 115,150 |
| SHA sidecar (binary) | 106,480 | 106,680 | 106,550 |
| Manifest | 514 | 458 | 348 |

## Interpretation

- Stripping SHA1 strings to COLD_ID + binary sidecar is the dominant win (raw 841,438 -> 176,822 for main payload).
- SHA sidecar is incompressible (high entropy); keep 20B/SHA and hydrate lazily.
- Including sidecar vs not dominates size: 208,490 B (together) vs 101,832 B (COLD_ID-only).
- NSC5 is valid/ZIP-compatible but currently trails `zip -9` on larger structured streams; it beats NSC3 fixed substantially.
