[![Livive](docs/assets/livive-banner.png)](https://www.livive.net/)

# ll-padr-livive-net (LodaLite PADR)

**PADR** (*Packed Ablation Dimensional Reducer/Restorer*) is the producer/workflow side of the LodaLite packing paradigm: it reduces source data to PACT artifacts, restores canonical source, and verifies byte-for-byte against manifests and hashes. PACT (the wire contract and `no_std` decoder) lives in [`ll-pact-livive-net`](https://github.com/jpeckenpaugh/ll-pact-livive-net).

## Quickstart

```bash
# Install dev dependencies & run tests
uv sync --frozen
uv run pytest -v

# Single-table reduce/restore/verify (PACT/0.1, commit_event)
uv run python tools/reduce_restore.py examples/commit_event/commit_event.min.json --out /tmp/pact_out
```

## Documentation

- [`docs/README.md`](docs/README.md) — Documentation index & reading order
- [`docs/PADR.md`](docs/PADR.md) — PADR process, artifacts, PACT/0.1 vs PACT/0.2, CLI
- [`docs/architecture.md`](docs/architecture.md) — End-to-end pipeline, two-repo split, verification gates
- [`docs/verification.md`](docs/verification.md) — Canonicalization, manifest checks, reproduction commands
- [`docs/interop.md`](docs/interop.md) — ZIP / NSC / PACT interop notes
- [`docs/wire-contract-ref.md`](docs/wire-contract-ref.md) — Pointer to the canonical wire contract in PACT
- [`docs/evals/end-to-end.md`](docs/evals/end-to-end.md) — `commit_event` end-to-end PACT/0.1 measurements
- [`docs/evals/grail-full-db.md`](docs/evals/grail-full-db.md) — Full `grail.db` pipeline measurements (PACT/0.2)

-----

[![Mapped by AI-Atlas](https://getaiatlas.com/api/badge/jpeckenpaugh/ll-padr-livive-net)](https://getaiatlas.com/projects/jpeckenpaugh/ll-padr-livive-net)
