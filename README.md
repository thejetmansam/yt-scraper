# Thumbly Studio

Premium AI YouTube thumbnail generator built on n8n. Slack-triggered, ensemble-model generation, Flux LoRA + PuLID face identity, Templated.io text overlay, A/B testing automation, client portal.

Inspired by [Clickly](https://clicklyapp.com/offer) — built to agency-grade quality.

---

## What it does

```
/thumb https://youtube.com/watch?v=... --face james --count 4
```

In ~3 minutes:

1. Fetches video metadata + transcript
2. Looks up your trained face (PuLID zero-shot or LoRA)
3. Retrieves top-CTR references from weekly niche scrapes
4. Claude Sonnet 4.5 generates 12 concepts → top 6 advance
5. 3 image models render each concept in parallel (Flux Ultra + Recraft v3 + gpt-image-1.5)
6. GPT-4V aesthetic-scores every plate → best-of-3 per concept
7. Face identity injected via LoRA + PuLID + FaceDetailer
8. Real-ESRGAN upscale + cinematic LUT grade
9. Templated.io burns in headline text (branded template library)
10. Multi-format export: 1280×720, HD, 4K, square, vertical, animated MP4
11. Bundle uploaded to Google Drive, logged in n8n Data Tables
12. Slack thread delivery with approve/reject + regen buttons
13. Optional A/B deployment to YouTube Data API → cron polls CTR → auto-picks winner

---

## Status

| Phase | State |
|---|---|
| 1. Foundation (infra + scaffolding) | ⏳ In progress |
| 2. Intelligence layer (niche scrape, transcript analyze) | ⬜️ |
| 3. Face stack (add, train, bank) | ⬜️ |
| 4. Core generation (main pipeline) | ⬜️ |
| 5. A/B testing | ⬜️ |
| 6. Ops (weekly digest) | ⬜️ |
| 7. Client portal (Next.js) | ⬜️ |

---

## Repo layout

```
thumbly-n8n/                ← this repo (n8n workflows + project docs)
├── README.md
├── SETUP.md                step-by-step setup for all external accounts & credentials
├── COSTS.md                run economics
├── workflows/              exported n8n workflow JSON files (sync from n8n UI)
├── prompts/                Claude system prompts (concept strategist, GPT-4V scorer, weekly digest)
├── code/                   Pillow/DeepFace helpers (fallbacks, face validation)
├── templated-io/           docs for each Templated.io template + slot IDs
├── slack/                  Slack app manifest YAML (paste into api.slack.com)
└── data-tables/            n8n Data Table schemas (reference doc)

thumbly-portal/             ← separate repo (Next.js client portal, Phase 7)
```

---

## Quickstart

1. Complete **[SETUP.md](SETUP.md)** — create accounts, add credentials to n8n, configure Slack app.
2. Click Run on the bootstrap workflow in n8n → creates 4 Data Tables (idempotent).
3. Activate workflows as each phase ships.
4. Smoke test: `/thumb https://youtube.com/watch?v=dQw4w9WgXcQ --fast`

---

## Cost expectations

- **Per 4-pack thumbnail:** $6–$12 (Flux ensemble + face stack + overlays + upscale)
- **Per face LoRA train (one-time per person):** $3
- **Fixed monthly:** $0–$40 (Clerk + Vercel + Resend free tiers)

At agency rates ($200–500/thumbnail to clients), gross margin is 95%+.

---

## Plan reference

Full architecture lives in `/Users/jamesgurtnerjr./.claude/plans/rippling-pondering-gadget.md`.
