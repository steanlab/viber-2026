import argparse
import base64
import html
import os
import random
from pathlib import Path

import requests
from playwright.sync_api import sync_playwright

THEMES = [
    {
        "name": "cozy_tangerine",
        "bg_grad": "radial-gradient(circle at 75% 78%, #8f3a14 0%, #3b140d 45%, #120709 100%)",
        "bokeh": ["#ffb84d", "#ff7b29", "#ffd27d", "#e84a27"],
        "header_font": "'Lobster', cursive",
        "year_font": "'Playfair Display', serif",
        "wish_font": "'Lora', serif",
        "header_style": "color: #fff8ea; text-shadow: 0 4px 18px rgba(0,0,0,0.95), 0 0 28px rgba(255,185,80,0.45);",
        "accent": "#ffd97d",
        "prompt": (
            "Cozy winter New Year still life, peeled tangerines with green leaves on a chunky knit cream blanket, "
            "steaming mug with cinnamon stick, glowing warm Christmas tree lights bokeh, vertical portrait, "
            "large dark empty blurred bokeh background at the upper half for text overlay, photorealistic, no text, no watermark"
        ),
    },
    {
        "name": "sapphire_gold",
        "bg_grad": "radial-gradient(circle at 50% 82%, #1d4e89 0%, #0b2247 50%, #050b1a 100%)",
        "bokeh": ["#ffd700", "#7ec8ff", "#fff0a8", "#4fa3ff"],
        "header_font": "'Great Vibes', cursive",
        "year_font": "'Cormorant Garamond', serif",
        "wish_font": "'Lora', serif",
        "header_style": "color: #ffe8a3; text-shadow: 0 4px 16px rgba(0,0,0,0.95), 0 0 24px rgba(255,215,90,0.5);",
        "accent": "#ffe28a",
        "prompt": (
            "Magical sapphire blue and gold Christmas tree with golden ornaments and glowing gift boxes in snow, "
            "starry night sky, vertical portrait, large clean dark starry sky at the top third for typography, "
            "hyperdetailed holiday card background, no text, no letters"
        ),
    },
    {
        "name": "frosty_retro",
        "bg_grad": "radial-gradient(circle at 50% 75%, #2a5d84 0%, #16324f 52%, #0c1829 100%)",
        "bokeh": ["#ffffff", "#a8e1ff", "#ffe599", "#72c2ff"],
        "header_font": "'Marck Script', cursive",
        "year_font": "'Playfair Display', serif",
        "wish_font": "'Lora', serif",
        "header_style": (
            "color: #104e8b; -webkit-text-stroke: 6px #ffffff; paint-order: stroke fill; "
            "filter: drop-shadow(0 5px 12px rgba(0,0,0,0.75));"
        ),
        "accent": "#ffffff",
        "prompt": (
            "Vintage Soviet New Year greeting card aesthetic, cute smiling snowman in knitted red scarf holding a glowing star, "
            "snowy spruce branch, warm lantern light, vertical portrait, clean soft blurred sky at the top for text, "
            "painterly illustration, no text, no words"
        ),
    },
    {
        "name": "cute_lamb_2027",
        "bg_grad": "radial-gradient(circle at 50% 80%, #6b2434 0%, #38101c 50%, #17060b 100%)",
        "bokeh": ["#ffccd5", "#ffd166", "#ff8fa3", "#fff1e6"],
        "header_font": "'Lobster', cursive",
        "year_font": "'Cormorant Garamond', serif",
        "wish_font": "'Lora', serif",
        "header_style": "color: #fff0f3; text-shadow: 0 4px 16px rgba(0,0,0,0.9), 0 0 22px rgba(255,150,170,0.45);",
        "accent": "#ffd166",
        "prompt": (
            "Adorable fluffy white plush little lamb wearing a burgundy knitted scarf and bow, holding a glowing golden star, "
            "cozy snowy village house and lantern in background bokeh, vertical portrait, clean blurred space at the top for text, "
            "hyperdetailed soft felt texture, no text, no letters"
        ),
    },
]

HEADERS = [
    "С наступающим!",
    "С Новым годом!",
    "Скоро Новый год!",
    "С волшебным праздником!",
]

WISHES = [
    "Тепла в доме,<br>любви в сердце<br>и радости на душе!",
    "Пусть каждый день<br>дарит повод быть счастливым,<br>а мечты сбываются!",
    "Желаю крепкого здоровья,<br>уюта, достатка<br>и только добрых чудес!",
    "Пусть деньги не заканчиваются,<br>здоровье не подводит,<br>а рядом будут близкие!",
    "Пусть новый год будет<br>светлым, щедрым<br>и по-настоящему счастливым!",
]

SIGNATURES = [
    "— С душой к 2027 —",
    "— Тепла и добра ❤️ —",
    "— Для самых дорогих —",
    "✨ От всей души ✨",
]


def try_generate_ai_bg(prompt: str) -> str | None:
    fal_key = os.getenv("FAL_KEY", "").strip()
    if not fal_key:
        return None
    try:
        resp = requests.post(
            "https://fal.run/fal-ai/flux/schnell",
            headers={
                "Authorization": f"Key {fal_key}",
                "Content-Type": "application/json",
            },
            json={
                "prompt": prompt,
                "image_size": "portrait_16_9",
                "num_inference_steps": 4,
                "output_format": "jpeg",
            },
            timeout=60,
        )
        resp.raise_for_status()
        img_url = resp.json()["images"][0]["url"]
        img_bytes = requests.get(img_url, timeout=60).content
        b64 = base64.b64encode(img_bytes).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    except Exception as exc:
        print(f"AI fallback triggered: {exc}")
        return None


def make_bokeh_html(colors: list[str]) -> str:
    items = []
    for _ in range(28):
        x = random.randint(-5, 100)
        y = random.randint(0, 105)
        size = random.randint(18, 95)
        opacity = random.uniform(0.14, 0.55)
        color = random.choice(colors)
        blur = random.randint(2, 12)
        items.append(
            f'<div style="position:absolute;left:{x}%;top:{y}%;width:{size}px;height:{size}px;'
            f'border-radius:50%;background:{color};opacity:{opacity:.2f};filter:blur({blur}px);"></div>'
        )
    for _ in range(36):
        x = random.randint(2, 98)
        y = random.randint(2, 98)
        size = random.randint(10, 22)
        opacity = random.uniform(0.25, 0.75)
        items.append(
            f'<div style="position:absolute;left:{x}%;top:{y}%;font-size:{size}px;'
            f'color:#ffffff;opacity:{opacity:.2f};">❄</div>'
        )
    return "\n".join(items)


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@700&family=Great+Vibes&family=Lobster&family=Lora:ital,wght@1,700&family=Marck+Script&family=Playfair+Display:wght@800&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 720px;
    height: 1280px;
    overflow: hidden;
    position: relative;
    background: __BG_GRAD__;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    padding: 72px 44px 54px;
    text-align: center;
  }
  .bg-img {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    z-index: 0;
  }
  .vignette {
    position: absolute;
    inset: 0;
    background: linear-gradient(
      to bottom,
      rgba(0,0,0,0.68) 0%,
      rgba(0,0,0,0.35) 40%,
      rgba(0,0,0,0.18) 65%,
      rgba(0,0,0,0.58) 100%
    );
    z-index: 1;
  }
  .decor-layer {
    position: absolute;
    inset: 0;
    z-index: 1;
    pointer-events: none;
  }
  .frame {
    position: absolute;
    inset: 20px;
    border: 2px solid rgba(255, 224, 140, 0.35);
    border-radius: 26px;
    z-index: 2;
    pointer-events: none;
  }
  .top-block {
    position: relative;
    z-index: 3;
    width: 100%;
  }
  .header {
    font-family: __HEADER_FONT__;
    font-size: 74px;
    line-height: 1.08;
    margin-bottom: 14px;
    __HEADER_STYLE__
  }
  .year-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16px;
    margin-bottom: 18px;
  }
  .year {
    font-family: __YEAR_FONT__;
    font-size: 104px;
    font-weight: 800;
    line-height: 0.95;
    letter-spacing: 3px;
    background: linear-gradient(135deg, #fff6c2 0%, #f6c445 32%, #d48c1c 52%, #ffe98a 75%, #b87314 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 5px 12px rgba(0,0,0,0.85));
  }
  .divider {
    margin: 6px auto 22px;
    width: 340px;
    color: __ACCENT__;
    filter: drop-shadow(0 2px 6px rgba(0,0,0,0.8));
  }
  .wish {
    font-family: __WISH_FONT__;
    font-style: italic;
    font-weight: 700;
    font-size: 36px;
    line-height: 1.38;
    color: #fffdf7;
    text-shadow: 0 3px 12px rgba(0,0,0,0.95), 0 0 18px rgba(0,0,0,0.75);
  }
  .bottom-decor {
    position: relative;
    z-index: 3;
    width: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
  }
  .signature {
    font-family: __WISH_FONT__;
    font-style: italic;
    font-size: 24px;
    color: rgba(255, 240, 200, 0.9);
    text-shadow: 0 2px 8px rgba(0,0,0,0.95);
  }
</style>
</head>
<body>
  __BG_TAG__
  <div class="decor-layer">__BOKEH__</div>
  <div class="vignette"></div>
  <div class="frame"></div>

  <div class="top-block">
    <div class="header">__HEADER__</div>
    <div class="year-row">
      <svg width="56" height="24" viewBox="0 0 56 24" fill="none">
        <path d="M2 12C14 2 24 22 38 12C44 8 50 10 54 12" stroke="__ACCENT__" stroke-width="2.5" stroke-linecap="round"/>
        <circle cx="8" cy="12" r="3" fill="__ACCENT__"/>
      </svg>
      <div class="year">2027</div>
      <svg width="56" height="24" viewBox="0 0 56 24" fill="none" style="transform:scaleX(-1)">
        <path d="M2 12C14 2 24 22 38 12C44 8 50 10 54 12" stroke="__ACCENT__" stroke-width="2.5" stroke-linecap="round"/>
        <circle cx="8" cy="12" r="3" fill="__ACCENT__"/>
      </svg>
    </div>

    <div class="divider">
      <svg viewBox="0 0 320 34" width="100%" fill="none">
        <path d="M10 17 H125 M195 17 H310" stroke="currentColor" stroke-width="2" stroke-linecap="round" opacity="0.85"/>
        <path d="M160 5 L163 14 L172 17 L163 20 L160 29 L157 20 L148 17 L157 14 Z" fill="currentColor"/>
        <circle cx="135" cy="17" r="3" fill="currentColor"/>
        <circle cx="185" cy="17" r="3" fill="currentColor"/>
      </svg>
    </div>

    <div class="wish">__WISH__</div>
  </div>

  <div class="bottom-decor">
    __FALLBACK_ART__
    <div class="signature">__SIGNATURE__</div>
  </div>
</body>
</html>
"""

FALLBACK_TREE_SVG = """
<svg width="340" height="340" viewBox="0 0 200 200" fill="none" style="filter:drop-shadow(0 12px 24px rgba(0,0,0,0.7));">
  <polygon points="100,15 62,72 138,72" fill="#1e5631"/>
  <polygon points="100,45 48,112 152,112" fill="#174627"/>
  <polygon points="100,80 34,158 166,158" fill="#11361e"/>
  <rect x="88" y="158" width="24" height="24" rx="4" fill="#5c3a21"/>
  <polygon points="100,4 104,14 114,14 106,20 109,30 100,24 91,30 94,20 86,14 96,14" fill="#ffd700"/>
  <circle cx="85" cy="60" r="5" fill="#ff4d6d"/>
  <circle cx="116" cy="92" r="6" fill="#ffd166"/>
  <circle cx="72" cy="128" r="6" fill="#ffd166"/>
  <circle cx="128" cy="138" r="5" fill="#ff4d6d"/>
  <circle cx="98" cy="118" r="5" fill="#7ec8ff"/>
  <circle cx="62" cy="175" r="14" fill="#ff7b00"/>
  <circle cx="84" cy="178" r="12" fill="#ff9500"/>
  <ellipse cx="66" cy="160" rx="6" ry="3" fill="#2d6a4f" transform="rotate(-20 66 160)"/>
</svg>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="site/latest.jpg")
    args = parser.parse_args()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    theme = random.choice(THEMES)
    header = random.choice(HEADERS)
    wish = random.choice(WISHES)
    signature = random.choice(SIGNATURES)

    ai_bg = try_generate_ai_bg(theme["prompt"])
    if ai_bg:
        bg_tag = f'<img class="bg-img" src="{ai_bg}" alt="bg">'
        bokeh = ""
        fallback_art = ""
    else:
        bg_tag = ""
        bokeh = make_bokeh_html(theme["bokeh"])
        fallback_art = FALLBACK_TREE_SVG

    page_html = (
        HTML_TEMPLATE.replace("__BG_GRAD__", theme["bg_grad"])
        .replace("__HEADER_FONT__", theme["header_font"])
        .replace("__YEAR_FONT__", theme["year_font"])
        .replace("__WISH_FONT__", theme["wish_font"])
        .replace("__HEADER_STYLE__", theme["header_style"])
        .replace("__ACCENT__", theme["accent"])
        .replace("__BG_TAG__", bg_tag)
        .replace("__BOKEH__", bokeh)
        .replace("__HEADER__", html.escape(header))
        .replace("__WISH__", wish)
        .replace("__FALLBACK_ART__", fallback_art)
        .replace("__SIGNATURE__", html.escape(signature))
    )

    tmp_html = out_path.parent / "_tmp_card.html"
    tmp_html.write_text(page_html, encoding="utf-8")

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 720, "height": 1280})
            page.goto(tmp_html.resolve().as_uri(), wait_until="networkidle")
            page.evaluate("() => document.fonts.ready")
            page.wait_for_timeout(400)
            page.screenshot(path=str(out_path), type="jpeg", quality=92)
            browser.close()
    finally:
        if tmp_html.exists():
            tmp_html.unlink()

    print(f"Generated card: {out_path} (theme={theme['name']}, ai={bool(ai_bg)})")


if __name__ == "__main__":
    main()
