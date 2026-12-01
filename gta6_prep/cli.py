"""Command-line interface for platform-neutral GTA VI evidence preparation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import (
    Policy,
    PrepError,
    build_inventory,
    compare_inventories,
    create_evidence_zip,
    read_manifest,
    verify_inventory,
    write_json,
)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gta6-prep",
        description="Inventory, verify, pack and compare GTA VI save evidence without converting saves.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    inventory = sub.add_parser("inventory", help="Create a SHA-256 evidence manifest")
    inventory.add_argument("--root", type=Path, required=True, help="Evidence directory")
    inventory.add_argument("--label", required=True, help="For example xbox-1.0.2.1 or official-pc-build")
    inventory.add_argument("--output", type=Path, required=True, help="Output JSON manifest")
    inventory.add_argument("--max-file-mib", type=int, default=256)
    inventory.add_argument("--metadata", type=Path, help="Optional JSON object with provenance metadata")

    verify = sub.add_parser("verify", help="Verify a directory against a manifest")
    verify.add_argument("--manifest", type=Path, required=True)
    verify.add_argument("--root", type=Path, required=True)
    verify.add_argument("--output", type=Path, help="Optional JSON report")

    pack = sub.add_parser("pack", help="Create a verified ZIP evidence pack")
    pack.add_argument("--manifest", type=Path, required=True)
    pack.add_argument("--root", type=Path, required=True)
    pack.add_argument("--output", type=Path, required=True)

    compare = sub.add_parser("compare", help="Compare Xbox and official-PC manifests")
    compare.add_argument("--xbox", type=Path, required=True)
    compare.add_argument("--pc", type=Path, required=True)
    compare.add_argument("--output", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "inventory":
            metadata = {}
            if args.metadata:
                metadata = json.loads(args.metadata.read_text(encoding="utf-8"))
                if not isinstance(metadata, dict):
                    raise PrepError("Metadata file must contain a JSON object")
            output = args.output.resolve()
            root = args.root.resolve()
            excluded = (output,) if output == root or root in output.parents else ()
            manifest = build_inventory(
                root,
                args.label,
                policy=Policy(max_file_bytes=args.max_file_mib * 1024 * 1024),
                excluded=excluded,
                metadata=metadata,
            )
            write_json(output, manifest)
            result = {
                "ok": True,
                "manifest": str(output),
                "fileCount": manifest["fileCount"],
                "totalBytes": manifest["totalBytes"],
            }
        elif args.command == "verify":
            manifest = read_manifest(args.manifest)
            result = verify_inventory(manifest, args.root)
            if args.output:
                write_json(args.output, result)
        elif args.command == "pack":
            manifest = read_manifest(args.manifest)
            result = create_evidence_zip(manifest, args.root, args.output)
        elif args.command == "compare":
            result = compare_inventories(read_manifest(args.xbox), read_manifest(args.pc))
            write_json(args.output, result)
        else:
            raise PrepError(f"Unknown command: {args.command}")
    except (PrepError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
