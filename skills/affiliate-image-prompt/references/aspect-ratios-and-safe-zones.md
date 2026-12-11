# Aspect Ratios, Topology & Safe Zones

Provenance tags: `[V]` official Google Gemini Docs/SDK or platform specs (2026-12-11) · `[E]` locked Flow/Skill baseline · `[U]` architecture or secondary safe-zone guides.

## 1. Model & Surface Ratio Capabilities

| Surface / Model | Status | Supported Aspect Ratios | Resolution / Token Ceiling | Key Rule |
|---|---|---|---|---|
| **Gemini Image API (`gemini-nano-banana-2.1`)** *(Default API)* | GA `2026-10-06` `[V]` | **14 ratios `[V]`:** `1:1`, `1:4`, `1:8`, `2:3`, `3:2`, `3:4`, `4:1`, `4:3`, `4:5`, `5:4`, `8:1`, `9:16`, `16:9`, `21:9` | `1K` (`1120t`, `$0.0336`), `2K` (`1680t`, `$0.0504`), `4K` (`2520t` guide vs `3780t`/`$0.113` pricing `[V]`) | Max `14` ref images (`10` objects + `4` characters) `[V]`; `SynthID` embedded; Thai (`th`) absent from 15 best languages `[V]` |
| **Gemini Image API (`gemini-3.1-flash-image`)** | Deprecated `2026-10-06` `[V]` | Same `14` ratios `[V]` | `512` (`0.5K`), `1K`, `2K`, `4K` | Legacy only when `512px` is strictly required |
| **Gemini Image API (`gemini-3.1-flash-lite-image`)** | GA `2026-06` `[V]` | Ratio table omitted in guide `[U]` | `65,536` in / `4,096` out | **Do not use** with product reference photos (`[V]` docs warn against multi-ref/multi-turn) |
| **Google Flow UI (`Nano Banana 2`)** | Active `[E]` | **Guaranteed `[E]`:** `16:9`, `9:16`, `1:1`<br>**Extended `[U]`:** `4:3`, `3:4` | Flow UI dropdown selector | Never embed `"aspectRatio"` inside Flow UI prompt JSON |
| **`Nano Banana Pro` (`gemini-3-pro-image`)** | **Shutting down `2026-12-22` `[E]`/`[V]`** | `10` ratios | `1K`, `2K`, `4K` | Never recommend as default |
| **`Imagen` (`generate_images`)** | **Shut down `[V]`** | — | — | Migrate to `Interactions` or `generate_content` with Nano Banana |
| **Video Keyframes (`Omni Flash 1.2` / `Veo 3.1 Lite`)** | Active `[V]` | **Only `9:16` and `16:9` `[V]`** | Veo prompt `<= 720t` (`1,024t` hard cap `[E]`) | Only `hero_single` (`videoKeyframeCompatible: true`) |

## 2. Platform Targets & Flow UI Fallbacks

| Target Ratio | API Pixels (`2.1` @ `1K`/`2K`) `[V]` | Platform Targets `[V]` | Flow UI Fallback (`16:9`/`9:16`/`1:1`) `[U]` | Safe Zone Profile |
|---|---|---|---|---|
| `9:16` | `768×1376` / `1536×2752` | TikTok Photo Mode (`1080×1920`), IG/FB Reels, YT Shorts, Shopee Video | Native `9:16` | `SZ-VERTICAL-SOCIAL` |
| `4:5` | `928×1152` / `1856×2304` | IG Feed (`1080×1350`), FB Feed (`1080×1350`/`1440×1800`) | Flow UI `9:16` center-safe crop (`4:5`) or `1:1` expand | `SZ-PORTRAIT-FEED` |
| `3:4` | `896×1200` / `1792×2400` | IG Profile Grid (`1080×1440`), Shopee/Lazada Fashion (`750×1000`) | Flow UI `3:4` `[U]` or `9:16` center-safe crop | `SZ-PORTRAIT-FEED` |
| `1:1` | `1024×1024` / `2048×2048` | Shopee Cover (`1024–2000px`), Lazada Cover (`1000–3000px`), TikTok Grid | Native `1:1` (not direct `Frames` input) | `SZ-MARKETPLACE-COVER` |
| `16:9` | `1376×768` / `2752×1536` | YouTube Thumbnail (`1280×720`–`4K`), Shopee Banner (`2000×1125`) | Native `16:9` | `SZ-LANDSCAPE-THUMB` |
| `4:3` / `3:2` | `1200×896` / `2400×1792` | Editorial slides, secondary marketplace cards | Flow UI `4:3` `[U]` or `16:9` center-safe crop | `SZ-LANDSCAPE-EDITORIAL` |
| `2:3` | `848×1264` / `1696×2528` | Pinterest Pin (`1000×1500`), vertical lookbook | Flow UI `9:16` center-safe crop | `SZ-PORTRAIT-FEED` |
| `21:9` / `2:1` | `21:9` `1584×672`; `2:1` derived | Shopee Storefront Banner `2:1` (`2000×1000 px`) `[V]` | Generate `16:9` or `21:9`, crop center `70%` `[V]`/`[U]` | `SZ-BANNER-WIDE` |

## 3. Topology Switching & Dual-Mode Execution (`[U]`)

Never force `2x2` into `16:9` or `21:9` (sub-panels flatten and clip upright items), nor `2x2` at `1K` `9:16` (`< 384 px` per panel). Switch `layoutTopology` by `(layoutFamily, aspectRatio)`:

- **`collage_grid`:** `9:16`/`2:3` -> `1x3_vertical_strip` or `1+2_top_hero`; `4:5`/`3:4`/`1:1` -> `2x2_balanced_grid` (`>= 2K`) or `1+2_top_hero`; `16:9`/`4:3` -> `1+2_horizontal_split` (`50%` left hero + `2` right tiles) or `3x1_horizontal_strip`.
- **`sequential_story`:** `9:16`/`2:3` -> `1x3_vertical_strip`; `4:5`/`3:4`/`1:1` -> `2x2_clockwise_story` or `1+2`; `16:9`/`4:3`/`21:9` -> `3x1_horizontal_strip`.
- **`editorial_split`:** `9:16`/`4:5` -> `2x1_vertical_compare`; `1:1`/`4:3`/`16:9`/`21:9` -> `1x2_side_by_side`.
- **`bento_modular`:** `9:16` -> `1+2_vertical_bento`; `4:5`/`3:4`/`1:1` -> `1+2_asymmetric_bento`; `16:9`/`21:9` -> `1+2_horizontal_bento`.
- **`hero_single`:** Keep `hero_single`; on `16:9` shift to Rule-of-Thirds (`hero_single_thirds`); on `21:9`/`2:1` center inside `70%` band.

**Dual-Mode + Bridge Selection:**
1. **`one_shot`** (`$0.0504` @ `2K`): Fast single call on Flow UI or Gemini API (`>= 2K` mandatory for multi-panel layouts to reduce `Panel Count Drift` `[V]` and `Grid Bleed` `[U]`).
2. **`atomic_grid`** (`2–4x` calls): **Production default** for SKUs with small labels, ports, or complex patterns—generate separate `hero_single` frames with product reference images, then stitch via Pillow/HTML-CSS/Canva or post as a multi-slide Carousel.
3. **`outpaint_bridge`**: Expand `1:1` cover assets into `9:16`/`16:9` video keyframes or crop `16:9`/`21:9` into `2:1` Shopee banners.

## 4. Safe Zone Profiles & Spatial Negative-Space Framing

Never write raw pixel numbers (`660px`, `240px`) inside AI image prompts; use **Spatial Negative-Space Framing** in `scene`/`layout` and reserve pixel math for the 2D overlay tool `[U]`:

- **`SZ-VERTICAL-SOCIAL` (`9:16`):** Standard bottom `22%` / Commerce Union bottom `35%`, top `14–15%`, right `12–14%`, left `6%`; keep hero inside middle `1:1` square for TikTok Profile Grid `[V]`. Cue: `keep main subject and product centered in middle square core with generous uncluttered space at upper and lower thirds`.
- **`SZ-PORTRAIT-FEED` (`4:5`, `3:4`, `2:3`):** `[0.06, 0.10, 0.06, 0.10]`. Keep `10%` left/right breathing room because IG `3:4` profile grid trims `~3.1%` off each side of `4:5` `[V]`. Cue: `center key subject inside inner vertical column leaving clean breathing margins on left and right edges`.
- **`SZ-MARKETPLACE-COVER` (`1:1`):** `[0.10, 0.10, 0.10, 0.10]`, `60–75%` product fill, zero text `[V]`. Cue: `centered product filling two-thirds of frame with clean even margin on all four sides, zero overlaid text`.
- **`SZ-LANDSCAPE-THUMB` (`16:9`, `4:3`):** Clear bottom-right `20%W × 15%H` for YouTube duration badge `[V]`. Cue: `place hero subject on left third and keep right side plus lower-right corner uncluttered soft background`.
- **`SZ-BANNER-WIDE` (`21:9`, `2:1`):** Keep all essential elements inside central `70%` band `[U]`. Cue: `compose all essential items inside central 70 percent horizontal band with clean ambient bleed at left and right ends`.
