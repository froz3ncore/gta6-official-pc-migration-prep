# Architecture

## Evidence workflow

1. An external tool exports a player's own Xbox cloud save files.
2. Preserve the exported metadata and the corresponding save data and header as a snapshot.
3. Use a separate save inspector to document container and payload observations against that snapshot.
4. Use `gta6_prep inventory` and `verify` to record and confirm the snapshot's file content. Use `pack` to produce a verified archive for local storage.
5. Once native official PC samples are available, inventory a PC snapshot and compare both layouts before investigating migration.

## Toolkit boundaries

`gta6_prep` operates on local files using Python's standard library. Its inventory stores relative paths, file sizes, SHA-256 hashes and optional provenance metadata. Structural comparison matches paths first and compares hashes for shared paths.

An evidence ZIP contains the generated `manifest.json` at its root plus the verified snapshot files at their relative paths. Packing occurs in a temporary location beside the output before the finished archive is published. On POSIX systems, the output filesystem must support hard links for no-overwrite publication.

The default policy rejects symlinks and known secret or game-asset filenames. Treat it as a safeguard against accidental inclusion. Review exported data and metadata separately, and keep archives private.

Xbox cloud access and save inspection are handled by [external tools](TOOLS.md). A future PC migration implementation depends on [native official samples and in-game validation](OFFICIAL_PC_CHECKLIST.md).
