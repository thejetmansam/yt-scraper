# Thumbly Studio — Setup Guide

Complete this before any workflow can run. Budget ~3 hours for all accounts + configuration.

---

## 0. Bootstrap (do this first)

The bootstrap workflow is already created in your n8n instance. Run it once to provision the 4 Data Tables.

1. Open https://aprendamesmo.app.n8n.cloud/workflow/q1a3uLlq68oMVgFn
2. Click **Execute Workflow** (the play button at the top)
3. Verify: 4 Data Tables appear in n8n sidebar → Data Tables. Names: `Faces`, `Requests`, `Variants`, `NicheScrapes`.

This workflow is idempotent (uses `createIfNotExists: true`) — safe to re-run anytime.

---

## 1. Accounts to create

Check off as you complete each. Links in each section.

- [ ] **fal.ai** — primary image generation
- [ ] **Replicate** — fallback image gen + LoRA training + FaceDetailer
- [ ] **OpenAI** — gpt-image-1.5 (ensemble), GPT-4V aesthetic scoring
- [ ] **Anthropic** — Claude Sonnet 4.5 for concept generation
- [ ] **Apify** — weekly niche scraping of YouTube
- [ ] **Templated.io** — branded text overlay rendering
- [ ] **Runway** — animated MP4 variants (Gen-3 Turbo)
- [ ] **YouTube Data API v3** — A/B deploys + analytics (via Google Cloud)
- [ ] **Resend** — weekly digest emails
- [ ] **Clerk** — client portal auth (Phase 7 only)
- [ ] **Vercel** — portal hosting (Phase 7 only)

Already connected (nothing to do):
- ✅ Slack (MCP already connected)
- ✅ Google Drive (MCP already connected via Google account)

---

## 2. Sign up + get API keys

### 2.1 fal.ai (primary image gen)
1. Sign up: https://fal.ai
2. Add payment method (no free tier; you pay per use, ~$0.06/Flux Ultra render)
3. Dashboard → API Keys → Create Key → copy
4. In n8n: Credentials → New → HTTP Header Auth
   - Name: `fal.ai API`
   - Header name: `Authorization`
   - Header value: `Key <your-key-here>`

### 2.2 Replicate (fallback + LoRA trainer)
1. Sign up: https://replicate.com (GitHub auth)
2. Account → API Tokens → Create token → copy
3. n8n → Credentials → HTTP Header Auth
   - Name: `Replicate API`
   - Header value: `Token <your-token>`

### 2.3 OpenAI
1. https://platform.openai.com — sign in or sign up
2. Billing → add payment method (min $5 credit)
3. API Keys → Create → copy
4. n8n → Credentials → **OpenAI API** node (built-in credential type)
   - Name: `OpenAI — Thumbly`
   - API Key: paste

### 2.4 Anthropic
1. https://console.anthropic.com
2. Settings → API Keys → Create → copy
3. n8n → Credentials → **Anthropic API**
   - Name: `Anthropic — Thumbly`
   - API Key: paste

### 2.5 Apify
1. Sign up: https://apify.com (free tier: $5 credit/mo, enough for ~1000 scrapes)
2. Console → Settings → Integrations → API Token → copy
3. n8n → Credentials → HTTP Header Auth
   - Name: `Apify API`
   - Header name: `Authorization`
   - Header value: `Bearer <your-token>`
4. Rent the YouTube scraper: https://apify.com/streamers/youtube-scraper → Try for free → note the actor ID

### 2.6 Templated.io
1. Sign up: https://templated.io (free tier: 100 renders/mo, enough for testing)
2. Dashboard → API Keys → copy
3. n8n → Credentials → HTTP Header Auth
   - Name: `Templated.io API`
   - Header value: `Bearer <your-key>`
4. **Template design (~3 hours):** see [templated-io/templates.md](templated-io/templates.md) for the 8 CTR-pattern templates to build. Each needs slots: `background_image`, `headline`, `subtitle`, `accent_color`, `logo_url`.

### 2.7 Runway (animated variants)
1. Sign up: https://runwayml.com
2. Apply for API access: https://runwayml.com/api (may require approval — can be deferred to later)
3. When approved: Dashboard → API Keys → copy
4. n8n → HTTP Header Auth credential

### 2.8 YouTube Data API v3
1. Google Cloud Console: https://console.cloud.google.com
2. Create project: `Thumbly Studio`
3. Enable APIs:
   - YouTube Data API v3
   - YouTube Analytics API
4. Create OAuth 2.0 credentials:
   - Application type: Web
   - Authorized redirect URIs: `https://aprendamesmo.app.n8n.cloud/rest/oauth2-credential/callback`
5. Download JSON (client ID + secret)
6. n8n → Credentials → **Google OAuth2 API** → paste client ID/secret → Authorize

### 2.9 Resend (emails)
1. Sign up: https://resend.com (free tier: 3k emails/mo)
2. Verify your sending domain (or use default test domain for MVP)
3. API Keys → Create → copy
4. n8n → Credentials → HTTP Header Auth
   - Name: `Resend API`
   - Header value: `Bearer <your-key>`

### 2.10 Clerk (Phase 7 only — portal auth)
1. Sign up: https://clerk.com
2. Create application: `Thumbly Studio`
3. Enable magic link authentication
4. Copy Publishable Key + Secret Key — these go in the portal's `.env.local`, not n8n

### 2.11 Vercel (Phase 7 only — portal hosting)
1. Sign up: https://vercel.com (Hobby tier free)
2. Connect GitHub
3. Import will happen from `thumbly-portal/` repo when Phase 7 ships

---

## 3. Slack app configuration

### 3.1 Create the app
1. Go to https://api.slack.com/apps
2. Create New App → From an app manifest → pick your workspace
3. Paste the YAML from [slack/app-manifest.yaml](slack/app-manifest.yaml)
4. Install to workspace

### 3.2 Configure credentials in n8n
1. Copy **Bot User OAuth Token** (starts with `xoxb-`)
2. n8n → Credentials → **Slack API** → paste token
3. Copy **Signing Secret** (from Basic Information page)
4. Add as n8n environment variable: `SLACK_SIGNING_SECRET`

### 3.3 Set the request URLs
Once workflows are deployed in later phases, paste these URLs into the Slack app config:

| Command | URL (Request URL field) |
|---|---|
| `/thumb` | `https://aprendamesmo.app.n8n.cloud/webhook/thumbly-generate` |
| `/face-add` | `https://aprendamesmo.app.n8n.cloud/webhook/thumbly-face-add` |
| `/face-train` | `https://aprendamesmo.app.n8n.cloud/webhook/thumbly-face-train` |
| `/niche-add` | `https://aprendamesmo.app.n8n.cloud/webhook/thumbly-niche-add` |
| **Interactivity** | `https://aprendamesmo.app.n8n.cloud/webhook/thumbly-buttons` |

(URLs will be confirmed as each workflow ships.)

---

## 4. Google Drive folder structure

Pre-create these parent folders (n8n creates subfolders per request):

```
My Drive/
└── Thumbly/
    ├── faces/           (reference selfies, post-validation)
    ├── face-banks/      (12-expression bank per person)
    └── deliveries/      (per-client, per-video thumbnail bundles)
        ├── {client}/
        │   └── {YYYY-MM}/
        │       └── {video-slug}/
        │           ├── variants/
        │           ├── hd/
        │           ├── 4k/
        │           ├── social/
        │           ├── animated/
        │           └── source/
```

Note the **root folder ID** from the URL (looks like `1abc...xyz`) — you'll reference this in each workflow's Drive node.

---

## 5. Verification

After all credentials are added:

1. Open n8n → Credentials — all 10+ credentials should be listed and tested (green checkmark)
2. Open n8n → Data Tables — `Faces`, `Requests`, `Variants`, `NicheScrapes` all present
3. Slack → type `/thumb` in any channel — it should show the command (even if it errors, means the slash command is registered)

Once all green, ping Claude to start Phase 2.

---

## Security notes

- **Never commit API keys.** All credentials live in n8n's encrypted store or Vercel env vars (for the portal).
- **Never share Slack signing secret.** It proves requests came from Slack — if leaked, anyone can spoof commands.
- **Rotate keys every 90 days** for fal.ai, Replicate, OpenAI, Anthropic (biggest spend).
- **Set billing alerts** on OpenAI, fal.ai, Replicate (Anthropic has built-in caps).
