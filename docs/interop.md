# ZIP / Codec Interop

This repo tracks PADR interop behavior; the reference no_std codec lives in
`ll-pact-livive-net/codec/nsc`, and the PACT restorer in
`ll-pact-livive-net/codec/pact-core`.

## PACT payloads over ZIP

- ZIP is transport only; PACT is the payload. A bundle holds the `.pact` pack,
  the `*.bin` SHA sidecar, and (optionally) `manifest.json`.
- PACT/0.1 (`PACT`, single table) is used for `commit_event`; PACT/0.2
  (`PAMT`, multi-table) is used for the full `grail.db`.
- Restore path: ZIP entry -> inflate (`nsc`) -> decode PACT (`pact-core`) ->
  canonical JSON, with the sidecar verified against the pack's embedded
  `sha256` before any output is emitted.
- The sidecar is lazy: clients that only need local handles can skip it.
- `--zip` restore is available in `codec/pact-wasm`; entry names are resolved by
  known PADR names, then by `.pact` / `.bin` suffix.

See `docs/wire-contract-ref.md` (canonical: PACT `docs/WIRE-CONTRACT.md` §4/§6).

## Observed interop (NSC3/NSC4/NSC5)

- NSC3/NSC5 produce raw deflate (RFC 1951) and ZIP containers (method 8, CRC32) that `unzip -t/-p` accepts (byte-equal extraction).
- NSC4 inflates raw deflate blocks 0/1/2 and reads minimal ZIPs (methods 0/8), including system `zip -9` outputs (CRC/size verified).
- NSC5 is valid and ZIP-compatible, but currently larger than `zip -9` on larger/structured streams.

## Limits (current)

- ZIP reader: minimal/single-file oriented, no ZIP64, no encryption, no streamed data-descriptor handling.
- Inflate: raw deflate/zipped deflate payloads; no zlib/gzip wrapper parsing.
- NSC5: single/fixed block strategies as configured; fixed block split currently resets hash per block (no cross-block refs).
- PACT multi-entry bundles with several `*.pact` entries need explicit entry
  names (the wasm suffix fallback takes the first).

## Configurability

NSC5 exposes a runtime `SearchConfig` (chain depth, search targets, parse width/DP-lite, lazy matching, fixed block split, cost-model iterations). This allows constrained vs aggressive runs while preserving deterministic behavior.
