#!/usr/bin/env python3
"""
================================================================================
UNSEALED ARCHIVES PRESS — V5.0 BEHANCE EDITORIAL PINTEREST -> AMAZON KDP STUDIO
================================================================================
Generates museum-grade 1000x1500 (2:3) Behance-inspired editorial book ad posters
rendered at 2x supersampling (2000x3000 -> 1000x1500 LANCZOS + UnsharpMask, 500 DPI)
across 4 luxury Behance art-direction systems & 50 verified archival dossiers:
  1. behance_swiss_gallery     — Warm Limestone Museum Grid + Real Kindle Cover + Spread
  2. behance_obsidian_monolith — Dark Architectural Spotlight + Registration Marks + Brass Rules
  3. behance_tactile_split     — 50/50 Film Still + Cream Paper Card + Seam-Overlapping Book
  4. behance_editorial_dossier — Neo-Editorial Archival Spread Plate + Floating Kindle Cover

Dispatches via Make #2 Router Branch #3 (media_type="pinterest_whop") with 0 MB Make transfer:
15 Pins/day x 31 days x 2 ops = 930 / 1,000 Make #2 Free Ops/Month!
================================================================================
"""

from __future__ import annotations

import argparse
import datetime
import io
import json
import math
import os
import random
import re
import sys
import time
from typing import Dict, List, Optional, Tuple

import numpy as np
import requests
import seo_v10_core
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(BASE_DIR, "fonts")
ASSET_DIR = os.path.join(BASE_DIR, "assets")
STATE_FILE = os.path.join(BASE_DIR, "state", "pin_history.json")
BANK_FILE = os.path.join(BASE_DIR, "dossiers_bank.json")
PUBLISHED_DIR = os.path.join(BASE_DIR, "published")

# Live verified Amazon KDP URLs (Paperback + Kindle auto-linked on Amazon!)
KDP_LINKS = {
    "book1": "https://www.amazon.com/dp/B0HT8718HT",  # The Declassified Vault — $22.99 Paperback + $8.99 Kindle / FREE on KU
    "book2": "https://www.amazon.com/dp/B0GYB2WDDW",  # History Unsealed — $8.99 Kindle / FREE on Kindle Unlimited
}
# Direct Kindle ASINs used automatically during active 48-hour KDP Free Book Promotions ($0.00 FREE!)
KDP_FREE_PROMO_LINKS = {
    "book1": "https://www.amazon.com/dp/B0H5BZFQQS",
    "book2": "https://www.amazon.com/dp/B0GYB2WDDW",
}
# Exact Amazon KDP Free Book Promotion dates in Pacific Time (America/Los_Angeles — Amazon KDP's official clock!)
FREE_PROMO_WINDOWS = {
    "book1": ("2026-11-30", "2026-12-01"),  # Confirmed 48h Free Book Promotion (Mon Nov 30 – Tue Dec 1 PST)!
    "book2": None,                           # Ready: set to ("2026-12-04", "2026-12-05") once scheduled in KDP!
}


def is_free_promo_active(book_key: str) -> bool:
    """Return True when book_key is inside its scheduled Amazon KDP Free Book Promotion (PST)."""
    override = os.environ.get("FORCE_FREE_PROMO_BOOK", "").strip().lower()
    if override:
        return override == str(book_key).lower()
    win = FREE_PROMO_WINDOWS.get(book_key)
    if not win:
        return False
    try:
        from zoneinfo import ZoneInfo
        today_pst = datetime.datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d")
    except Exception:
        today_pst = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=8)).strftime("%Y-%m-%d")
    return win[0] <= today_pst <= win[1]


_UNIQUE_LIGHTING_MOODS = [
    "dramatic amber tungsten desk lamp light cutting through deep shadows, volumetric dust motes",
    "rain-drenched midnight European street reflections, cold sodium lamps and wet cobblestones",
    "crisp golden-hour winter sunrise slanting across misty landscape, warm atmospheric haze",
    "foggy coastal pre-dawn harbor mist in muted steel blue and silver light",
    "rich chiaroscuro candlelight illuminating weathered stone arches and parchment maps",
    "overcast moody wartime documentary daylight, soft silver sky and crisp realistic texture",
    "emerald submarine control-room instrument glow in dim atmospheric steel corridors",
    "sunlit Renaissance travertine courtyard with dramatic long architectural shadows",
    "dramatic museum vitrine spotlight from above onto authentic historical artifacts",
    "snowbound high-altitude alpine morning expedition light, crisp frosty blue-white air",
    "warm desert twilight sunset haze casting terracotta gold over ancient stone ruins",
    "stormy North Atlantic slate ocean swells under brooding dark clouds",
    "warm 1960s Kodachrome archive photography with rich natural sunlight and subtle film grain",
    "dim intelligence briefing bunker illuminated by glowing wall maps and brass lamps",
    "autumn mist drifting through ancient European forest ruins at dawn",
    "high-contrast noir moonlight streaming through tall Venetian blinds in a dark study",
]

_UNIQUE_CAMERA_ANGLES = [
    "wide architectural establishing shot on 35mm cinema lens, dramatic depth of field",
    "moody overhead archival desk flatlay composition with weathered maps, brass compass and aged brass instruments",
    "dramatic low-angle heroic perspective looking up toward monumental historic silhouette",
    "intimate medium documentary photograph framed with authentic historical foreground objects",
    "elevated atmospheric vantage point overlooking vast historic terrain and architecture",
    "cinematic telephoto compressed perspective through fog and atmospheric mist",
    "symmetrical corridor vanishing-point framing inside historic stone or steel architecture",
    "editorial macro still-life focus on authentic period artifacts in dramatic side lighting",
    "panoramic horizon-line documentary composition with dramatic moody sky",
    "off-center rule-of-thirds gallery photograph with rich dark negative space for clean editorial typography",
]

_UNIQUE_COLOR_GRADES = [
    "warm Rembrandt ochre, deep espresso shadows and burnished antique gold highlights",
    "muted Nordic teal, iron charcoal and icy silver-blue documentary palette",
    "authentic 1960s Kodachrome warm amber, olive drab and desaturated crimson tones",
    "deep obsidian navy, warm tungsten brass and parchment ivory accents",
    "earthy Venetian terracotta, aged limestone cream and deep slate shadow contrast",
    "subtle sepia-tinted archival silver-gelatin press photograph tone with rich midtones",
    "moody British intelligence forest green, mahogany wood and warm brass highlights",
    "frosty arctic slate blue, crisp snow ivory and dramatic storm charcoal",
]


def generate_fresh_ai_historical_scene(dossier: dict, book_key: str, width: int = 640, height: int = 960) -> Optional[Image.Image]:
    """Generate a 100% UNIQUE, never-repeated photorealistic historical scene per Pin via free GPU clusters.
    Uses Combinatorial Visual DNA (16 lighting moods x 10 camera angles x 8 color grades = 1,280+ distinct looks
    per dossier) + true random seed every run so NO TWO PINS EVER LOOK ALIKE!
    """
    if os.environ.get("DISABLE_AI_BG", "").strip().lower() in ("1", "true", "yes"):
        return None
    title = str(dossier.get("title") or "").strip()
    code = str(dossier.get("code") or "").strip()
    yr = clean_year(dossier.get("year"))
    era_hint = (
        "authentic Cold War 1950s-1980s espionage, naval, diplomatic and intelligence history"
        if book_key == "book1"
        else "authentic ancient, medieval, imperial, maritime and wartime world history"
    )
    mood = random.choice(_UNIQUE_LIGHTING_MOODS)
    cam = random.choice(_UNIQUE_CAMERA_ANGLES)
    grade = random.choice(_UNIQUE_COLOR_GRADES)
    rand_seed = random.randint(1, 2_147_483_647)

    prompt = (
        f"Ultra-photorealistic museum documentary photograph depicting {title} ({code}, {yr}), {era_hint}. "
        f"Composition: {cam}. Lighting: {mood}. Color grade: {grade}. "
        f"Shot on medium-format analog film, razor sharp authentic period realism, full bleed edge-to-edge, "
        f"ZERO text, ZERO words, ZERO letters, ZERO numbers, ZERO watermarks, ZERO book covers, ZERO frames, ZERO cartoons."
    )
    neg = "text, words, letters, numbers, typography, watermark, logo, signature, border, frame, letterbox, black bars, book cover, cartoon, anime, illustration, comic, deformed"
    w_s = max(512, min(896, (width // 64) * 64))
    h_s = max(512, min(960, (height // 64) * 64))

    spaces = [
        ("FLUX.1-schnell", "https://black-forest-labs-flux-1-schnell.hf.space", "/infer", [prompt, rand_seed, True, w_s, h_s, 4]),
        ("SD-3.5-Turbo",   "https://stabilityai-stable-diffusion-3-5-large-turbo.hf.space", "/infer", [prompt, neg, rand_seed, True, w_s, h_s, 1.0, 4]),
        ("FLUX.1-merged",  "https://multimodalart-flux-1-merged.hf.space", "/infer", [prompt, rand_seed, True, w_s, h_s, 3.5, 8]),
    ]
    hf_tok = (os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN") or "").strip()
    hdrs = {"Authorization": f"Bearer {hf_tok}"} if hf_tok else {}
    for label, base, ep, data in spaces:
        try:
            r = requests.post(f"{base}/gradio_api/call{ep}", json={"data": data}, headers=hdrs, timeout=18)
            if r.status_code != 200:
                print(f"[V6 AI SCENE HTTP {r.status_code}] {label}", flush=True)
                continue
            eid = r.json().get("event_id")
            if not eid:
                continue
            with requests.get(f"{base}/gradio_api/call{ep}/{eid}", headers=hdrs, stream=True, timeout=55) as sr:
                ev = None
                for line in sr.iter_lines(decode_unicode=True):
                    if not line:
                        continue
                    if line.startswith("event:"):
                        ev = line.split(":", 1)[1].strip()
                    elif line.startswith("data:") and ev == "complete":
                        payload = json.loads(line.split(":", 1)[1].strip())
                        img_info = payload[0] if isinstance(payload, list) and payload else None
                        img_url = img_info.get("url") if isinstance(img_info, dict) else None
                        if img_url:
                            ir = requests.get(img_url, headers=hdrs, timeout=25)
                            if ir.status_code == 200 and len(ir.content) > 25000:
                                im = Image.open(io.BytesIO(ir.content)).convert("RGB")
                                print(f"[V6 UNIQUE AI SCENE OK] {label} seed={rand_seed} {im.size} for '{code}' ({yr})", flush=True)
                                return im
        except Exception as _ae:
            print(f"[V6 AI SCENE SKIP] {label}: {str(_ae)[:90]}", flush=True)
            continue
    # Tier 4: Unlimited free AI Horde anonymous GPU cluster fallback (random seed!)
    try:
        r = requests.post(
            "https://stablehorde.net/api/v2/generate/async",
            headers={"apikey": "0000000000", "Client-Agent": "UnsealedPinterestV6:1.1:github"},
            json={
                "prompt": f"{prompt} ### {neg}",
                "params": {"width": min(768, w_s), "height": min(768, h_s), "steps": 22, "cfg_scale": 7.0, "seed": str(rand_seed), "n": 1},
                "models": ["AlbedoBase XL (SDXL)", "Juggernaut XL", "ICBINP - I Can't Believe It's Not Photography"],
                "nsfw": False, "censor_nsfw": True, "r2": True,
            },
            timeout=18,
        )
        if r.status_code in (200, 202):
            gid = r.json().get("id")
            if gid:
                t0 = time.time()
                while time.time() - t0 < 55:
                    time.sleep(4)
                    chk = requests.get(f"https://stablehorde.net/api/v2/generate/check/{gid}", timeout=12).json()
                    if chk.get("done"):
                        st = requests.get(f"https://stablehorde.net/api/v2/generate/status/{gid}", timeout=15).json()
                        gens = st.get("generations") or []
                        if gens and gens[0].get("img"):
                            ir = requests.get(gens[0]["img"], timeout=25)
                            if ir.status_code == 200 and len(ir.content) > 25000:
                                im = Image.open(io.BytesIO(ir.content)).convert("RGB")
                                print(f"[V6 UNIQUE AI SCENE OK] AI-Horde seed={rand_seed} {im.size} for '{code}' ({yr})", flush=True)
                                return im
                        break
                    if chk.get("wait_time", 0) > 75:
                        break
    except Exception:
        pass
    return None

BOOK_META = {
    "book1": {
        "vol": "VOL. I",
        "title_short": "THE DECLASSIFIED VAULT",
        "subtitle_short": "25 Secret Cold War, CIA & KGB Operations",
        "cover_file": "book1_kindle_cover.jpg",
        "fallback_cover": "book1_cover.png",
        "spread_file": "book1_spread.jpg",
        "accent": (196, 36, 38),       # Archival Vermilion
        "gold": (198, 154, 58),        # Burnished Brass
        "gold_bright": (238, 198, 88), # Spotlight Gold
        "scenes": ['scene_cia_desk.jpg', 'scene_dark_academia.jpg', 'scene_museum_archive.jpg', 'scene_collector_pedestal.jpg', 'scene_editorial_coffee.jpg'],
        "has_paperback": True,
    },
    "book2": {
        "vol": "VOL. II",
        "title_short": "HISTORY UNSEALED",
        "subtitle_short": "25 Hidden Turning Points That Rewrote History",
        "cover_file": "book2_kindle_cover.jpg",
        "fallback_cover": "book2_cover.png",
        "spread_file": "book2_spread.jpg",
        "accent": (176, 128, 42),      # Museum Bronze-Gold
        "gold": (194, 150, 56),
        "gold_bright": (240, 200, 92),
        "scenes": ['scene_cia_desk.jpg', 'scene_dark_academia.jpg', 'scene_museum_archive.jpg', 'scene_collector_pedestal.jpg', 'scene_editorial_coffee.jpg'],
        "has_paperback": False,
    },
}

SEO_TEMPLATES = {
    "book1": [
        "Declassified {year}: {code} — Inside The Declassified Vault (Amazon Kindle)",
        "{code} ({year}) — 25 Secret Cold War CIA & KGB Files | Illustrated Book",
        "The True Story of {code} ({year}) | 86 Full-Color Archival Pages on Kindle",
        "Cold War Secrets Unsealed: {code} — Free on Kindle Unlimited ($8.99 Kindle)",
    ],
    "book2": [
        "Hidden History ({year}): {code} — Inside History Unsealed (Amazon Kindle)",
        "{code} ({year}) — 25 Forgotten Turning Points | Illustrated Collector Book",
        "The Untold Story of {code} ({year}) | 86 Full-Color Archival Pages on Kindle",
        "What Really Happened in {year}: {code} — Free on Kindle Unlimited ($8.99)",
    ],
}


# ------------------------------------------------------------------------------
# TYPOGRAPHY & IMAGE UTILITIES (2x SUPERSAMPLED 2000x3000 -> 1000x1500 @ 500 DPI)
# ------------------------------------------------------------------------------
def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    p = os.path.join(FONT_DIR, name)
    if os.path.exists(p):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    for fb in ("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"):
        for d in ("/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/liberation"):
            fp = os.path.join(d, fb)
            if os.path.exists(fp):
                return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def clean_code(raw_code: str) -> str:
    txt = str(raw_code or "").strip()
    txt = re.sub(r"^ARCHIVE\s*#\d+\s*[•\-—:]\s*", "", txt, flags=re.IGNORECASE)
    return txt.strip()


def clean_year(raw_y) -> str:
    s = str(raw_y or "").strip()
    m = re.search(r"\b(\d{3,4}(?:\s*[–\-]\s*\d{2,4})?)\b", s)
    return m.group(1) if m else (s[:12] or "ARCHIVE")


def load_cover_crop(path: str, w: int, h: int, y_bias: float = 0.50) -> Image.Image:
    im = Image.open(path).convert("RGB")
    iw, ih = im.size
    sc = max(w / max(1, iw), h / max(1, ih))
    nw, nh = int(round(iw * sc)), int(round(ih * sc))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - w) // 2
    y0 = int(round((nh - h) * y_bias))
    y0 = max(0, min(nh - h, y0))
    return im.crop((x0, y0, x0 + w, y0 + h))


def load_book_cover(book_key: str) -> Image.Image:
    meta = BOOK_META[book_key]
    for fn in (meta["cover_file"], meta["fallback_cover"]):
        p = os.path.join(ASSET_DIR, fn)
        if os.path.exists(p):
            return Image.open(p).convert("RGB")
    return Image.new("RGB", (800, 1280), (16, 20, 30))


def load_book_spread(book_key: str) -> Image.Image:
    p = os.path.join(ASSET_DIR, BOOK_META[book_key]["spread_file"])
    if os.path.exists(p):
        return Image.open(p).convert("RGB")
    return load_book_cover(book_key)


def wrap_lines(dr: ImageDraw.ImageDraw, text: str, font_name: str, start_sz: int, min_sz: int, max_px: int, max_lines: int = 2) -> Tuple[ImageFont.FreeTypeFont, List[str]]:
    words = text.split()
    for sz in range(start_sz, min_sz - 1, -4):
        f = load_font(font_name, sz)
        lines: List[str] = []
        cur = ""
        for w in words:
            cand = (cur + " " + w).strip()
            if dr.textlength(cand, font=f) <= max_px:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        if len(lines) <= max_lines and all(dr.textlength(ln, font=f) <= max_px for ln in lines):
            return f, lines
    f = load_font(font_name, min_sz)
    out = []
    cur = ""
    for w in words:
        cand = (cur + " " + w).strip()
        if dr.textlength(cand, font=f) <= max_px or not cur:
            cur = cand
        else:
            out.append(cur)
            cur = w
            if len(out) >= max_lines - 1:
                break
    if cur:
        out.append(cur)
    return f, out[:max_lines]


def make_editorial_book_object(book_key: str, target_h: int, angle: float = 0.0, border_rgb=(210, 174, 92)) -> Image.Image:
    """Create a razor-sharp Behance-style hardcover/Kindle book presentation with subtle spine sheen & rim."""
    cov = load_book_cover(book_key)
    aspect = cov.width / max(1.0, cov.height)
    tw = int(round(target_h * aspect))
    cov = cov.resize((tw, target_h), Image.Resampling.LANCZOS).convert("RGBA")

    # Add realistic left-edge book spine crease + soft studio highlight sheen!
    ov = Image.new("RGBA", (tw, target_h), (0, 0, 0, 0))
    arr = np.zeros((target_h, tw, 4), dtype=np.uint8)
    # Subtle spine groove at x = 2.5%..5.5%
    x_sp0 = max(4, int(tw * 0.022))
    x_sp1 = max(x_sp0 + 4, int(tw * 0.044))
    arr[:, 0:x_sp0, 3] = 28
    arr[:, x_sp0:x_sp1, 0:3] = 255
    arr[:, x_sp0:x_sp1, 3] = 34
    arr[:, x_sp1:x_sp1 + 5, 3] = 56
    ov = Image.fromarray(arr, "RGBA")
    cov = Image.alpha_composite(cov, ov)

    # Crisp 3px museum hairline rim
    dr = ImageDraw.Draw(cov)
    dr.rectangle([0, 0, tw - 1, target_h - 1], outline=(*border_rgb, 155), width=3)

    if abs(angle) > 0.1:
        cov = cov.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    return cov


def paste_layered_shadow(
    canvas: Image.Image,
    obj: Image.Image,
    xy: Tuple[int, int],
    ambient_blur: int = 54,
    key_off: Tuple[int, int] = (24, 38),
    key_blur: int = 28,
    opacity: int = 165,
) -> None:
    """Multi-layer Behance gallery drop shadow (soft ambient contact + directional key shadow)."""
    x, y = xy
    alpha = obj.split()[3]
    # Layer 1: wide soft ambient shadow
    pad1 = ambient_blur * 2
    sh1 = Image.new("RGBA", (obj.width + pad1 * 2, obj.height + pad1 * 2), (0, 0, 0, 0))
    sh1_a = alpha.point(lambda p: int(p * (opacity * 0.55) / 255))
    sh1.paste((10, 12, 18, 255), (pad1, pad1), sh1_a)
    sh1 = sh1.filter(ImageFilter.GaussianBlur(ambient_blur))
    canvas.alpha_composite(sh1, (x - pad1 + key_off[0] // 2, y - pad1 + key_off[1] // 2))

    # Layer 2: tighter directional key shadow
    pad2 = key_blur * 2
    sh2 = Image.new("RGBA", (obj.width + pad2 * 2, obj.height + pad2 * 2), (0, 0, 0, 0))
    sh2_a = alpha.point(lambda p: int(p * opacity / 255))
    sh2.paste((6, 8, 14, 255), (pad2, pad2), sh2_a)
    sh2 = sh2.filter(ImageFilter.GaussianBlur(key_blur))
    canvas.alpha_composite(sh2, (x - pad2 + key_off[0], y - pad2 + key_off[1]))

    canvas.alpha_composite(obj, (x, y))


def add_subtle_paper_grain(im_rgb: Image.Image, strength: float = 5.5) -> Image.Image:
    rng = np.random.default_rng(42)
    arr = np.asarray(im_rgb, dtype=np.float32)
    noise = rng.normal(0.0, strength, (arr.shape[0], arr.shape[1], 1)).astype(np.float32)
    out = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGB")


def apply_free_promo_ribbon(im: Image.Image, book_key: str) -> None:
    """When book_key is in an active 48h Free Book Promotion, stamp an ultra-high-CTR Gold/Crimson ribbon!"""
    if not is_free_promo_active(book_key):
        return
    W, H = im.size
    dr = ImageDraw.Draw(im)
    # Blazing Crimson + Burnished Gold top urgency banner (never overlaps top masthead at y=108+!)
    dr.rectangle([0, 0, W, 86], fill=(196, 20, 28, 255))
    dr.rectangle([0, 82, W, 90], fill=(244, 204, 88, 255))
    dr.text(
        (W // 2, 43),
        "LIMITED 48H FREE KINDLE PROMO  •  $0.00 TODAY ONLY (WAS $8.99)",
        font=load_font("Montserrat-ExtraBold.ttf", 36),
        fill=(255, 252, 240, 255),
        anchor="mm",
    )


def save_behance_500dpi_pin(im_hi: Image.Image, out_jpg: str, book_key: str = "") -> str:
    """Downsample 2000x3000 -> razor-sharp 1000x1500 JPG at 500 DPI."""
    os.makedirs(os.path.dirname(os.path.abspath(out_jpg)), exist_ok=True)
    if book_key:
        apply_free_promo_ribbon(im_hi, book_key)
    im = im_hi.convert("RGB").resize((1000, 1500), Image.Resampling.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=0.9, percent=108, threshold=2))
    im.save(out_jpg, "JPEG", quality=93, optimize=True, progressive=True, dpi=(500, 500))
    return out_jpg


def draw_registration_marks(dr: ImageDraw.ImageDraw, W: int, H: int, m: int, col: Tuple[int, int, int, int]) -> None:
    """Behance luxury print case-study corner registration crosses."""
    L = 22
    for cx, cy in [(m, m), (W - m, m), (m, H - m), (W - m, H - m)]:
        dr.line([(cx - L, cy), (cx + L, cy)], fill=col, width=3)
        dr.line([(cx, cy - L), (cx, cy + L)], fill=col, width=3)


# ==============================================================================
# STYLE 1: BEHANCE SWISS GALLERY (Warm Limestone Cream — Giant Thumb-Stopper!)
# ==============================================================================
def render_behance_swiss_gallery(dossier: dict, book_key: str, out_jpg: str) -> str:
    W, H = 2000, 3000
    meta = BOOK_META[book_key]
    accent = meta["accent"]
    ink = (18, 20, 24, 255)
    muted = (92, 88, 80, 255)
    hairline = (196, 186, 170, 255)

    bg = Image.new("RGB", (W, H), (243, 237, 226))  # Warm gallery limestone
    bg = add_subtle_paper_grain(bg, strength=4.0)
    im = bg.convert("RGBA")
    dr = ImageDraw.Draw(im)

    M = 112
    draw_registration_marks(dr, W, H, 56, (165, 154, 138, 200))

    # Top Swiss masthead strip with crisp hairlines
    f_mono_sm = load_font("IBMPlexMono-Bold.ttf", 30)
    f_mono_md = load_font("IBMPlexMono-Bold.ttf", 34)
    dr.line([(M, 120), (W - M, 120)], fill=ink, width=4)
    dr.text((M, 146), "UNSEALED ARCHIVES PRESS", font=f_mono_sm, fill=ink)
    dr.text((W // 2, 146), f"{meta['vol']}  //  ILLUSTRATED EDITION", font=f_mono_sm, fill=(*accent, 255), anchor="ma")
    is_pb = bool(meta.get("has_paperback"))
    dr.text((W - M, 146), "PAPERBACK & KINDLE" if is_pb else "AMAZON KINDLE", font=f_mono_sm, fill=ink, anchor="ra")
    dr.line([(M, 200), (W - M, 200)], fill=hairline, width=3)

    # Editorial Dossier Kicker + Monumental Serif Headline
    yr = clean_year(dossier.get("year"))
    code_up = clean_code(dossier["code"]).upper()
    dr.text((M, 244), f"ARCHIVE NO. {str(dossier.get('num', '01')).zfill(2)}  —  {yr}  //  {code_up[:34]}", font=f_mono_sm, fill=muted)

    headline = dossier["title"]
    f_h, lines = wrap_lines(dr, headline, "PlayfairDisplay-Black.ttf", 118, 74, W - 2 * M, max_lines=2)
    yc = 304
    for ln in lines:
        dr.text((M, yc), ln, font=f_h, fill=ink)
        yc += int(f_h.size * 1.14)

    # Subtle accent underline bar + deck subtitle
    dr.rectangle([M, yc + 22, M + 190, yc + 34], fill=(*accent, 255))
    f_deck = load_font("Montserrat-SemiBold.ttf", 38)
    sub_clean = str(dossier.get("subtitle") or meta["subtitle_short"]).strip()
    _, sub_lines = wrap_lines(dr, sub_clean, "Montserrat-SemiBold.ttf", 38, 32, W - 2 * M, max_lines=2)
    ys = yc + 62
    for sl in sub_lines:
        dr.text((M, ys), sl, font=f_deck, fill=muted)
        ys += 50

    # Museum Display Plinth Area — filled with a BRAND-NEW UNIQUE AI historical exhibition photograph every run!
    stage_y0 = 760
    stage_y1 = 2230
    plinth_w = W - 2 * M
    plinth_h = stage_y1 - stage_y0
    ai_s1 = generate_fresh_ai_historical_scene(dossier, book_key, width=640, height=768)
    if ai_s1 is not None:
        pl_img = ImageOps.fit(ai_s1, (plinth_w, plinth_h), method=Image.Resampling.LANCZOS)
        pl_img = ImageEnhance.Brightness(pl_img).enhance(0.88)
        im.paste(pl_img.convert("RGBA"), (M, stage_y0))
        pl_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(pl_ov).rectangle([M, stage_y0, W - M, stage_y1], fill=(20, 18, 16, 48), outline=hairline, width=5)
        im = Image.alpha_composite(im, pl_ov)
        dr = ImageDraw.Draw(im)
    else:
        dr.rectangle([M, stage_y0, W - M, stage_y1], fill=(231, 223, 209, 255), outline=hairline, width=3)

    # Tucked tilted interior archival spread card behind the book cover (depth!)
    spread = load_book_spread(book_key)
    sp_w = 1040
    sp_h = int(round(sp_w * spread.height / max(1, spread.width)))
    sp_im = spread.resize((sp_w, sp_h), Image.Resampling.LANCZOS).convert("RGBA")
    sp_pad = Image.new("RGBA", (sp_w + 28, sp_h + 28), (252, 249, 242, 255))
    sp_pad.paste(sp_im, (14, 14))
    sp_rot = sp_pad.rotate(-6.5, expand=True, resample=Image.Resampling.BICUBIC)
    paste_layered_shadow(im, sp_rot, (W - M - sp_rot.width - 44, stage_y0 + 185), ambient_blur=42, key_off=(16, 28), opacity=115)

    # Hero Floating Kindle Book Cover (front-left sculptural focus!)
    bk_obj = make_editorial_book_object(book_key, target_h=1260, angle=2.0, border_rgb=(176, 142, 74))
    paste_layered_shadow(im, bk_obj, (M + 105, stage_y0 + 95), ambient_blur=64, key_off=(28, 44), key_blur=30, opacity=175)

    # Crisp corner gallery caption inside plinth
    dr = ImageDraw.Draw(im)
    dr.text((W - M - 46, stage_y1 - 68), "86 FULL-COLOR PLATES  •  8.5×11 LAYOUT", font=load_font("IBMPlexMono-Bold.ttf", 28), fill=muted, anchor="ra")

    # 3-Column Swiss Spec Strip below plinth
    spec_y0 = 2300
    spec_y1 = 2500
    dr.line([(M, spec_y0), (W - M, spec_y0)], fill=ink, width=4)
    dr.line([(M, spec_y1), (W - M, spec_y1)], fill=hairline, width=3)
    col_w = (W - 2 * M) // 3
    specs = [
        ("EDITION", "PAPERBACK & KU" if is_pb else "KINDLE & KU"),
        ("ARCHIVE", "25 FILES / 86P"),
        ("PRICE", "$0.00 FREE 48H!" if is_free_promo_active(book_key) else ("$22.99 / $8.99" if is_pb else "$8.99 OR $0 KU")),
    ]
    f_lbl = load_font("IBMPlexMono-Regular.ttf", 26)
    f_val = load_font("Montserrat-ExtraBold.ttf", 40)
    for ci, (lbl, val) in enumerate(specs):
        cx = M + ci * col_w
        if ci > 0:
            dr.line([(cx, spec_y0 + 26), (cx, spec_y1 - 26)], fill=hairline, width=3)
        dr.text((cx + 28, spec_y0 + 38), lbl, font=f_lbl, fill=muted)
        dr.text((cx + 28, spec_y0 + 88), val, font=f_val, fill=(*accent, 255) if ci == 2 else ink)

    # Architectural Matte-Obsidian Behance CTA Bar
    cta_y0, cta_y1 = 2580, 2768
    dr.rounded_rectangle([M, cta_y0, W - M, cta_y1], radius=22, fill=ink)
    dr.text((M + 76, (cta_y0 + cta_y1) // 2), "DOWNLOAD FREE ON AMAZON ($0.00)" if is_free_promo_active(book_key) else ("SHOP PAPERBACK & KINDLE" if is_pb else "READ NOW ON AMAZON KINDLE"), font=load_font("Montserrat-ExtraBold.ttf", 48), fill=(250, 246, 238, 255), anchor="lm")
    # Gold arrow badge on right
    dr.rounded_rectangle([W - M - 310, cta_y0 + 28, W - M - 32, cta_y1 - 28], radius=14, fill=(*meta["gold_bright"], 255))
    dr.text((W - M - 171, (cta_y0 + cta_y1) // 2), "FREE →" if is_free_promo_active(book_key) else "GET IT →", font=load_font("Montserrat-ExtraBold.ttf", 42), fill=ink, anchor="mm")

    # Minimalist Behance footer signature
    dr.text((W // 2, 2838), f"{meta['title_short']}  •  FREE WITH KINDLE UNLIMITED", font=f_mono_md, fill=muted, anchor="ma")
    return save_behance_500dpi_pin(im, out_jpg, book_key=book_key)


# ==============================================================================
# STYLE 2: BEHANCE OBSIDIAN MONOLITH (Dark Architectural Spotlight Exhibition!)
# ==============================================================================
def render_behance_obsidian_monolith(dossier: dict, book_key: str, out_jpg: str) -> str:
    W, H = 2000, 3000
    meta = BOOK_META[book_key]
    accent = meta["accent"]
    gold = meta["gold_bright"]

    # Rich deep obsidian backdrop with volumetric warm gallery spotlight behind book!
    yy, xx = np.mgrid[0:H, 0:W]
    dx = (xx - W * 0.50) / (W * 0.44)
    dy = (yy - H * 0.50) / (H * 0.30)
    rad = np.exp(-(dx * dx + dy * dy) * 1.45)

    arr = np.zeros((H, W, 3), dtype=np.float32)
    if book_key == "book1":
        arr[:, :, 0] = 10 + rad * 76
        arr[:, :, 1] = 12 + rad * 36
        arr[:, :, 2] = 18 + rad * 28
    else:
        arr[:, :, 0] = 10 + rad * 74
        arr[:, :, 1] = 12 + rad * 58
        arr[:, :, 2] = 16 + rad * 26
    ai_s2 = generate_fresh_ai_historical_scene(dossier, book_key, width=640, height=960)
    if ai_s2 is not None:
        ai_fit = ImageOps.fit(ai_s2, (W, H), method=Image.Resampling.LANCZOS)
        ai_fit = ImageEnhance.Contrast(ImageEnhance.Brightness(ai_fit).enhance(0.56)).enhance(1.16)
        base_grad = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
        blended = Image.blend(base_grad, ai_fit, alpha=0.68)
        bg = add_subtle_paper_grain(blended, strength=3.0)
    else:
        bg = add_subtle_paper_grain(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB"), strength=4.2)
    im = bg.convert("RGBA")
    dr = ImageDraw.Draw(im)

    M = 110
    hair = (238, 198, 88, 95)
    # Architectural hairline outer border + registration marks
    dr.rectangle([62, 62, W - 62, H - 62], outline=(238, 198, 88, 80), width=3)
    draw_registration_marks(dr, W, H, 62, (238, 198, 88, 210))

    # Giant ghost watermark dossier number behind book (classic Behance luxury print detail!)
    wm_txt = f"{str(dossier.get('num', '01')).zfill(2)}"
    f_wm = load_font("PlayfairDisplay-Black.ttf", 720)
    wm_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(wm_ov).text((W // 2, 1320), wm_txt, font=f_wm, fill=(255, 245, 220, 18), anchor="mm")
    im = Image.alpha_composite(im, wm_ov)
    dr = ImageDraw.Draw(im)

    # Top Swiss masthead
    f_mono = load_font("IBMPlexMono-Bold.ttf", 30)
    dr.text((M, 128), "UNSEALED ARCHIVES PRESS", font=f_mono, fill=(224, 226, 232, 220))
    is_pb = bool(meta.get("has_paperback"))
    ed_lbl = "PAPERBACK & KINDLE" if is_pb else "KINDLE EDITION"
    dr.text((W - M, 128), f"{meta['vol']} // {ed_lbl}", font=f_mono, fill=(*gold, 245), anchor="ra")
    dr.line([(M, 184), (W - M, 184)], fill=hair, width=2)

    # Monumental centered editorial title
    yr = clean_year(dossier.get("year"))
    code_up = clean_code(dossier["code"]).upper()
    dr.text((W // 2, 232), f"{code_up[:34]}  •  {yr}", font=f_mono, fill=(*gold, 235), anchor="ma")

    f_h, lines = wrap_lines(dr, dossier["title"], "PlayfairDisplay-Black.ttf", 112, 72, W - 2 * M, max_lines=2)
    yc = 294
    for ln in lines:
        dr.text((W // 2, yc), ln, font=f_h, fill=(252, 249, 242, 255), anchor="ma")
        yc += int(f_h.size * 1.15)

    # Sculptural Centered Hero Book Cover bathed in spotlight
    bk = make_editorial_book_object(book_key, target_h=1420, angle=0.0, border_rgb=gold)
    bx = (W - bk.width) // 2
    by = 695
    paste_layered_shadow(im, bk, (bx, by), ambient_blur=85, key_off=(0, 56), key_blur=36, opacity=210)
    dr = ImageDraw.Draw(im)

    # Floating minimalist price/KU pill overlapping bottom edge of cover cleanly
    pill_w, pill_h = 840, 96
    px0 = (W - pill_w) // 2
    py0 = by + bk.height - 46
    dr.rounded_rectangle([px0, py0, px0 + pill_w, py0 + pill_h], radius=48, fill=(*accent, 255), outline=(*gold, 255), width=4)
    dr.text((W // 2, py0 + pill_h // 2), "PAPERBACK $22.99  •  KINDLE $8.99 / FREE KU" if is_pb else "KINDLE $8.99  •  FREE ON KINDLE UNLIMITED", font=load_font("Montserrat-ExtraBold.ttf", 29 if is_pb else 31), fill=(255, 255, 255, 255), anchor="mm")

    # Refined Behance editorial quote / descriptor below book
    dr.line([(M + 180, 2248), (W - M - 180, 2248)], fill=hair, width=2)
    dr.text((W // 2, 2292), meta["title_short"], font=load_font("Montserrat-ExtraBold.ttf", 56), fill=(*gold, 255), anchor="ma")
    dr.text((W // 2, 2374), "86 FULL-COLOR PAGES  •  25 ARCHIVAL PLATES  •  INSTANT KINDLE", font=load_font("IBMPlexMono-Bold.ttf", 30), fill=(214, 218, 228, 230), anchor="ma")

    # Luminous Gold Behance Action Bar
    cta_y0, cta_y1 = 2486, 2678
    dr.rounded_rectangle([M + 40, cta_y0, W - M - 40, cta_y1], radius=24, fill=(*gold, 255))
    dr.text((W // 2, (cta_y0 + cta_y1) // 2), "DOWNLOAD FREE ON AMAZON NOW ($0.00)  →" if is_free_promo_active(book_key) else ("OUT NOW ON AMAZON (PB & KINDLE)  →" if is_pb else "AVAILABLE NOW ON AMAZON KINDLE  →"), font=load_font("Montserrat-ExtraBold.ttf", 44 if is_pb else 48), fill=(12, 14, 18, 255), anchor="mm")

    dr.text((W // 2, 2766), "READ ON ANY PHONE, TABLET OR KINDLE APP  •  NO DEVICE REQUIRED", font=load_font("IBMPlexMono-Regular.ttf", 28), fill=(168, 174, 188, 210), anchor="ma")
    return save_behance_500dpi_pin(im, out_jpg, book_key=book_key)


# ==============================================================================
# STYLE 3: BEHANCE TACTILE SPLIT (50/50 Film Still + Warm Cream Specimen Card!)
# ==============================================================================
def render_behance_tactile_split(dossier: dict, book_key: str, out_jpg: str, scene_idx: int = 0) -> str:
    W, H = 2000, 3000
    meta = BOOK_META[book_key]
    accent = meta["accent"]
    gold = meta["gold_bright"]
    ink = (18, 20, 24, 255)
    muted = (92, 88, 80, 255)

    split_y = 1520
    # Top 51%: V6 FRESH PIN — Generate bespoke AI historical photograph for THIS exact dossier!
    ai_scene = generate_fresh_ai_historical_scene(dossier, book_key, width=896, height=640)
    if ai_scene is not None:
        # Center-crop resize to W x split_y
        sr = ai_scene.width / max(1, ai_scene.height)
        dr_r = W / max(1, split_y)
        if sr > dr_r:
            nw = int(ai_scene.height * dr_r)
            lx = (ai_scene.width - nw) // 2
            top_photo = ai_scene.crop((lx, 0, lx + nw, ai_scene.height)).resize((W, split_y), Image.Resampling.LANCZOS)
        else:
            nh = int(ai_scene.width / dr_r)
            ty = int((ai_scene.height - nh) * 0.42)
            top_photo = ai_scene.crop((0, ty, ai_scene.width, ty + nh)).resize((W, split_y), Image.Resampling.LANCZOS)
        top_photo = ImageEnhance.Contrast(top_photo).enhance(1.10)
    else:
        scene_file = meta["scenes"][scene_idx % len(meta["scenes"])]
        scene_path = os.path.join(ASSET_DIR, scene_file)
        if os.path.exists(scene_path):
            top_photo = load_cover_crop(scene_path, W, split_y, y_bias=0.45)
            top_photo = ImageEnhance.Contrast(top_photo).enhance(1.16)
            top_photo = ImageEnhance.Color(top_photo).enhance(0.92)
        else:
            top_photo = Image.new("RGB", (W, split_y), (18, 22, 30))

    # Bottom 49%: Warm tactile museum cream card
    bot_paper = add_subtle_paper_grain(Image.new("RGB", (W, H - split_y), (245, 239, 228)), strength=4.0)

    canvas_rgb = Image.new("RGB", (W, H))
    canvas_rgb.paste(top_photo, (0, 0))
    canvas_rgb.paste(bot_paper, (0, split_y))
    im = canvas_rgb.convert("RGBA")

    # Cinematic top gradient scrim over upper photo for ultra-clean Swiss headline
    scrim = np.zeros((split_y, W, 4), dtype=np.uint8)
    ys = np.linspace(0, 1, split_y)
    top_a = np.clip((1.0 - ys / 0.55) * 215, 0, 215)
    bot_a = np.clip(((ys - 0.65) / 0.35) * 180, 0, 180)
    scrim[:, :, 0] = 8
    scrim[:, :, 1] = 10
    scrim[:, :, 2] = 16
    scrim[:, :, 3] = np.maximum(top_a, bot_a).astype(np.uint8)[:, None]
    im.alpha_composite(Image.fromarray(scrim, "RGBA"), (0, 0))

    dr = ImageDraw.Draw(im)
    M = 112
    f_mono = load_font("IBMPlexMono-Bold.ttf", 30)
    yr = clean_year(dossier.get("year"))
    code_up = clean_code(dossier["code"]).upper()

    # Top editorial masthead on photo
    dr.rounded_rectangle([M, 108, M + 455, 174], radius=8, fill=(*accent, 250))
    is_pb = bool(meta.get("has_paperback"))
    b_lbl = "AMAZON BOOK" if is_pb else "AMAZON KINDLE"
    dr.text((M + 227, 141), f"{meta['vol']}  •  {b_lbl}", font=f_mono, fill=(255, 255, 255, 255), anchor="mm")
    dr.text((W - M, 141), f"ARCHIVE #{str(dossier.get('num', '01')).zfill(2)} // {yr}", font=f_mono, fill=(242, 238, 228, 240), anchor="rm")

    # Crisp headline in upper safe zone
    f_h, lines = wrap_lines(dr, dossier["title"], "PlayfairDisplay-Black.ttf", 114, 72, W - 2 * M, max_lines=2)
    yc = 232
    for ln in lines:
        dr.text((M + 4, yc + 6), ln, font=f_h, fill=(0, 0, 0, 180))
        dr.text((M, yc), ln, font=f_h, fill=(255, 252, 246, 255))
        yc += int(f_h.size * 1.14)

    # Gold hairline seam divider between photo and paper
    dr.rectangle([0, split_y - 6, W, split_y + 6], fill=(*gold, 255))

    # SIGNATURE BEHANCE LAYOUT TRICK: Floating Book Cover overlapping the horizontal seam on the left!
    bk = make_editorial_book_object(book_key, target_h=1180, angle=-2.2, border_rgb=(188, 146, 62))
    paste_layered_shadow(im, bk, (M + 10, split_y - 310), ambient_blur=64, key_off=(26, 38), opacity=180)

    # Right-column Behance specimen block on cream paper
    dr = ImageDraw.Draw(im)
    rx = M + bk.width + 82
    max_rw = W - M - rx
    dr.text((rx, split_y + 78), f"{code_up[:24]}", font=load_font("IBMPlexMono-Bold.ttf", 30), fill=(*accent, 255))
    f_bt, bt_lines = wrap_lines(dr, meta["title_short"], "Montserrat-ExtraBold.ttf", 62, 42, max_rw, max_lines=2)
    yb = split_y + 138
    for ln in bt_lines:
        dr.text((rx, yb), ln, font=f_bt, fill=ink)
        yb += int(f_bt.size * 1.15)

    dr.line([(rx, yb + 24), (W - M, yb + 24)], fill=(192, 182, 166, 255), width=3)

    # Minimalist Behance spec checklist beside book cover
    bullets = [
        "86 Full-Color Illustrated Pages",
        "25 Verified Archival Dossiers",
        "FREE Kindle $0.00 (48H!) • PB $22.99" if is_free_promo_active(book_key) else ("Paperback $22.99 • Kindle $8.99" if is_pb else "Kindle $8.99  •  Free on KU"),
        "8.5x11 Color Print & Kindle App" if is_pb else "Read on Phone, iPad or Kindle",
    ]
    f_bul = load_font("Montserrat-SemiBold.ttf", 34)
    ybul = yb + 64
    for btxt in bullets:
        dr.rectangle([rx, ybul + 14, rx + 18, ybul + 32], fill=(*accent, 255))
        dr.text((rx + 36, ybul), btxt, font=f_bul, fill=ink)
        ybul += 76

    # Full-width Architectural Matte-Black CTA Bar at bottom
    cta_y0, cta_y1 = 2546, 2742
    dr.rounded_rectangle([M, cta_y0, W - M, cta_y1], radius=22, fill=ink)
    dr.text((M + 72, (cta_y0 + cta_y1) // 2), "DOWNLOAD FREE ON AMAZON (48H ONLY)" if is_free_promo_active(book_key) else ("SHOP PAPERBACK & KINDLE ON AMAZON" if is_pb else "GET THE KINDLE EDITION ON AMAZON"), font=load_font("Montserrat-ExtraBold.ttf", 42 if is_pb else 46), fill=(252, 248, 240, 255), anchor="lm")
    dr.rounded_rectangle([W - M - 290, cta_y0 + 30, W - M - 30, cta_y1 - 30], radius=14, fill=(*gold, 255))
    dr.text((W - M - 160, (cta_y0 + cta_y1) // 2), "$0.00 →" if is_free_promo_active(book_key) else ("SHOP →" if is_pb else "$8.99 →"), font=load_font("Montserrat-ExtraBold.ttf", 44), fill=ink, anchor="mm")

    dr.text((W // 2, 2820), "UNSEALED ARCHIVES PRESS  •  FREE WITH KINDLE UNLIMITED", font=f_mono, fill=muted, anchor="ma")
    return save_behance_500dpi_pin(im, out_jpg, book_key=book_key)


# ==============================================================================
# STYLE 4: BEHANCE EDITORIAL DOSSIER (Inside-the-Book Archival Proof Showcase!)
# ==============================================================================
def render_behance_editorial_dossier(dossier: dict, book_key: str, out_jpg: str) -> str:
    W, H = 2000, 3000
    meta = BOOK_META[book_key]
    accent = meta["accent"]
    gold = meta["gold_bright"]

    bg = add_subtle_paper_grain(Image.new("RGB", (W, H), (20, 23, 30)), strength=4.5)
    im = bg.convert("RGBA")
    dr = ImageDraw.Draw(im)

    M = 108
    hair = (255, 255, 255, 42)
    draw_registration_marks(dr, W, H, 54, (238, 198, 88, 195))

    # Top Behance Neo-Editorial Header with Oversized Index Number
    f_mono = load_font("IBMPlexMono-Bold.ttf", 30)
    dr.text((M, 108), "INSIDE THE ILLUSTRATED EDITION", font=f_mono, fill=(*gold, 245))
    is_pb = bool(meta.get("has_paperback"))
    dr.text((W - M, 108), "AMAZON  //  PB $22.99 & KINDLE" if is_pb else "AMAZON KINDLE  //  $8.99", font=f_mono, fill=(224, 228, 236, 225), anchor="ra")
    dr.line([(M, 166), (W - M, 166)], fill=hair, width=3)

    # Big editorial numeral on left + stacked title on right
    yr = clean_year(dossier.get("year"))
    f_num = load_font("PlayfairDisplay-Black.ttf", 215)
    dr.text((M, 185), f"{str(dossier.get('num', '01')).zfill(2)}", font=f_num, fill=(*accent, 255))
    tx = M + 310
    dr.text((tx, 214), f"{clean_code(dossier['code']).upper()[:30]}  •  {yr}", font=f_mono, fill=(*gold, 235))
    f_h, lines = wrap_lines(dr, dossier["title"], "Montserrat-ExtraBold.ttf", 84, 54, W - M - tx, max_lines=2)
    yc = 268
    for ln in lines:
        dr.text((tx, yc), ln, font=f_h, fill=(252, 250, 246, 255))
        yc += int(f_h.size * 1.15)

    # Ivory Museum Specimen Card housing REAL inside-the-book spread!
    card_y0, card_y1 = 550, 2160
    dr.rounded_rectangle([M, card_y0, W - M, card_y1], radius=26, fill=(244, 238, 226, 255))
    # Header bar inside specimen card
    dr.text((M + 52, card_y0 + 44), f"ARCHIVAL EXHIBITION PLATE  //  {meta['title_short']}", font=load_font("IBMPlexMono-Bold.ttf", 28), fill=(94, 88, 78, 255))
    dr.line([(M + 52, card_y0 + 96), (W - M - 52, card_y0 + 96)], fill=(198, 188, 172, 255), width=3)

    # Place a BRAND-NEW UNIQUE AI historical archival exhibition plate inside the ivory specimen card!
    sp_w = W - 2 * M - 104
    ai_s4 = generate_fresh_ai_historical_scene(dossier, book_key, width=896, height=640)
    if ai_s4 is not None:
        sp_h = 1040
        sp_im = ImageOps.fit(ai_s4, (sp_w, sp_h), method=Image.Resampling.LANCZOS)
        sp_im = ImageEnhance.Contrast(sp_im).enhance(1.06)
    else:
        spread = load_book_spread(book_key)
        sp_h = min(int(round(sp_w * spread.height / max(1, spread.width))), 1140)
        sp_im = load_cover_crop(os.path.join(ASSET_DIR, meta["spread_file"]), sp_w, sp_h)
    sp_rgba = sp_im.convert("RGBA")
    ImageDraw.Draw(sp_rgba).rectangle([0, 0, sp_w - 1, sp_h - 1], outline=(165, 155, 140, 220), width=4)
    paste_layered_shadow(im, sp_rgba, (M + 52, card_y0 + 132), ambient_blur=36, key_off=(10, 18), opacity=110)

    # Floating Kindle Book Cover tucked stylishly at lower-left overlapping the specimen card!
    bk = make_editorial_book_object(book_key, target_h=800, angle=-3.5, border_rgb=gold)
    paste_layered_shadow(im, bk, (M + 42, card_y1 - 635), ambient_blur=56, key_off=(22, 34), opacity=185)

    # Editorial callout specs beside floating book cover inside cream card
    dr = ImageDraw.Draw(im)
    sx = M + bk.width + 95
    sy = card_y1 - 385
    dr.text((sx, sy), "86 FULL-COLOR PAGES", font=load_font("Montserrat-ExtraBold.ttf", 48), fill=(18, 20, 24, 255))
    dr.text((sx, sy + 68), "25 ARCHIVAL PLATES & MAPS", font=load_font("Montserrat-Bold.ttf", 36), fill=(*accent, 255))
    dr.text((sx, sy + 132), "FREE TODAY ($0.00) • PB $22.99" if is_free_promo_active(book_key) else ("PAPERBACK $22.99 • KINDLE $8.99" if is_pb else "KINDLE $8.99  •  FREE ON KU"), font=load_font("IBMPlexMono-Bold.ttf", 30 if is_pb else 34), fill=(72, 68, 60, 255))

    # Bottom luminous CTA strip
    cta_y0, cta_y1 = 2360, 2566
    dr.rounded_rectangle([M, cta_y0, W - M, cta_y1], radius=24, fill=(*accent, 255), outline=(*gold, 255), width=4)
    dr.text((W // 2, (cta_y0 + cta_y1) // 2), "GET PAPERBACK & KINDLE ON AMAZON →" if is_pb else "READ ON AMAZON KINDLE NOW  →", font=load_font("Montserrat-ExtraBold.ttf", 44 if is_pb else 50), fill=(255, 255, 255, 255), anchor="mm")

    dr.text((W // 2, 2652), "FREE WITH KINDLE UNLIMITED  •  OR $8.99 INSTANT ACCESS", font=load_font("Montserrat-Bold.ttf", 36), fill=(*gold, 250), anchor="ma")
    dr.text((W // 2, 2736), f"UNSEALED ARCHIVES PRESS  •  {meta['title_short']}", font=f_mono, fill=(170, 176, 190, 215), anchor="ma")
    return save_behance_500dpi_pin(im, out_jpg, book_key=book_key)


# ==============================================================================
# STYLE 5 (NEW V6.0): BEHANCE CINEMA POSTER (Full-Bleed AI Historical Film Poster!)
# ==============================================================================
def render_behance_cinema_poster(dossier: dict, book_key: str, out_jpg: str, scene_idx: int = 0) -> str:
    W, H = 2000, 3000
    meta = BOOK_META[book_key]
    accent = meta["accent"]
    gold = meta["gold_bright"]
    is_pb = bool(meta.get("has_paperback"))
    is_free = is_free_promo_active(book_key)

    ai_scene = generate_fresh_ai_historical_scene(dossier, book_key, width=640, height=960)
    if ai_scene is not None:
        sr = ai_scene.width / max(1, ai_scene.height)
        dr_r = W / float(H)
        if sr > dr_r:
            nw = int(ai_scene.height * dr_r)
            lx = (ai_scene.width - nw) // 2
            bg = ai_scene.crop((lx, 0, lx + nw, ai_scene.height)).resize((W, H), Image.Resampling.LANCZOS)
        else:
            nh = int(ai_scene.width / dr_r)
            ty = int((ai_scene.height - nh) * 0.42)
            bg = ai_scene.crop((0, ty, ai_scene.width, ty + nh)).resize((W, H), Image.Resampling.LANCZOS)
        bg = ImageEnhance.Contrast(bg).enhance(1.12)
    else:
        scene_file = meta["scenes"][scene_idx % len(meta["scenes"])]
        scene_path = os.path.join(ASSET_DIR, scene_file)
        bg = load_cover_crop(scene_path, W, H, y_bias=0.45) if os.path.exists(scene_path) else Image.new("RGB", (W, H), (16, 20, 28))

    im = bg.convert("RGBA")
    # Deep cinematic top + bottom velvet scrims keeping the middle historical drama luminous!
    scrim = np.zeros((H, W, 4), dtype=np.uint8)
    ys = np.linspace(0, 1, H)
    top_a = np.clip((1.0 - ys / 0.34) * 238, 0, 238)
    bot_a = np.clip(((ys - 0.56) / 0.44) * 246, 0, 246)
    scrim[:, :, 0] = 9
    scrim[:, :, 1] = 11
    scrim[:, :, 2] = 16
    scrim[:, :, 3] = np.maximum(top_a, bot_a).astype(np.uint8)[:, None]
    im.alpha_composite(Image.fromarray(scrim, "RGBA"), (0, 0))

    dr = ImageDraw.Draw(im)
    M = 112
    draw_registration_marks(dr, W, H, 54, (*gold, 175))
    f_mono = load_font("IBMPlexMono-Bold.ttf", 30)
    yr = clean_year(dossier.get("year"))
    code_up = clean_code(dossier["code"]).upper()

    # Editorial dossier masthead
    dr.rounded_rectangle([M, 118, M + 490, 184], radius=10, fill=(*accent, 250))
    dr.text((M + 245, 151), f"ARCHIVE #{str(dossier.get('num', '01')).zfill(2)}  •  {yr}", font=f_mono, fill=(255, 255, 255, 255), anchor="mm")
    top_r = "FREE $0.00 (48H!)" if is_free else ("PAPERBACK & KINDLE" if is_pb else "AMAZON KINDLE")
    dr.text((W - M, 151), top_r, font=f_mono, fill=(*gold, 255), anchor="rm")

    # Monumental cinema headline
    f_h, lines = wrap_lines(dr, dossier["title"], "PlayfairDisplay-Black.ttf", 122, 76, W - 2 * M, max_lines=2)
    yc = 236
    for ln in lines:
        dr.text((M + 5, yc + 7), ln, font=f_h, fill=(0, 0, 0, 200))
        dr.text((M, yc), ln, font=f_h, fill=(255, 252, 246, 255))
        yc += int(f_h.size * 1.14)
    dr.text((M, yc + 24), f"{code_up[:38]}  //  INSIDE {meta['title_short']}", font=f_mono, fill=(*gold, 245))

    # Lower floating book showcase + specs card
    bk = make_editorial_book_object(book_key, target_h=940, angle=-2.4, border_rgb=gold)
    paste_layered_shadow(im, bk, (M + 10, 1650), ambient_blur=64, key_off=(24, 36), opacity=195)

    rx = M + bk.width + 70
    max_rw = W - M - rx - 44
    # Frosted dark editorial card behind specs for razor-sharp readability over ANY bright or dark AI scene!
    card_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cdr = ImageDraw.Draw(card_ov)
    cdr.rounded_rectangle([rx - 36, 1748, W - M, 2265], radius=24, fill=(10, 12, 18, 208), outline=(*gold, 155), width=3)
    im = Image.alpha_composite(im, card_ov)
    dr = ImageDraw.Draw(im)
    f_bt, bt_lines = wrap_lines(dr, meta["title_short"], "Montserrat-ExtraBold.ttf", 62, 42, max_rw, max_lines=2)
    yb = 1786
    for ln in bt_lines:
        dr.text((rx, yb), ln, font=f_bt, fill=(255, 252, 246, 255))
        yb += int(f_bt.size * 1.15)
    dr.rectangle([rx, yb + 18, rx + 210, yb + 28], fill=(*gold, 255))
    specs = [
        "86 Full-Color Illustrated Pages",
        "25 Declassified Historical Files",
        "FREE TODAY ($0.00) • PB $22.99" if is_free else ("Paperback $22.99 • Kindle $8.99" if is_pb else "Kindle $8.99 • FREE on KU"),
        "Perfect 2026 History Lover Gift",
    ]
    f_sp = load_font("Montserrat-SemiBold.ttf", 35)
    ysp = yb + 64
    for sp_t in specs:
        dr.rectangle([rx, ysp + 14, rx + 16, ysp + 30], fill=(*gold, 255))
        dr.text((rx + 34, ysp), sp_t, font=f_sp, fill=(240, 236, 226, 255))
        ysp += 72

    # Blazing CTA bar
    cta_y0, cta_y1 = 2642, 2826
    cta_bg = (212, 26, 34, 255) if is_free else (*gold, 255)
    cta_fg = (255, 255, 255, 255) if is_free else (16, 18, 24, 255)
    cta_txt = "DOWNLOAD FREE ON AMAZON NOW ($0.00) →" if is_free else ("SHOP PAPERBACK & KINDLE ON AMAZON →" if is_pb else "READ NOW ON AMAZON KINDLE →")
    dr.rounded_rectangle([M, cta_y0, W - M, cta_y1], radius=22, fill=cta_bg)
    dr.text((W // 2, (cta_y0 + cta_y1) // 2), cta_txt, font=load_font("Montserrat-ExtraBold.ttf", 44), fill=cta_fg, anchor="mm")
    dr.text((W // 2, 2876), "UNSEALED ARCHIVES PRESS  •  AMAZON PRIME & KINDLE UNLIMITED", font=f_mono, fill=(215, 210, 198, 220), anchor="ma")
    return save_behance_500dpi_pin(im, out_jpg, book_key=book_key)


# ------------------------------------------------------------------------------
# STATE, ROTATION, SEO COPY & MAKE #2 DISPATCH
# ------------------------------------------------------------------------------
def load_state() -> dict:
    if os.path.exists(STATE_FILE):
        try:
            return json.load(open(STATE_FILE, encoding="utf-8"))
        except Exception:
            pass
    return {"run_count": 0, "history": []}


def save_state(st: dict) -> None:
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)


def prune_published(keep: int = 24) -> None:
    if not os.path.isdir(PUBLISHED_DIR):
        return
    files = sorted(
        [os.path.join(PUBLISHED_DIR, f) for f in os.listdir(PUBLISHED_DIR) if f.endswith(".jpg")],
        key=os.path.getmtime,
        reverse=True,
    )
    for old in files[keep:]:
        try:
            os.remove(old)
        except Exception:
            pass


def build_seo_copy(dossier: dict, book_key: str, run_idx: int) -> Tuple[str, str, str]:
    """SEO V10 Pinterest Visual Search & OCR-Synced Zero-Duplicate Copy Engine."""
    yr = clean_year(dossier.get("year"))
    code_clean = clean_code(dossier["code"])
    poster_headline = str(dossier.get("title") or code_clean).strip()
    meta = BOOK_META[book_key]

    is_free = is_free_promo_active(book_key)
    if book_key == "book1":
        book_name = "The Declassified Vault"
        seeds = (
            [
                f"free kindle history book {code_clean}",
                "free amazon kindle books today history",
                "cold war cia books christmas gift for dad",
                "declassified intelligence history book paperback",
            ]
            if is_free
            else [
                f"{code_clean} cold war",
                "christmas gift for dad history buff 2026",
                "cold war cia books illustrated paperback",
                "declassified intelligence history books amazon",
            ]
        )
        facts = (
            (f"LIMITED 48-HOUR FREE KINDLE EVENT ($0.00 TODAY ONLY — Nov 30 to Dec 1, regularly $8.99)! " if is_free else "Perfect 2026 Christmas Gift for Dad & History Lovers — Full-Color 8.5x11 Paperback ($22.99 Amazon Prime) & Kindle ($8.99 / Free on KU). ")
            + f"86 full-color illustrated collector pages uncovering {code_clean} ({yr}) "
            + "plus 24 more verified Cold War CIA & KGB espionage operations."
        )
    else:
        book_name = "History Unsealed"
        seeds = [
            f"{code_clean} history",
            "hidden history books kindle",
            "forgotten world history nonfiction books",
            "best illustrated history books amazon",
        ]
        facts = (
            f"86 full-color illustrated collector pages uncovering {code_clean} ({yr}) "
            "plus 24 forgotten turning points that secretly rewrote American and world history."
        )

    res = seo_v10_core.build_pinterest_v10_copy(
        book_name=book_name,
        poster_headline=poster_headline,
        dossier_code=code_clean,
        year=yr,
        price_str=("FREE ($0.00) ON AMAZON KINDLE FOR 48 HOURS ONLY — Was $8.99! Paperback $22.99 Prime" if is_free else ("$22.99 Full-Color Paperback (Amazon Prime Gift) & $8.99 Kindle (FREE on KU)" if book_key == "book1" else "$8.99 on Amazon Kindle (FREE with Kindle Unlimited — 2026 History Gift)")),
        niche="history",
        niche_seeds=seeds,
        extra_facts=facts,
        seed_idx=run_idx,
        amazon_alias=("stripbooks" if book_key == "book1" else "digital-text"),
    )
    print(f"[SEO V10 PINTEREST] engine={res['engine']} | mined={res['mined_keywords'][:4]}", flush=True)
    out_t = str(res["title"]).strip()
    if is_free and "free" not in out_t.lower():
        out_t = f"FREE 48H ($0.00): {out_t}"
    out_d = str(res["description"]).strip()
    if is_free and "$0.00" not in out_d:
        out_d = f"LIMITED 48-HOUR FREE KINDLE PROMOTION ($0.00 Nov 30–Dec 1, regularly $8.99 — Paperback $22.99 on Amazon)! {out_d}"
    return out_t[:100], out_d[:498], str(res["alt_text"])[:490]


def pick_slot(bank: List[dict], run_idx: int, style_override: str = "", book_override: str = "") -> Tuple[str, str, dict]:
    # V6.0 Rotation across ALL 5 Behance Editorial + AI Cinema Poster styles!
    # Automatically boosts active Free Book Promotion book to 80% share (12/15 daily pins!) during 48h window!
    styles_all = [
        "behance_cinema_poster",
        "behance_tactile_split",
        "behance_swiss_gallery",
        "behance_obsidian_monolith",
        "behance_editorial_dossier",
    ]
    style = styles_all[run_idx % len(styles_all)]
    if is_free_promo_active("book1"):
        target_key = "book2" if (run_idx % 5 == 4) else "book1"
    elif is_free_promo_active("book2"):
        target_key = "book1" if (run_idx % 5 == 4) else "book2"
    else:
        target_key = "book1" if (run_idx % 2 == 0) else "book2"

    if style_override in tuple(styles_all):
        style = style_override
    if book_override in ("book1", "book2"):
        target_key = book_override

    pool = [d for d in bank if d["book"] == target_key]
    dossier = pool[run_idx % len(pool)]
    return style, target_key, dossier


def render_pin(style: str, dossier: dict, book_key: str, out_jpg: str, run_idx: int = 0) -> str:
    if style == "behance_cinema_poster":
        return render_behance_cinema_poster(dossier, book_key, out_jpg, scene_idx=run_idx)
    if style == "behance_swiss_gallery":
        return render_behance_swiss_gallery(dossier, book_key, out_jpg)
    if style == "behance_obsidian_monolith":
        return render_behance_obsidian_monolith(dossier, book_key, out_jpg)
    if style == "behance_tactile_split":
        return render_behance_tactile_split(dossier, book_key, out_jpg, scene_idx=run_idx // 2)
    return render_behance_editorial_dossier(dossier, book_key, out_jpg)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["generate", "dispatch", "all"], default="all")
    ap.add_argument("--style", default="", help="Optional Behance style override")
    ap.add_argument("--book", default="", help="Optional book override: book1, book2")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    bank = json.load(open(BANK_FILE, encoding="utf-8"))
    state = load_state()
    pending_json = os.path.join(BASE_DIR, "state", "pending_pin.json")

    if args.phase in ("generate", "all"):
        run_idx = int(state.get("run_count", 0))
        style, target_key, dossier = pick_slot(bank, run_idx, args.style, args.book)
        kdp_link = (KDP_FREE_PROMO_LINKS if is_free_promo_active(target_key) else KDP_LINKS).get(target_key, "").strip()
        if not kdp_link:
            print(f"[PAUSED] Amazon KDP link not set for {target_key!r} — skipping.")
            return

        ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d_%H%M%S")
        fname = f"pin_{ts}_{dossier['slug']}.jpg"
        os.makedirs(PUBLISHED_DIR, exist_ok=True)
        out_jpg = os.path.join(PUBLISHED_DIR, fname)

        render_pin(style, dossier, target_key, out_jpg, run_idx=run_idx)
        prune_published(keep=24)
        title, desc, alt = build_seo_copy(dossier, target_key, run_idx)

        repo = os.environ.get("GITHUB_REPOSITORY", "wailbouaicda2525-commits/unsealed-pinterest-autopilot")
        branch = os.environ.get("GITHUB_REF_NAME", "main")
        image_url = f"https://raw.githubusercontent.com/{repo}/{branch}/published/{fname}"

        payload = {
            "media_type": "pinterest_whop",  # Make #2 Router Branch #3 filter key (do not rename!)
            "image_url": image_url,
            "title": title,
            "description": desc,
            "alt_text": alt,
            "link": kdp_link,
            "book_key": target_key,
            "style": style,
            "dossier_slug": dossier["slug"],
            "local_file": out_jpg,
        }
        with open(pending_json, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

        state["run_count"] = run_idx + 1
        state.setdefault("history", []).append({"ts": ts, "slug": dossier["slug"], "style": style, "target": target_key, "file": fname})
        state["history"] = state["history"][-200:]
        save_state(state)
        print(f"[GENERATED V5 BEHANCE PIN #{run_idx + 1}] {fname} | style={style} | book={target_key} | link={kdp_link}", flush=True)

    if args.phase in ("dispatch", "all"):
        if not os.path.exists(pending_json):
            print("[DISPATCH] No pending_pin.json found.")
            return
        payload = json.load(open(pending_json, encoding="utf-8"))
        if not payload.get("link", "").startswith("https://www.amazon.com/"):
            print("[PAUSED] Skipping dispatch — pending_pin.json has no live Amazon KDP URL.")
            return
        if args.dry_run:
            print("[DRY RUN] Skipping Make webhook & Telegram:", json.dumps(payload, indent=2))
            return

        img_url = payload["image_url"]
        for attempt in range(1, 7):
            try:
                r = requests.head(img_url, timeout=12, allow_redirects=True)
                if r.status_code == 200:
                    print(f"[CDN OK] {img_url} is live (attempt {attempt})", flush=True)
                    break
                print(f"[CDN WAIT {attempt}/6] HTTP {r.status_code} for {img_url}", flush=True)
            except Exception as exc:
                print(f"[CDN WAIT {attempt}/6] {exc}", flush=True)
            time.sleep(5)

        webhook = os.environ.get("MAKE_DW_WEBHOOK_URL", "").strip()
        if not webhook:
            print("[ERROR] MAKE_DW_WEBHOOK_URL secret is not set!")
            sys.exit(1)

        send_body = {k: v for k, v in payload.items() if k != "local_file"}
        resp = requests.post(webhook, json=send_body, timeout=30)
        print(f"[MAKE #2 DISPATCH] HTTP {resp.status_code}: {resp.text[:200]}", flush=True)
        resp.raise_for_status()

        tg_tok = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
        tg_cid = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
        if tg_tok and tg_cid and os.path.exists(payload.get("local_file", "")):
            cap = f"📌 Behance V5 Pinterest Pin LIVE!\n\n📖 {payload['title']}\n🎨 Style: {payload['style']}\n🔗 {payload['link']}"
            try:
                with open(payload["local_file"], "rb") as pf:
                    requests.post(
                        f"https://api.telegram.org/bot{tg_tok}/sendPhoto",
                        data={"chat_id": tg_cid, "caption": cap[:1000]},
                        files={"photo": pf},
                        timeout=25,
                    )
                print("[TELEGRAM] Preview sent OK!", flush=True)
            except Exception as exc:
                print("[TELEGRAM WARN]", exc, flush=True)


if __name__ == "__main__":
    main()
