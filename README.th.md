# affiliate-image-prompt

**ภาษา:** [English](README.md) | ภาษาไทย

Agent Skill กลางสำหรับเขียนพรอมต์สร้างภาพนิ่งเพื่อการขายของออนไลน์และ Affiliate ที่รองรับหลายสัดส่วน (`9:16`, `4:5`, `3:4`, `1:1`, `16:9`, `4:3`, `2:3`, `21:9` และแบนเนอร์ `2:1`) ครอบคลุม **`22` สไตล์** สำหรับ **Google Flow (`Nano Banana 2`)** และ **Gemini Image API (`gemini-nano-banana-2.1`)**

พัฒนาต่อยอดจากงานวิจัยของ Lean Research Council (`RES-017`) ด้วยโครงสร้างแบบ zero-dependency (Python 3.9+ stdlib และ Node >= 18 built-in)

## จุดเด่นของแพ็กเกจ

- **แค็ตตาล็อก `22` สไตล์ (แบ่ง `4` กลุ่มเจตนาผู้ซื้อ + ทางลัด `Starter 5`):** คง `10` สไตล์ UGC ตั้งต้นครบ (`UGC_COLLAGE` ถึง `UGC_VINTAGE`) และเพิ่ม `12` สไตล์ใหม่ที่ไม่ซ้ำซ้อน (`ECOM_WHITE_HERO`, `SCALE_HAND_PROOF`, `MACRO_TEXTURE_PROOF`, `POV_HANDS_DEMO`, `THAI_MARKET_STALL`, `LIVE_ROOM_TABLETOP`, `HOWTO_STEP_STRIP`, `SPACE_SETUP_HERO`, `EDC_BAG_SPILL`, `CAROUSEL_THUMB_HOOK`, `COMPARE_TWO_UP`, `BENTO_SPEC_GRID`) พร้อมกฎ Form Factor และแฟล็ก `videoKeyframeCompatible`
- **รองรับหลายสัดส่วนอย่างเป็นระบบ:** แยกขีดความสามารถจริงระหว่าง `Flow UI` (`16:9`/`9:16`/`1:1` `[E]`), `Gemini Image API` (`14` สัดส่วน `[V]` บน `gemini-nano-banana-2.1`), และ `Video Keyframe` (`9:16`/`16:9` `[V]`) โดยสลับโครงสร้างกริด (`1+2`, `1x3`, `3x1`, `2x2`, `1x2`, `hero_single`) และเว้นพื้นที่ปลอดภัย `5 Safe Zones` ด้วยคำบรรยายเชิงพื้นที่
- **คุมตัวอักษรไทยและกฎหมาย อย./แพลตฟอร์ม:** ใช้ `clean-plate-for-post-overlay` เป็นค่าเริ่มต้น (`text-free` บน `ECOM_WHITE_HERO`), รักษา `SynthID` พร้อมเตือนเปิดป้าย AIGC หลัง Export 2D, ห้ามภาพ Before-After ผิว/น้ำหนัก/อาหารเสริมตามกฎหมาย อย. ไทย และห้ามฝังราคาตายตัว

## ติดตั้งผ่าน `npx`

### 1. ผ่าน `npx skills` (แนะนำ — ครอบคลุมหลายเอเจนต์)

```bash
# ติดตั้งแบบ global ให้ Codex, Claude Code, Antigravity และ Gemini CLI
npx skills add leanforgeth/affiliate-image-prompt -g -a codex claude-code antigravity gemini-cli -y

# หรือติดตั้งเฉพาะโปรเจกต์ปัจจุบัน
npx skills add leanforgeth/affiliate-image-prompt -a codex claude-code -y
```

### 2. ผ่านตัวติดตั้ง CLI ของแพ็กเกจโดยตรง (`npx github:...`)

```bash
# ติดตั้งเฉพาะโปรเจกต์ปัจจุบัน (ค่าเริ่มต้น: agents และ claude-code)
npx github:leanforgeth/affiliate-image-prompt

# ติดตั้งแบบ global ให้หลายเอเจนต์พร้อมกัน
npx github:leanforgeth/affiliate-image-prompt --global --agent codex claude-code antigravity gemini-cli cursor

# ดูรายการไฟล์ในแพ็กเกจ หรือทดสอบแบบไม่แก้ไฟล์จริง
npx github:leanforgeth/affiliate-image-prompt --list
npx github:leanforgeth/affiliate-image-prompt --global --dry-run
```

## ติดตั้งบน Gemini Web และ Gemini App (`.zip`)

สร้างไฟล์ `.zip` ที่สะอาดและได้ค่าแฮชตรงกันทุกครั้งสำหรับอัปโหลดเข้า `https://gemini.google.com` (**การปรับแต่ง -> ทักษะ -> อัปโหลดไฟล์ทักษะ**) และใช้งานร่วมกับแอป Gemini บน macOS:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/export_gemini_skill.py
```

ไฟล์ที่ได้จะอยู่ที่ `dist/affiliate-image-prompt-gemini-skill.zip` (มีเฉพาะ `SKILL.md` ที่รากไฟล์และ `references/*.md`)

## ตัวตรวจพรอมต์อัตโนมัติ (`check_image_prompt.py`)

ตรวจพรอมต์ Format-A JSON หรือข้อความเดี่ยวด้วย Python 3.9+ stdlib โดยไม่ต้องติดตั้งไลบรารีเพิ่ม:

```bash
# ตรวจผลลัพธ์จากสกิล (Exit 0 = PASS, 1 = WARN, 2 = HARD_BLOCK)
python3 skills/affiliate-image-prompt/scripts/check_image_prompt.py output.md --preset SCALE_HAND_PROOF --aspect-ratio 4:5 --target gemini-api

# โหมดเคร่งครัดและส่งออก JSON
python3 skills/affiliate-image-prompt/scripts/check_image_prompt.py output.md --strict --json

# ตรวจ Format-A JSON เดี่ยวสำหรับ Flow UI
python3 skills/affiliate-image-prompt/scripts/check_image_prompt.py prompt.json --raw --target flow-ui --aspect-ratio 9:16
```

## การตรวจสอบและทดสอบ

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_package.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/export_gemini_skill.py --check
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 tests/install_smoke.py
```

## สัญญาอนุญาต

เผยแพร่ภายใต้สัญญาอนุญาต [MIT](LICENSE)
