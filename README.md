# affiliate-image-prompt

**Language:** English | [ภาษาไทย](README.th.md)

Shared Agent Skill for writing multi-aspect-ratio still-image prompts (`9:16`, `4:5`, `3:4`, `1:1`, `16:9`, `4:3`, `2:3`, `21:9`, and derived `2:1` banners) across **22** UGC and social-commerce styles for **Google Flow (`Nano Banana 2`)** and **Gemini Image API (`gemini-nano-banana-2.1`)**.

Researched and verified through Lean Research Council (`RES-017`) with a zero-dependency package structure (Python 3.9+ stdlib and Node >= 18 built-ins).

## Highlights

- **22 Canonical Styles (4 Buyer-Intent Groups + Starter 5):** Preserves all `10` core UGC presets (`UGC_COLLAGE` to `UGC_VINTAGE`) and adds `12` deduplicated styles (`ECOM_WHITE_HERO`, `SCALE_HAND_PROOF`, `MACRO_TEXTURE_PROOF`, `POV_HANDS_DEMO`, `THAI_MARKET_STALL`, `LIVE_ROOM_TABLETOP`, `HOWTO_STEP_STRIP`, `SPACE_SETUP_HERO`, `EDC_BAG_SPILL`, `CAROUSEL_THUMB_HOOK`, `COMPARE_TWO_UP`, `BENTO_SPEC_GRID`) with Form-Factor exclusions and `videoKeyframeCompatible` flags.
- **Multi-Aspect-Ratio Adapter:** Distinguishes `Flow UI` (`16:9`/`9:16`/`1:1` guaranteed), `Gemini Image API` (`14` native ratios on `gemini-nano-banana-2.1`), and `Video Keyframes` (`9:16`/`16:9` only on `Omni Flash 1.2` / `Veo 3.1 Lite`), switching layout topology (`1+2`, `1x3`, `3x1`, `2x2`, `1x2`, `hero_single`) and applying **Spatial Negative-Space Framing** for 5 platform Safe Zones.
- **Thai Post-Overlay & 3-Layer Compliance:** Defaults to `clean-plate-for-post-overlay` (`text-free` on `ECOM_WHITE_HERO`), enforces Google Policy (`2024-12-17`/`2027-01-05`), `SynthID`/`C2PA` provenance + AIGC disclosure reminders, Thai FDA Food/Cosmetics Acts (blocking skincare/supplement `Before-After` claims), and Shopee/Lazada/TikTok Shop cover rules.

## Install via `npx`

### 1. Via `npx skills` (Recommended — Multi-Agent)

```bash
# Install globally for Codex, Claude Code, Antigravity, and Gemini CLI
npx skills add leanforgeth/affiliate-image-prompt -g -a codex claude-code antigravity gemini-cli -y

# Or install for the current project only
npx skills add leanforgeth/affiliate-image-prompt -a codex claude-code -y
```

### 2. Via the Package CLI Installer (`npx github:...`)

```bash
# Install into the current project (default: agents and claude-code)
npx github:leanforgeth/affiliate-image-prompt

# Install globally across multiple agents
npx github:leanforgeth/affiliate-image-prompt --global --agent codex claude-code antigravity gemini-cli cursor

# List packaged files or preview actions
npx github:leanforgeth/affiliate-image-prompt --list
npx github:leanforgeth/affiliate-image-prompt --global --dry-run
```

## Gemini Skills (`.zip` for Gemini Web & App)

Export a clean, deterministic `.zip` archive for `https://gemini.google.com` (**Customize -> Skills -> Upload skill file**) and the Gemini macOS App:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/export_gemini_skill.py
```

The archive is written to `dist/affiliate-image-prompt-gemini-skill.zip` (containing `SKILL.md` at the root and `references/*.md` only).

## Automated Prompt Linter (`check_image_prompt.py`)

Validate generated Format-A JSON or raw prose prompts with Python 3.9+ stdlib only:

```bash
# Validate skill output (Exit 0 = PASS, 1 = WARN, 2 = HARD_BLOCK)
python3 skills/affiliate-image-prompt/scripts/check_image_prompt.py output.md --preset SCALE_HAND_PROOF --aspect-ratio 4:5 --target gemini-api

# Strict mode with JSON output
python3 skills/affiliate-image-prompt/scripts/check_image_prompt.py output.md --strict --json

# Lint a bare Format-A JSON prompt for Flow UI
python3 skills/affiliate-image-prompt/scripts/check_image_prompt.py prompt.json --raw --target flow-ui --aspect-ratio 9:16
```

## Repository Structure

```text
.
├── bin/affiliate-image-prompt.mjs              # npx CLI installer (Node >= 18 built-ins)
├── skills/affiliate-image-prompt/
│   ├── SKILL.md                                # Core skill instructions (< 12,000 bytes)
│   ├── LICENSE                                 # MIT License
│   ├── agents/openai.yaml                      # Codex metadata and default prompt
│   ├── references/
│   │   ├── styles-catalog.md                   # 22 presets, Starter 5, Form Factors, modifiers
│   │   ├── aspect-ratios-and-safe-zones.md     # Model ratios, topology switching, 5 Safe Zones
│   │   ├── prompt-schema-and-adapter.md        # RequestEnvelope, Format-A JSON, SDK patterns
│   │   └── policy-and-compliance.md            # Google policy, Thai FDA, C2PA, blocklists
│   └── scripts/check_image_prompt.py           # Zero-dependency Python stdlib prompt linter
├── scripts/
│   ├── validate_package.py                     # Package, skill, and manifest validator
│   └── export_gemini_skill.py                  # Deterministic Gemini Skills .zip exporter
└── tests/
    ├── fixtures/cases.json                     # Linter test fixtures (pass, warn, hard-block)
    ├── test_affiliate_image_prompt.py          # Unit tests
    └── install_smoke.py                        # Isolated HOME smoke tests for npx installs
```

## Validation and Tests

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_package.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/export_gemini_skill.py --check
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 tests/install_smoke.py
```

## License

Released under the [MIT License](LICENSE).
