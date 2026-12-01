"""Safe, deterministic evidence inventory, verification, packaging and comparison."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import BinaryIO, Iterable, Iterator

SCHEMA_VERSION = 1
DEFAULT_MAX_FILE_BYTES = 256 * 1024 * 1024
FORBIDDEN_PARTS = {
    ".git",
    "victory-slots",
    "victory_slots",
    "whiplash",
    "tokens",
    "credentials",
}
FORBIDDEN_NAMES = {
    "session.json",
    "token.json",
    "tokens.json",
    "credentials.json",
    ".env",
    "id_rsa",
    "id_ed25519",
}
FORBIDDEN_SUFFIXES = {".exe", ".dll", ".rpf", ".pem", ".pfx", ".key"}


class PrepError(ValueError):
    """Raised when evidence does not satisfy the preparation-pack policy."""


@dataclass(frozen=True)
class Policy:
    max_file_bytes: int = DEFAULT_MAX_FILE_BYTES
    forbid_compatibility_layers: bool = True
    forbid_secrets_and_game_assets: bool = True


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _sha256_stream(handle: BinaryIO) -> str:
    digest = hashlib.sha256()
    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
        digest.update(chunk)
    return digest.hexdigest()


def sha256_file(path: Path) -> str:
    with path.open("rb") as handle:
        return _sha256_stream(handle)


def _relative_posix(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def validate_relative_path(value: str) -> str:
    """Reject absolute paths, traversal, empty segments and Windows drive paths."""
    if not isinstance(value, str) or not value or "\x00" in value or "\\" in value:
        raise PrepError(f"Unsafe relative path: {value!r}")
    pure = PurePosixPath(value)
    raw_parts = value.split("/")
    if pure.is_absolute() or any(part in {"", ".", ".."} for part in raw_parts):
        raise PrepError(f"Unsafe relative path: {value!r}")
    if ":" in pure.parts[0]:
        raise PrepError(f"Drive-qualified path is not allowed: {value!r}")
    return value


def assert_allowed_path(relative: str, policy: Policy = Policy()) -> None:
    relative = validate_relative_path(relative)
    pure = PurePosixPath(relative)
    parts = {part.lower() for part in pure.parts}
    name = pure.name.lower()
    suffix = pure.suffix.lower()
    if policy.forbid_compatibility_layers and parts & FORBIDDEN_PARTS:
        raise PrepError(f"Compatibility-layer or VCS path is not allowed: {relative}")
    if policy.forbid_secrets_and_game_assets:
        if name in FORBIDDEN_NAMES or suffix in FORBIDDEN_SUFFIXES:
            raise PrepError(f"Secret or game-asset path is not allowed: {relative}")
        if name.startswith(".env") or name.endswith((".token", ".secret")):
            raise PrepError(f"Secret-like path is not allowed: {relative}")


def _iter_files(root: Path, policy: Policy, excluded: Iterable[Path]) -> Iterator[Path]:
    for directory, dirnames, filenames in os.walk(root, followlinks=False):
        current = Path(directory)
        kept_dirs = []
        for dirname in sorted(dirnames):
            candidate = current / dirname
            relative = _relative_posix(candidate, root)
            if candidate.is_symlink():
                raise PrepError(f"Symlink directories are not allowed: {relative}")
            if any(candidate == item or item in candidate.parents for item in excluded):
                continue
            try:
                assert_allowed_path(relative, policy)
            except PrepError:
                if policy.forbid_compatibility_layers and dirname.lower() in FORBIDDEN_PARTS:
                    continue
                if policy.forbid_secrets_and_game_assets and dirname.lower() in {"tokens", "credentials"}:
                    continue
                raise
            kept_dirs.append(dirname)
        dirnames[:] = kept_dirs
        for filename in sorted(filenames):
            candidate = current / filename
            if candidate.is_symlink():
                raise PrepError(f"Symlink files are not allowed: {_relative_posix(candidate, root)}")
            if any(candidate == item or item in candidate.parents for item in excluded):
                continue
            relative = _relative_posix(candidate, root)
            assert_allowed_path(relative, policy)
            yield candidate


def infer_role(relative: str) -> str:
    pure = PurePosixPath(relative)
    parts = {part.lower() for part in pure.parts}
    name = pure.name.lower()
    if "raw_atoms" in parts:
        return "xbox-cloud-atom"
    if "reconstructed" in parts or name in {"save game data", "save game header"}:
        return "xbox-container"
    if suffix_is(name, ".jsav"):
        return "decrypted-jsav"
    if suffix_is(name, ".json"):
        return "metadata"
    return "evidence"


def suffix_is(name: str, suffix: str) -> bool:
    return name.endswith(suffix)


def build_inventory(
    root: Path,
    label: str,
    *,
    policy: Policy = Policy(),
    excluded: Iterable[Path] = (),
    metadata: dict | None = None,
) -> dict:
    root = root.resolve()
    if not root.is_dir():
        raise PrepError(f"Evidence root is not a directory: {root}")
    excluded = tuple(path.resolve() for path in excluded)
    files = []
    for path in _iter_files(root, policy, excluded):
        relative = _relative_posix(path, root)
        size = path.stat().st_size
        if size > policy.max_file_bytes:
            raise PrepError(f"File exceeds size limit ({size} > {policy.max_file_bytes}): {relative}")
        files.append({
            "path": relative,
            "bytes": size,
            "sha256": sha256_file(path),
            "role": infer_role(relative),
        })
    files.sort(key=lambda item: item["path"])
    return {
        "schema": "gta6-evidence-inventory",
        "schemaVersion": SCHEMA_VERSION,
        "label": label,
        "createdAt": utc_now(),
        "root": str(root),
        "fileCount": len(files),
        "totalBytes": sum(item["bytes"] for item in files),
        "files": files,
        "metadata": metadata or {},
        "policy": {
            "maxFileBytes": policy.max_file_bytes,
            "forbidCompatibilityLayers": policy.forbid_compatibility_layers,
            "forbidSecretsAndGameAssets": policy.forbid_secrets_and_game_assets,
        },
    }


def validate_output_path(
    path: Path, *, evidence_root: Path | None = None, inputs: Iterable[Path] = ()
) -> Path:
    output = path.parent.resolve() / path.name
    target = output.resolve()
    if evidence_root is not None:
        root = evidence_root.resolve()
        if output.is_relative_to(root) or target.is_relative_to(root):
            raise PrepError(f"Output must be outside the evidence directory: {path}")
    if any(target == source.resolve() for source in inputs):
        raise PrepError(f"Output would overwrite an input file: {path}")
    return output


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".gta6-prep-", dir=path.parent) as directory:
        staged = Path(directory) / "output.json"
        staged.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        staged.replace(path)


def read_manifest(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PrepError(f"Cannot read manifest {path}: {exc}") from exc
    if value.get("schema") != "gta6-evidence-inventory" or value.get("schemaVersion") != SCHEMA_VERSION:
        raise PrepError(f"Unsupported manifest schema: {path}")
    if not isinstance(value.get("files"), list):
        raise PrepError(f"Manifest has no file list: {path}")
    seen = set()
    for item in value["files"]:
        relative = validate_relative_path(item.get("path", ""))
        if relative in seen:
            raise PrepError(f"Duplicate manifest path: {relative}")
        seen.add(relative)
        if not isinstance(item.get("bytes"), int) or item["bytes"] < 0:
            raise PrepError(f"Invalid byte count for {relative}")
        digest = item.get("sha256", "")
        if len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
            raise PrepError(f"Invalid SHA-256 for {relative}")
    return value


def verify_inventory(manifest: dict, root: Path, *, policy: Policy = Policy()) -> dict:
    root = root.resolve()
    if not root.is_dir():
        raise PrepError(f"Evidence root is not a directory: {root}")
    checked = []
    failures = []
    manifest_paths = set()
    for item in manifest["files"]:
        relative = validate_relative_path(item["path"])
        manifest_paths.add(relative)
        try:
            assert_allowed_path(relative, policy)
        except PrepError as exc:
            failures.append({"path": relative, "reason": str(exc)})
            continue
        path = root / relative
        if not path.is_file() or path.is_symlink():
            failures.append({"path": relative, "reason": "missing or symlink"})
            continue
        size = path.stat().st_size
        digest = sha256_file(path)
        if size != item["bytes"] or digest != item["sha256"]:
            failures.append({
                "path": relative,
                "reason": "content mismatch",
                "expectedBytes": item["bytes"],
                "actualBytes": size,
                "expectedSha256": item["sha256"],
                "actualSha256": digest,
            })
        else:
            checked.append(relative)
    for path in _iter_files(root, policy, ()):
        relative = _relative_posix(path, root)
        if relative not in manifest_paths:
            failures.append({"path": relative, "reason": "unlisted file"})
    return {
        "ok": not failures,
        "checkedFiles": len(checked),
        "failures": failures,
    }


def _verify_packed_files(staged: Path, manifest: dict, manifest_bytes: bytes) -> None:
    try:
        with zipfile.ZipFile(staged) as archive:
            if archive.read("manifest.json") != manifest_bytes:
                raise PrepError("Packed manifest does not match the evidence manifest")
            for item in manifest["files"]:
                info = archive.getinfo(item["path"])
                with archive.open(info) as handle:
                    if info.file_size != item["bytes"] or _sha256_stream(handle) != item["sha256"]:
                        raise PrepError(f"Packed file does not match manifest: {info.filename}")
    except (KeyError, zipfile.BadZipFile) as exc:
        raise PrepError(f"ZIP integrity check failed: {exc}") from exc


def create_evidence_zip(manifest: dict, root: Path, output: Path, *, policy: Policy = Policy()) -> dict:
    root = root.resolve()
    output = validate_output_path(output, evidence_root=root)
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"Refusing to overwrite existing ZIP: {output}")
    if any(item["path"].casefold() == "manifest.json" for item in manifest["files"]):
        raise PrepError("Evidence root contains manifest.json, a reserved ZIP entry")

    verification = verify_inventory(manifest, root, policy=policy)
    if not verification["ok"]:
        raise PrepError(f"Refusing to pack unverified evidence: {verification['failures']}")
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".gta6-prep-", dir=output.parent) as directory:
        staged = Path(directory) / "evidence.zip"
        with zipfile.ZipFile(
            staged, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6, strict_timestamps=False
        ) as archive:
            archive.writestr("manifest.json", manifest_bytes)
            for item in manifest["files"]:
                relative = validate_relative_path(item["path"])
                archive.write(root / relative, relative)
        _verify_packed_files(staged, manifest, manifest_bytes)
        result = {
            "output": str(output),
            "files": len(manifest["files"]),
            "bytes": staged.stat().st_size,
            "sha256": sha256_file(staged),
        }

        # Windows rename and POSIX hard links both refuse to replace an existing file.
        if os.name == "nt":
            staged.rename(output)
        else:
            os.link(staged, output)
    return result


def compare_inventories(xbox: dict, pc: dict) -> dict:
    left = {item["path"]: item for item in xbox["files"]}
    right = {item["path"]: item for item in pc["files"]}
    shared = sorted(left.keys() & right.keys())
    return {
        "schema": "gta6-platform-manifest-comparison",
        "schemaVersion": SCHEMA_VERSION,
        "createdAt": utc_now(),
        "xboxLabel": xbox.get("label"),
        "pcLabel": pc.get("label"),
        "exactMatches": [path for path in shared if left[path]["sha256"] == right[path]["sha256"]],
        "differentContent": [path for path in shared if left[path]["sha256"] != right[path]["sha256"]],
        "xboxOnly": sorted(left.keys() - right.keys()),
        "pcOnly": sorted(right.keys() - left.keys()),
        "note": "Manifest comparison is structural evidence only; it does not prove save compatibility.",
    }
