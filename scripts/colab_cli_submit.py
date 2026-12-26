"""Lightweight tarball bundler and google-colab-cli job dispatch helper.

Packages a .blend scene, optional extra assets, render manifest, and the
headless Blender render script into a .tar.gz archive ready for Google Colab.

Example:
    python scripts/colab_cli_submit.py \
        --scene ./scene.blend \
        --samples 64 \
        --res-x 1920 \
        --res-y 1080 \
        --drive-dir /content/drive/MyDrive/blender_colab_jobs \
        --dry-run
"""

from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path
from typing import List


DEFAULT_DRIVE_DIR = "/content/drive/MyDrive/blender_colab_jobs"
DEFAULT_NOTEBOOK = "colab/Colab_Blender5_OPTIX_RIFE.ipynb"


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Bundle a Blender scene into a tarball and submit it via google-colab-cli."
    )
    parser.add_argument(
        "--scene",
        required=True,
        help="Path to the local .blend scene file.",
    )
    parser.add_argument(
        "--assets",
        nargs="*",
        default=[],
        help="Optional extra asset files or directories to include in the tarball.",
    )
    parser.add_argument(
        "--archive",
        default="scene_job.tar.gz",
        help="Output tarball filename (default: scene_job.tar.gz).",
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=64,
        help="Cycles render samples recorded in job_manifest.json (default: 64).",
    )
    parser.add_argument(
        "--res-x",
        type=int,
        default=1920,
        help="Horizontal resolution in pixels (default: 1920).",
    )
    parser.add_argument(
        "--res-y",
        type=int,
        default=1080,
        help="Vertical resolution in pixels (default: 1080).",
    )
    parser.add_argument(
        "--engine",
        default="CYCLES",
        choices=["CYCLES", "BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"],
        help="Render engine (default: CYCLES).",
    )
    parser.add_argument(
        "--drive-dir",
        default=DEFAULT_DRIVE_DIR,
        help=f"Target Google Drive folder for Colab jobs (default: {DEFAULT_DRIVE_DIR}).",
    )
    parser.add_argument(
        "--notebook",
        default=DEFAULT_NOTEBOOK,
        help=f"Colab notebook path to dispatch (default: {DEFAULT_NOTEBOOK}).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Build the tarball and print the dispatch command without executing google-colab-cli.",
    )
    return parser.parse_args(argv)


def build_tarball(
    scene_path: Path,
    archive_path: Path,
    extra_assets: List[Path],
    manifest: dict,
    render_script_path: Path,
) -> Path:
    """Create a compressed .tar.gz job bundle with manifest and headless render script."""
    archive_path.parent.mkdir(parents=True, exist_ok=True)

    with tarfile.open(archive_path, "w:gz") as tar:
        tar.add(scene_path, arcname=scene_path.name)

        if render_script_path.exists():
            tar.add(render_script_path, arcname=render_script_path.name)

        for asset in extra_assets:
            if not asset.exists():
                raise FileNotFoundError(f"Asset path not found: {asset}")
            tar.add(asset, arcname=asset.name)

        manifest_bytes = json.dumps(manifest, indent=2).encode("utf-8")
        info = tarfile.TarInfo(name="job_manifest.json")
        info.size = len(manifest_bytes)
        tar.addfile(info, io.BytesIO(manifest_bytes))

    return archive_path


def dispatch_colab_job(
    archive_path: Path,
    notebook_path: str,
    drive_dir: str,
    dry_run: bool,
) -> int:
    """Dispatch the bundled job using google-colab-cli (or print command in dry-run mode)."""
    cmd = [
        "google-colab-cli",
        "run",
        "--notebook",
        notebook_path,
        "--upload",
        str(archive_path),
        "--dest",
        drive_dir,
    ]

    if dry_run:
        print("[submit] Dry-run enabled. Tarball is ready at:", archive_path)
        print("[submit] Command:", " ".join(cmd))
        return 0

    cli_bin = shutil.which("google-colab-cli")
    if cli_bin is None:
        print(
            "[submit] 'google-colab-cli' was not found in PATH.\n"
            f"Upload '{archive_path}' manually to '{drive_dir}' in Google Drive, "
            f"then open '{notebook_path}' in Google Colab.",
            file=sys.stderr,
        )
        return 1

    print("[submit] Dispatching job:", " ".join(cmd))
    result = subprocess.run(cmd)
    return result.returncode


def main(argv: List[str] | None = None) -> int:
    args = parse_args(argv)
    scene_path = Path(args.scene).resolve()
    if not scene_path.exists():
        print(f"Error: Scene file not found: {scene_path}", file=sys.stderr)
        return 1

    archive_path = Path(args.archive).resolve()
    extra_assets = [Path(p).resolve() for p in args.assets]
    render_script_path = Path(__file__).resolve().parent / "blender_headless_render.py"

    manifest = {
        "scene": scene_path.name,
        "samples": args.samples,
        "res_x": args.res_x,
        "res_y": args.res_y,
        "engine": args.engine,
        "drive_dir": args.drive_dir,
    }

    build_tarball(
        scene_path=scene_path,
        archive_path=archive_path,
        extra_assets=extra_assets,
        manifest=manifest,
        render_script_path=render_script_path,
    )
    print(f"[submit] Created job archive: {archive_path} ({archive_path.stat().st_size} bytes)")

    return dispatch_colab_job(
        archive_path=archive_path,
        notebook_path=args.notebook,
        drive_dir=args.drive_dir,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    raise SystemExit(main())
