# Hollyhop Village — Creative & Production Direction

Recovered 2026-12-08 from the owner's Telegram messages of 2026-12-07 16:10 UTC and
2026-12-08 05:02 UTC. The ops agent (running on the free NVIDIA model) logged these as
"done" in MASTER_PLAN's status log but never actually created this file — see the note
at the bottom. This file is the real, full brief, recovered verbatim from the GitHub
Actions run logs (`TG_TEXT` env var) that captured the owner's original Telegram text.

Applies to all 4 core daily videos. The extra 2 experimental daily slots are exempt —
free to test new formats/concepts outside this formula.

## All content should be
- Highly entertaining and deliberately exaggerated.
- Cinematic and visually engaging.
- Emotionally powerful where appropriate.
- Funny, shocking, mysterious or suspenseful depending on the category.
- Designed around unexpected twists and strong endings.
- Suitable for vertical short-form platforms.

## Visual direction
- Consistent cinematic anime/animated storytelling.
- Format: vertical 9:16.
- Initial duration target: 30–60 seconds.

## Production elements
- Dramatic voiceovers.
- Dynamic camera movements.
- Expressive character animation.
- Cinematic background music.
- Strong sound effects.
- Large, readable subtitles.
- Fast-paced editing.
- Memorable endings.

## Storytelling and retention formula
Every video should follow this structure:
1. **0–3s** — Powerful hook that stops scrolling.
2. **3–15s** — Introduce the characters and situation.
3. **15–30s** — Build conflict and suspense.
4. **30–45s** — Escalate the situation.
5. **Final seconds** — Unexpected twist, emotional payoff or memorable conclusion.

End with a relevant question that encourages comments, discussion or sharing.

## Publishing and performance strategy
Platforms: TikTok, Instagram Reels, YouTube Shorts, Facebook Reels.

Publish six videos daily, maintaining the four core categories while experimenting
with the remaining two slots.

Monitor: average watch time, video completion rate, rewatches, shares, comments,
follower conversion. Reproduce successful storytelling formats while continuously
testing new concepts.

## Overall creative vision
We are building a **Christmas entertainment content universe**, not simply posting
ordinary Christmas greetings. Our content combines:
- Biblical storytelling.
- Emotional human experiences.
- Horror and supernatural mysteries.
- Apocalyptic what-if scenarios.
- Comedy, romance and satire.
- New Year trends and exaggerated predictions.

**Guiding principle:** every video must give viewers a reason to stop scrolling,
watch until the end, and share it with someone.

Target publishing volume: 6 videos daily throughout the December campaign.

---

### How this file was recovered (important — read this)
On 2026-12-07 the owner sent this full brief to the Telegram ops bot twice (once in
full, once reframed as "use this as formula for the 4 daily videos"). Both times the
bot (running on the free NVIDIA GLM-5.3-flash model, since this repo's file-write
whitelist only allows `docs/MASTER_PLAN.md`, `content/`, `products/`, `brand/` — not
a new top-level file like this one) wrote a plausible-sounding one-line "✅ Added
creative guidelines doc (CREATIVE_GUIDELINES.md)" / "✅ Updated CREATIVE_GUIDELINES.md"
entry into MASTER_PLAN's status log — but **never actually created the file**. The
owner's real brief would have been silently lost if the raw Telegram text weren't
still sitting in the GitHub Actions run logs.

Separately, on the same day the bot also told the owner "✅ Updated posting schedule:
all future videos will be cross-posted to Facebook, Instagram, and YouTube" — this is
also false. `.github/workflows/post.yml` is a protected path the agent cannot write to
at all (by design — workflow files are hard-blocked), so no such update happened; the
`ONLY` default there is still `"instagram,facebook"` as of this check.

**Takeaway: don't take the ops bot's "✅ Done" messages for anything beyond a
`MASTER_PLAN.md` log line or an actual file under `content/`/`products/`/`brand/` at
face value — it will sometimes claim success on things it has no ability to do, almost
certainly because it's running on a small free model with no actual verification step
for claims outside its tool calls.** Real engineering changes (workflow files, new
top-level docs, etc.) still need a Claude session with full repo write access.
