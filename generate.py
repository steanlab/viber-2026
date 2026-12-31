import argparse
import base64
import html
import json
import os
import random
import shutil
from pathlib import Path

import requests
from playwright.sync_api import sync_playwright

THEMES = [
    {
        "name": "cozy_tangerine",
        "bg_grad": "radial-gradient(circle at 50% 62%, #7c2f12 0%, #36110a 48%, #120608 100%)",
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
        "bg_grad": "radial-gradient(circle at 50% 62%, #1d4e89 0%, #0b2247 52%, #050b1a 100%)",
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
        "bg_grad": "radial-gradient(circle at 50% 62%, #2c628c 0%, #16324f 54%, #0b1626 100%)",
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
        "bg_grad": "radial-gradient(circle at 50% 62%, #6b2434 0%, #38101c 52%, #17060b 100%)",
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
    {
        "name": "emerald_pine",
        "bg_grad": "radial-gradient(circle at 50% 62%, #185e36 0%, #0b331d 50%, #04140b 100%)",
        "bokeh": ["#ffd700", "#ff6b6b", "#b7e4c7", "#ffe8a3"],
        "header_font": "'Lobster', cursive",
        "year_font": "'Playfair Display', serif",
        "wish_font": "'Lora', serif",
        "header_style": "color: #fff9e6; text-shadow: 0 4px 16px rgba(0,0,0,0.92), 0 0 24px rgba(255,215,100,0.4);",
        "accent": "#ffd97d",
        "prompt": (
            "Rich emerald green spruce branches with golden Christmas baubles, glowing fairy lights and red berries, "
            "vertical portrait, dark blurred pine background in upper half for typography, photorealistic, no text"
        ),
    },
    {
        "name": "crimson_velvet",
        "bg_grad": "radial-gradient(circle at 50% 62%, #7b1126 0%, #420814 52%, #170206 100%)",
        "bokeh": ["#ffe08a", "#ff99ac", "#ffffff", "#f4a261"],
        "header_font": "'Great Vibes', cursive",
        "year_font": "'Cormorant Garamond', serif",
        "wish_font": "'Lora', serif",
        "header_style": "color: #fff3d6; text-shadow: 0 4px 16px rgba(0,0,0,0.95), 0 0 24px rgba(255,205,110,0.5);",
        "accent": "#ffe08a",
        "prompt": (
            "Festive New Year glass champagne flutes, glowing golden sparkles, velvet burgundy ribbon and snow-dusted pine, "
            "vertical portrait, clean dark warm bokeh space at the top for text overlay, photorealistic, no text"
        ),
    },
]

HEADERS = [
    "С наступающим!",
    "С Новым годом!",
    "Скоро Новый год!",
    "С волшебным праздником!",
    "С Новым счастьем!",
    "Тепла и радости!",
]

WISHES = [
    "Тепла в доме,<br>любви в сердце<br>и радости на душе!",
    "Пусть каждый день<br>дарит повод быть счастливым,<br>а мечты сбываются!",
    "Желаю крепкого здоровья,<br>уюта, достатка<br>и только добрых чудес!",
    "Пусть деньги не заканчиваются,<br>здоровье не подводит,<br>а рядом будут близкие!",
    "Пусть новый год будет<br>светлым, щедрым<br>и по-настоящему счастливым!",
    "Пусть в доме будет уют,<br>в душе — покой,<br>а в жизни — большая удача!",
    "Здоровья крепкого, как мороз,<br>и счастья тёплого,<br>как домашний очаг!",
    "Пусть каждый огонёк<br>зажжёт новую надежду<br>и принесёт добрые вести!",
    "Пусть всё задуманное сбудется,<br>а в семье всегда царят<br>мир, смех и согласие!",
    "Желаю ярких улыбок,<br>приятных сюрпризов<br>и счастливых перемен!",
]

SIGNATURES = [
    "— С душой к 2027 —",
    "— Тепла и добра ❤️ —",
    "— Для самых дорогих —",
    "✨ От всей души ✨",
    "— Будьте здоровы! —",
]

DIVIDERS = [
    """<svg viewBox="0 0 320 34" width="100%" fill="none">
      <path d="M10 17 H125 M195 17 H310" stroke="currentColor" stroke-width="2" stroke-linecap="round" opacity="0.85"/>
      <path d="M160 5 L163 14 L172 17 L163 20 L160 29 L157 20 L148 17 L157 14 Z" fill="currentColor"/>
      <circle cx="135" cy="17" r="3" fill="currentColor"/>
      <circle cx="185" cy="17" r="3" fill="currentColor"/>
    </svg>""",
    """<svg viewBox="0 0 320 34" width="100%" fill="none">
      <path d="M25 17 Q90 6 155 17 Q220 28 295 17" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      <circle cx="160" cy="17" r="4.5" fill="currentColor"/>
      <circle cx="110" cy="12" r="2.8" fill="currentColor"/>
      <circle cx="210" cy="22" r="2.8" fill="currentColor"/>
      <circle cx="70" cy="13" r="2.2" fill="currentColor"/>
      <circle cx="250" cy="21" r="2.2" fill="currentColor"/>
    </svg>""",
    """<svg viewBox="0 0 320 34" width="100%" fill="none">
      <path d="M15 17 H132 M188 17 H305" stroke="currentColor" stroke-width="2" stroke-linecap="round" opacity="0.85"/>
      <path d="M160 11 C156 5, 146 8, 150 16 C153 21, 160 26, 160 26 C160 26, 167 21, 170 16 C174 8, 164 5, 160 11 Z" fill="currentColor"/>
    </svg>""",
]

SCENE_BAUBLE_SVG = """
<svg viewBox="0 0 500 520" width="560" height="580" style="filter:drop-shadow(0 18px 34px rgba(0,0,0,0.65));">
  <defs>
    <radialGradient id="bGlow" cx="50%" cy="55%" r="50%">
      <stop offset="0%" stop-color="#ffd580" stop-opacity="0.45"/>
      <stop offset="70%" stop-color="#ff9e40" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="goldCap" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#9e6d1b"/>
      <stop offset="35%" stop-color="#ffe694"/>
      <stop offset="65%" stop-color="#d4982a"/>
      <stop offset="100%" stop-color="#875a12"/>
    </linearGradient>
    <radialGradient id="skyInside" cx="50%" cy="35%" r="65%">
      <stop offset="0%" stop-color="#224c7a"/>
      <stop offset="55%" stop-color="#0f2542"/>
      <stop offset="100%" stop-color="#071121"/>
    </radialGradient>
    <linearGradient id="snowHill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="100%" stop-color="#bdd4ea"/>
    </linearGradient>
    <radialGradient id="winGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff8b8"/>
      <stop offset="50%" stop-color="#ffae33"/>
      <stop offset="100%" stop-color="#ff8800" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="baubleClip">
      <circle cx="250" cy="290" r="198"/>
    </clipPath>
  </defs>

  <circle cx="250" cy="290" r="245" fill="url(#bGlow)"/>
  <line x1="250" y1="0" x2="250" y2="72" stroke="#ffe18c" stroke-width="4" opacity="0.85"/>
  <circle cx="250" cy="68" r="10" fill="none" stroke="url(#goldCap)" stroke-width="5"/>
  <rect x="220" y="72" width="60" height="28" rx="6" fill="url(#goldCap)"/>

  <g clip-path="url(#baubleClip)">
    <circle cx="250" cy="290" r="200" fill="url(#skyInside)"/>

    <!-- Задние ели -->
    <polygon points="105,375 140,210 175,375" fill="#123828"/>
    <polygon points="120,310 140,200 160,310" fill="#1c523b"/>
    <polygon points="325,380 365,205 405,380" fill="#123828"/>
    <polygon points="342,300 365,195 388,300" fill="#1c523b"/>
    <polygon points="62,395 95,255 128,395" fill="#0d2b1f"/>
    <polygon points="382,395 415,260 448,395" fill="#0d2b1f"/>

    <!-- Звёзды и снежинки внутри -->
    <circle cx="170" cy="155" r="3" fill="#fff8d6" opacity="0.9"/>
    <circle cx="220" cy="130" r="2.5" fill="#fff"/>
    <circle cx="315" cy="145" r="3.2" fill="#ffe699"/>
    <circle cx="135" cy="215" r="2" fill="#fff" opacity="0.8"/>
    <circle cx="355" cy="190" r="2.2" fill="#fff" opacity="0.8"/>
    <circle cx="265" cy="160" r="2" fill="#fff" opacity="0.7"/>

    <!-- Сугробы -->
    <path d="M40,368 Q155,332 250,350 Q350,368 460,342 L460,500 L40,500 Z" fill="url(#snowHill)"/>
    <path d="M40,405 Q200,375 460,415 L460,500 L40,500 Z" fill="#dbe9f6" opacity="0.7"/>

    <!-- Избушка -->
    <circle cx="250" cy="315" r="95" fill="url(#winGlow)" opacity="0.55"/>
    <rect x="282" y="218" width="22" height="45" fill="#6b3b24"/>
    <circle cx="294" cy="202" r="9" fill="#fff" opacity="0.45"/>
    <circle cx="304" cy="184" r="12" fill="#fff" opacity="0.32"/>
    <circle cx="318" cy="164" r="15" fill="#fff" opacity="0.2"/>
    <rect x="182" y="276" width="136" height="90" rx="4" fill="#7c4428"/>
    <line x1="182" y1="298" x2="318" y2="298" stroke="#592e19" stroke-width="3"/>
    <line x1="182" y1="322" x2="318" y2="322" stroke="#592e19" stroke-width="3"/>
    <line x1="182" y1="346" x2="318" y2="346" stroke="#592e19" stroke-width="3"/>
    <!-- Крыша в снегу -->
    <polygon points="158,282 250,210 342,282" fill="#592e19"/>
    <path d="M150,284 L250,204 L350,284 L334,292 L250,224 L166,292 Z" fill="#ffffff"/>
    <!-- Светящиеся окна -->
    <rect x="202" y="302" width="34" height="36" rx="3" fill="#ffdf70"/>
    <line x1="219" y1="302" x2="219" y2="338" stroke="#6b3b24" stroke-width="3"/>
    <line x1="202" y1="320" x2="236" y2="320" stroke="#6b3b24" stroke-width="3"/>
    <rect x="262" y="302" width="34" height="36" rx="3" fill="#ffdf70"/>
    <line x1="279" y1="302" x2="279" y2="338" stroke="#6b3b24" stroke-width="3"/>
    <line x1="262" y1="320" x2="296" y2="320" stroke="#6b3b24" stroke-width="3"/>
    <!-- Заборчик -->
    <path d="M145,382 H355 M145,396 H355" stroke="#8b5a3c" stroke-width="3"/>
    <rect x="160" y="366" width="8" height="38" rx="2" fill="#a6724e"/>
    <rect x="190" y="366" width="8" height="38" rx="2" fill="#a6724e"/>
    <rect x="220" y="366" width="8" height="38" rx="2" fill="#a6724e"/>
    <rect x="272" y="366" width="8" height="38" rx="2" fill="#a6724e"/>
    <rect x="302" y="366" width="8" height="38" rx="2" fill="#a6724e"/>
    <rect x="332" y="366" width="8" height="38" rx="2" fill="#a6724e"/>
  </g>

  <!-- Стеклянный контур и блик -->
  <circle cx="250" cy="290" r="198" fill="none" stroke="rgba(255,255,255,0.65)" stroke-width="5"/>
  <circle cx="250" cy="290" r="192" fill="none" stroke="rgba(255,224,140,0.3)" stroke-width="2"/>
  <path d="M112,205 A162,162 0 0,1 225,112" fill="none" stroke="rgba(255,255,255,0.45)" stroke-width="11" stroke-linecap="round"/>
  <path d="M365,385 A160,160 0 0,1 290,445" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="7" stroke-linecap="round"/>
</svg>
"""

SCENE_SNOWMAN_SVG = """
<svg viewBox="0 0 500 520" width="560" height="580" style="filter:drop-shadow(0 18px 32px rgba(0,0,0,0.65));">
  <defs>
    <radialGradient id="snowBall" cx="40%" cy="35%" r="65%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="70%" stop-color="#e7f1fa"/>
      <stop offset="100%" stop-color="#b8cee3"/>
    </radialGradient>
    <radialGradient id="starLight" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="35%" stop-color="#ffe47a"/>
      <stop offset="100%" stop-color="#ff9900" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="knitRed" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#d63447"/>
      <stop offset="100%" stop-color="#7c1623"/>
    </linearGradient>
  </defs>

  <!-- Сугроб -->
  <ellipse cx="250" cy="465" rx="230" ry="42" fill="#dcebf7"/>
  <ellipse cx="250" cy="472" rx="210" ry="30" fill="#ffffff" opacity="0.65"/>

  <!-- Фонарик слева -->
  <rect x="44" y="340" width="76" height="106" rx="6" fill="#2b2d42" stroke="#ffd97d" stroke-width="3"/>
  <polygon points="36,342 82,308 128,342" fill="#1d1f2e" stroke="#ffd97d" stroke-width="2"/>
  <circle cx="82" cy="395" r="46" fill="url(#starLight)" opacity="0.7"/>
  <rect x="74" y="395" width="16" height="38" rx="3" fill="#fff5d6"/>
  <polygon points="82,368 88,388 76,388" fill="#ffb703"/>

  <!-- Подарок справа -->
  <rect x="372" y="365" width="94" height="84" rx="8" fill="#b5173c"/>
  <rect x="366" y="352" width="106" height="20" rx="5" fill="#d6284f"/>
  <rect x="411" y="352" width="16" height="97" fill="#ffd166"/>
  <rect x="372" y="394" width="94" height="14" fill="#ffd166"/>
  <path d="M419 352 C400 325, 378 336, 396 352 Z" fill="#ffd166"/>
  <path d="M419 352 C438 325, 460 336, 442 352 Z" fill="#ffd166"/>

  <!-- Тело снеговика -->
  <circle cx="250" cy="356" r="102" fill="url(#snowBall)"/>
  <circle cx="250" cy="352" r="9" fill="#5c3a21"/>
  <circle cx="250" cy="392" r="10" fill="#5c3a21"/>

  <!-- Голова снеговика -->
  <circle cx="250" cy="204" r="76" fill="url(#snowBall)"/>
  <!-- Румянец -->
  <ellipse cx="204" cy="218" rx="16" ry="9" fill="#ff8fa3" opacity="0.6"/>
  <ellipse cx="296" cy="218" rx="16" ry="9" fill="#ff8fa3" opacity="0.6"/>
  <!-- Счастливые глазки -->
  <path d="M212,194 Q222,182 232,194" fill="none" stroke="#1d1e2c" stroke-width="5" stroke-linecap="round"/>
  <path d="M268,194 Q278,182 288,194" fill="none" stroke="#1d1e2c" stroke-width="5" stroke-linecap="round"/>
  <!-- Нос-морковка -->
  <polygon points="248,200 248,216 288,206" fill="#ff6b00"/>
  <!-- Улыбка -->
  <path d="M225,228 Q250,248 275,228" fill="none" stroke="#1d1e2c" stroke-width="4.5" stroke-linecap="round"/>

  <!-- Вязаный шарф -->
  <rect x="184" y="256" width="132" height="32" rx="14" fill="url(#knitRed)"/>
  <path d="M204,282 L192,374 L228,378 L234,284 Z" fill="url(#knitRed)"/>
  <line x1="194" y1="374" x2="191" y2="392" stroke="#9e1b2c" stroke-width="4"/>
  <line x1="206" y1="375" x2="204" y2="394" stroke="#9e1b2c" stroke-width="4"/>
  <line x1="218" y1="376" x2="217" y2="395" stroke="#9e1b2c" stroke-width="4"/>

  <!-- Шапка с помпоном -->
  <path d="M180,152 C188,82 312,82 320,152 Z" fill="url(#knitRed)"/>
  <rect x="172" y="138" width="156" height="28" rx="14" fill="#9e1b2c" stroke="#ffb3c1" stroke-width="2" stroke-opacity="0.35"/>
  <circle cx="250" cy="76" r="24" fill="#fff5f7"/>

  <!-- Звезда и варежки -->
  <circle cx="250" cy="306" r="74" fill="url(#starLight)" opacity="0.85"/>
  <polygon points="250,256 263,286 296,289 270,310 278,342 250,324 222,342 230,310 204,289 237,286" fill="#ffe066" stroke="#ff9f1c" stroke-width="3"/>
  <circle cx="204" cy="308" r="22" fill="#e9f2fa" stroke="#c8daeb" stroke-width="2"/>
  <circle cx="296" cy="308" r="22" fill="#e9f2fa" stroke="#c8daeb" stroke-width="2"/>
</svg>
"""

SCENE_MUG_SVG = """
<svg viewBox="0 0 500 520" width="560" height="580" style="filter:drop-shadow(0 18px 34px rgba(0,0,0,0.68));">
  <defs>
    <linearGradient id="woodTable" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#6b3e24"/>
      <stop offset="100%" stop-color="#2e170b"/>
    </linearGradient>
    <linearGradient id="mugRed" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7a1120"/>
      <stop offset="40%" stop-color="#c92338"/>
      <stop offset="100%" stop-color="#660d19"/>
    </linearGradient>
    <radialGradient id="houseLight" cx="50%" cy="60%" r="55%">
      <stop offset="0%" stop-color="#fff4b0"/>
      <stop offset="60%" stop-color="#ffaa2b"/>
      <stop offset="100%" stop-color="#ff8800" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="tangerine" cx="35%" cy="30%" r="70%">
      <stop offset="0%" stop-color="#ffb703"/>
      <stop offset="55%" stop-color="#fb8500"/>
      <stop offset="100%" stop-color="#b84a00"/>
    </radialGradient>
  </defs>

  <!-- Деревянный стол -->
  <path d="M20,375 Q250,360 480,375 L495,500 L5,500 Z" fill="url(#woodTable)"/>

  <!-- Хвойная ветка и золотой шар справа -->
  <path d="M350,150 Q420,185 485,175" stroke="#1b4332" stroke-width="18" stroke-linecap="round"/>
  <path d="M370,150 L395,115 M395,160 L430,125 M425,170 L465,140 M385,175 L410,210 M420,180 L450,220" stroke="#2d6a4f" stroke-width="9" stroke-linecap="round"/>
  <line x1="425" y1="175" x2="425" y2="215" stroke="#ffd97d" stroke-width="3"/>
  <circle cx="425" cy="252" r="38" fill="#d4982a"/>
  <circle cx="413" cy="238" r="12" fill="#ffe999" opacity="0.7"/>

  <!-- Светящийся домик-фонарик на фоне -->
  <circle cx="310" cy="285" r="110" fill="url(#houseLight)" opacity="0.6"/>
  <rect x="256" y="240" width="108" height="128" rx="6" fill="#f5e6d3"/>
  <polygon points="242,244 310,184 378,244" fill="#d9c2a8"/>
  <rect x="330" y="192" width="16" height="32" fill="#d9c2a8"/>
  <rect x="294" y="302" width="32" height="66" rx="16" fill="#ffcf56"/>
  <rect x="296" y="242" width="28" height="28" rx="3" fill="#ffcf56"/>
  <line x1="310" y1="242" x2="310" y2="270" stroke="#d9c2a8" stroke-width="3"/>
  <line x1="296" y1="256" x2="324" y2="256" stroke="#d9c2a8" stroke-width="3"/>

  <!-- Пар над кружкой -->
  <path d="M128,175 Q108,135 135,98 Q155,70 135,45" fill="none" stroke="rgba(255,255,255,0.45)" stroke-width="8" stroke-linecap="round"/>
  <path d="M172,165 Q192,125 168,88 Q150,62 172,38" fill="none" stroke="rgba(255,255,255,0.35)" stroke-width="7" stroke-linecap="round"/>

  <!-- Палочка корицы и долька апельсина в кружке -->
  <rect x="172" y="156" width="18" height="72" rx="5" fill="#7f4f24" transform="rotate(24 181 192)"/>
  <circle cx="132" cy="196" r="32" fill="#fb8500"/>

  <!-- Красная кружка с узором -->
  <path d="M68,242 C24,242 24,362 68,362" fill="none" stroke="#8f1324" stroke-width="20" stroke-linecap="round"/>
  <rect x="64" y="205" width="184" height="196" rx="22" fill="url(#mugRed)"/>
  <ellipse cx="156" cy="205" rx="92" ry="22" fill="#f7e8d8"/>
  <ellipse cx="156" cy="208" rx="80" ry="15" fill="#b55d1c"/>
  <!-- Скандинавский узор -->
  <path d="M72,248 L88,236 L104,248 L120,236 L136,248 L152,236 L168,248 L184,236 L200,248 L216,236 L232,248 L244,240" fill="none" stroke="#fff5eb" stroke-width="4" opacity="0.9"/>
  <path d="M72,366 L88,354 L104,366 L120,354 L136,366 L152,354 L168,366 L184,354 L200,366 L216,354 L232,366 L244,358" fill="none" stroke="#fff5eb" stroke-width="4" opacity="0.9"/>
  <path d="M114,280 L114,332 M88,306 L140,306 M96,288 L132,324 M132,288 L96,324" stroke="#fff5eb" stroke-width="5" stroke-linecap="round" opacity="0.92"/>
  <path d="M198,280 L198,332 M172,306 L224,306 M180,288 L216,324 M216,288 L180,324" stroke="#fff5eb" stroke-width="5" stroke-linecap="round" opacity="0.92"/>

  <!-- Мандарины с листьями -->
  <circle cx="385" cy="390" r="46" fill="url(#tangerine)"/>
  <ellipse cx="368" cy="370" rx="12" ry="6" fill="#ffd97d" opacity="0.45"/>
  <path d="M385,346 Q418,318 446,338 Q418,364 385,346 Z" fill="#2d6a4f"/>

  <circle cx="298" cy="415" r="44" fill="url(#tangerine)"/>
  <ellipse cx="282" cy="398" rx="11" ry="5" fill="#ffd97d" opacity="0.45"/>
  <path d="M298,372 Q265,342 238,364 Q266,390 298,372 Z" fill="#40916c"/>
</svg>
"""

FALLBACK_SCENES = [SCENE_BAUBLE_SVG, SCENE_SNOWMAN_SVG, SCENE_MUG_SVG]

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
    padding: 58px 40px 40px;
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
      rgba(0,0,0,0.28) 38%,
      rgba(0,0,0,0.12) 68%,
      rgba(0,0,0,0.52) 100%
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
    inset: 18px;
    border: 2px solid rgba(255, 224, 140, 0.38);
    border-radius: 26px;
    z-index: 2;
    pointer-events: none;
  }
  .top-block {
    position: relative;
    z-index: 3;
    width: 100%;
    flex-shrink: 0;
  }
  .header {
    font-family: __HEADER_FONT__;
    font-size: 72px;
    line-height: 1.06;
    margin-bottom: 10px;
    __HEADER_STYLE__
  }
  .year-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16px;
    margin-bottom: 12px;
  }
  .year {
    font-family: __YEAR_FONT__;
    font-size: 98px;
    font-weight: 800;
    line-height: 0.95;
    letter-spacing: 3px;
    background: linear-gradient(135deg, #fff6c2 0%, #f6c445 32%, #d48c1c 52%, #ffe98a 75%, #b87314 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 5px 12px rgba(0,0,0,0.85));
  }
  .divider {
    margin: 4px auto 16px;
    width: 340px;
    color: __ACCENT__;
    filter: drop-shadow(0 2px 6px rgba(0,0,0,0.8));
  }
  .wish {
    font-family: __WISH_FONT__;
    font-style: italic;
    font-weight: 700;
    font-size: 35px;
    line-height: 1.35;
    color: #fffdf7;
    text-shadow: 0 3px 12px rgba(0,0,0,0.95), 0 0 18px rgba(0,0,0,0.75);
  }
  .center-art {
    position: relative;
    z-index: 3;
    flex: 1;
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .signature {
    position: relative;
    z-index: 3;
    flex-shrink: 0;
    font-family: __WISH_FONT__;
    font-style: italic;
    font-size: 24px;
    color: rgba(255, 240, 200, 0.92);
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

    <div class="divider">__DIVIDER__</div>
    <div class="wish">__WISH__</div>
  </div>

  <div class="center-art">__CENTER_ART__</div>
  <div class="signature">__SIGNATURE__</div>
</body>
</html>
"""


def load_local_bgs() -> list[str]:
    bg_dir = Path("assets/bgs")
    if not bg_dir.exists():
        return []
    result = []
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp"):
        for path in sorted(bg_dir.glob(ext)):
            mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
            b64 = base64.b64encode(path.read_bytes()).decode("ascii")
            result.append(f"data:{mime};base64,{b64}")
    return result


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
    for _ in range(34):
        x = random.randint(-5, 100)
        y = random.randint(0, 105)
        size = random.randint(20, 105)
        opacity = random.uniform(0.14, 0.5)
        color = random.choice(colors)
        blur = random.randint(3, 14)
        items.append(
            f'<div style="position:absolute;left:{x}%;top:{y}%;width:{size}px;height:{size}px;'
            f'border-radius:50%;background:{color};opacity:{opacity:.2f};filter:blur({blur}px);"></div>'
        )
    for _ in range(42):
        x = random.randint(2, 98)
        y = random.randint(2, 98)
        size = random.randint(10, 24)
        opacity = random.uniform(0.25, 0.78)
        items.append(
            f'<div style="position:absolute;left:{x}%;top:{y}%;font-size:{size}px;'
            f'color:#ffffff;opacity:{opacity:.2f};">❄</div>'
        )
    return "\n".join(items)


def build_html(theme: dict, header: str, wish: str, signature: str, scene_svg: str, local_bg: str | None) -> str:
    bg_data = try_generate_ai_bg(theme["prompt"]) or local_bg
    if bg_data:
        bg_tag = f'<img class="bg-img" src="{bg_data}" alt="bg">'
        bokeh = ""
        center_art = ""
    else:
        bg_tag = ""
        bokeh = make_bokeh_html(theme["bokeh"])
        center_art = scene_svg

    return (
        HTML_TEMPLATE.replace("__BG_GRAD__", theme["bg_grad"])
        .replace("__HEADER_FONT__", theme["header_font"])
        .replace("__YEAR_FONT__", theme["year_font"])
        .replace("__WISH_FONT__", theme["wish_font"])
        .replace("__HEADER_STYLE__", theme["header_style"])
        .replace("__ACCENT__", theme["accent"])
        .replace("__BG_TAG__", bg_tag)
        .replace("__BOKEH__", bokeh)
        .replace("__HEADER__", html.escape(header))
        .replace("__DIVIDER__", random.choice(DIVIDERS))
        .replace("__WISH__", wish)
        .replace("__CENTER_ART__", center_art)
        .replace("__SIGNATURE__", html.escape(signature))
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default="site")
    parser.add_argument("--count", type=int, default=10)
    args = parser.parse_args()

    out_dir = Path(args.dir)
    cards_dir = out_dir / "cards"
    out_dir.mkdir(parents=True, exist_ok=True)
    cards_dir.mkdir(parents=True, exist_ok=True)

    for old in cards_dir.glob("*.jpg"):
        old.unlink()

    local_bgs = load_local_bgs()
    themes_pool = (THEMES * ((args.count // len(THEMES)) + 1))[: args.count]
    wishes_pool = (WISHES * ((args.count // len(WISHES)) + 1))[: args.count]
    headers_pool = (HEADERS * ((args.count // len(HEADERS)) + 1))[: args.count]
    scenes_pool = (FALLBACK_SCENES * ((args.count // len(FALLBACK_SCENES)) + 1))[: args.count]
    random.shuffle(themes_pool)
    random.shuffle(wishes_pool)
    random.shuffle(headers_pool)
    random.shuffle(scenes_pool)

    tmp_html = out_dir / "_tmp_card.html"
    generated_files = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 720, "height": 1280})

            for idx in range(1, args.count + 1):
                local_bg = random.choice(local_bgs) if local_bgs else None
                page_html = build_html(
                    theme=themes_pool[idx - 1],
                    header=headers_pool[idx - 1],
                    wish=wishes_pool[idx - 1],
                    signature=random.choice(SIGNATURES),
                    scene_svg=scenes_pool[idx - 1],
                    local_bg=local_bg,
                )
                tmp_html.write_text(page_html, encoding="utf-8")

                card_name = f"card_{idx}.jpg"
                card_path = cards_dir / card_name
                page.goto(tmp_html.resolve().as_uri(), wait_until="networkidle")
                page.evaluate("() => document.fonts.ready")
                page.wait_for_timeout(300)
                page.screenshot(path=str(card_path), type="jpeg", quality=92)

                generated_files.append(f"cards/{card_name}")
                print(f"Generated {idx}/{args.count}: {card_path}")

            browser.close()
    finally:
        if tmp_html.exists():
            tmp_html.unlink()

    shutil.copy2(cards_dir / "card_1.jpg", out_dir / "latest.jpg")
    (out_dir / "cards.json").write_text(json.dumps(generated_files), encoding="utf-8")


if __name__ == "__main__":
    main()
