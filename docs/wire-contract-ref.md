# Wire contract reference

The canonical, byte-level PACT/PADR wire contract is maintained in the
companion PACT repo:

- [`../../ll-pact-livive-net/docs/WIRE-CONTRACT.md`](../../ll-pact-livive-net/docs/WIRE-CONTRACT.md)

It defines:

- the layering (ZIP = transport, PACT = payload, SHA sidecar = lazy);
- PACT/0.1 single-table (`PACT`, `commit_event.pact` + `sha_sidecar.bin`) and
  PACT/0.2 multi-table (`PAMT`, version 2, `grail.full.pact` +
  `grail.full.sha_sidecar.bin`) layouts;
- cell kinds (int, string, float-as-raw-token, SHA-string);
- canonical JSON rules and escaping;
- sidecar-SHA256 verification before output;
- the `no_std` / wasm32 restore ABI (`../../ll-pact-livive-net/codec/pact-core`,
  `../../ll-pact-livive-net/codec/pact-wasm`).

This repo does not duplicate that document to avoid drift. PADR's job is to
**produce** packs that satisfy the contract and to **verify** them via the PACT
restorer. See [`architecture.md`](architecture.md) for the end-to-end pipeline
and [`verification.md`](verification.md) for the acceptance gates.
