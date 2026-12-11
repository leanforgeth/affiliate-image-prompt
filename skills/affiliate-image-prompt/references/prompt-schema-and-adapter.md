# Prompt Schema, RequestEnvelope & Aspect-Ratio Adapter

Provenance tags: `[V]` official Gemini API docs/SDK (2026-12-11) · `[E]` locked `affiliate-flow-script` Format-A contract · `[U]` engineering architecture.

## 1. Two-Layer Separation (`RequestEnvelope` vs `Format-A Payload`)

`affiliate-flow-script` omits `aspectRatio` from Format-A JSON because Veo 3.1 Lite enforces a hard `1,024`-token ceiling (`<= 720` target `[E]`) and Flow UI reads aspect ratio from its UI selector, whereas Gemini Image API takes `aspect_ratio` in config (`131,072`-token input limit `[V]`). Keep **RequestEnvelope** separate from **Format-A Payload**:

```json
{
  "schemaVersion": "res017.v1",
  "presetId": "UGC_COLLAGE",
  "aspectRatio": "4:5",
  "renderTarget": "gemini-interactions-api",
  "executionMode": "one_shot",
  "model": "gemini-nano-banana-2.1",
  "imageSize": "2K",
  "textOverlayMode": "clean-plate-for-post-overlay",
  "platformProfile": "ig_feed_4_5",
  "modifiers": {
    "lightingMood": "natural_daylight",
    "backdropMode": "everyday_clean",
    "bundleMode": "single_sku"
  },
  "referenceImages": { "objects": 1, "characters": 0 }
}
```

## 2. Aspect-Ratio Adapter Compiler Rules

1. **Inheritance:** If `aspectRatio` is omitted, inherit `preset.defaultAspectRatio` and validate against `supportedAspectRatios`.
2. **Model Guard:**
   - Reject `Nano Banana Pro` (`gemini-3-pro-image`, shutting down `2026-12-22` `[E]`/`[V]`), `gemini-3.1-flash-image` (`deprecated` `[V]`), and `Imagen` (`shut down` `[V]`) as defaults.
   - Reject `gemini-3.1-flash-lite-image` whenever `referenceImages.objects > 0` or `referenceImages.characters > 0` (`[V]`).
   - Enforce `objects <= 10`, `characters <= 4`, total `<= 14` (`[V]`).
3. **Target Routing:**
   - **`video-keyframe`:** Require `aspectRatio in {"9:16", "16:9"}` `[V]` and `videoKeyframeCompatible == true`; strip `aspectRatio` and multi-panel `layout`; enforce `<= 720` tokens.
   - **`flow-ui`:** Emit Flow UI selector hint outside the code block and **strip `aspectRatio`** from the Format-A JSON. If user asks for `4:5`/`2:3`, emit `9:16` center-safe framing hint (`4:3`/`3:4` on Flow UI remain `[U]`).
   - **`gemini-interactions-api` (Recommended API path `[V]`):** Pass `response_format={"type": "image", "aspect_ratio": aspectRatio, "image_size": imageSize}` (supports all `14` ratios; `image_config` moved out of `generation_config` in May 2026 `[V]`).
   - **`gemini-generate-content-api` `[V]`:** Pass `config=types.GenerateContentConfig(response_modalities=["IMAGE"], image_config=types.ImageConfig(aspect_ratio=aspectRatio))`. Apply the **OpenAPI 8-Value Fallback Map** (`4:5 -> 3:4`, `5:4 -> 4:3`, `1:4/1:8 -> 9:16`, `4:1/8:1 -> 21:9`) if an OpenAPI-v1beta client rejects `4:5` (`[V]` schema discrepancy).
4. **Budget Note (`[V]`):** Use `2K` (`1680` tokens, `$0.0504` standard / `$0.0252` batch) for multi-panel and label-sensitive work. Budget `4K` at the `pricing.md` upper ceiling of **`3780` tokens (`$0.113`/image)** rather than `image-generation.md`'s `2520` tokens (`[V]`).

## 3. Format-A Compact JSON Contract

- Format `1` top-level key per line (`{` and `}` on their own lines), keeping total length `<= 720` BPE-proxy tokens.
- Required keys: `style`, `camera` (`framing`, `angle`, `lens`, `dof`; **no `movement`**), `scene` (`setting`, `lighting`, `foreground`, `background`), `props` (`["1x exact product from attached product reference image (...)"]`), `characterCount`, `characterA` *(only when `characterCount: 1`)*, `avoid` *(comma-separated bare nouns, zero `no`/`not`/`don't`/`without`/`never`)*. Optional `layout` (`topology`, `safeMargin`) is omitted on `video-keyframe`.
- Never place `aspectRatio`, `product`, `keyframe`, `shot`, `audio`, `voiceover`, `timeline`, `motion`, `speaking`, `voice`, `speechTiming`, `says`, or raw pixel numbers (`\d+px`) inside the payload.

## 4. Python SDK Integration Pattern (`[V]`)

```python
response = client.interactions.create(
    model="gemini-nano-banana-2.1",
    input=format_a_payload_json_string,
    response_format={"type": "image", "aspect_ratio": "4:5", "image_size": "2K"},
)
```

## 5. Multi-Aspect Format-A Examples (Token-Verified)

### `4:5` (`SCALE_HAND_PROOF` — IG/FB Feed)
```json
{
  "style": "Natural Thai UGC smartphone photo, authentic everyday scale proof, crisp realistic textures, true-to-life colors",
  "layout": {"topology":"single centered hero composition","safeMargin":"keep hand and product well inside inner portrait column with clean breathing space on left and right edges for grid trim"},
  "camera": {"framing":"medium close-up tabletop hand-scale shot","angle":"35-deg elevated three-quarter tabletop angle","lens":"35mm","dof":"natural shallow smartphone depth separation"},
  "scene": {"setting":"neat everyday Thai wooden work table beside a plain closed A5 notebook","lighting":"soft natural side window daylight with gentle contact shadows","foreground":"smooth clean wood grain","background":"orderly neutral beige wall softly blurred"},
  "props": ["1x exact product from attached product reference image (exact proportions, color zones, real palm-to-notebook scale, zero legible small lettering), resting naturally in open adult Thai hand"],
  "characterCount": 0,
  "avoid": "forced perspective distortion, oversized hand, duplicate product, baked-in text, price tags, subtitles, captions, watermark, logo, platform UI"
}
```

### `16:9` (`SPACE_SETUP_HERO` — Video Keyframe / YouTube)
```json
{
  "style": "Natural Thai lifestyle architectural photograph, authentic condo study ambiance, clean everyday realism, true-to-life colors",
  "layout": {"topology":"rule-of-thirds widescreen hero","safeMargin":"place main desk item on left two-thirds while keeping right edge and lower-right corner calm uncluttered wall and floor"},
  "camera": {"framing":"wide environmental lifestyle shot","angle":"natural eye-level slight three-quarter perspective","lens":"28mm","dof":"natural deep focus across desk and room depth"},
  "scene": {"setting":"tidy modern Thai apartment study corner with light oak desk, woven mat, and sheer-curtained window","lighting":"soft morning daylight streaming from left window balanced with warm desk lamp glow","foreground":"clean uncluttered floor edge","background":"calm matte off-white wall and minimal wooden shelf"},
  "props": ["1x exact product from attached product reference image (exact proportions, color finish, realistic room-scale footprint, seated flush on floor or desk)"],
  "characterCount": 0,
  "avoid": "cluttered cables, oversized distorted scale, duplicate product, baked-in text, subtitles, captions, watermark, logo, platform UI"
}
```
