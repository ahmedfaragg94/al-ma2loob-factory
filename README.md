# AL-MA2LOOB - 2D cloud test branch

This branch introduces the 2D production path. The original 3D Phase 1 files and workflow are retained as a fallback; they are not used by the new 2D workflow.

## 2D technical test
- GitHub Actions workflow: `.github/workflows/phase2-2d-test.yml`
- Renderer: `factory/render_character_2d.py` (layered Pillow compositor, no Blender and no 3D rendering)
- Output: 10 seconds, 720x1280 portrait, 120 unique frames at 12 fps, encoded to 24 fps.
- Delivery: sends the MP4 to Telegram using the existing `factory/send_telegram.py`.

## Required repository secrets
In Settings > Secrets and variables > Actions, configure:
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

The workflow is manual-only (`workflow_dispatch`). It does not publish to TikTok, create paid resources, or run on pushes/PRs. Do not run it until the owner explicitly approves the test.

## Important art limitation
The renderer now accepts layered transparent PNG artwork and a rig manifest. It refuses to render if the approved Adam artwork is missing or the owner approval flag is absent. See `assets/characters/adam/README.md` for the exact asset package and pivot format. The previous generic placeholder renderer is retained only as a diagnostic reference and is not called by the workflow.

## Original 3D test
The original `phase1-render-test` workflow and `factory/render_test.py` remain in this branch as a preserved fallback. The new 2D workflow does not call them.
