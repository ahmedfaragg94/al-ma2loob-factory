# AL-MA2LOOB - 2D cloud test branch

This branch introduces the 2D production path. The original 3D Phase 1 files and workflow are retained as a fallback; they are not used by the new 2D workflow.

## 2D technical test
- GitHub Actions workflow: `.github/workflows/phase2-2d-test.yml`
- Renderer: `factory/render_test_2d.py` (Pillow, no Blender and no 3D rendering)
- Output: 10 seconds, 720x1280 portrait, 120 unique frames at 12 fps, encoded to 24 fps.
- Delivery: sends the MP4 to Telegram using the existing `factory/send_telegram.py`.

## Required repository secrets
In Settings > Secrets and variables > Actions, configure:
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

The workflow is manual-only (`workflow_dispatch`). It does not publish to TikTok, create paid resources, or run on pushes/PRs. Do not run it until the owner explicitly approves the test.

## Important art limitation
The current renderer draws a clearly labelled generic technical placeholder. It is only to validate cloud frame generation, encoding, and Telegram delivery. It is NOT the approved Adam design and must NOT be treated as a character approval or published content.

The approved AL-MA2LOOB character artwork is not present in this repository. See `assets/characters/README.md` for the exact asset handoff expected before building the faithful character rig and animation.

## Original 3D test
The original `phase1-render-test` workflow and `factory/render_test.py` remain in this branch as a preserved fallback. The new 2D workflow does not call them.
