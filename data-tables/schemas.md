# n8n Data Tables — Schemas

Four tables hold all Thumbly state. Provisioned by the Bootstrap workflow (`q1a3uLlq68oMVgFn`).

---

## 1. `Faces`

Registry of trained face profiles.

| Column | Type | Notes |
|---|---|---|
| `name` | string | Unique. `james`, `james-pro`, `client-a-jane` |
| `method` | string | `pulid` (zero-shot, 1 selfie) or `lora` (trained, high fidelity) |
| `reference_image_url` | string | Drive URL of validated selfie (square-cropped, 1024+px face) |
| `lora_url` | string | Replicate model weights URL. Null unless `method=lora` |
| `trigger_word` | string | e.g. `jmsgtnr8k`. Injected into Flux prompts. Null for PuLID. |
| `face_bank_folder_url` | string | Drive folder with 12-expression reference bank |
| `status` | string | `queued` / `training` / `ready` / `failed` |
| `cost_usd` | number | $0 for PuLID, ~$3 for LoRA |
| `created_at` | date | Auto-set on first insert |

**Writers:** `face-add`, `face-train` (upsert by name), `face-bank-build` (update).
**Readers:** `generate-studio` (lookup by `--face <name>`).

---

## 2. `Requests`

One row per `/thumb` invocation.

| Column | Type | Notes |
|---|---|---|
| `request_id` | string | UUID, generated on creation |
| `youtube_url` | string | Source video URL |
| `youtube_title` | string | From YouTube Data API |
| `face_name` | string | Nullable — FK to `Faces.name` |
| `variant_count` | number | 4 / 6 / 12 |
| `style_flag` | string | Nullable — `fast` skips Apify reference lookup |
| `status` | string | `generating` / `delivered` / `failed` |
| `drive_folder_url` | string | Root folder for this request's bundle |
| `slack_user` | string | User ID of requester |
| `slack_channel` | string | Channel ID |
| `slack_thread_ts` | string | Parent message timestamp for threaded replies |
| `total_cost_usd` | number | Sum of Flux + Claude + Templated + upscale |
| `created_at` | date | |
| `delivered_at` | date | Set when status → delivered |

**Writers:** `generate-studio` (create + update).
**Readers:** `regenerate-variant` (look up original context), `client-weekly-digest`.

---

## 3. `Variants`

One row per generated thumbnail. 4–12 rows per Request.

| Column | Type | Notes |
|---|---|---|
| `variant_id` | string | UUID |
| `request_id` | string | FK → `Requests.request_id` |
| `variant_num` | number | 1..N |
| `concept_json` | string | Full Claude concept: {pattern, headline, palette, flux_prompt, overlay_layout} |
| `model_used` | string | `fal-flux-ultra` / `recraft-v3` / `gpt-image-1.5` / `justmalhar-flux-thumbs-v2` |
| `plate_url` | string | Pre-overlay image (raw Flux output) |
| `final_url` | string | Post-Templated.io final thumbnail (Drive URL) |
| `aesthetic_score` | number | 0–10, from GPT-4V judgment |
| `face_similarity` | number | DeepFace cosine, 0–1. Only if face used. Target ≥ 0.92 |
| `ab_ctr` | number | Populated by `ab-poll-ctr` if A/B deployed |
| `ab_winner` | boolean | Set true by `ab-finalize-winner` |
| `created_at` | date | |

**Writers:** `generate-studio` (bulk insert N), `ab-poll-ctr` (update CTR), `ab-finalize-winner` (mark winner), `regenerate-variant` (update single).
**Readers:** `client-weekly-digest`, portal.

---

## 4. `NicheScrapes`

Weekly snapshot per niche. One row per niche, overwritten weekly.

| Column | Type | Notes |
|---|---|---|
| `niche_name` | string | Primary. e.g. `ai tools reviews`, `horror stories`, `real estate coaching` |
| `scraped_at` | date | Timestamp of last scrape |
| `top_refs_json` | string | Array of up to 50 `{thumb_url, title, views, channel, pattern_description}` |
| `trend_report_md` | string | 500-word Claude-authored markdown summary of patterns that week |

**Writers:** `niche-scrape` (cron, Sun 3am; upserts by niche_name).
**Readers:** `generate-studio` step 4 (reference inspiration), `client-weekly-digest`.

---

## Column type notes

n8n Data Tables support: `string`, `number`, `boolean`, `date`. No arrays or nested objects natively — we serialize JSON into `string` columns for `concept_json`, `top_refs_json`, etc.

Reads via expressions:
```
{{ JSON.parse($node["Get Variant"].json.concept_json).pattern }}
```

---

## Conventions

- **UUIDs** generated in Code nodes via `crypto.randomUUID()` (Node) or `uuid` lib (Python).
- **Timestamps** use ISO 8601 strings (`new Date().toISOString()`).
- **Costs** stored in USD, 4 decimal places (round with `Math.round(n * 10000) / 10000`).
- **URLs** must be absolute (Drive share links use `?export=view` format for direct image embedding in Slack).
- **Upserts** (e.g. `Faces` by `name`) use Data Table's `upsert` operation with match condition on primary key.
