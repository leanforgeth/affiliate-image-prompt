# Changelog

## 1.0.0 — 2026-12-12
- Initial release of `affiliate-image-prompt` Agent Skill built from Lean Research Council `RES-017`.
- Added 22 canonical social-commerce and Affiliate image styles (`10` baseline UGC styles + `12` deduplicated styles organized into 4 Buyer-Intent groups with Starter 5 shortcuts and Form-Factor exclusions).
- Added multi-aspect-ratio topology switching and 5 platform Safe Zone profiles covering `9:16`, `4:5`, `3:4`, `1:1`, `16:9`, `4:3`, `2:3`, `21:9`, and derived `2:1` Shopee banners across Google Flow UI (`Nano Banana 2`), Gemini Image API (`gemini-nano-banana-2.1`, 14 ratios), and Video Keyframes (`9:16` / `16:9`).
- Added two-layer `RequestEnvelope` + Format-A JSON separation (`<= 720` tokens, zero `aspectRatio` leakage into Flow UI/video prompts), Thai post-overlay strategy, and 3-layer compliance guardrails (Google Policy `2024-12-17`/`2027-01-05`, Thai FDA Food/Cosmetics Acts, Shopee/Lazada/TikTok Shop).
- Added zero-dependency Python 3.9+ validator (`skills/affiliate-image-prompt/scripts/check_image_prompt.py`), Node >= 18 `npx` CLI installer (`bin/affiliate-image-prompt.mjs`), multi-host manifests, and deterministic Gemini Skills `.zip` exporter.
