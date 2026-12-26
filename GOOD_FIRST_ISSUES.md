# Good First Issues

Copy-paste ready GitHub Issue drafts for new contributors. Every issue below is scoped to a single, self-contained PR and labeled `good first issue`.

---

### Issue 1: Add `--format` CLI flag (PNG, EXR, FFMPEG) to `blender_headless_render.py`

**Labels:** `good first issue`, `enhancement`

**Summary:**
Allow callers to pick the output image/video format (`PNG`, `OPEN_EXR`, `JPEG`, or `FFMPEG`) directly from the command line in `scripts/blender_headless_render.py`.

**Acceptance Criteria:**
- Add `--format` argument to `parse_args()` with sensible defaults (`PNG`).
- Configure `scene.render.image_settings.file_format` accordingly.
- Document the flag in `README.md`.

---

### Issue 2: Support frame-range slicing (`--frame-start`, `--frame-end`, `--frame-step`)

**Labels:** `good first issue`, `enhancement`

**Summary:**
Long animations can exceed a single Colab session. Add optional `--frame-start`, `--frame-end`, and `--frame-step` flags to `scripts/blender_headless_render.py` and `job_manifest.json`.

**Acceptance Criteria:**
- Override `scene.frame_start`, `scene.frame_end`, and `scene.frame_step` only when the corresponding flags are provided.
- Pass optional frame-range keys through `scripts/colab_cli_submit.py` into `job_manifest.json`.
- Passes `python -m py_compile`.

---

### Issue 3: Add `--exclude` glob filtering to `colab_cli_submit.py`

**Labels:** `good first issue`, `enhancement`

**Summary:**
When bundling asset folders with `--assets`, users may accidentally include `.blend1` backups or temporary cache files. Add an `--exclude` glob option to `scripts/colab_cli_submit.py`.

**Acceptance Criteria:**
- Accept repeatable `--exclude` patterns (defaulting to `*.blend1`, `__pycache__`, `.DS_Store`).
- Use `tarfile.TarFile.add(..., filter=...)` to skip matching paths.
- Log skipped file count in stdout.

---

### Issue 4: Add SHA-256 checksum verification for Colab job archives

**Labels:** `good first issue`, `reliability`

**Summary:**
Large `.tar.gz` uploads to Google Drive can occasionally sync partially. Compute a SHA-256 hash in `colab_cli_submit.py` and verify it in `colab/Colab_Blender5_OPTIX_RIFE.ipynb` before extraction.

**Acceptance Criteria:**
- Write a `.sha256` sidecar file or embed the hash in stdout during bundling.
- Add an optional checksum verification check in Cell 4 of `colab/Colab_Blender5_OPTIX_RIFE.ipynb`.
- Ensure the notebook remains valid JSON (`python -m json.tool`).

---

### Issue 5: Add unit tests for `colab_cli_submit.py` tarball and manifest generation

**Labels:** `good first issue`, `testing`

**Summary:**
Add a lightweight `unittest` suite (`tests/test_colab_cli_submit.py`) that verifies `build_tarball()` creates a valid `.tar.gz` archive containing the `.blend` file, `blender_headless_render.py`, and `job_manifest.json`.

**Acceptance Criteria:**
- Uses only Python standard library (`unittest`, `tempfile`, `tarfile`, `json`).
- Runs cleanly with `python -m unittest discover -s tests`.
- Does not require Blender or network access.

---

### Issue 6: Add GitHub Actions CI workflow for syntax and JSON validation

**Labels:** `good first issue`, `ci`

**Summary:**
Create `.github/workflows/ci.yml` to automatically run `python -m py_compile` on all Python scripts and `python -m json.tool` on all `.json` and `.ipynb` files on every push and pull request.

**Acceptance Criteria:**
- Triggers on `push` and `pull_request` to `main`.
- Runs on `ubuntu-latest` with Python 3.11+.
- Fails fast if any script has a syntax error or invalid JSON.

---

### Issue 7: Add configurable Blender download mirror and version check in Colab notebook

**Labels:** `good first issue`, `colab`

**Summary:**
In `colab/Colab_Blender5_OPTIX_RIFE.ipynb`, allow users to specify a custom mirror URL and verify the downloaded `.tar.xz` archive before extracting.

**Acceptance Criteria:**
- Add `BLENDER_MIRROR_BASE` parameter to Cell 1 (defaulting to `https://download.blender.org/release`).
- Print a clear error message if `wget` returns a non-zero exit code.
- Keep `google.colab.runtime.unassign()` intact in the `finally` block.

---

### Issue 8: Add optional Discord/Slack webhook notification before `runtime.unassign()`

**Labels:** `good first issue`, `enhancement`

**Summary:**
Notify the user when a cloud render finishes (or fails) right before Colab releases the GPU runtime.

**Acceptance Criteria:**
- Add an optional `WEBHOOK_URL` parameter (empty by default; never hardcoded) to Cell 1 of `colab/Colab_Blender5_OPTIX_RIFE.ipynb`.
- Send a lightweight `urllib.request` JSON POST inside the `finally` block before calling `runtime.unassign()`, catching any network errors so teardown is never blocked.

---

### Issue 9: Add a local MCP socket health-check script (`localhost:9876`)

**Labels:** `good first issue`, `mcp`

**Summary:**
Create `scripts/mcp_health_check.py` using Python's `socket` module to test whether the Blender MCP bridge is listening on `BLENDER_HOST` / `BLENDER_PORT` (default `localhost:9876`).

**Acceptance Criteria:**
- Reads `BLENDER_HOST` and `BLENDER_PORT` from environment variables with CLI flag overrides.
- Exits `0` if reachable and `1` with a helpful troubleshooting tip if not.
- Zero third-party dependencies.

---

### Issue 10: Add `--fps` and `--crf` encoding options for the FFmpeg & RIFE video pass

**Labels:** `good first issue`, `video`

**Summary:**
Expose source frame rate (`SOURCE_FPS`, default `30`) and H.264 quality (`FFMPEG_CRF`, default `18`) as form parameters in `colab/Colab_Blender5_OPTIX_RIFE.ipynb`.

**Acceptance Criteria:**
- Replace hardcoded `"30"` framerate with `str(SOURCE_FPS)` in the `ffmpeg` command.
- Pass `"-crf", str(FFMPEG_CRF)` to `ffmpeg`.
- Validate the notebook with `python -m json.tool`.
