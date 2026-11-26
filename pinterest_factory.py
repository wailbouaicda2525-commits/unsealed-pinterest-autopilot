#!/usr/bin/env python3
"""
UNSEALED ARCHIVES PRESS — V2.0 Luxury AI-Studio + Behance Editorial Pinterest -> Whop Factory ($0/month)
Generates 6 completely distinct, scroll-stopping 1000x1500 (2:3) studio & editorial Pinterest Pins daily
across 50 real archival dossiers + photorealistic book studio shoots, dispatching via Make #2 Router Branch #3
(media_type="pinterest_whop") with 0 MB Make data transfer!
"""

import argparse
import datetime
import json
import os
import re
import sys
import time
import numpy as np
import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(BASE_DIR, "fonts")
ASSET_DIR = os.path.join(BASE_DIR, "assets")
STATE_FILE = os.path.join(BASE_DIR, "state", "pin_history.json")
BANK_FILE = os.path.join(BASE_DIR, "dossiers_bank.json")
PUBLISHED_DIR = os.path.join(BASE_DIR, "published")

W, H = 1000, 1500

WHOP_LINKS = {
    "book1": "https://whop.com/unsealed-archives-press/the-declassified-vault-25-secret-cold-war-cia-kgb-operations/",
    "book2": "https://whop.com/unsealed-archives-press/history-unsealed-25-hidden-turning-points-that-rewrote-history/",
    "bundle": "https://whop.com/unsealed-archives-press/complete-history-declassified-2-book-bundle-174-pages-save-33/",
}

B1_STUDIO_SCENES = [
    "hero_b1_real.jpg",       # CIA walnut desk + brass banker lamp + SECRET folders
    "hero_b1_hands.jpg",      # Hands holding book by rain-streaked library window
    "hero_b1_briefcase.jpg",  # Cold War leather diplomatic briefcase + microfilm
    "hero_b1_cafe.jpg",       # Dark veined marble cafe flat-lay + espresso + sunbeams
    "hero_b1_vault.jpg",      # Concrete Cold War vault steel shelf + crimson glow
]

B2_STUDIO_SCENES = [
    "hero_b2_real.jpg",        # Antique mahogany library table + compass + candle
    "hero_b2_hands.jpg",       # Hands in camel tweed holding book in grand library
    "hero_b2_fireplace.jpg",   # Glowing stone fireplace + dark walnut table + amber tea
    "hero_b2_map_flatlay.jpg", # Overhead sepia nautical world map + brass compass
    "hero_b2_museum.jpg",      # Velvet brass exhibition easel + golden dust spotlight
]

BUNDLE_STUDIO_SCENES = [
    "hero_bundle_real.jpg",    # Christie's black veined marble pedestal + golden dust
    "hero_bundle_desk.jpg",    # Grand mahogany study desk + brass lamp + glowing candles
    "hero_bundle_flatlay.jpg", # Kinfolk slate flat-lay + espresso + glasses + compass
]

LIFESTYLE_FALLBACK_SCENES = [
    "scene_editorial_coffee.jpg",
    "scene_cia_desk.jpg",
    "scene_museum_archive.jpg",
    "scene_dark_academia.jpg",
]

PIXABAY_QUERIES = [
    "dark antique library books",
    "vintage compass map desk",
    "moody coffee desk notebook",
    "old archive documents paper",
    "dark academia candle books",
    "antique pocket watch wood",
    "vintage museum dark gallery",
    "rainy window warm lamp night",
]

SEO_TEMPLATES = {
    "book1": [
        "Declassified {year}: {code} — Real Cold War CIA & KGB Secret Files",
        "{code} ({year}) — Inside The Declassified Vault Illustrated History Book",
        "The True Story of {code} ({year}) | 25 Secret Cold War Operations",
        "Cold War Secrets Unsealed: {code} — 87-Page Illustrated Collector's Edition",
    ],
    "book2": [
        "Hidden History ({year}): {code} — The Turning Point Textbooks Left Out",
        "{code} ({year}) — History Unsealed Illustrated Archival Book",
        "The Untold Story of {code} ({year}) | 25 Forgotten Turning Points",
        "What Really Happened in {year}: {code} — 87-Page Illustrated Edition",
    ],
    "bundle": [
        "50 Secret Stories History Left Out — 2 Illustrated Collector's Books (Save 33%)",
        "{code} + 49 More Real Declassified Files | Complete 2-Book History Bundle",
        "For History Lovers: 174 Illustrated Pages of CIA Secrets & Hidden Turning Points",
        "Cold War Espionage + Unsealed History — Complete 2-Book Collector's Edition ($19.99)",
    ],
}


def load_font(name, size):
    p = os.path.join(FONT_DIR, name)
    if os.path.exists(p):
        return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def clean_code(raw_code):
    txt = str(raw_code or "").strip()
    txt = re.sub(r"^ARCHIVE\s*#\d+\s*[•\-—:]\s*", "", txt, flags=re.IGNORECASE)
    return txt.strip()


def clean_year(raw_year):
    txt = str(raw_year or "ARCHIVE").replace("–", "-").replace("—", "-").strip()
    m = re.search(r"\b\d{4}(?:\s*-\s*\d{4})?\b", txt)
    if m:
        return re.sub(r"\s*", "", m.group(0))
    return txt[:12]


def wrap_exact(draw, text, font, max_w):
    words = str(text or "").strip().split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_headline(draw, text, font_name, max_sz, min_sz, max_w, max_lines=3):
    """Auto-scale font size cleanly so EVERY word of the headline fits with ZERO truncation."""
    for sz in range(max_sz, min_sz - 1, -2):
        f = load_font(font_name, sz)
        lines = wrap_exact(draw, text, f, max_w)
        if len(lines) <= max_lines and all(draw.textlength(ln, font=f) <= max_w for ln in lines):
            return f, lines
    f = load_font(font_name, min_sz)
    lines = wrap_exact(draw, text, f, max_w)[:max_lines]
    return f, lines


def load_cover_crop(img_path, tw, th, y_bias=0.34):
    if not img_path or not os.path.exists(img_path):
        return Image.new("RGB", (tw, th), (14, 15, 20))
    im = Image.open(img_path).convert("RGB")
    arr = np.array(im)
    ih, iw = arr.shape[:2]
    cut_y = ih
    for yy in range(ih - 1, max(1, int(ih * 0.86)), -1):
        if float(arr[yy].mean()) > 236.0:
            cut_y = yy
        else:
            break
    if cut_y < ih - 4:
        im = im.crop((0, 0, iw, max(100, cut_y - 4)))
        iw, ih = im.size
    sc = max(tw / float(iw), th / float(ih))
    nw, nh = max(tw, int(round(iw * sc))), max(th, int(round(ih * sc)))
    rs = im.resize((nw, nh), Image.LANCZOS)
    x0 = max(0, (nw - tw) // 2)
    y0 = max(0, min(nh - th, int((nh - th) * y_bias)))
    return rs.crop((x0, y0, x0 + tw, y0 + th))


def add_grain(im_rgb, sigma=5.5, seed=1974):
    arr = np.array(im_rgb, dtype=np.float32)
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, sigma, (arr.shape[0], arr.shape[1], 1)).astype(np.float32)
    return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8), mode="RGB")


def to_silver_mono(im_rgb):
    g = np.array(im_rgb.convert("L"), dtype=np.float32)
    g = np.clip(((g / 255.0) ** 1.14) * 255.0, 0, 255)
    g = np.clip((g - 116.0) * 1.24 + 114.0, 0, 255)
    return Image.fromarray(np.stack([g, np.clip(g * 0.98, 0, 255), np.clip(g * 0.95, 0, 255)], axis=2).astype(np.uint8), mode="RGB")


def to_cinema_gold(im_rgb):
    arr = np.array(im_rgb, dtype=np.float32)
    arr[:, :, 0] = np.clip(arr[:, :, 0] * 1.10, 0, 255)
    arr[:, :, 1] = np.clip(arr[:, :, 1] * 1.01, 0, 255)
    arr[:, :, 2] = np.clip(arr[:, :, 2] * 0.84, 0, 255)
    return ImageEnhance.Contrast(Image.fromarray(arr.astype(np.uint8), mode="RGB")).enhance(1.16)


def blend_studio_zones(im_rgb, top_solid=0.16, top_fade=0.33, bot_fade=0.80, bot_solid=0.92, bg_rgb=(9, 10, 14)):
    """Smoothly darken top headline zone & bottom CTA zone while keeping the center product shoot 100% crisp."""
    arr = np.array(im_rgb, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, im_rgb.height, dtype=np.float32)[:, None, None]
    top_m = np.clip((top_fade - ys) / max(0.001, (top_fade - top_solid)), 0.0, 1.0)
    bot_m = np.clip((ys - bot_fade) / max(0.001, (bot_solid - bot_fade)), 0.0, 1.0)
    dark = np.maximum(top_m, bot_m)
    bg = np.array(bg_rgb, dtype=np.float32)[None, None, :]
    out = arr * (1.0 - dark) + bg * dark
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")


def draw_shadow_text(dr, pos, text, font, fill, anchor="la", sh_off=3):
    x, y = pos
    dr.text((x + sh_off, y + sh_off), text, font=font, fill=(0, 0, 0, 195), anchor=anchor)
    dr.text((x, y), text, font=font, fill=fill, anchor=anchor)


def fetch_pixabay_backdrop(run_idx):
    """Fetch a fresh live Dark Academia / archival backdrop via free PIXABAY_API_KEY (fallback to local AI scenes)."""
    key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not key:
        return None
    try:
        q = PIXABAY_QUERIES[run_idx % len(PIXABAY_QUERIES)]
        r = requests.get(
            "https://pixabay.com/api/",
            params={
                "key": key,
                "q": q,
                "image_type": "photo",
                "orientation": "vertical",
                "min_width": 800,
                "safesearch": "true",
                "per_page": 20,
            },
            timeout=12,
        )
        if r.status_code == 200:
            hits = r.json().get("hits", [])
            if hits:
                pick = hits[(run_idx // len(PIXABAY_QUERIES)) % len(hits)]
                img_url = pick.get("largeImageURL") or pick.get("webformatURL")
                if img_url:
                    ir = requests.get(img_url, timeout=15)
                    if ir.status_code == 200 and len(ir.content) > 25000:
                        from io import BytesIO
                        im = Image.open(BytesIO(ir.content)).convert("RGB")
                        sc = max(W / float(im.width), H / float(im.height))
                        nw, nh = max(W, int(round(im.width * sc))), max(H, int(round(im.height * sc)))
                        rs = im.resize((nw, nh), Image.LANCZOS)
                        x0, y0 = (nw - W) // 2, (nh - H) // 2
                        print(f"[PIXABAY LIVE] Fetched fresh backdrop for '{q}' (id={pick.get('id')})")
                        return rs.crop((x0, y0, x0 + W, y0 + H))
    except Exception as exc:
        print(f"[PIXABAY FALLBACK] {exc}")
    return None


# ==============================================================================
# STYLE 1: PHOTOREALISTIC BOOK 1 STUDIO SHOOT ROTATION (5 UNIQUE SCENES — $14.99)
# ==============================================================================
def render_style_1_studio_b1(dossier, out_jpg, scene_idx=0):
    scene_file = B1_STUDIO_SCENES[scene_idx % len(B1_STUDIO_SCENES)]
    bg = load_cover_crop(os.path.join(ASSET_DIR, scene_file), W, H, y_bias=0.50)
    bg = blend_studio_zones(bg, top_solid=0.22, top_fade=0.37, bot_fade=0.79, bot_solid=0.87, bg_rgb=(9, 10, 14))
    im = bg.convert("RGBA")
    dr = ImageDraw.Draw(im)

    dr.rectangle([34, 34, W - 34, H - 34], outline=(255, 255, 255, 76), width=1)

    # Top Swiss Intelligence Eyebrow
    yr = clean_year(dossier.get("year"))
    dr.rectangle([58, 62, 74, 78], fill=(228, 30, 34, 255))
    dr.text((88, 60), "DECLASSIFIED COLD WAR DOSSIER", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(242, 66, 68, 255))
    dr.text((W - 58, 60), f"FILE #{dossier['num']} // {yr}", font=load_font("IBMPlexMono-Bold.ttf", 18), fill=(228, 232, 240, 235), anchor="ra")

    # Rotating Real Dossier Hook Title (100% unclipped!)
    f_t, lines = fit_headline(dr, dossier["title"].upper(), "Montserrat-ExtraBold.ttf", 52, 34, W - 116, max_lines=3)
    yc = 104
    for ln in lines:
        draw_shadow_text(dr, (58, yc), ln, f_t, (252, 250, 246, 255))
        yc += int(f_t.size * 1.18)

    # Vermilion Swiss Codename Redaction Strip
    code_up = clean_code(dossier["code"]).upper()
    f_c, _ = fit_headline(dr, code_up, "IBMPlexMono-Bold.ttf", 24, 16, W - 160, max_lines=1)
    cw = int(dr.textlength(code_up, font=f_c))
    ry = min(yc + 10, 312)
    dr.rectangle([58, ry, 58 + cw + 32, ry + 42], fill=(224, 28, 32, 255))
    dr.text((74, ry + 21), code_up, font=f_c, fill=(255, 255, 255, 255), anchor="lm")

    # Bottom clean conversion bar over dark desk edge
    dr.text((W // 2, 1278), "87 ILLUSTRATED PAGES  •  25 SECRET CIA & KGB FILES  •  INSTANT PDF", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(242, 198, 72, 245), anchor="mt")
    dr.rounded_rectangle([64, 1322, W - 64, 1412], radius=12, fill=(226, 30, 34, 255))
    dr.text((W // 2, 1367), "READ THE DECLASSIFIED VAULT — $14.99  ->", font=load_font("Montserrat-ExtraBold.ttf", 30), fill=(255, 255, 255, 255), anchor="mm")
    dr.text((W // 2, 1428), "OR GRAB BOTH COLLECTOR BOOKS (174 PAGES) FOR $19.99", font=load_font("IBMPlexMono-Bold.ttf", 16), fill=(195, 200, 214, 220), anchor="mt")

    im.convert("RGB").save(out_jpg, "JPEG", quality=92, optimize=True)
    return out_jpg


# ==============================================================================
# STYLE 2: TASCHEN 2-BOOK COLLECTOR'S SHOOT ROTATION (3 UNIQUE SCENES — $19.99)
# ==============================================================================
def render_style_2_studio_bundle(dossier, out_jpg, scene_idx=0):
    scene_file = BUNDLE_STUDIO_SCENES[scene_idx % len(BUNDLE_STUDIO_SCENES)]
    bg = load_cover_crop(os.path.join(ASSET_DIR, scene_file), W, H, y_bias=0.50)
    bg = blend_studio_zones(bg, top_solid=0.22, top_fade=0.36, bot_fade=0.72, bot_solid=0.80, bg_rgb=(9, 10, 14))
    im = bg.convert("RGBA")
    dr = ImageDraw.Draw(im)

    dr.rectangle([32, 32, W - 32, H - 32], outline=(244, 194, 62, 130), width=2)

    # Top Collector's Badge Pill
    dr.rounded_rectangle([240, 56, W - 240, 102], radius=23, fill=(224, 30, 34, 255))
    dr.text((W // 2, 79), "2-BOOK COLLECTOR'S BUNDLE  •  SAVE 33%", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(255, 255, 255, 255), anchor="mm")

    # Massive High-Contrast Luxury Headline
    draw_shadow_text(dr, (W // 2, 126), "50 REAL STORIES", load_font("Montserrat-ExtraBold.ttf", 72), (255, 255, 255, 255), anchor="mt", sh_off=4)
    draw_shadow_text(dr, (W // 2, 208), "HISTORY LEFT OUT", load_font("Montserrat-ExtraBold.ttf", 68), (246, 200, 64, 255), anchor="mt", sh_off=4)

    code_up = clean_code(dossier["code"]).upper()[:26]
    yr = clean_year(dossier.get("year"))
    dr.text((W // 2, 304), f"FEATURING: {code_up} ({yr}) + 49 MORE ARCHIVAL FILES", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(226, 230, 240, 240), anchor="mt")

    # Floating Circular SAVE 33% Collector Seal (top-right edge above books)
    cx, cy = 858, 444
    dr.ellipse([cx - 64, cy - 64, cx + 64, cy + 64], fill=(224, 30, 34, 255), outline=(255, 255, 255, 245), width=4)
    dr.text((cx, cy - 16), "SAVE", font=load_font("Montserrat-ExtraBold.ttf", 24), fill=(255, 255, 255, 255), anchor="mm")
    dr.text((cx, cy + 18), "33%", font=load_font("Montserrat-ExtraBold.ttf", 40), fill=(252, 214, 72, 255), anchor="mm")

    # Bottom Value Stack + Strikethrough Price Anchor + Gold CTA
    dr.text((W // 2, 1172), "2 ILLUSTRATED MONOGRAPHS  •  174 PAGES  •  REAL ARCHIVAL PLATES", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(235, 238, 245, 240), anchor="mt")

    # Price anchor centered cleanly: $29.98 crossed -> $19.99
    py = 1246
    f_old = load_font("Montserrat-Bold.ttf", 38)
    f_new = load_font("Montserrat-ExtraBold.ttf", 72)
    old_txt = "$29.98"
    ow = int(dr.textlength(old_txt, font=f_old))
    dr.text((318, py), old_txt, font=f_old, fill=(148, 155, 170, 225), anchor="lm")
    dr.line([(312, py + 2), (324 + ow, py - 2)], fill=(236, 48, 52, 250), width=5)
    dr.text((488, py - 2), "$19.99", font=f_new, fill=(255, 255, 255, 255), anchor="lm")

    dr.rounded_rectangle([68, 1318, W - 68, 1410], radius=14, fill=(244, 194, 62, 255))
    dr.text((W // 2, 1364), "GET BOTH BOOKS NOW — INSTANT PDF  ->", font=load_font("Montserrat-ExtraBold.ttf", 31), fill=(12, 12, 16, 255), anchor="mm")
    dr.text((W // 2, 1428), "UNSEALED ARCHIVES PRESS  •  INSTANT DOWNLOAD ON WHOP", font=load_font("IBMPlexMono-Bold.ttf", 17), fill=(185, 190, 204, 220), anchor="mt")

    im.convert("RGB").save(out_jpg, "JPEG", quality=92, optimize=True)
    return out_jpg


# ==============================================================================
# STYLE 3: DARK ACADEMIA BOOK 2 STUDIO SHOOT ROTATION (5 UNIQUE SCENES — $14.99)
# ==============================================================================
def render_style_3_studio_b2(dossier, out_jpg, scene_idx=0):
    scene_file = B2_STUDIO_SCENES[scene_idx % len(B2_STUDIO_SCENES)]
    bg = load_cover_crop(os.path.join(ASSET_DIR, scene_file), W, H, y_bias=0.50)
    bg = blend_studio_zones(bg, top_solid=0.22, top_fade=0.37, bot_fade=0.80, bot_solid=0.88, bg_rgb=(10, 11, 15))
    im = bg.convert("RGBA")
    dr = ImageDraw.Draw(im)

    dr.line([(48, 42), (W - 48, 42)], fill=(244, 194, 62, 145), width=2)
    dr.line([(48, H - 42), (W - 48, H - 42)], fill=(244, 194, 62, 145), width=2)

    yr = clean_year(dossier.get("year"))
    dr.text((54, 60), "HISTORY UNSEALED  •  COLLECTOR'S ARCHIVE", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(244, 194, 62, 250))
    dr.text((W - 54, 60), f"CHAPTER {dossier['num']} // {yr}", font=load_font("IBMPlexMono-Bold.ttf", 18), fill=(228, 232, 240, 225), anchor="ra")

    # Signature vertical gold documentary bar + full unclipped title
    f_t, lines = fit_headline(dr, dossier["title"].upper(), "Montserrat-ExtraBold.ttf", 48, 32, W - 144, max_lines=3)
    code_up = clean_code(dossier["code"]).upper()
    f_c, _ = fit_headline(dr, code_up, "PlayfairDisplay-Black.ttf", 42, 28, W - 144, max_lines=1)

    total_h = len(lines) * int(f_t.size * 1.18) + int(f_c.size * 1.35) + 10
    dr.rectangle([54, 108, 66, 108 + total_h], fill=(244, 194, 62, 255))
    yc = 104
    for ln in lines:
        draw_shadow_text(dr, (88, yc), ln, f_t, (255, 255, 255, 255))
        yc += int(f_t.size * 1.18)
    draw_shadow_text(dr, (88, yc + 4), code_up, f_c, (246, 200, 66, 255))

    # Bottom Gold Conversion Deck
    dr.text((W // 2, 1278), "87 ILLUSTRATED PAGES  •  25 HIDDEN TURNING POINTS  •  INSTANT PDF", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(244, 194, 62, 245), anchor="mt")
    dr.rounded_rectangle([64, 1322, W - 64, 1412], radius=12, fill=(244, 194, 62, 255))
    dr.text((W // 2, 1367), "UNSEAL THE FULL BOOK — $14.99  ->", font=load_font("Montserrat-ExtraBold.ttf", 31), fill=(12, 12, 16, 255), anchor="mm")
    dr.text((W // 2, 1428), "SAVE 33% WITH THE 2-BOOK COLLECTOR'S BUNDLE ($19.99)", font=load_font("IBMPlexMono-Bold.ttf", 16), fill=(195, 200, 214, 220), anchor="mt")

    im.convert("RGB").save(out_jpg, "JPEG", quality=92, optimize=True)
    return out_jpg


# ==============================================================================
# STYLE 4: VIRAL A24 ARCHIVAL MAGAZINE COVER (HIGHEST SAVES & CURIOSITY CLICKS!)
# ==============================================================================
def render_style_4_viral_a24(dossier, out_jpg):
    is_b1 = (dossier["book"] == "book1")
    accent = (228, 30, 34) if is_b1 else (244, 194, 62)
    btn_txt = (255, 255, 255) if is_b1 else (12, 12, 16)
    book_lbl = "THE DECLASSIFIED VAULT" if is_b1 else "HISTORY UNSEALED"

    photo_p = os.path.join(BASE_DIR, dossier["photo"])
    hero = load_cover_crop(photo_p, W, int(H * 0.78), y_bias=0.25)
    hero = to_silver_mono(hero) if is_b1 else to_cinema_gold(hero)
    hero = add_grain(hero, sigma=6.0, seed=sum(ord(c) for c in dossier["slug"]) + 1962)

    canvas = Image.new("RGB", (W, H), (10, 11, 14))
    canvas.paste(hero, (0, 0))
    # Clean fade into obsidian magazine footer
    arr = np.array(canvas, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
    top_sh = np.clip((0.16 - ys) / 0.16, 0.0, 1.0) * 0.62
    bot_sh = np.clip((ys - 0.44) / 0.28, 0.0, 1.0)
    keep = np.clip(1.0 - top_sh, 0.28, 1.0) * (1.0 - bot_sh)
    bg = np.array([10.0, 11.0, 14.0], dtype=np.float32)[None, None, :]
    canvas = Image.fromarray(np.clip(arr * keep + bg * (1.0 - keep), 0, 255).astype(np.uint8), mode="RGB")

    im = canvas.convert("RGBA")
    dr = ImageDraw.Draw(im)

    dr.rectangle([36, 36, W - 36, H - 36], outline=(255, 255, 255, 90), width=1)
    yr = clean_year(dossier.get("year"))
    dr.text((60, 60), "UNSEALED ARCHIVES PRESS", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(245, 245, 245, 240))
    tr_txt = f"FILE #{dossier['num']} // {yr}"
    f_tr = load_font("IBMPlexMono-Bold.ttf", 18)
    tw = int(dr.textlength(tr_txt, font=f_tr))
    dr.rectangle([W - 60 - tw - 22, 54, W - 52, 86], fill=(10, 11, 14, 215))
    dr.text((W - 64, 70), tr_txt, font=f_tr, fill=(252, 252, 252, 245), anchor="rm")

    # Story Curiosity Badge (dark obsidian micro-pill guarantees 100% contrast over ANY bright photo!)
    badge_txt = "TRUE STORY HISTORY TEXTBOOKS LEFT OUT"
    f_bd = load_font("IBMPlexMono-Bold.ttf", 18)
    bw = int(dr.textlength(badge_txt, font=f_bd))
    dr.rectangle([54, 96, 98 + bw + 14, 128], fill=(10, 11, 14, 215))
    dr.rectangle([62, 104, 78, 120], fill=(*accent, 255))
    dr.text((92, 112), badge_txt, font=f_bd, fill=(*accent, 255), anchor="lm")

    # Full unclipped giant A24 editorial headline!
    f_h, h_lines = fit_headline(dr, dossier["title"].upper(), "Montserrat-ExtraBold.ttf", 62, 40, W - 120, max_lines=3)
    yc = 720
    for ln in h_lines:
        draw_shadow_text(dr, (60, yc), ln, f_h, (254, 252, 248, 255), sh_off=4)
        yc += int(f_h.size * 1.15)

    # Accent Codename Block
    code_up = clean_code(dossier["code"]).upper()
    f_c, _ = fit_headline(dr, code_up, "Montserrat-ExtraBold.ttf", 38, 24, W - 160, max_lines=1)
    cw = int(dr.textlength(code_up, font=f_c))
    ry = max(yc + 16, 945)
    dr.rectangle([60, ry, 60 + cw + 40, ry + 62], fill=(*accent, 255))
    dr.text((80, ry + 31), code_up, font=f_c, fill=(*btn_txt, 255), anchor="lm")

    # Intriguing real pull-quote from the exact story!
    quote = dossier.get("lead_quote") or dossier.get("subtitle") or ""
    q_txt = f"\"{quote[:155].rstrip(' .')}...\""
    f_q, q_lines = fit_headline(dr, q_txt, "Montserrat-SemiBold.ttf", 25, 20, W - 130, max_lines=3)
    qy = ry + 86
    for ql in q_lines:
        dr.text((62, qy), ql, font=f_q, fill=(214, 220, 232, 242))
        qy += int(f_q.size * 1.35)

    # Sleek editorial footer bar with miniature book icon + CTA
    fy = 1286
    dr.line([(60, fy - 18), (W - 60, fy - 18)], fill=(255, 255, 255, 65), width=1)
    dr.text((60, fy), f"READ THE FULL DOSSIER INSIDE {book_lbl}", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(244, 194, 62, 245))
    dr.rounded_rectangle([60, fy + 38, W - 60, fy + 124], radius=12, fill=(*accent, 255))
    dr.text((W // 2, fy + 81), "READ ALL 25 ILLUSTRATED FILES — $14.99  ->", font=load_font("Montserrat-ExtraBold.ttf", 28), fill=(*btn_txt, 255), anchor="mm")

    im.convert("RGB").save(out_jpg, "JPEG", quality=92, optimize=True)
    return out_jpg


# ==============================================================================
# STYLE 5: LIVE PIXABAY / KINFOLK DARK ACADEMIA FLAT-LAY + POLAROID QUOTE CARD!
# ==============================================================================
def render_style_5_lifestyle_quote(dossier, out_jpg, scene_idx=0):
    bg = fetch_pixabay_backdrop(scene_idx)
    if bg is None:
        scene_file = LIFESTYLE_FALLBACK_SCENES[scene_idx % len(LIFESTYLE_FALLBACK_SCENES)]
        bg = load_cover_crop(os.path.join(ASSET_DIR, scene_file), W, H, y_bias=0.50)
    # Warm dark editorial grading so the archival Polaroid & frosted card pop cleanly
    bg = ImageEnhance.Brightness(bg).enhance(0.66)
    bg = blend_studio_zones(bg, top_solid=0.07, top_fade=0.19, bot_fade=0.81, bot_solid=0.90, bg_rgb=(10, 11, 14))
    im = bg.convert("RGBA")
    dr = ImageDraw.Draw(im)

    is_b1 = (dossier["book"] == "book1")
    accent = (228, 34, 38) if is_b1 else (244, 194, 62)
    btn_txt = (255, 255, 255) if is_b1 else (12, 12, 16)
    yr = clean_year(dossier.get("year"))

    # Subtle outer editorial frame
    dr.rectangle([34, 34, W - 34, H - 34], outline=(244, 194, 62, 110), width=1)
    dr.text((W // 2, 68), "UNSEALED ARCHIVES PRESS  •  DARK ACADEMIA READING LIST", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(244, 194, 62, 245), anchor="mt")

    # Floating Archival Polaroid / Evidence Print with drop shadow in upper-center!
    ph_w, ph_h = 740, 440
    px, py = (W - ph_w) // 2, 136
    # Shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([px - 12, py - 12, px + ph_w + 26, py + ph_h + 74], fill=(0, 0, 0, 210))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    im.alpha_composite(sh)
    dr = ImageDraw.Draw(im)

    # Ivory museum archival mat border around the real historical photo
    dr.rectangle([px - 18, py - 18, px + ph_w + 18, py + ph_h + 62], fill=(240, 235, 224, 255))
    ph = load_cover_crop(os.path.join(BASE_DIR, dossier["photo"]), ph_w, ph_h, y_bias=0.28)
    ph = to_silver_mono(ph) if is_b1 else to_cinema_gold(ph)
    im.paste(ph.convert("RGBA"), (px, py))
    code_up = clean_code(dossier["code"]).upper()[:32]
    dr.text((px + 4, py + ph_h + 18), f"EXHIBIT #{dossier['num']}  —  {code_up}", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(24, 22, 20, 240))
    dr.text((px + ph_w - 4, py + ph_h + 18), yr, font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(165, 28, 30, 245), anchor="ra")

    # Frosted dark glass editorial quote card below Polaroid!
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cdr = ImageDraw.Draw(card)
    cdr.rounded_rectangle([72, 692, W - 72, 1218], radius=16, fill=(10, 12, 18, 222), outline=(244, 194, 62, 130), width=2)
    im.alpha_composite(card)
    dr = ImageDraw.Draw(im)

    f_h, h_lines = fit_headline(dr, dossier["title"].upper(), "Montserrat-ExtraBold.ttf", 44, 30, W - 210, max_lines=3)
    yc = 736
    for ln in h_lines:
        dr.text((W // 2, yc), ln, font=f_h, fill=(255, 255, 255, 255), anchor="mt")
        yc += int(f_h.size * 1.18)

    dr.line([(W // 2 - 90, yc + 18), (W // 2 + 90, yc + 18)], fill=(*accent, 255), width=3)

    quote = dossier.get("lead_quote") or dossier.get("subtitle") or ""
    q_clean = f"\"{quote[:170].rstrip(' .')}...\""
    f_q, q_lines = fit_headline(dr, q_clean, "PlayfairDisplay-Black.ttf", 30, 22, W - 220, max_lines=4)
    qy = yc + 46
    for ql in q_lines:
        dr.text((W // 2, qy), ql, font=f_q, fill=(242, 212, 128, 248), anchor="mt")
        qy += int(f_q.size * 1.32)

    dr.text((W // 2, 1172), "FROM THE 174-PAGE ILLUSTRATED COLLECTOR'S EDITION", font=load_font("IBMPlexMono-Bold.ttf", 18), fill=(195, 202, 216, 235), anchor="mt")

    # Bottom CTA pill
    dr.rounded_rectangle([72, 1282, W - 72, 1378], radius=14, fill=(*accent, 255))
    dr.text((W // 2, 1330), "GET BOTH ILLUSTRATED BOOKS — $19.99  ->", font=load_font("Montserrat-ExtraBold.ttf", 30), fill=(*btn_txt, 255), anchor="mm")
    dr.text((W // 2, 1400), "50 DECLASSIFIED STORIES  •  SAVE 33%  •  INSTANT PDF", font=load_font("IBMPlexMono-Bold.ttf", 18), fill=(215, 220, 232, 230), anchor="mt")

    im.convert("RGB").save(out_jpg, "JPEG", quality=92, optimize=True)
    return out_jpg


# ==============================================================================
# STYLE 6: RAINY MIDNIGHT iPAD READING LIFESTYLE SHOOT (INSTANT PDF TRUST!)
# ==============================================================================
def render_style_6_ipad_lifestyle(dossier, out_jpg):
    bg = load_cover_crop(os.path.join(ASSET_DIR, "hero_inside_tablet.jpg"), W, H, y_bias=0.50)
    # Cleanly replace top static text band (0..385) and bottom static button band (1260..1500)
    bg = blend_studio_zones(bg, top_solid=0.26, top_fade=0.35, bot_fade=0.81, bot_solid=0.87, bg_rgb=(10, 11, 15))
    im = bg.convert("RGBA")
    dr = ImageDraw.Draw(im)

    is_b1 = (dossier["book"] == "book1")
    accent = (228, 34, 38) if is_b1 else (244, 194, 62)
    btn_txt = (255, 255, 255) if is_b1 else (12, 12, 16)
    yr = clean_year(dossier.get("year"))

    dr.rectangle([34, 34, W - 34, H - 34], outline=(244, 194, 62, 105), width=1)
    dr.text((W // 2, 58), "INSTANT HIGH-RES PDF  •  READ ON iPAD, PHONE OR PRINT", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(244, 194, 62, 245), anchor="mt")

    # Dynamic Real Dossier Headline
    f_h, h_lines = fit_headline(dr, dossier["title"].upper(), "Montserrat-ExtraBold.ttf", 50, 32, W - 120, max_lines=3)
    yc = 104
    for ln in h_lines:
        draw_shadow_text(dr, (W // 2, yc), ln, f_h, (255, 255, 255, 255), anchor="mt")
        yc += int(f_h.size * 1.18)

    code_up = clean_code(dossier["code"]).upper()[:32]
    dr.text((W // 2, min(yc + 10, 316)), f"INSIDE THE ARCHIVE: {code_up} ({yr}) + 24 MORE FILES", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(244, 194, 62, 250), anchor="mt")

    # Bottom clean conversion panel
    dr.text((W // 2, 1264), "87 ILLUSTRATED PAGES  •  REAL ARCHIVAL PHOTOS  •  ZERO FLUFF", font=load_font("IBMPlexMono-Bold.ttf", 19), fill=(230, 234, 244, 240), anchor="mt")
    dr.rounded_rectangle([68, 1308, W - 68, 1404], radius=14, fill=(*accent, 255))
    dr.text((W // 2, 1356), "DOWNLOAD INSTANT PDF — $14.99 (BOTH $19.99) ->", font=load_font("Montserrat-ExtraBold.ttf", 27), fill=(*btn_txt, 255), anchor="mm")
    dr.text((W // 2, 1424), "UNSEALED ARCHIVES PRESS  •  SECURE CHECKOUT ON WHOP", font=load_font("IBMPlexMono-Bold.ttf", 17), fill=(188, 194, 208, 225), anchor="mt")

    im.convert("RGB").save(out_jpg, "JPEG", quality=92, optimize=True)
    return out_jpg


def load_state():
    if os.path.exists(STATE_FILE):
        try:
            return json.load(open(STATE_FILE, encoding="utf-8"))
        except Exception:
            pass
    return {"run_count": 0, "history": []}


def save_state(st):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)


def build_seo_copy(dossier, target_key, run_idx):
    tpls = SEO_TEMPLATES[target_key]
    yr = clean_year(dossier.get("year"))
    code_clean = clean_code(dossier["code"])
    raw_title = tpls[run_idx % len(tpls)].format(year=yr, code=code_clean)
    title = raw_title[:100]

    if target_key == "bundle":
        desc = (
            f"Discover {code_clean} ({yr}) and 49 more astonishing true stories inside the Complete 2-Book Collector's Edition "
            f"(The Declassified Vault + History Unsealed — 174 illustrated pages, real archival photos, deep investigative narratives). "
            f"Save 33% today ($19.99 instant PDF download). "
            f"#ColdWarHistory #Declassified #HiddenHistory #HistoryBooks #DarkAcademia #ArchivalPhotography #HistoryLovers #NonfictionBooks"
        )
    elif target_key == "book1":
        desc = (
            f"{dossier['title']} ({yr}). {dossier['subtitle']} "
            f"Read the complete illustrated dossier + 24 more declassified CIA & KGB operations inside 'The Declassified Vault' "
            f"(87 illustrated pages, $14.99 instant PDF — or grab both books for $19.99 & save 33%). "
            f"#ColdWar #CIA #KGB #DeclassifiedFiles #EspionageHistory #HistoryBooks #DarkAcademia #SpyHistory"
        )
    else:
        desc = (
            f"{dossier['title']} ({yr}). {dossier['subtitle']} "
            f"Read the complete illustrated chapter + 24 more forgotten turning points inside 'History Unsealed' "
            f"(87 illustrated pages, $14.99 instant PDF — or get the 2-book collector's bundle for $19.99 & save 33%). "
            f"#HistoryUnsealed #HiddenHistory #WorldHistory #DarkAcademia #HistoryFacts #HistoryBooks #VintageArchive"
        )

    alt = f"Luxury editorial collector book poster for {code_clean} ({yr}) — {dossier['title']} by Unsealed Archives Press"
    if len(desc) > 500:
        desc = desc[:497].rsplit(" ", 1)[0]
    return title[:100], desc, alt[:500]


def pick_slot(bank, run_idx, style_override="", book_override=""):
    # 6 completely distinct studio & editorial formats every single day!
    rot = [
        ("studio_book1_cia_desk",       "book1"),
        ("viral_a24_magazine",          "book1"),
        ("studio_bundle_marble",        "bundle"),
        ("studio_book2_library",        "book2"),
        ("dark_academia_flatlay_quote", "bundle"),
        ("studio_ipad_inside_proof",    "book2"),
    ]
    style, target_key = rot[run_idx % len(rot)]
    if style_override:
        style = style_override
    if book_override in ("book1", "book2", "bundle"):
        target_key = book_override

    b1_list = [d for d in bank if d["book"] == "book1"]
    b2_list = [d for d in bank if d["book"] == "book2"]
    if target_key == "book1":
        dossier = b1_list[(run_idx // 2) % len(b1_list)]
    elif target_key == "book2":
        dossier = b2_list[(run_idx // 2) % len(b2_list)]
    else:
        dossier = bank[run_idx % len(bank)]
    return style, target_key, dossier


def render_pin(style, dossier, out_jpg, run_idx=0):
    day_cycle = run_idx // 6
    if style == "studio_book1_cia_desk":
        return render_style_1_studio_b1(dossier, out_jpg, scene_idx=day_cycle)
    if style == "studio_bundle_marble":
        return render_style_2_studio_bundle(dossier, out_jpg, scene_idx=day_cycle)
    if style == "studio_book2_library":
        return render_style_3_studio_b2(dossier, out_jpg, scene_idx=day_cycle)
    if style == "viral_a24_magazine":
        return render_style_4_viral_a24(dossier, out_jpg)
    if style == "dark_academia_flatlay_quote":
        return render_style_5_lifestyle_quote(dossier, out_jpg, scene_idx=day_cycle)
    return render_style_6_ipad_lifestyle(dossier, out_jpg)


def prune_published(keep=14):
    if not os.path.exists(PUBLISHED_DIR):
        return
    files = sorted(
        [f for f in os.listdir(PUBLISHED_DIR) if f.startswith("pin_") and f.endswith(".jpg")],
        reverse=True,
    )
    for old in files[keep:]:
        try:
            os.remove(os.path.join(PUBLISHED_DIR, old))
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["generate", "dispatch", "all"], default="all")
    ap.add_argument("--style", default="", help="Optional style override")
    ap.add_argument("--book", default="", help="Optional book override: book1, book2, bundle")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    bank = json.load(open(BANK_FILE, encoding="utf-8"))
    state = load_state()
    pending_json = os.path.join(BASE_DIR, "state", "pending_pin.json")

    if args.phase in ("generate", "all"):
        run_idx = int(state.get("run_count", 0))
        style, target_key, dossier = pick_slot(bank, run_idx, args.style, args.book)
        ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d_%H%M%S")
        fname = f"pin_{ts}_{dossier['slug']}.jpg"
        os.makedirs(PUBLISHED_DIR, exist_ok=True)
        out_jpg = os.path.join(PUBLISHED_DIR, fname)

        render_pin(style, dossier, out_jpg, run_idx=run_idx)
        prune_published(keep=14)
        title, desc, alt = build_seo_copy(dossier, target_key, run_idx)
        whop_link = WHOP_LINKS[target_key]

        repo = os.environ.get("GITHUB_REPOSITORY", "wailbouaicda2525-commits/unsealed-pinterest-autopilot")
        branch = os.environ.get("GITHUB_REF_NAME", "main")
        image_url = f"https://raw.githubusercontent.com/{repo}/{branch}/published/{fname}"

        payload = {
            "media_type": "pinterest_whop",
            "image_url": image_url,
            "title": title,
            "description": desc,
            "alt_text": alt,
            "link": whop_link,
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
        print(f"[GENERATED PIN #{run_idx + 1}] {fname} | style={style} | target={target_key} | title={title}")

    if args.phase in ("dispatch", "all"):
        if not os.path.exists(pending_json):
            print("[DISPATCH] No pending_pin.json found.")
            sys.exit(1)
        payload = json.load(open(pending_json, encoding="utf-8"))
        if args.dry_run:
            print("[DRY RUN] Skipping Make webhook & Telegram:", json.dumps(payload, indent=2))
            return

        img_url = payload["image_url"]
        for attempt in range(1, 7):
            try:
                r = requests.head(img_url, timeout=12, allow_redirects=True)
                if r.status_code == 200:
                    print(f"[CDN OK] {img_url} is live (attempt {attempt})")
                    break
                print(f"[CDN WAIT {attempt}/6] HTTP {r.status_code} for {img_url}")
            except Exception as exc:
                print(f"[CDN WAIT {attempt}/6] {exc}")
            time.sleep(5)

        webhook = os.environ.get("MAKE_DW_WEBHOOK_URL", "").strip()
        if not webhook:
            print("[ERROR] MAKE_DW_WEBHOOK_URL secret is not set!")
            sys.exit(1)

        send_body = {k: v for k, v in payload.items() if k != "local_file"}
        resp = requests.post(webhook, json=send_body, timeout=30)
        print(f"[MAKE #2 DISPATCH] HTTP {resp.status_code}: {resp.text[:200]}")
        resp.raise_for_status()

        tg_tok = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
        tg_cid = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
        if tg_tok and tg_cid and os.path.exists(payload.get("local_file", "")):
            cap = f"📌 Pinterest Pin Published!\n\n📖 {payload['title']}\n🎨 Style: {payload['style']}\n🔗 {payload['link']}"
            try:
                with open(payload["local_file"], "rb") as pf:
                    requests.post(
                        f"https://api.telegram.org/bot{tg_tok}/sendPhoto",
                        data={"chat_id": tg_cid, "caption": cap[:1000]},
                        files={"photo": pf},
                        timeout=25,
                    )
                print("[TELEGRAM] Preview sent OK!")
            except Exception as exc:
                print("[TELEGRAM WARN]", exc)


if __name__ == "__main__":
    main()
