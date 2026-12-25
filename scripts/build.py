#!/usr/bin/env python3
"""Build minimal, balanced, and full template trees from additive SSOT layers.

Zero external dependencies (Python 3 stdlib only). Preserves executable bits via shutil.copy2.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ROOT / "templates"
DEFAULT_OUT = ROOT / "dist"

TIER_LAYERS: dict[str, tuple[str, ...]] = {
    "minimal": ("minimal",),
    "balanced": ("minimal", "balanced"),
    "full": ("minimal", "balanced", "full"),
}

SKIP_NAMES: set[str] = {".DS_Store", "Thumbs.db", "__pycache__"}
SKIP_SUFFIXES: tuple[str, ...] = (".pyc", ".pyo", ".swp", ".swo", "~")


def is_junk(path: Path) -> bool:
    if any(part in SKIP_NAMES for part in path.parts):
        return True
    return path.name.endswith(SKIP_SUFFIXES)


def validate_out_dir(out_dir: Path) -> Path:
    if out_dir.is_symlink():
        raise ValueError(f"Refusing to build into symlink output directory: {out_dir}")
    resolved = out_dir.resolve()
    home = Path.home().resolve()
    if (
        resolved == Path("/")
        or resolved == home
        or resolved == ROOT
        or ROOT.is_relative_to(resolved)
        or resolved.is_relative_to(TEMPLATES_DIR)
        or resolved.is_relative_to(ROOT / ".git")
        or resolved.is_relative_to(ROOT / "scripts")
    ):
        raise ValueError(f"Unsafe output directory (must not target /, $HOME, repo root, templates/, scripts/, or .git/): {resolved}")
    return resolved


def copy_layer(src_dir: Path, dst_dir: Path) -> None:
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Missing template layer directory: {src_dir}")
    for path in sorted(src_dir.rglob("*")):
        rel = path.relative_to(src_dir)
        if is_junk(rel):
            continue
        if path.is_symlink():
            raise ValueError(f"Symlinks are forbidden inside templates/: {path}")
        target = dst_dir / rel
        if path.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() or target.is_symlink():
                target.unlink()
            shutil.copy2(path, target)


def build_all(out_dir: Path) -> dict[str, Path]:
    safe_out = validate_out_dir(out_dir)
    safe_out.mkdir(parents=True, exist_ok=True)

    built: dict[str, Path] = {}
    for tier, layers in TIER_LAYERS.items():
        tier_out = safe_out / tier
        if tier_out.is_symlink():
            raise ValueError(f"Refusing to overwrite symlink tier output: {tier_out}")
        if tier_out.exists():
            shutil.rmtree(tier_out)
        tier_out.mkdir(parents=True, exist_ok=True)
        for layer in layers:
            copy_layer(TEMPLATES_DIR / layer, tier_out)
        built[tier] = tier_out
    return built


def main() -> int:
    parser = argparse.ArgumentParser(description="Build starter-harness tier distributions.")
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help="Output directory (default: dist/)",
    )
    args = parser.parse_args()
    built = build_all(args.out)
    for tier, path in built.items():
        count = sum(1 for p in path.rglob("*") if p.is_file())
        print(f"Built {tier:<8} -> {path} ({count} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
