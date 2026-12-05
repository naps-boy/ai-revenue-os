# AI Revenue OS

Two brands, fully automated, $0 until revenue.
- **Brand A — Hollyhop Village:** cozy anime Christmas stories → Christmas printables on Whop.
- **Brand B — Services:** AI receptionist, WhatsApp automation, ad design → demos and sign-ups.

## How it runs (all free tiers)
| Part | Where | What |
|---|---|---|
| Content plan | `content/*.json` (from `build_week1.py`) | every video's shots, prompts, narration, caption |
| GPU clips | Kaggle notebook `pipeline/kaggle/generate.py` (T4 x2) | GPU0: video clips · GPU1: still images |
| Assembly | GitHub Actions CPU `pipeline/assemble.py` | voice (Kokoro), captions, hook, music → 1080x1920 MP4 |
| Posting | GitHub Actions `post.yml` → `pipeline/posting/post.py` | YouTube Shorts, Instagram Reels, Facebook Reels. TikTok by hand (API limit). |
| Always-on | Cloudflare Worker `worker/` + D1 | tracked links, lead form with call consent, Whop sales webhook, stats |
| Products | `products/` | free sampler PDF (built), full pack outline |

Live now:
- Worker: `https://ai-revenue-os.nova-workers-26.workers.dev` (root returns `ok`)
- D1 tables: leads, sales, posts, clicks

## Secrets (GitHub → Settings → Secrets and variables → Actions)
`KAGGLE_API_TOKEN`, `HF_TOKEN`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`,
`META_PAGE_TOKEN`, `META_PAGE_ID`, `META_IG_USER_ID`. Never commit keys; the master copy is the owner's `keys.txt`.

## Open questions to verify before first auto-post
1. YouTube: Google's docs disagree on whether uploads from an *unaudited* API project are forced to private.
   Test with one upload; if private, either publish from YouTube Studio by hand (1 click per video) or request the API audit.
2. Kaggle `machine_shape` value for T4 x2 in `kernel-metadata.json` — confirm on the first push.
3. Video model choice depends on the benchmark (see MASTER_PLAN status log).
