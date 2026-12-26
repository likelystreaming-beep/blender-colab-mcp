# Contributing to `blender-colab-mcp`

Thank you for your interest in contributing! Whether you are fixing a bug, improving Colab GPU compatibility, or extending the CLI scripts, your help is appreciated.

## How to Contribute

1. **Fork the repository** on GitHub (`likelystreaming-beep/blender-colab-mcp`).
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/<your-username>/blender-colab-mcp.git
   cd blender-colab-mcp
   ```
3. **Pick an issue**: Look for open issues labeled `good first issue` or browse [GOOD_FIRST_ISSUES.md](GOOD_FIRST_ISSUES.md) for starter ideas. Comment on an issue to let others know you are working on it.
4. **Create a feature branch**:
   ```bash
   git checkout -b feat/short-description
   ```
5. **Make your changes** and run the lightweight syntax checks before committing:
   ```bash
   python -m py_compile scripts/blender_headless_render.py scripts/colab_cli_submit.py
   python -m json.tool mcp/mcp_bridge_example.json > /dev/null
   python -m json.tool colab/Colab_Blender5_OPTIX_RIFE.ipynb > /dev/null
   ```
6. **Commit and push** your branch to your fork:
   ```bash
   git add .
   git commit -m "feat: short summary of your change"
   git push origin feat/short-description
   ```
7. **Open a Pull Request** against `main` with a clear description of what changed and how you tested it.

## Guidelines

- **Keep dependencies minimal**: Scripts under `scripts/` should rely on the Python standard library (and `bpy` only inside Blender headless scripts) so they run cleanly on low-spec machines.
- **No large binaries or personal data**: Never commit `.blend` scenes, rendered `.mp4` videos, API keys, or personal file paths. Use `/content/drive/MyDrive/blender_colab_jobs` for Drive path examples.
- **Preserve auto-unassign safety**: Any changes to `colab/Colab_Blender5_OPTIX_RIFE.ipynb` must keep `google.colab.runtime.unassign()` inside a `try / finally` block so GPU compute units are released even if a render fails.

## Community Standards

Be welcoming, constructive, and respectful in issues, code reviews, and discussions.
