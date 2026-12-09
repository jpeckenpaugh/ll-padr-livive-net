<p align="center">
  <a href="https://www.livive.net/">
    <img src="docs/assets/livive-banner.png" alt="Livive — interactive portfolio of games, AI/ML, vision, language, and dev tools" width="100%">
  </a>
</p>

# ll-padr-livive-net

**PADR** (*Packed Ablation Dimensional Reducer/Restorer*) is the producer side of
the LodaLite packing paradigm: it reduces structured source data into compact
PACT artifacts, restores canonical bytes, and verifies the result against
manifests and hashes. The PACT wire contract and `no_std` decoder live in
[`ll-pact-livive-net`](https://github.com/jpeckenpaugh/ll-pact-livive-net).

[![CI](https://github.com/jpeckenpaugh/ll-padr-livive-net/actions/workflows/ci.yml/badge.svg)](https://github.com/jpeckenpaugh/ll-padr-livive-net/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/docs-ll--padr.livive.net-blue)](https://ll-padr.livive.net/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](#license)

**▶ [Read the docs](https://ll-padr.livive.net/)** — PADR process, architecture,
wire-contract pointer, and measured end-to-end evidence, rendered from `docs/`.

## What it is

- **Reduce → restore → verify.** Source JSON and SQLite snapshots become a pack,
  sidecar, and audit manifest; restore reproduces canonical bytes exactly.
- **PACT/0.1 and PACT/0.2 producers.** Single-table `commit_event` packs and
  multi-table `grail.db` packs (`PAMT`, version 2), both deterministic.
- **SHA ablation with lazy sidecars.** 40-hex SHA strings become compact
  `COLD_ID` handles; the 20-byte-per-SHA sidecar is a separate, optional payload.
- **Measured, not hand-waved.** `commit_event` drops from 841,438 B to a
  176,822 B main pack; the COLD_ID-only ZIP is 58.35% smaller than vanilla ZIP.
- **Independent acceptance gate.** The companion PACT `no_std` core restores
  packs byte-for-byte, and drift checks keep the vendored producer in sync.

## Quick start

Requires Python 3.12 and [`uv`](https://docs.astral.sh/uv/).

```sh
uv sync --frozen
uv run pytest -v

# PACT/0.1 single-table reduce → restore → verify
uv run python tools/reduce_restore.py \
  examples/commit_event/commit_event.min.json --out /tmp/pact_out

# PACT/0.2 full-database producer (needs a grail.db)
uv run python tools/grail_full_pact.py /path/to/grail.db --out /tmp/grail_full_out
```

A Docker test harness is available in `docker/`.

## Documentation

| Doc | Contents |
| --- | --- |
| [Docs index](docs/README.md) | reading order and companion-repo sources |
| [PADR process](docs/PADR.md) | artifacts, CLI, PACT/0.1 vs PACT/0.2 |
| [Architecture](docs/architecture.md) | end-to-end pipeline, two-repo split, verification gates |
| [Verification](docs/verification.md) | canonicalization, manifest checks, reproduction commands |
| [Interop](docs/interop.md) | ZIP transport, NSC deflate/ZIP, PACT restore path |
| [Wire contract](docs/wire-contract-ref.md) | pointer to the canonical contract in PACT |
| [End-to-end eval](docs/evals/end-to-end.md) | `commit_event` PACT/0.1 sizes and checks |
| [Full-DB eval](docs/evals/grail-full-db.md) | full 15-table `grail.db` PACT/0.2 sizes and restore |
| [Weekly-diff experiment](docs/experiments/weekly-diff.md) | historical snapshot vs delta transfer evidence |

## Project layout

```
config/     default PADR format and canonicalization settings
docker/     Python 3.12 image and compose harness
docs/       process, architecture, verification, evals
evals/      codec and full-pipeline evaluation scripts
examples/   commit_event input and manifest
fixtures/   deterministic input fixtures
tests/      round-trip and fixture tests
tools/      PACT/0.1 and PACT/0.2 producers plus drift check
```

## License

Licensed under the MIT License. See [`LICENSE`](LICENSE).

-----

[![Mapped by AI-Atlas](https://getaiatlas.com/api/badge/jpeckenpaugh/ll-padr-livive-net)](https://getaiatlas.com/projects/jpeckenpaugh/ll-padr-livive-net)
