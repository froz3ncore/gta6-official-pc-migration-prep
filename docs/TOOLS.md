# External Tools

This repository provides the local evidence CLI. The following projects are maintained separately.

| Tool | Role |
|---|---|
| [xbox-cloud-save-downloader](https://github.com/ardax12/xbox-cloud-save-downloader) | Export a player's Xbox cloud saves. |
| [Save Garage](https://github.com/NotHGM/save-garage) | Inspect Xbox save containers and payloads on supported builds. |
| [ViceHex](https://github.com/spk-c/ViceHex) | Inspect payloads and independently compare chunk structure. |

For the original Xbox build `1.0.2.1` observations, the recorded versions are [exporter v0.1.0](https://github.com/ardax12/xbox-cloud-save-downloader/releases/tag/v0.1.0), [Save Garage `23e0d51`](https://github.com/NotHGM/save-garage/commit/23e0d5159c810598eee459657c445e93b0c7563a), and [ViceHex `d122c85`](https://github.com/spk-c/ViceHex/commit/d122c85844764ba5f3dc2895e74489691af6c92a).

Check the upstream instructions and license for each tool. Record the exact tool versions or commits, the game build, and any flags used in the local sample metadata. Keep tool installation directories, login caches, and game data outside evidence directories.
