# ZIP / Codec Interop

This repo tracks PADR interop behavior; the reference no_std codec lives in
`../../ll-pact-livive-net/codec/nsc`, and the PACT restorer in
`../../ll-pact-livive-net/codec/pact-core`.

## PACT payloads over ZIP

- ZIP is transport only; PACT is the payload. A bundle holds the `.pact` pack,
  the `*.bin` SHA sidecar, and (optionally) `manifest.json`.
- PACT/0.1 (`PACT`, single table) is used for `commit_event`
  (`commit_event.pact` + `sha_sidecar.bin`); PACT/0.2 (`PAMT`, version 2,
  multi-table) is used for the full `grail.db` pipeline
  (`grail.full.pact` + `grail.full.sha_sidecar.bin`).
- Restore path: ZIP entry -> inflate (`nsc`) -> decode PACT (`pact-core`) ->
  canonical JSON, with the sidecar verified against the pack's embedded
  `sha256` before any output is emitted.
- The sidecar is lazy: clients that only need local handles can skip it.
  Emitting canonical JSON materializes SHA strings and therefore requires it.
- `--zip` restore is available in `../../ll-pact-livive-net/codec/pact-wasm`;
  entry names are resolved by known PADR names, then by `.pact` / `.bin`
  suffix.

See [`wire-contract-ref.md`](wire-contract-ref.md) (canonical: PACT
`docs/WIRE-CONTRACT.md` §4/§6).

## Round-trip through both sides

From the PADR repo root:

```bash
# PADR produces
python3 tools/grail_full_pact.py ../grail.db --out /tmp/grail_full_out
zip -9 -q /tmp/grail.full.zip /tmp/grail_full_out/grail.full.pact \
    /tmp/grail_full_out/grail.full.sha_sidecar.bin

# PACT restores raw pack, then ZIP bundle (wasm)
cd ../ll-pact-livive-net/codec/pact-wasm
cargo build --release --target wasm32-unknown-unknown
node examples/verify.mjs --pack /tmp/grail_full_out/grail.full.pact \
  --sidecar /tmp/grail_full_out/grail.full.sha_sidecar.bin \
  --expected /tmp/grail_full_out/grail.full.origin.json --zip /tmp/grail.full.zip
```

## Observed interop (NSC3/NSC4/NSC5)

- NSC3/NSC5 produce raw deflate (RFC 1951) and ZIP containers (method 8, CRC32) that `unzip -t/-p` accepts (byte-equal extraction).
- NSC4 inflates raw deflate blocks 0/1/2 and reads minimal ZIPs (methods 0/8), including system `zip -9` outputs (CRC/size verified).
- NSC5 is valid and ZIP-compatible, but currently larger than `zip -9` on larger/structured streams.

Measured NSC evidence (raw deflate bytes, 32 KiB window) is preserved in the
historical snapshot at the end of [`PADR.md`](PADR.md) and in the current
sibling copy `../../ll-pact-livive-net/docs/evals/codec-results.md`.

## Limits (current)

- ZIP reader: minimal/single-file oriented, no ZIP64, no encryption, no streamed data-descriptor handling.
- Inflate: raw deflate/zipped deflate payloads; no zlib/gzip wrapper parsing.
- NSC5: single/fixed block strategies as configured; fixed block split currently resets hash per block (no cross-block refs).
- PACT multi-entry bundles with several `*.pact` entries need explicit entry
  names (the wasm suffix fallback takes the first).

## Configurability

NSC5 exposes a runtime `SearchConfig` (chain depth, search targets, parse width/DP-lite, lazy matching, fixed block split, cost-model iterations). This allows constrained vs aggressive runs while preserving deterministic behavior.
