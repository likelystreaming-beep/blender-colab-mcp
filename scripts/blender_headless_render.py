"""Headless Blender 5 CLI render script with Cycles OPTIX/CUDA/CPU fallback.

Usage:
    blender --background --python scripts/blender_headless_render.py -- \
        --scene /content/work/scene.blend \
        --output /content/output/frame_ \
        --samples 64 \
        --res-x 1920 \
        --res-y 1080 \
        --engine CYCLES \
        --animation
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import List


def parse_args(argv: List[str]) -> argparse.Namespace:
    """Parse CLI arguments passed after Blender's '--' separator."""
    if "--" in argv:
        script_args = argv[argv.index("--") + 1 :]
    else:
        script_args = []

    parser = argparse.ArgumentParser(
        description="Headless Blender 5 render helper with Cycles OPTIX/CUDA/CPU fallback."
    )
    parser.add_argument(
        "--scene",
        required=True,
        help="Path to the .blend scene file to open and render.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Output file path or frame prefix (e.g. /content/output/frame_).",
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=64,
        help="Number of Cycles render samples (default: 64).",
    )
    parser.add_argument(
        "--res-x",
        type=int,
        default=1920,
        help="Horizontal output resolution in pixels (default: 1920).",
    )
    parser.add_argument(
        "--res-y",
        type=int,
        default=1080,
        help="Vertical output resolution in pixels (default: 1080).",
    )
    parser.add_argument(
        "--engine",
        default="CYCLES",
        choices=["CYCLES", "BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"],
        help="Render engine identifier (default: CYCLES).",
    )
    parser.add_argument(
        "--animation",
        action="store_true",
        help="Render full frame range animation instead of a single still frame.",
    )
    return parser.parse_args(script_args)


def configure_cycles_device(bpy_module, scene) -> str:
    """Configure Cycles compute backend with OPTIX -> CUDA -> CPU fallback."""
    prefs = bpy_module.context.preferences
    cycles_addon = prefs.addons.get("cycles")
    if cycles_addon is None:
        scene.cycles.device = "CPU"
        print("[render] Cycles addon preferences unavailable; using CPU.")
        return "CPU"

    cycles_prefs = cycles_addon.preferences

    for backend in ("OPTIX", "CUDA"):
        try:
            cycles_prefs.compute_device_type = backend
            cycles_prefs.get_devices()
            gpu_devices = [
                dev for dev in cycles_prefs.devices if getattr(dev, "type", "") != "CPU"
            ]
            if gpu_devices:
                for dev in cycles_prefs.devices:
                    dev.use = getattr(dev, "type", "") != "CPU"
                scene.cycles.device = "GPU"
                names = ", ".join(dev.name for dev in gpu_devices)
                print(f"[render] Cycles backend selected: {backend} ({names})")
                return backend
        except Exception as exc:
            print(f"[render] Backend {backend} unavailable ({exc}); trying fallback...")

    try:
        cycles_prefs.compute_device_type = "NONE"
    except Exception:
        pass
    scene.cycles.device = "CPU"
    print("[render] No OPTIX/CUDA GPU found; falling back to CPU.")
    return "CPU"


def main() -> int:
    args = parse_args(sys.argv)

    try:
        import bpy  # type: ignore
    except ImportError as exc:
        print(
            "Error: This script must be executed inside Blender "
            "(e.g. `blender --background --python scripts/blender_headless_render.py -- ...`).",
            file=sys.stderr,
        )
        raise SystemExit(1) from exc

    scene_path = os.path.abspath(args.scene)
    if not os.path.exists(scene_path):
        print(f"Error: Scene file not found: {scene_path}", file=sys.stderr)
        return 1

    print(f"[render] Opening scene: {scene_path}")
    bpy.ops.wm.open_mainfile(filepath=scene_path)

    scene = bpy.context.scene
    scene.render.engine = args.engine
    scene.render.resolution_x = args.res_x
    scene.render.resolution_y = args.res_y
    scene.render.resolution_percentage = 100

    output_dir = os.path.dirname(os.path.abspath(args.output))
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    scene.render.filepath = args.output

    if args.engine == "CYCLES":
        configure_cycles_device(bpy, scene)
        scene.cycles.samples = args.samples
        if hasattr(scene.cycles, "use_denoising"):
            scene.cycles.use_denoising = True

    print(
        f"[render] Starting render | engine={args.engine} "
        f"res={args.res_x}x{args.res_y} samples={args.samples} "
        f"animation={args.animation} output={args.output}"
    )
    bpy.ops.render.render(animation=args.animation, write_still=not args.animation)
    print("[render] Render finished successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
