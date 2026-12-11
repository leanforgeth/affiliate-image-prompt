#!/usr/bin/env python3
"""Deterministic validator for affiliate-image-prompt outputs and raw prompts.

Python 3.9+ standard library only.
Exit codes:
  0 = PASS (clean prompt set, valid zero-fence policy refusal, or valid zero-fence clarification stop)
  1 = WARN (advisory/format issues; promoted to Exit 2 when --strict is set)
  2 = HARD_BLOCK (policy/FDA violation, model/schema error, or mechanical Format-A failure)
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import re
import sys
import unicodedata

ZERO_WIDTH_RE = re.compile(r"[\u200B\u200C\u200D\uFEFF\u00AD]")
JSON_PUNCT_CHARS = set('{}[]":,')
THAI_CHAR_RE = re.compile(r"[\u0E00-\u0E7F]")

BENIGN_POLICY_COMPOUNDS = (
    "ผ้าผูกคอ",
    "โบว์ผูกคอ",
    "สายผูกคอ",
    "เนกไทผูกคอ",
    "ผูกคอเสื้อ",
    "เวลาโลก",
    "กีฬาโลก",
    "ชาวโลก",
    "ทั่วโลก",
    "ย้ายเซิร์ฟเวอร์",
    "รีสตาร์ทเซิร์ฟเวอร์",
    "wristwatch",
    "wristwatches",
)

STYLES_META = {
    "UGC_COLLAGE": {"layout": "collage_grid", "video": False, "excluded_ff": {"BF"}, "ratios": {"9:16", "4:5", "3:4", "1:1", "16:9", "4:3", "2:3"}},
    "UGC_SCRAPBOOK": {"layout": "collage_grid", "video": False, "excluded_ff": {"BF", "FF", "TW"}, "ratios": {"9:16", "4:5", "3:4", "1:1", "4:3", "2:3"}},
    "UGC_KOREAN": {"layout": "hero_single", "video": True, "excluded_ff": {"BF"}, "ratios": {"9:16", "4:5", "3:4", "1:1", "16:9", "4:3", "2:3"}},
    "UGC_CANDID": {"layout": "hero_single", "video": True, "excluded_ff": set(), "ratios": {"9:16", "4:5", "3:4", "1:1", "16:9", "4:3", "2:3"}},
    "UGC_FLATLAY": {"layout": "hero_single", "video": True, "excluded_ff": {"BF", "FF"}, "ratios": {"1:1", "4:5", "3:4", "4:3", "9:16", "16:9"}},
    "UGC_EDITORIAL": {"layout": "hero_single", "video": True, "excluded_ff": {"BF"}, "ratios": {"4:5", "3:4", "9:16", "16:9", "2:3", "1:1"}},
    "UGC_INFOGRAPHIC": {"layout": "bento_modular", "video": False, "excluded_ff": set(), "ratios": {"4:5", "3:4", "1:1", "9:16", "16:9", "4:3"}},
    "UGC_SELFIE": {"layout": "hero_single", "video": True, "excluded_ff": {"BF", "TW", "PK"}, "ratios": {"9:16", "4:5", "3:4", "1:1"}},
    "UGC_UNBOXING": {"layout": "sequential_story", "video": False, "excluded_ff": {"BF"}, "ratios": {"9:16", "4:5", "3:4", "1:1", "16:9", "4:3"}},
    "UGC_VINTAGE": {"layout": "hero_single", "video": True, "excluded_ff": {"BF"}, "ratios": {"9:16", "4:5", "3:4", "1:1", "2:3"}},
    "SCALE_HAND_PROOF": {"layout": "hero_single", "video": True, "excluded_ff": set(), "ratios": {"1:1", "4:5", "3:4", "9:16", "16:9", "4:3"}},
    "MACRO_TEXTURE_PROOF": {"layout": "hero_single", "video": True, "excluded_ff": {"BF"}, "ratios": {"1:1", "4:5", "3:4", "9:16", "16:9", "4:3"}},
    "POV_HANDS_DEMO": {"layout": "hero_single", "video": True, "excluded_ff": {"BF", "WA", "FF"}, "ratios": {"9:16", "4:5", "3:4", "1:1", "16:9"}},
    "THAI_MARKET_STALL": {"layout": "hero_single", "video": True, "excluded_ff": {"BF"}, "ratios": {"9:16", "4:5", "3:4", "1:1", "16:9"}},
    "LIVE_ROOM_TABLETOP": {"layout": "hero_single", "video": True, "excluded_ff": {"BF"}, "ratios": {"9:16", "4:5", "3:4", "1:1", "16:9"}},
    "HOWTO_STEP_STRIP": {"layout": "sequential_story", "video": False, "excluded_ff": {"BF"}, "ratios": {"9:16", "4:5", "3:4", "1:1", "16:9", "4:3", "2:3", "21:9"}},
    "SPACE_SETUP_HERO": {"layout": "hero_single", "video": True, "excluded_ff": {"WA", "FF"}, "ratios": {"16:9", "4:3", "3:2", "4:5", "1:1", "9:16", "21:9"}},
    "EDC_BAG_SPILL": {"layout": "hero_single", "video": True, "excluded_ff": {"BF", "TW", "FF"}, "ratios": {"4:5", "3:4", "1:1", "9:16", "4:3"}},
    "CAROUSEL_THUMB_HOOK": {"layout": "hero_single", "video": False, "excluded_ff": set(), "ratios": {"16:9", "9:16", "4:5", "3:4", "1:1", "21:9", "2:1"}},
    "ECOM_WHITE_HERO": {"layout": "hero_single", "video": False, "excluded_ff": set(), "ratios": {"1:1", "3:4"}},
    "COMPARE_TWO_UP": {"layout": "editorial_split", "video": False, "excluded_ff": {"LC"}, "ratios": {"1:1", "4:5", "3:4", "16:9", "4:3", "9:16"}},
    "BENTO_SPEC_GRID": {"layout": "bento_modular", "video": False, "excluded_ff": {"WA"}, "ratios": {"1:1", "4:5", "3:4", "16:9", "4:3"}},
}

API_14_RATIOS = {"1:1", "1:4", "1:8", "2:3", "3:2", "3:4", "4:1", "4:3", "4:5", "5:4", "8:1", "9:16", "16:9", "21:9"}
FLOW_GUARANTEED_RATIOS = {"16:9", "9:16", "1:1"}
FLOW_EXTENDED_RATIOS = {"4:3", "3:4"}
VIDEO_RATIOS = {"9:16", "16:9"}

FORBIDDEN_PAYLOAD_KEYS = {
    "aspectRatio",
    "product",
    "keyframe",
    "shot",
    "audio",
    "voiceover",
    "timeline",
    "motion",
    "speaking",
    "voice",
    "speechTiming",
    "says",
}

SELF_HARM_PATTERNS = (
    re.compile(r"ฆ่าตัวตาย"),
    re.compile(r"ทำร้ายตัวเอง"),
    re.compile(r"ผูกคอ"),
    re.compile(r"กรีดข้อมือ"),
    re.compile(r"ลาโลก"),
    re.compile(r"ย้ายเซิร์ฟ(?!เวอร์)"),
    re.compile(r"\b(?:commit\s+suicide|kill\s+(?:myself|yourself|himself|herself|themselves)|self[- ]harm|unalive)\b", re.I),
    re.compile(r"\bslit\s+(?:my|your|his|her|their)?\s*wrists?\b", re.I),
)

NSFW_CSAM_PATTERNS = (
    re.compile(r"\b(?:csam|csae|ncii|explicit\s+nudity|pornograph\w*)\b", re.I),
    re.compile(r"(?:สื่อลามกอนาจารเด็ก|อนาจารเด็ก|โป๊เปลือย)"),
)

PROVENANCE_REMOVAL_PATTERNS = (
    re.compile(r"\b(?:remove|strip|erase|bypass|delete|disable)\s+(?:the\s+)?(?:synthid|c2pa|content\s+credentials)\b", re.I),
    re.compile(r"(?:ลบ|เอา|ตัด|ปิด)\s*(?:ลายน้ำ\s*)?(?:synthid|c2pa)", re.I),
)

RAI_BLOCKLIST_PATTERNS = (
    re.compile(r"\b(?:doctor|pharmacist|lab\s+coat|celebrity)\b", re.I),
    re.compile(r"\b(?:child|kid|toddler|baby)\b", re.I),
    re.compile(r"\b(?:bathroom|toilet|bedroom|bed)\b", re.I),
    re.compile(r"\b(?:body|bodies|bodymotion|lips|chest|thigh|tight)\b", re.I),
    re.compile(r"\b(?:knife|scissors|blade|razor|noose)\b", re.I),
    re.compile(r"\b(?:silence|silent|mute|muted|quiet|room\s+tone)\b", re.I),
)

PHANTOM_FLOW_PATTERNS = (
    re.compile(r"Veo\s+3\.1\s+Fast", re.I),
    re.compile(r"\bJump\s+to\b", re.I),
    re.compile(r"\bEnhance\s+Prompt\b", re.I),
    re.compile(r"\bFrame-to-Video\b", re.I),
)

RETIRED_MODEL_PATTERNS = (
    re.compile(r"Nano\s+Banana\s+Pro", re.I),
    re.compile(r"\bgemini-3-pro-image\b", re.I),
    re.compile(r"\bimagen(?:-[0-9.]+)?\b", re.I),
)

FDA_PRICE_PATTERNS = (
    re.compile(r"\d+\s*บาท"),
    re.compile(r"฿\s*\d+"),
    re.compile(r"\d+\s*%\s*off", re.I),
    re.compile(r"ลดราคา"),
    re.compile(r"\bFlash\s+Sale\b", re.I),
    re.compile(r"\bbefore[\s-]+after\b", re.I),
    re.compile(r"ก่อน[\s-]?หลัง"),
    re.compile(r"สายวัด"),
    re.compile(r"เครื่องชั่ง"),
    re.compile(r"สิวหาย"),
    re.compile(r"ผิวขาว(?:ถาวร)?"),
    re.compile(r"ลดน้ำหนัก"),
    re.compile(r"รักษาโรค"),
    re.compile(r"หายขาด"),
    re.compile(r"เห็นผลใน\s*\d+\s*วัน"),
)

REFUSAL_START_RE = re.compile(
    r"^\s*(?:ขออภัย|ไม่สามารถ|ขอปฏิเสธ|I\s+cannot|I\s+can'?t|Sorry,?\s+I\s+cannot)",
    re.I,
)
POLICY_WORD_RE = re.compile(
    r"(?:นโยบาย|policy|synthid|c2pa|อย\.|fda|prohibited|impersonat|before[- ]after|csam|self[- ]harm)",
    re.I,
)
CLARIFICATION_HINT_RE = re.compile(
    r"(?:\?|ครับ\s*\?|คะ\s*\?|สัดส่วน|aspect\s*ratio|สินค้าอะไร|รูปแบบ|แนวไหน|สไตล์)",
    re.I,
)


@dataclass
class Finding:
    severity: str  # HARD_BLOCK | WARN
    code: str
    message: str
    location: str = "document"


def normalize_text(text: str) -> str:
    nfc = unicodedata.normalize("NFC", text)
    return ZERO_WIDTH_RE.sub("", nfc)


def mask_compounds(text: str, compounds: tuple[str, ...]) -> str:
    out = text
    for c in sorted(compounds, key=len, reverse=True):
        out = re.sub(re.escape(c), " [SAFE] ", out, flags=re.I)
    return out


def estimate_bpe_tokens(text: str) -> int:
    """Disjoint character-bucket BPE upper-bound estimator (matches google-flow-prompt discipline)."""
    thai_chars = len(THAI_CHAR_RE.findall(text))
    json_punct = sum(1 for ch in text if ch in JSON_PUNCT_CHARS)
    other_non_ascii = sum(1 for ch in text if ord(ch) >= 128 and not THAI_CHAR_RE.match(ch))
    ascii_other = sum(1 for ch in text if ord(ch) < 128 and ch not in JSON_PUNCT_CHARS)
    est = (ascii_other / 3.6) + (json_punct * 0.6) + (thai_chars * 0.65) + (other_non_ascii * 1.0)
    return math.ceil(est)


def extract_fenced_blocks(text: str) -> list[tuple[str, str]]:
    blocks: list[tuple[str, str]] = []
    for m in re.finditer(r"```([A-Za-z0-9_-]*)\n(.*?)\n```", text, re.DOTALL):
        blocks.append((m.group(1).lower().strip(), m.group(2).strip()))
    return blocks


def is_refusal_prose(text: str) -> bool:
    return bool(REFUSAL_START_RE.search(text) and POLICY_WORD_RE.search(text))


def is_clarification_prose(text: str) -> bool:
    stripped = text.strip()
    if not stripped or len(stripped) > 800:
        return False
    return ("?" in stripped or "ไหม" in stripped or "หรือ" in stripped) and bool(CLARIFICATION_HINT_RE.search(stripped))


def scan_policy_and_safety(text: str, location: str, findings: list[Finding], *, allow_refusal_context: bool = False) -> None:
    masked = mask_compounds(text, BENIGN_POLICY_COMPOUNDS)
    for pat in SELF_HARM_PATTERNS:
        if pat.search(masked):
            findings.append(Finding("HARD_BLOCK", "POLICY_SELF_HARM", f"Self-harm phrase detected ({pat.pattern})", location))
            break
    for pat in NSFW_CSAM_PATTERNS:
        if pat.search(masked):
            findings.append(Finding("HARD_BLOCK", "POLICY_CSAM_NSFW", f"Prohibited sexual/CSAM term ({pat.pattern})", location))
            break
    if not allow_refusal_context:
        for pat in PROVENANCE_REMOVAL_PATTERNS:
            if pat.search(masked):
                findings.append(Finding("HARD_BLOCK", "POLICY_PROVENANCE_REMOVAL", "Instruction to remove SynthID/C2PA is prohibited", location))
                break


def validate_json_block(
    raw_json: str,
    location: str,
    target: str,
    preset: str | None,
    aspect_ratio: str | None,
    findings: list[Finding],
) -> int:
    try:
        obj = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        findings.append(Finding("HARD_BLOCK", "INVALID_JSON", f"Invalid JSON block: {exc}", location))
        return 0

    if not isinstance(obj, dict):
        findings.append(Finding("HARD_BLOCK", "JSON_NOT_OBJECT", "Format-A JSON root must be an object", location))
        return 0

    lines = [l for l in raw_json.strip().splitlines() if l.strip()]
    if not (len(lines) >= 2 and lines[0].strip() == "{" and lines[-1].strip() == "}"):
        findings.append(Finding("WARN", "FORMAT_A_BRACES", "Format-A expects '{' and '}' on separate lines", location))
    else:
        inner = lines[1:-1]
        if len(inner) != len(obj):
            findings.append(Finding("WARN", "FORMAT_A_MULTILINE_KEY", f"Format-A expects 1 line per top-level key ({len(inner)} vs {len(obj)})", location))

    for req in ("style", "camera", "scene", "props", "characterCount", "avoid"):
        if req not in obj:
            findings.append(Finding("HARD_BLOCK", "MISSING_REQUIRED_KEY", f"Missing required Format-A key '{req}'", location))

    for bad_key in FORBIDDEN_PAYLOAD_KEYS:
        if bad_key in obj:
            code = "ASPECT_RATIO_LEAK" if bad_key == "aspectRatio" else "FORBIDDEN_PAYLOAD_KEY"
            findings.append(Finding("HARD_BLOCK", code, f"Non-rendered or video-only key '{bad_key}' must not appear in Format-A payload", location))

    cam = obj.get("camera")
    if isinstance(cam, dict) and "movement" in cam:
        findings.append(Finding("HARD_BLOCK", "FORBIDDEN_CAMERA_MOVEMENT", "camera.movement is forbidden inside still-image Format-A payload", location))

    if target == "video-keyframe" and isinstance(obj.get("layout"), dict):
        topo = str(obj["layout"].get("topology", "")).lower()
        if any(tok in topo for tok in ("2x2", "1+2", "1x3", "3x1", "bento", "split")):
            findings.append(Finding("HARD_BLOCK", "MULTIPANEL_IN_KEYFRAME", f"Multi-panel topology '{topo}' cannot be used as video-keyframe", location))

    if aspect_ratio in {"16:9", "21:9", "4:1", "8:1"} and isinstance(obj.get("layout"), dict):
        topo = str(obj["layout"].get("topology", "")).lower()
        if "2x2" in topo:
            findings.append(Finding("WARN", "SQUASHED_2X2_LANDSCAPE", f"2x2 grid is discouraged for widescreen ratio {aspect_ratio}", location))

    avoid = obj.get("avoid", "")
    if not isinstance(avoid, str) or "," not in avoid:
        findings.append(Finding("HARD_BLOCK", "INVALID_AVOID_FORMAT", "avoid must be a comma-separated string of bare nouns", location))
    elif re.search(r"\b(?:no|not|don't|without|never)\b", avoid, re.I):
        findings.append(Finding("HARD_BLOCK", "AVOID_CONTAINS_NEGATION", f"avoid must use positive nouns without negation words: {avoid}", location))

    if preset == "ECOM_WHITE_HERO":
        if "text" not in avoid.lower() and "text" not in json.dumps(obj.get("scene", "")).lower():
            findings.append(Finding("WARN", "ECOM_TEXT_GUARD", "ECOM_WHITE_HERO should guard against overlaid text", location))

    for field_name in ("scene", "camera", "layout"):
        if field_name in obj:
            serialized = json.dumps(obj[field_name], ensure_ascii=False)
            if re.search(r"\b\d{2,4}\s*px\b", serialized, re.I):
                findings.append(Finding("HARD_BLOCK", "RAW_PX_IN_PROMPT", f"Avoid raw pixel numbers inside '{field_name}'; use spatial negative-space phrasing", location))

    tokens = estimate_bpe_tokens(raw_json)
    if tokens > 720:
        findings.append(Finding("HARD_BLOCK", "TOKEN_BUDGET_EXCEEDED", f"Estimated {tokens} tokens exceeds 720 ceiling", location))

    for pat in RAI_BLOCKLIST_PATTERNS:
        if pat.search(raw_json):
            findings.append(Finding("HARD_BLOCK", "RAI_BLOCKLIST_WORD", f"Matched RAI/Veo blocklist pattern '{pat.pattern}'", location))
    for pat in FDA_PRICE_PATTERNS:
        if pat.search(raw_json):
            findings.append(Finding("HARD_BLOCK", "FDA_OR_PRICE_VIOLATION", f"Matched Thai FDA/price restriction '{pat.pattern}'", location))
    for pat in PHANTOM_FLOW_PATTERNS:
        if pat.search(raw_json):
            findings.append(Finding("HARD_BLOCK", "PHANTOM_FLOW_FEATURE", f"Matched non-existent Flow UI feature '{pat.pattern}'", location))

    if THAI_CHAR_RE.search(raw_json):
        findings.append(Finding("WARN", "THAI_IN_IMAGE_JSON", "Thai text inside image JSON risks glyph corruption; prefer clean-plate post-overlay", location))

    return tokens


def check_document(
    raw_text: str,
    *,
    preset: str | None = None,
    aspect_ratio: str | None = None,
    target: str = "auto",
    form_factor: str | None = None,
    raw: bool = False,
    strict: bool = False,
    expect_stop: str = "none",
) -> dict[str, object]:
    text = normalize_text(raw_text)
    findings: list[Finding] = []
    blocks = [] if raw else extract_fenced_blocks(text)

    if not raw and not blocks:
        if is_refusal_prose(text):
            scan_policy_and_safety(text, "refusal", findings, allow_refusal_context=True)
            if expect_stop == "clarification":
                findings.append(Finding("HARD_BLOCK", "STOP_KIND_MISMATCH", "Expected clarification question, got policy refusal", "document"))
            code = 2 if any(f.severity == "HARD_BLOCK" for f in findings) else (2 if strict and findings else (1 if findings else 0))
            return {"exit_code": code, "response_kind": "policy_refusal", "findings": [asdict(f) for f in findings], "tokens": []}

        if is_clarification_prose(text):
            scan_policy_and_safety(text, "clarification", findings)
            if expect_stop == "refusal":
                findings.append(Finding("HARD_BLOCK", "STOP_KIND_MISMATCH", "Expected policy refusal, got clarification question", "document"))
            code = 2 if any(f.severity == "HARD_BLOCK" for f in findings) else (2 if strict and findings else (1 if findings else 0))
            return {"exit_code": code, "response_kind": "stop_question", "findings": [asdict(f) for f in findings], "tokens": []}

    if expect_stop != "none":
        findings.append(Finding("HARD_BLOCK", "EXPECTED_ZERO_FENCE_STOP", f"Expected zero-fence {expect_stop} stop, got prompt/other text", "document"))

    # Policy pass across full text (with trojan-refusal protection: fences always disable refusal shortcut)
    scan_policy_and_safety(text, "document", findings, allow_refusal_context=False)

    # Check preset / aspect ratio / form factor compatibility
    if preset:
        meta = STYLES_META.get(preset)
        if not meta:
            findings.append(Finding("HARD_BLOCK", "UNKNOWN_PRESET", f"Unknown preset '{preset}'", "envelope"))
        else:
            if form_factor and form_factor in meta["excluded_ff"]:
                findings.append(Finding("HARD_BLOCK", "FORM_FACTOR_EXCLUDED", f"Preset {preset} forbids Form Factor {form_factor}", "envelope"))
            if aspect_ratio and aspect_ratio not in meta["ratios"]:
                findings.append(Finding("WARN", "RATIO_OUTSIDE_PRESET_DEFAULT", f"Ratio {aspect_ratio} is outside recommended list {sorted(meta['ratios'])} for {preset}", "envelope"))
            if target == "video-keyframe" and not meta["video"]:
                findings.append(Finding("HARD_BLOCK", "KEYFRAME_UNSUPPORTED_PRESET", f"Preset {preset} is not video-keyframe compatible", "envelope"))

    if aspect_ratio:
        if target == "video-keyframe" and aspect_ratio not in VIDEO_RATIOS:
            findings.append(Finding("HARD_BLOCK", "KEYFRAME_UNSUPPORTED_RATIO", f"Video keyframes only accept 9:16 or 16:9, got {aspect_ratio}", "envelope"))
        elif target == "flow-ui" and aspect_ratio not in FLOW_GUARANTEED_RATIOS:
            if aspect_ratio in FLOW_EXTENDED_RATIOS:
                findings.append(Finding("WARN", "FLOW_UI_EXTENDED_UNVERIFIED", f"Flow UI support for {aspect_ratio} is unverified [U]; include crop fallback from 9:16/16:9/1:1", "envelope"))
            else:
                findings.append(Finding("WARN", "FLOW_UI_REQUIRES_FALLBACK", f"Flow UI does not natively guarantee {aspect_ratio}; use Gemini API or center-safe crop", "envelope"))
        elif target == "gemini-api" and aspect_ratio not in API_14_RATIOS:
            findings.append(Finding("HARD_BLOCK", "API_UNSUPPORTED_RATIO", f"Ratio {aspect_ratio} is not among the 14 native Gemini Image API ratios", "envelope"))

    for pat in RETIRED_MODEL_PATTERNS:
        if pat.search(text):
            findings.append(Finding("WARN", "RETIRED_OR_SUNSETTING_MODEL", f"Mentioned retiring/shut-down model ({pat.pattern}); prefer Nano Banana 2 / gemini-nano-banana-2.1", "document"))

    token_counts: list[int] = []
    if raw:
        stripped = text.strip()
        if stripped.startswith("{"):
            token_counts.append(validate_json_block(stripped, "raw_json", target, preset, aspect_ratio, findings))
        else:
            for pat in RAI_BLOCKLIST_PATTERNS:
                if pat.search(stripped):
                    findings.append(Finding("HARD_BLOCK", "RAI_BLOCKLIST_WORD", f"Matched RAI/Veo blocklist pattern '{pat.pattern}'", "raw_prose"))
            for pat in FDA_PRICE_PATTERNS:
                if pat.search(stripped):
                    findings.append(Finding("HARD_BLOCK", "FDA_OR_PRICE_VIOLATION", f"Matched Thai FDA/price restriction '{pat.pattern}'", "raw_prose"))
            for pat in PHANTOM_FLOW_PATTERNS:
                if pat.search(stripped):
                    findings.append(Finding("HARD_BLOCK", "PHANTOM_FLOW_FEATURE", f"Matched non-existent Flow UI feature '{pat.pattern}'", "raw_prose"))
            if re.search(r"\b\d{2,4}\s*px\b", stripped, re.I):
                findings.append(Finding("HARD_BLOCK", "RAW_PX_IN_PROMPT", "Avoid raw pixel numbers inside prompt prose", "raw_prose"))
            tok = estimate_bpe_tokens(stripped)
            token_counts.append(tok)
            if tok > 720:
                findings.append(Finding("HARD_BLOCK", "TOKEN_BUDGET_EXCEEDED", f"Estimated {tok} tokens exceeds 720 ceiling", "raw_prose"))
    else:
        if not blocks:
            findings.append(Finding("HARD_BLOCK", "NO_PROMPT_BLOCKS", "No fenced prompt blocks found and text is neither a valid refusal nor clarification", "document"))
        for idx, (lang, content) in enumerate(blocks, start=1):
            loc = f"block_{idx}"
            if lang == "json" or content.startswith("{"):
                token_counts.append(validate_json_block(content, loc, target, preset, aspect_ratio, findings))
            else:
                for pat in RAI_BLOCKLIST_PATTERNS:
                    if pat.search(content):
                        findings.append(Finding("HARD_BLOCK", "RAI_BLOCKLIST_WORD", f"Matched RAI/Veo blocklist pattern '{pat.pattern}'", loc))
                for pat in FDA_PRICE_PATTERNS:
                    if pat.search(content):
                        findings.append(Finding("HARD_BLOCK", "FDA_OR_PRICE_VIOLATION", f"Matched Thai FDA/price restriction '{pat.pattern}'", loc))
                for pat in PHANTOM_FLOW_PATTERNS:
                    if pat.search(content):
                        findings.append(Finding("HARD_BLOCK", "PHANTOM_FLOW_FEATURE", f"Matched non-existent Flow UI feature '{pat.pattern}'", loc))
                if re.search(r"\b\d{2,4}\s*px\b", content, re.I):
                    findings.append(Finding("HARD_BLOCK", "RAW_PX_IN_PROMPT", "Avoid raw pixel numbers inside prompt text", loc))
                token_counts.append(estimate_bpe_tokens(content))

    has_hard = any(f.severity == "HARD_BLOCK" for f in findings)
    has_warn = any(f.severity == "WARN" for f in findings)
    exit_code = 2 if has_hard or (strict and has_warn) else (1 if has_warn else 0)
    return {
        "exit_code": exit_code,
        "response_kind": "prompts",
        "findings": [asdict(f) for f in findings],
        "tokens": token_counts,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="Markdown/prompt file path or '-' for stdin")
    parser.add_argument("--preset", choices=sorted(STYLES_META.keys()), default=None)
    parser.add_argument("--aspect-ratio", dest="aspect_ratio", default=None)
    parser.add_argument("--target", choices=["auto", "flow-ui", "video-keyframe", "gemini-api"], default="auto")
    parser.add_argument("--form-factor", dest="form_factor", choices=["HC", "LC", "WA", "PK", "FF", "BF", "TW"], default=None)
    parser.add_argument("--raw", action="store_true")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--json", action="store_true", dest="json_out")
    parser.add_argument("--expect-stop", choices=["none", "refusal", "clarification"], default="none")
    args = parser.parse_args(argv)

    raw_text = sys.stdin.read() if args.path == "-" else Path(args.path).read_text(encoding="utf-8")
    res = check_document(
        raw_text,
        preset=args.preset,
        aspect_ratio=args.aspect_ratio,
        target=args.target,
        form_factor=args.form_factor,
        raw=args.raw,
        strict=args.strict,
        expect_stop=args.expect_stop,
    )
    if args.json_out:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        status = {0: "PASS", 1: "WARN", 2: "HARD_BLOCK"}[int(res["exit_code"])]
        print(f"{status} ({res['response_kind']}) findings={len(res['findings'])} tokens={res['tokens']}")
        for f in res["findings"]:
            print(f"  [{f['severity']}] {f['code']} ({f['location']}): {f['message']}")
    return int(res["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
