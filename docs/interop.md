# ZIP / Codec Interop

This repo tracks PADR interop behavior; the reference no_std codec lives in `ll-pact-livive-net/codec/nsc`.

## Observed interop (NSC3/NSC4/NSC5)

- NSC3/NSC5 produce raw deflate (RFC 1951) and ZIP containers (method 8, CRC32) that `unzip -t/-p` accepts (byte-equal extraction).
- NSC4 inflates raw deflate blocks 0/1/2 and reads minimal ZIPs (methods 0/8), including system `zip -9` outputs (CRC/size verified).
- NSC5 is valid and ZIP-compatible, but currently larger than `zip -9` on larger/structured streams.

## Limits (current)

- ZIP reader: minimal/single-file oriented, no ZIP64, no encryption, no streamed data-descriptor handling.
- Inflate: raw deflate/zipped deflate payloads; no zlib/gzip wrapper parsing.
- NSC5: single/fixed block strategies as configured; fixed block split currently resets hash per block (no cross-block refs).

## Configurability

NSC5 exposes a runtime `SearchConfig` (chain depth, search targets, parse width/DP-lite, lazy matching, fixed block split, cost-model iterations). This allows constrained vs aggressive runs while preserving deterministic behavior.
