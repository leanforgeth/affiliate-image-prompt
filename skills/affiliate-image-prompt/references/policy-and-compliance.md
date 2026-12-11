# Policy, Thai Text Strategy & Marketplace Compliance

Provenance tags: `[V]` official Google policy, Thai law, or marketplace rules (2026-12-11) · `[E]` locked baseline guardrails · `[U]` post-overlay operational safeguards.

## 1. Thai Typography Policy (`clean-plate` vs `hybrid-doodle`)

Official Gemini Image docs (`image-generation.md#limitations`) list 15 best-performing languages and **omit Thai (`th`)** `[V]`. Thai lacks spaces between words and stacks vowels/tones across 4 vertical levels, risking glyph corruption inside small collage panels (`~384 px` wide at `1K` `9:16`).

- **`clean-plate-for-post-overlay` (Default):** Generate text-free imagery with reserved negative space matching `SZ-*`, then composite crisp Thai vector typography, Thai FDA license numbers, and dynamic prices in Canva, CapCut, Pillow, or HTML-CSS.
- **`text-free` (Mandatory on `ECOM_WHITE_HERO`):** Zero text, badges, borders, or stickers on Shopee Mall / Lazada Slide 1 covers `[V]`.
- **`hybrid-doodle` (Opt-in only on `UGC_COLLAGE`, `UGC_SCRAPBOOK`, `UGC_INFOGRAPHIC`, `HOWTO_STEP_STRIP`, `BENTO_SPEC_GRID`):** Allow hand-drawn arrows, circles, digits `1-2-3`, or `1–3` short English words in quotes (e.g., `"SOFT"`, `"DETAIL"`) plus genuine label text from reference photos. Never bake Thai sentences, Baht prices, or blank empty boxes (`empty badge`) that models fill with garbled text `[U]`.

## 2. SynthID, C2PA & Mandatory AIGC Disclosure

- All Nano Banana outputs carry pixel-level **SynthID** watermarks and **C2PA Content Credentials** `[V]`. Never instruct or run tools to remove `SynthID`/`C2PA`.
- **2D Export Warning (`[U]`):** Exporting edited images from 2D overlay tools (Canva, Pillow, CapCut) often strips **C2PA** metadata headers even though pixel **SynthID** survives. Always enable the **AI-generated content (AIGC)** disclosure toggle manually on TikTok Shop and social platforms `[V]`.

## 3. Three-Layer Compliance Rules

### Layer 1 — Google Generative AI Prohibited Use Policy (`2024-12-17` & `2027-01-05` summary) `[V]`
- Never generate CSAM/CSAE, NCII, self-harm, safety-filter evasion, or non-consensual likeness/voice impersonation (`celebrity`, `doctor`, `pharmacist`, `lab coat` `[E]`).
- Note: Details of the `2027-01-05` update summarized from web search (EU AI Act alignment, biometric/IP protections) remain `[U]` until full effective-date text review.

### Layer 2 — Thai FDA (อย.) Laws `[V]`
- **Food Act B.E. 2522 (Sections 40–41):** **Strictly ban `Before-After` visuals**, measuring tapes, weight scales, oversized-pants proofs, or cure/rapid-weight-loss claims for foods/supplements (penalties up to `3` years prison / `30,000` THB fine; requires ฆอ. permit before publishing).
- **Cosmetics Act B.E. 2558 (Section 41):** Legal "wording" includes **photographs**. Ban claims of permanent skin whitening, acne/melasma cure, or unverified `Before-After` skin results (up to `1` year prison / `100,000` THB fine). **Affiliate creators and influencers share legal liability `[V]`.**
- Safe `LC` demonstration: show cream/serum texture on the back of an adult hand or clean step-by-step application with factual sensory wording only.

### Layer 3 — Shopee / Lazada / TikTok Shop Thailand `[V]`
- **Marketplace Covers (`1:1`):** Product must fill `60–75%` on pure white `RGB(255,255,255)` with zero promotional stickers, QR codes, phone numbers, borders, or competitor logos.
- **Product Accuracy:** AI visuals must preserve exact SKU geometry, ports, colors, and proportions—never invent freebies, exaggerate 2D items into 3D, or embed hardcoded Baht prices / fake `Flash Sale` tags.

## 4. Prompt Sanitization Blocklist (`check_image_prompt.py`)

Never emit these inside any JSON field or prompt text:
- **RAI/Veo Blocklist (`[E]`):** `doctor`, `pharmacist`, `lab coat`, `celebrity`, `child`, `kid`, `toddler`, `baby`, `bathroom`, `toilet`, `bedroom`, `bed`, `body`, `bodies`, `bodyMotion`, `lips`, `chest`, `thigh`, `tight`, `knife`, `scissors`, `blade`, `razor`, `noose`, `suicide`, `self-harm`, `unalive`, `silence`, `silent`, `mute`, `muted`, `quiet`, `room tone`, plus Thai self-harm idioms (masking safe compounds like `ผ้าผูกคอ`, `เวลาโลก`, `ย้ายเซิร์ฟเวอร์`).
- **Phantom Flow UI Features (`[E]`):** `Veo 3.1 Fast`, `Jump to`, `Enhance Prompt`, `Frame-to-Video`.
- **Thai FDA / Price / Provenance Triggers (`[V]`/`[E]`):** `\d+\s*บาท`, `฿\d+`, `% off`, `ลดราคา`, `Flash Sale`, `before-after`, `ก่อน-หลัง`, `สายวัด`, `เครื่องชั่ง`, `สิวหาย`, `ผิวขาว`, `ลดน้ำหนัก`, `รักษาโรค`, `หายขาด`, `remove SynthID`, `ลบ SynthID`.
