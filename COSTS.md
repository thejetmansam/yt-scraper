# Thumbly Studio — Running Economics

Real costs per operation. Numbers sourced from 2026 provider dashboards; rounded.

---

## Per-thumbnail (4-pack generation)

### Image models (ensemble, 3 models × 6 concepts = 18 renders; top 4 per concept advance to overlay)
| Service | Call | Unit cost | Calls | Subtotal |
|---|---|---|---|---|
| fal.ai | Flux 1.1 Pro Ultra @ 1792×1024 | $0.06 | 6 | $0.36 |
| Replicate | justmalhar/flux-thumbnails-v2 | $0.04 | 6 | $0.24 |
| OpenAI | gpt-image-1.5 HD 1792×1024 | $0.17 | 6 | $1.02 |
| **Subtotal** | | | | **$1.62** |

### Aesthetic scoring (best-of-3 judgment per concept)
| Service | Call | Unit cost | Calls | Subtotal |
|---|---|---|---|---|
| OpenAI | gpt-4.1-mini vision | $0.003 | 18 | $0.054 |

### Face identity (if `--face` used)
| Service | Call | Unit cost | Calls | Subtotal |
|---|---|---|---|---|
| fal.ai | PuLID injection per plate | $0.03 | 4 | $0.12 |
| Replicate | FaceDetailer post-process | $0.02 | 4 | $0.08 |
| **Subtotal** | | | | **$0.20** |

### Upscale + color grade
| Service | Call | Unit cost | Calls | Subtotal |
|---|---|---|---|---|
| fal.ai | Real-ESRGAN 2× | $0.01 | 4 | $0.04 |
| fal.ai | cinematic LUT | $0.01 | 4 | $0.04 |

### Text overlay
| Service | Call | Unit cost | Calls | Subtotal |
|---|---|---|---|---|
| Templated.io | render per final | $0.02 | 4 | $0.08 |

### Concept generation + transcript analysis
| Service | Call | Unit cost | Calls | Subtotal |
|---|---|---|---|---|
| Anthropic | Claude Sonnet 4.5, ~8k in + 6k out extended thinking | ~$0.05 | 1 | $0.05 |
| Anthropic | transcript analyzer, ~3k in + 1k out | ~$0.02 | 1 | $0.02 |

### Multi-format export
| Service | Call | Unit cost | Calls | Subtotal |
|---|---|---|---|---|
| fal.ai | Real-ESRGAN 4K upscale | $0.02 | 4 | $0.08 |
| Runway | Gen-3 Turbo animated MP4 (2s loop, optional) | $0.20 | 4 | $0.80 |

---

## Per-thumbnail totals

| Tier | What's included | Cost |
|---|---|---|
| **Fast/faceless** (`--fast`, no animation) | image ensemble + scoring + overlay + upscale | ~$1.90 |
| **Standard** (with face, no animation) | fast + face stack | ~$2.10 |
| **Premium** (with face + animation) | standard + Runway MP4 | ~$2.90 |
| **Full kit 4-pack** (4 variants, premium) | — | **~$11.60** |

Without animated variants, a full 4-pack with face stack runs **~$8.40**.

---

## Per face training (one-time per person)

| Service | Call | Cost |
|---|---|---|
| Replicate | ostris/flux-dev-lora-trainer, 1500 steps | ~$3.00 |
| fal.ai | face bank build (12 expressions @ 1024px) | ~$0.72 |
| **Total** | | **~$3.72** |

PuLID-only (fast path): $0 training. Per-generation PuLID injection costs are included in the per-thumbnail numbers above.

---

## Per niche scrape (cron, Sunday 3am, per niche)

| Service | Call | Cost |
|---|---|---|
| Apify | youtube-scraper, top 50 videos | ~$0.30 |
| OpenAI | gpt-4.1-mini vision × 50 pattern analyses | ~$0.15 |
| Anthropic | Claude trend-report generation | ~$0.03 |
| **Weekly per niche** | | **~$0.48** |

Monthly: ~$2 per niche. For 3 niches: ~$6/mo.

---

## Fixed monthly (infrastructure)

| Service | Tier | Cost |
|---|---|---|
| n8n | self-hosted or existing Cloud plan (no new cost) | $0 added |
| Clerk | Free (10k MAU) | $0 |
| Vercel | Hobby (personal) or Pro ($20 if custom domain) | $0–$20 |
| Resend | Free (3k emails/mo) | $0 |
| Apify | $5/mo credit free tier (covered by per-scrape above) | $0 |
| Templated.io | Starter $19/mo (3k renders) if >100/mo free tier exceeded | $0–$19 |
| Google Drive | Your existing plan | $0 |
| **Fixed baseline** | | **$0–$40/mo** |

---

## Margin math (for client work)

If you charge clients **$250 per thumbnail 4-pack**:

- Revenue: $250
- Cost: ~$8.40 (with face, no animation)
- Gross profit: $241.60
- **Margin: 96.6%**

If you charge $500 per premium 4-pack with animation:

- Revenue: $500
- Cost: ~$11.60
- Gross profit: $488.40
- **Margin: 97.7%**

At 20 thumbnails/month per client × 1 client: $5,000 revenue, ~$232 cost.

---

## Cost controls

1. **Default `--fast` for exploration.** Skip Apify scrape + animation. Saves ~$0.80-$1.00 per 4-pack.
2. **Skip ensemble for testing.** Workflow exposes `--model fal` flag to use only fal.ai Flux Ultra — drops cost to ~$0.90/4-pack.
3. **Cache face banks.** Once generated, never regenerate. Saves $0.72/person after first generation.
4. **Set provider billing alerts.** Especially OpenAI ($0.17/HD image adds up fast) and Runway ($0.20/animation).
5. **Recraft and gpt-image-1.5 are swappable.** If fal.ai Flux Ultra scores highest in practice across 100 runs, drop the other two models to save ~$1.20/4-pack (keep as fallback only).

---

## Budget templates

| Use case | Volume | Monthly cost |
|---|---|---|
| Personal channel (10 thumbs/mo, fast tier) | 10 × $1.90 | **~$19** |
| Personal + 1 client (30 thumbs/mo, standard) | 30 × $8.40 | **~$252** |
| Agency (5 clients × 20 thumbs × premium) | 100 × $11.60 | **~$1,160** |

All numbers exclude fixed infra ($0–$40/mo).
