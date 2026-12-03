# GTA VI Xbox-to-PC Save Migration

[简体中文](README.zh-CN.md)

This project aims to migrate GTA VI story saves from Xbox to the official PC release. The current toolkit inventories, verifies, archives, and compares local save exports with Python 3.11 or later. PC save conversion depends on validating native PC samples.

## What works today

| Step | Status |
|---|---|
| Export Xbox cloud saves | Use a separate Xbox export tool. See [tooling notes](docs/TOOLS.md). |
| Inspect Xbox save containers | External tools have been checked against a limited Xbox Series sample set. See [Xbox format notes](docs/XBOX_FORMAT.md). |
| Inventory, verify, archive, compare | The four commands below are available. |
| Build or import a PC save | Waiting on native official PC samples and a verified migration path. |

## Quick start

Start with a copy of your own exported Xbox save files under `evidence/xbox`. Keep any accompanying header, data, and export metadata together. Run the commands from the repository root.

```sh
python -m gta6_prep inventory --root evidence/xbox --label xbox-export --output artifacts/xbox.json
python -m gta6_prep verify --root evidence/xbox --manifest artifacts/xbox.json
python -m gta6_prep pack --root evidence/xbox --manifest artifacts/xbox.json --output artifacts/xbox.zip
```

- `inventory` records relative paths, byte counts, and SHA-256 hashes. Add `--metadata` to attach a JSON description of the export. [Metadata template](examples/source-metadata.example.json)
- `verify` identifies missing, changed, and unexpected files. Add `--output` to save a JSON report.
- `pack` creates an evidence ZIP and checks the archived file hashes before publishing it to the output path.

Keep outputs outside the evidence directory. The ZIP reserves the root name `manifest.json` for the generated inventory. A source file named `manifest.json` can stay in an export subdirectory.

## Compare an official PC export

Collect a native official PC save using the [sample checklist](docs/OFFICIAL_PC_CHECKLIST.md), then inventory your export and compare the manifests.

```sh
python -m gta6_prep inventory --root evidence/pc --label official-pc-export --output artifacts/pc.json
python -m gta6_prep compare --xbox artifacts/xbox.json --pc artifacts/pc.json --output artifacts/comparison.json
```

The comparison reports matching relative paths, matching hashes, and files unique to each export. Format compatibility and successful migration require separate validation in the official PC game.

## Development and data handling

```sh
python -m unittest discover -s tests -v
```

The toolkit uses the standard library. Installing with `python -m pip install -e .` also provides the `gta6-prep` command.

Keep save files, evidence ZIPs, tokens, and game assets local. Generated manifests can include an absolute source path and supplied metadata. Use synthetic fixtures and redacted logs when reporting an issue.

[Development status](docs/PROJECT_STATUS.md) · [Architecture](docs/ARCHITECTURE.md) · [MIT license](LICENSE)
