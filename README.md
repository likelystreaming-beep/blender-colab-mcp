# blender-colab-mcp

Offload heavy **Blender 5 Cycles OPTIX** renders and **Practical RIFE 60fps** frame interpolation from 4GB laptops to **Google Colab GPUs** — with guaranteed `google.colab.runtime.unassign()` teardown and a ready-to-use **Blender MCP** bridge.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Why This Exists

Low-RAM laptops (4GB–8GB) struggle to render Cycles scenes locally, and leaving a Colab GPU runtime idle burns through compute units. `blender-colab-mcp` gives you a lightweight, open-source pipeline to:

- **Build scenes locally** with AI assistance over a clean Blender MCP bridge (`localhost:9876`).
- **Bundle & dispatch** `.blend` scenes as compact tarballs to Google Drive (`/content/drive/MyDrive/blender_colab_jobs`).
- **Render headless on Colab GPUs** using Linux Blender 5 with automatic `OPTIX → CUDA → CPU` fallback.
- **Interpolate to 60fps** with an optional Practical RIFE pass.
- **Never waste compute units** thanks to a guaranteed `try / finally` block calling `google.colab.runtime.unassign()`.

## 3-Step Quickstart

### 1. Bundle your `.blend` scene

Use the lightweight bundler (Python standard library only) to package your scene and render manifest:

```bash
python scripts/colab_cli_submit.py \
  --scene ./my_scene.blend \
  --samples 64 \
  --res-x 1920 \
  --res-y 1080 \
  --drive-dir /content/drive/MyDrive/blender_colab_jobs \
  --dry-run
```

Upload the generated `.tar.gz` archive to `/content/drive/MyDrive/blender_colab_jobs` (or omit `--dry-run` when `google-colab-cli` is configured).

### 2. Run the Colab GPU Notebook

1. Upload or open [`colab/Colab_Blender5_OPTIX_RIFE.ipynb`](colab/Colab_Blender5_OPTIX_RIFE.ipynb) in Google Colab.
2. Select a GPU runtime (**Runtime → Change runtime type → T4 / L4 / A100**).
3. Update the job filename and render parameters in Cell 1, then choose **Runtime → Run all**.

The notebook mounts Drive, verifies the GPU, installs headless Linux Blender 5, renders with Cycles OPTIX, optionally runs Practical RIFE 60fps interpolation, saves outputs to `/content/drive/MyDrive/blender_colab_jobs/outputs/`, and releases the runtime automatically via `google.colab.runtime.unassign()`.

### 3. Connect the Blender MCP Bridge (Optional)

Copy [`mcp/mcp_bridge_example.json`](mcp/mcp_bridge_example.json) into your MCP client configuration and start your Blender MCP socket addon on `localhost:9876` to let AI coding assistants inspect and edit scenes before you submit a cloud render.

## Folder Layout

```text
blender-colab-mcp/
├── colab/
│   └── Colab_Blender5_OPTIX_RIFE.ipynb   # Headless Blender 5 OPTIX + RIFE 60fps notebook
├── mcp/
│   └── mcp_bridge_example.json           # Blender MCP server config template (localhost:9876)
├── scripts/
│   ├── blender_headless_render.py        # Parameterized bpy CLI renderer (OPTIX/CUDA/CPU)
│   └── colab_cli_submit.py               # Tarball bundler + google-colab-cli dispatcher
├── CONTRIBUTING.md                       # Contributor workflow & PR guidelines
├── GOOD_FIRST_ISSUES.md                  # Ready-to-claim starter issues
├── LICENSE                               # MIT License
└── README.md
```

## Contributing

Contributions are welcome! Check out [CONTRIBUTING.md](CONTRIBUTING.md) for setup instructions and browse [GOOD_FIRST_ISSUES.md](GOOD_FIRST_ISSUES.md) (or the GitHub Issues tab) for `good first issue` tasks.

## License

Released under the [MIT License](LICENSE).
