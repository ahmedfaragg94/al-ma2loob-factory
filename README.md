# AL-MA2LOOB - Phase 1 render test

Code only. No secrets, no personal data, no production files in this public repo.

## Setup (once)
1. Create a public repo and upload these files keeping the same folders.
2. In the repo: Settings > Secrets and variables > Actions > New repository secret
   - `TELEGRAM_BOT_TOKEN` (from BotFather)
   - `TELEGRAM_CHAT_ID` (your chat id with the bot; send the bot a message first)
3. Actions tab > `phase1-render-test` > Run workflow (samples = 16).

## What it measures
- Install time, seconds per frame at 8/16/32 samples, full 60-frame render,
  video size, estimated render minutes for a 30 s video (see the run Summary).
- Optional: tick `try_eevee` to test Eevee through xvfb (experiment B).

## Success criteria
- 60 frames in 20 min or less, video under 10 MB, arrives vertical on Telegram,
  no secret visible in logs.
