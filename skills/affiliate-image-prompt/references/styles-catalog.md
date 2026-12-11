# Canonical Styles Catalog (22 Styles)

Provenance tags: `[E]` from locked ChatGPT/Affiliate baseline · `[U]` council-synthesized structural design pending live render CTR trials · `[V]` verified marketplace/API specs.

## 1. Form Factor Codes

- `HC`: `handheld-compact` (gadgets, cables, mugs, small accessories)
- `LC`: `liquid-cream-consumable` (skincare, serums, beverages, supplements)
- `WA`: `worn-apparel` (adult clothing, bags, hats)
- `PK`: `petite-kids-garment` (lock `<1/2` adult torso scale & `25cm` mini hanger; never write minor nouns `[E]`)
- `FF`: `footwear-floor` (shoes, mats, floor items)
- `BF`: `bulky-furniture-setup` (desks, shelves, racks, furniture)
- `TW`: `tool-workstation-cookware` (cookware, tools, desk hardware)

## 2. Starter 5 Fast-Path

| # | Preset ID | Buyer Goal | Default Ratios |
|---|---|---|---|
| 1 | `ECOM_WHITE_HERO` | Shopee/Lazada Slide 1 clean cover (`text-free` 100%) | `1:1`, `3:4` |
| 2 | `SCALE_HAND_PROOF` | Proving real physical size in hand / beside A5 notebook / `25cm` hanger | `1:1`, `4:5`, `9:16` |
| 3 | `THAI_MARKET_STALL` | High-trust grassroots Thai booth/counter demo | `9:16`, `4:5`, `1:1` |
| 4 | `CAROUSEL_THUMB_HOOK` | High-contrast Rule-of-Thirds slide 1 / YouTube Thumbnail cover | `16:9`, `9:16`, `4:5`, `3:4` |
| 5 | `COMPARE_TWO_UP` | Side-by-side color, port, fold/unfold, or tidy-setup proof (NO `LC`) | `1:1`, `4:5`, `16:9`, `9:16` |

## 3. All 22 Styles Grouped by Buyer Intent

### Group 1 — Proof & Physical Trust (`proof_trust`)

| Preset ID | Origin | Layout Family | Video Keyframe | Allowed / Excluded Form Factors | Text Mode Default |
|---|---|---|---|---|---|
| `UGC_CANDID` | Baseline `[E]` | `hero_single` | Yes | Allow: `HC, LC, WA, PK, FF, TW, BF` / Exclude: stiff studio posing | `clean-plate-for-post-overlay` |
| `SCALE_HAND_PROOF` | New `[U]` | `hero_single` | Yes | Allow: `HC, LC, PK, TW, BF` / Exclude: forced perspective | `clean-plate-for-post-overlay` |
| `MACRO_TEXTURE_PROOF` | New `[U]` | `hero_single` | Yes (Shot 2) | Allow: `HC, LC, WA, PK, FF, TW` / Exclude: full-room `BF`, skin cure claims | `clean-plate-for-post-overlay` |
| `POV_HANDS_DEMO` | New `[U]` | `hero_single` | Yes (`characterCount: 0`) | Allow: `HC, LC, TW` / Exclude: `BF`, full-body `WA, FF` | `clean-plate-for-post-overlay` |

### Group 2 — Usage Demo & Thai Context (`usage_demo`)

| Preset ID | Origin | Layout Family | Video Keyframe | Allowed / Excluded Form Factors | Text Mode Default |
|---|---|---|---|---|---|
| `UGC_COLLAGE` | Baseline `[E]` | `collage_grid` | **No** | Allow: `HC, LC, WA, PK, FF, TW` / Exclude: `BF`, Slide 1 Mall cover | `clean-plate` / `hybrid-doodle` |
| `UGC_UNBOXING` | Baseline `[E]` | `sequential_story` | **No** | Allow: `HC, LC, WA, PK, FF, TW` / Exclude: `BF` in small parcel | `clean-plate-for-post-overlay` |
| `THAI_MARKET_STALL` | New `[U]` | `hero_single` | Yes | Allow: `HC, WA, PK, FF, TW` / Exclude: `BF`, clinical luxury | `clean-plate-for-post-overlay` |
| `LIVE_ROOM_TABLETOP` | New `[U]` | `hero_single` | Yes | Allow: `HC, LC, WA, PK, TW` / Exclude: `BF`, fake live UI | `clean-plate-for-post-overlay` |
| `HOWTO_STEP_STRIP` | New `[U]` | `sequential_story` | **No** | Allow: `HC, LC, TW` / Exclude: `BF`, body/skin Before-After, `knife/blade` | `clean-plate` / `hybrid-doodle` |

### Group 3 — Lifestyle, Space & Hook (`lifestyle_hook`)

| Preset ID | Origin | Layout Family | Video Keyframe | Allowed / Excluded Form Factors | Text Mode Default |
|---|---|---|---|---|---|
| `UGC_SCRAPBOOK` | Baseline `[E]` | `collage_grid` | **No** | Allow: `HC, LC, WA, PK` / Exclude: `BF, FF, TW`, Slide 1 cover | `clean-plate` / `hybrid-doodle` |
| `UGC_KOREAN` | Baseline `[E]` | `hero_single` | Yes | Allow: `HC, LC, WA, PK` / Exclude: `BF` cluttered room | `clean-plate-for-post-overlay` |
| `UGC_SELFIE` | Baseline `[E]` | `hero_single` | Yes | Allow: `WA, HC` / Exclude: **`BF, TW, PK`**, mirrored readable text | `clean-plate-for-post-overlay` |
| `UGC_EDITORIAL` | Baseline `[E]` | `hero_single` | Yes | Allow: `WA, FF, HC, LC` / Exclude: `BF`, Slide 1 Mall cover | `clean-plate-for-post-overlay` |
| `UGC_VINTAGE` | Baseline `[E]` | `hero_single` | Yes | Allow: `WA, FF, HC` / Exclude: `BF`, Slide 1 cover | `clean-plate-for-post-overlay` |
| `SPACE_SETUP_HERO` | New `[U]` | `hero_single` | Yes | Allow: **`BF`**, `TW, HC` / Exclude: `WA, FF`, `bedroom`/`bed` | `clean-plate-for-post-overlay` |
| `EDC_BAG_SPILL` | New `[U]` | `hero_single` | Yes | Allow: `HC, LC` (portable) / Exclude: **`BF, TW, FF`** | `clean-plate-for-post-overlay` |
| `CAROUSEL_THUMB_HOOK` | New `[U]` | `hero_single` | **No** | Allow: All (`HC..TW`) / Exclude: bottom-right clutter on `16:9` | `clean-plate-for-post-overlay` |

### Group 4 — Catalog, Compare & Spec (`catalog_compare`)

| Preset ID | Origin | Layout Family | Video Keyframe | Allowed / Excluded Form Factors | Text Mode Default |
|---|---|---|---|---|---|
| `UGC_FLATLAY` | Baseline `[E]` | `hero_single` | Yes | Allow: `HC, LC, WA` (folded), `PK` (`25cm`) / Exclude: **`BF, FF`** | `clean-plate-for-post-overlay` |
| `UGC_INFOGRAPHIC` | Baseline `[E]` | `bento_modular` | **No** | Allow: All (`HC..TW`) / Exclude: Slide 1 Mall cover, baked Thai copy | `clean-plate` / `hybrid-doodle` |
| `ECOM_WHITE_HERO` | New `[U]` | `hero_single` | **No** | Allow: All (`HC..TW`) (`1:1`/`3:4`, `60–75%` fill, `RGB 255,255,255`) | **`text-free` 100%** |
| `COMPARE_TWO_UP` | New `[U]` | `editorial_split` | **No** | Allow: `HC, WA, FF, BF, TW` / **Hard-Exclude:** `LC`, body/skin Before-After | `clean-plate-for-post-overlay` |
| `BENTO_SPEC_GRID` | New `[U]` | `bento_modular` | **No** | Allow: `HC` (IT/Gadget), `TW, BF` / Exclude: `WA` OOTD, unverified specs | `clean-plate` / `hybrid-doodle` |

## 4. Scene, Lighting & Bundle Modifiers (`[U]`)

Combine these orthogonal modifiers instead of creating duplicate preset IDs:
- **`lightingMood`:** `natural_daylight` (default), `harsh_thai_outdoor` (outdoor color/waterproof proof), `lofi_direct_flash` (anti-ad-blindness direct smartphone flash), `night_ambient_glow` (LED/desk lamp warm glow in `tidy study corner`).
- **`backdropMode`:** `everyday_clean`, `korean_cream`, `monochrome_color_drench` (tone-on-tone SKU backdrop), `pure_white_255` (Slide 1 marketplace).
- **`bundleMode`:** `single_sku` or `curated_bundle_multi_ref` (`2–4` items within `<= 10` object references on `gemini-nano-banana-2.1` `[V]`).
