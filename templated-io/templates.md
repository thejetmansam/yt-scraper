# Templated.io — Branded Text Overlay Templates

8 templates, one per CTR pattern. Design once in Templated.io's visual editor,
then n8n calls `/v1/render` with the template ID + slot data per plate.

**Template IDs** go here once you create them. Empty until you complete the design pass.

---

## Design pass workflow

1. Sign in to https://app.templated.io
2. **New template** → choose blank 1280×720
3. Upload the brand logo (PNG, transparent bg)
4. Add the 5 slots listed per template below
5. Configure font-loading: upload Anton, Bebas Neue, Impact as custom fonts
6. Save → copy the template ID (looks like `ct_abc123xyz`)
7. Paste the ID into the table below

Budget: ~20 minutes per template × 8 = ~3 hours total.

---

## Slot conventions (every template uses these 5)

| Slot name | Type | Purpose |
|---|---|---|
| `background_image` | image | The plate output from Flux (passed via URL) |
| `headline` | text | 2-5 word ALL CAPS headline |
| `subtitle` | text | Optional 0-3 word lowercase subtitle |
| `accent_color` | color | Accent hex from concept palette |
| `logo` | image | Brand logo (may be template-baked, not per-render) |

---

## Template library

### 1. `closed_mouth_confident`

The default. Headline sits bottom-left in a clean cinema-title lockup.

- Layout: headline bottom-left, 35% of frame width, left-aligned, 2 lines max
- Font: Anton, 120px, white with 6px black stroke
- Subtitle: lowercase below headline, 40% headline size, accent color
- Accent element: thin 4px horizontal bar in accent_color under the headline
- Template ID: `<paste here>`

### 2. `curiosity_object`

Giant object dominates; headline points at it.

- Layout: headline top-center, 2-word stacked format ("WHAT IS / THIS?!")
- Font: Bebas Neue, 140px, white with accent_color stroke (8px)
- No subtitle
- Accent: arrow graphic pointing down-left (SVG asset in template)
- Template ID: `<paste here>`

### 3. `before_after_split`

Headline straddles the split; before/after labels.

- Layout: headline center, "BEFORE" left-badge + "AFTER" right-badge
- Font: Impact, 100px for main headline + 48px for side badges
- Subtitle: hidden in this pattern
- Accent: two diagonal bars framing the split line in accent_color
- Template ID: `<paste here>`

### 4. `bold_statement`

Text-dominant. 60% of frame is typography.

- Layout: headline center, 3-4 line stack, variable size per word emphasis
- Font: Anton, 180px-260px mixed (biggest word gets largest size)
- Subtitle: single line below, Bebas 64px
- Accent: full-width bottom bar 12px in accent_color
- Template ID: `<paste here>`

### 5. `reaction_pointing`

Face points; hand is a visual arrow.

- Layout: headline on opposite side from the pointing direction
  (if subject points left → headline right; if right → headline left)
- Font: Anton 120px white with black stroke
- Subtitle: optional, below headline, 48px
- Accent: curved arrow SVG from pointing hand to headline
- Template ID: `<paste here>`

### 6. `question_arrow`

Headline as a question with a literal arrow.

- Layout: headline top-center as question ("WHY NO ONE TELLS YOU..."), arrow
  graphic points down to subject
- Font: Bebas Neue, 110px, accent_color with white stroke (6px)
- Subtitle: "the truth" or similar, below headline, 44px white italic
- Accent: hand-drawn-style arrow SVG (template-baked asset)
- Template ID: `<paste here>`

### 7. `numbered_list`

Huge number dominates one corner.

- Layout: big number top-right or top-left (e.g. "#7", "$10K", "DAY 30"),
  headline bottom explains
- Font: Impact, 260px for number, Anton 90px for headline
- Number color: accent_color; headline: white/black stroke
- Accent: subtle drop-shadow on number
- Template ID: `<paste here>`

### 8. `versus_battle`

Split comparison with VS badge.

- Layout: headline bottom center (1-line), VS badge dead-center over split line
- Font: Bebas Neue 100px headline, Impact 140px for "VS" (in accent_color)
- Subtitle: name-labels on each side at top ("GPT-4" / "CLAUDE"), 48px
- Accent: angular slash separator in accent_color
- Template ID: `<paste here>`

---

## API call pattern

```
POST https://api.templated.io/v1/render
Authorization: Bearer <token>
Content-Type: application/json

{
  "template": "ct_abc123xyz",
  "layers": {
    "background_image": {"image_url": "<plate-url>"},
    "headline": {"text": "CLAUDE BEATS GPT-4"},
    "subtitle": {"text": "live test"},
    "accent_color": {"color": "#ff6b35"}
  },
  "async": false
}
```

Response: `{ "render_url": "https://cdn.templated.io/.../render.png" }`

Wall-clock: ~2s per render. Cost: $0.02.

---

## Fallback when Templated.io fails

Workflow 1 wraps the Templated.io call in Try/Catch. On failure, falls back to
`code/text-overlay-fallback.py` (Pillow) which draws a basic headline with
black-stroke white-fill in the concept's specified position. Not as pretty, but
guarantees delivery.
