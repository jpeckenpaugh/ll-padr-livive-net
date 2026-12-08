# Wire contract reference

The canonical, byte-level PACT/PADR wire contract is maintained in the
companion PACT repo:

- `ll-pact-livive-net/docs/WIRE-CONTRACT.md`

It defines:

- the layering (ZIP = transport, PACT = payload, SHA sidecar = lazy);
- PACT/0.1 single-table (`PACT`) and PACT/0.2 multi-table (`PAMT`) layouts;
- cell kinds (int, string, float-as-raw-token, sha-string);
- canonical JSON rules and escaping;
- sidecar-SHA256 verification;
- the `no_std` / wasm32 restore ABI (`codec/pact-core`, `codec/pact-wasm`).

This repo does not duplicate that document to avoid drift. PADR's job is to
**produce** packs that satisfy the contract and to **verify** them via the PACT
restorer.
