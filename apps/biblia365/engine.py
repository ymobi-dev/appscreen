import os
import json
import math
import re
import numpy as np
from collections import namedtuple
from PIL import Image, ImageDraw, ImageFont

# --- CONFIGURAÇÕES GLOBAIS ---
WIDTH, HEIGHT = 1290, 2796
TEXT_WIDTH = WIDTH - 260
ANCHOR_MARGIN = 200

# Variantes escuras e dessaturadas das próprias cores da marca
# (darkBackgroundColor, primaryColor, secondaryColor em biblia365-config.js),
# com luminância baixa o bastante pra texto branco/dourado manter contraste
# AA+ em qualquer ponto do frame -- o fundo inteiro é zona segura, não só
# uma faixa atrás do texto.
DEEP_NAVY = (6, 11, 22)     # darkBackgroundColor, como está
DEEP_PLUM = (35, 21, 46)    # secondaryColor #6A5FA7, escurecida
DEEP_EMBER = (44, 23, 15)   # primaryColor #CB7835, escurecida

# Ajuste fino do layout de texto
TEXT_TOP_MARGIN = 160
HEADLINE_LINE_HEIGHT_RATIO = 1.08
SUBHEAD_LINE_HEIGHT_RATIO = 1.35
HEADLINE_SUBHEAD_GAP_RATIO = 0.32
DEVICE_Y_MAX = 800
DEVICE_Y_FALLBACK = 750
GRADIENT_ANGLE_DEG = 132

GOLD_HIGHLIGHT = (255, 197, 92)
TextStyle = namedtuple("TextStyle", "color shadow_alpha")
HEADLINE_STYLE = TextStyle(color=(253, 253, 253), shadow_alpha=90)
SUBHEAD_STYLE = TextStyle(color=(210, 210, 220), shadow_alpha=70)

APP_ROOT = os.path.dirname(os.path.abspath(__file__))
FONTS_DIR = os.path.join(APP_ROOT, "fonts")
ASSETS_DIR = os.environ.get("B365_ASSETS_DIR") or os.path.join(APP_ROOT, "assets")
BASE_OUTPUT_DIR = os.path.join(APP_ROOT, "output")

# MAPEAMENTO DE LOCALE PARA PASTA DE ASSETS
LOCALE_TO_FOLDER = {
    "pt-BR": "pt", "pt-PT": "pt-PT",
    "en-US": "en", "en-GB": "en", "en-AU": "en", "en-CA": "en",
    "en-IN": "en", "en-SG": "en", "en-ZA": "en",
    "es-419": "es", "es-ES": "es", "es-MX": "es", "es-US": "es",
    "fr-FR": "fr", "fr-CA": "fr",
    "id": "id", "fil": "fil", "de-DE": "de", "sw": "sw", "vi": "vi",
    "it-IT": "it", "nl-NL": "nl", "sv-SE": "sv",
    "pl-PL": "pl", "uk-UA": "uk", "am": "am", "ru-RU": "ru",
    "ar-SA": "ar", "ar": "ar",
    "ro-RO": "ro", "ro": "ro",
    "ko-KR": "ko", "ko": "ko"
}

# App-store mockup proportions from the approved PT-BR proposal.
SLIDE_CONFIGS = {
    0: {"scale": 0.72, "angle": 0, "x_off": 0},  # Annual reading
    1: {"scale": 0.72, "angle": 0, "x_off": 0},  # Life journeys
    2: {"scale": 0.72, "angle": 0, "x_off": 0},  # Bible audio
    3: {"scale": 0.72, "angle": 0, "x_off": 0},  # Verse insight
    4: {"scale": 0.72, "angle": 0, "x_off": 0},  # Daily widget
    5: {"scale": 0.72, "angle": 0, "x_off": 0},  # Focus reading
    6: {"scale": 0.72, "angle": 0, "x_off": 0},  # Offline Bible
    7: {"scale": 0.72, "angle": 0, "x_off": 0},  # Share verse
}

IOS_SLIDE_CONFIGS = {
    index: SLIDE_CONFIGS[index]
    for index in range(8)
}
def get_fonts(locale=None):
    # Para amárico, usar Kefa III (especializada em Ge'ez)
    if locale == "am":
        f_bold = "/System/Library/Fonts/Supplemental/KefaIII.ttf"
        f_semi = "/System/Library/Fonts/Supplemental/KefaIII.ttf"
        if not os.path.exists(f_bold): f_bold = "/System/Library/Fonts/Supplemental/Arial.ttf"
        if not os.path.exists(f_semi): f_semi = "/System/Library/Fonts/Supplemental/Arial.ttf"
        return ImageFont.truetype(f_bold, 95), ImageFont.truetype(f_semi, 52)

    # Para árabe, usar Arial Bold (suporte nativo árabe completo)
    if locale in ("ar", "ar-SA"):
        f_bold = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
        f_semi = "/System/Library/Fonts/Supplemental/Arial.ttf"
        return ImageFont.truetype(f_bold, 85), ImageFont.truetype(f_semi, 48)

    # Para coreano, usar Apple SD Gothic Neo
    if locale in ("ko", "ko-KR"):
        f_bold = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
        f_semi = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
        return ImageFont.truetype(f_bold, 88), ImageFont.truetype(f_semi, 48)

    # Para outros idiomas, usar Montserrat (bold no título, regular no
    # subtítulo -- contraste de peso é o que separa manchete de apoio,
    # não precisa mais do glow pra isso)
    f_bold = os.path.join(FONTS_DIR, "montserrat_bold.ttf")
    f_reg = os.path.join(FONTS_DIR, "montserrat.ttf")
    if not os.path.exists(f_bold): f_bold = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
    if not os.path.exists(f_reg): f_reg = "/System/Library/Fonts/Supplemental/Arial.ttf"
    return ImageFont.truetype(f_bold, 108), ImageFont.truetype(f_reg, 52)

def expand_bold_spans(text):
    """Um trecho **com várias palavras** é tokenizado como um bloco só pelo
    wrap_text, então um título todo em negrito e largo o bastante (ex.:
    "Hell- und Dunkelmodus" em alemão) não quebra linha e vaza pra fora do
    frame. Separar cada trecho em **tags** por palavra mantém a cor
    dourada em cada uma e deixa a quebra de linha normal funcionar."""
    return re.sub(
        r'\*\*([^*]+)\*\*',
        lambda m: ' '.join(f'**{w}**' for w in m.group(1).split(' ')),
        text,
    )

def wrap_text(text, draw, font, max_width, is_rtl=False):
    import arabic_reshaper
    from bidi.algorithm import get_display

    raw_tokens = re.findall(r'\*\*[^*]+\*\*|\S+', text)
    lines = []
    current = []
    current_w = 0
    space_w = draw.textlength(' ', font=font)
    for tok in raw_tokens:
        visible = tok.replace('**', '')
        if is_rtl:
            visible = get_display(arabic_reshaper.reshape(visible))
        tok_w = draw.textlength(visible, font=font)
        added = tok_w + (space_w if current else 0)
        if current and current_w + added > max_width:
            lines.append(' '.join(current))
            current = [tok]
            current_w = tok_w
        else:
            current.append(tok)
            current_w += added
    if current:
        lines.append(' '.join(current))
    return lines

def _draw_line_centered(draw, line, font, y, width, style, is_rtl=False):
    import arabic_reshaper
    from bidi.algorithm import get_display

    space_w = draw.textlength(' ', font=font)
    parts = re.findall(r'\*\*[^*]+\*\*|\S+', line)
    segments = []
    total_w = 0
    for i, part in enumerate(parts):
        is_hl = part.startswith('**') and part.endswith('**')
        visible = part.replace('**', '')
        if is_rtl:
            visible = get_display(arabic_reshaper.reshape(visible))
        w = draw.textlength(visible, font=font)
        segments.append((visible, is_hl, w))
        total_w += w
        if i < len(parts) - 1:
            total_w += space_w

    if is_rtl:
        segments.reverse()

    x = (width - total_w) / 2
    for visible, is_hl, w in segments:
        fill = GOLD_HIGHLIGHT if is_hl else style.color
        # Sombra suave única -- o contraste já vem do fundo (ver
        # draw_brand_background), não precisa mais do glow em 8 direções
        draw.text((x + 3, y + 3), visible, font=font, fill=(0, 0, 0, style.shadow_alpha))
        draw.text((x, y), visible, font=font, fill=fill)
        x += w + space_w

def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)

def draw_brand_background(canvas, angle_deg=GRADIENT_ANGLE_DEG):
    """Um único gradiente diagonal contínuo entre 3 tons profundos da
    marca (navy -> ameixa -> âmbar). Cada stop já é escuro o bastante
    sozinho pra contraste AA+, então o frame inteiro é zona segura --
    sem costura, sem faixa de transição pra calcular."""
    xx, yy = np.meshgrid(np.arange(WIDTH), np.arange(HEIGHT))
    rad = math.radians(angle_deg)
    proj = xx * math.cos(rad) + yy * math.sin(rad)
    t = (proj - proj.min()) / (proj.max() - proj.min())
    t = smoothstep(t)

    out = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
    half = t < 0.5
    t1 = np.clip(t / 0.5, 0, 1)
    t2 = np.clip((t - 0.5) / 0.5, 0, 1)
    for c in range(3):
        seg1 = DEEP_NAVY[c] + (DEEP_PLUM[c] - DEEP_NAVY[c]) * t1
        seg2 = DEEP_PLUM[c] + (DEEP_EMBER[c] - DEEP_PLUM[c]) * t2
        out[:, :, c] = np.where(half, seg1, seg2)

    img = Image.fromarray(out.astype(np.uint8), mode="RGB")
    canvas.paste(img, (0, 0))

def draw_text_block(canvas, headline, subheadline, f_h, f_s, locale=None):
    """Desenha título + subtítulo centralizados e retorna a altura total
    do bloco, pra quem chamou posicionar o mockup do device logo abaixo."""
    draw = ImageDraw.Draw(canvas)
    headline = expand_bold_spans(headline)
    subheadline = expand_bold_spans(subheadline)
    is_rtl = locale in ("ar", "ar-SA")
    h_lines = wrap_text(headline, draw, f_h, TEXT_WIDTH, is_rtl=is_rtl)
    s_lines = wrap_text(subheadline, draw, f_s, TEXT_WIDTH, is_rtl=is_rtl)
    h_lh = int(f_h.size * HEADLINE_LINE_HEIGHT_RATIO)
    s_lh = int(f_s.size * SUBHEAD_LINE_HEIGHT_RATIO)
    gap = int(f_h.size * HEADLINE_SUBHEAD_GAP_RATIO)

    curr_y = TEXT_TOP_MARGIN
    for line in h_lines:
        _draw_line_centered(draw, line, f_h, curr_y, WIDTH, HEADLINE_STYLE, is_rtl=is_rtl)
        curr_y += h_lh
    curr_y += gap
    for line in s_lines:
        _draw_line_centered(draw, line, f_s, curr_y, WIDTH, SUBHEAD_STYLE, is_rtl=is_rtl)
        curr_y += s_lh

    return (len(h_lines) * h_lh) + (len(s_lines) * s_lh) + gap

def _build_device_layer(input_path, target_w, platform="android"):
    screen = Image.open(input_path).convert("RGBA")
    aspect = screen.height / screen.width
    target_h = int(target_w * aspect)
    screen = screen.resize((target_w, target_h), Image.LANCZOS)

    if platform == "android":
        radius = 45
        border_col = (130, 130, 135)
        light_col = (190, 190, 195)
    else:
        radius = 80
        border_col = (210, 210, 215)
        light_col = (245, 245, 250)

    mask = Image.new('L', (target_w, target_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, target_w, target_h], radius=radius, fill=255)

    device_layer = Image.new("RGBA", (target_w + 100, target_h + 100), (0, 0, 0, 0))
    device_layer.paste(screen, (50, 50), mask)

    # Android bezel is drawn outside the capture so the status bar is never covered.
    grow = 22 if platform == "android" else 0
    ImageDraw.Draw(device_layer).rounded_rectangle([50 - grow, 50 - grow, target_w + 50 + grow, target_h + 50 + grow], radius=radius + grow, outline=border_col, width=22)
    ImageDraw.Draw(device_layer).rounded_rectangle([52 - grow, 52 - grow, target_w + 48 + grow, target_h + 48 + grow], radius=radius + grow, outline=light_col, width=3)

    cam_x = (target_w + 100) // 2
    if platform == "android":
        ImageDraw.Draw(device_layer).ellipse([cam_x - 10, 80, cam_x + 10, 100], fill=(15, 15, 15))
    elif os.environ.get("B365_HIDE_DYNAMIC_ISLAND") != "1":
        island_w, island_h = 135, 38
        ImageDraw.Draw(device_layer).rounded_rectangle([cam_x - (island_w // 2), 75, cam_x + (island_w // 2), 75 + island_h], radius=18, fill=(10, 10, 10))
    return device_layer


def process_screenshot(locale, idx, headline, subheadline, input_path, output_path, platform="android", secondary_input_path=None):
    canvas = Image.new('RGB', (WIDTH, HEIGHT))
    draw_brand_background(canvas)

    f_h, f_s = get_fonts(locale)
    total_text_h = draw_text_block(canvas, headline, subheadline, f_h, f_s, locale=locale)

    device_y = TEXT_TOP_MARGIN + total_text_h + (ANCHOR_MARGIN // 2)
    if device_y > DEVICE_Y_MAX: device_y = DEVICE_Y_FALLBACK

    if secondary_input_path and os.path.exists(secondary_input_path) and os.path.exists(input_path):
        # Back/left: real Home Screen with Widget (higher up so widget is 100% visible)
        back_layer = _build_device_layer(input_path, int(WIDTH * 0.68), platform=platform)
        back_layer = back_layer.rotate(-5, resample=Image.BICUBIC, expand=True)
        canvas.paste(back_layer, ((WIDTH - back_layer.width) // 2 - 195, device_y), back_layer)

        # Front/right: in-app Widgets screen (smaller zoom & lower so Home widget is 100% uncovered)
        front_layer = _build_device_layer(secondary_input_path, int(WIDTH * 0.62), platform=platform)
        front_layer = front_layer.rotate(2, resample=Image.BICUBIC, expand=True)
        canvas.paste(front_layer, ((WIDTH - front_layer.width) // 2 + 215, device_y + 530), front_layer)
    elif os.path.exists(input_path):
        configs = IOS_SLIDE_CONFIGS if platform == "ios" else SLIDE_CONFIGS
        conf = configs.get(idx, configs[0])
        device_layer = _build_device_layer(input_path, int(WIDTH * conf["scale"]), platform=platform)
        if conf["angle"] != 0:
            device_layer = device_layer.rotate(conf["angle"], resample=Image.BICUBIC, expand=True)
        canvas.paste(device_layer, ((WIDTH - device_layer.width) // 2 + conf["x_off"], device_y), device_layer)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    temporary_output = f"{output_path}.tmp.png"
    canvas.save(temporary_output, quality=100, subsampling=0)
    os.replace(temporary_output, output_path)

def run_factory(target_platform=None, target_locale=None, target_slide=None):
    trans_path = os.path.join(APP_ROOT, "biblia365-translations.json")
    with open(trans_path, 'r') as f:
        translations = json.load(f)

    def find_file(platform, folder, slide_idx, total_slides):
        # Slots are staged by scripts/store_assets/screenshot_plan.py in plan order.
        path = os.path.join(ASSETS_DIR, platform, folder, f"slide_{slide_idx + 1}.png")
        return path if os.path.exists(path) else None

    print(f"🚀 Fábrica Bíblia 365 (Filtro: {target_platform or 'Todas'} / {target_locale or 'Todos'} / slide {target_slide or 'todos'})...")
    
    platforms = [target_platform] if target_platform else ["android", "ios"]
    
    for platform in platforms:
        platform_asset_dir = os.path.join(ASSETS_DIR, platform)
        if not os.path.exists(platform_asset_dir): continue
        
        print(f"\n📱 Plataforma: {platform.upper()}")
        for locale, folder_name in LOCALE_TO_FOLDER.items():
            if target_locale and locale != target_locale: continue
            if locale not in translations: continue
            has_plat_folder = os.path.exists(os.path.join(platform_asset_dir, folder_name))
            has_android_folder = os.path.exists(os.path.join(ASSETS_DIR, "android", folder_name))
            if not has_plat_folder and not has_android_folder: continue

            print(f"  📦 Locale: {locale}")
            slides = translations[locale]['slides']
            for i, slide_text in enumerate(slides):
                # Se --slide especificado, pula os outros (converte para 0-indexed)
                if target_slide is not None and i != target_slide - 1:
                    continue
                input_path = find_file(platform, folder_name, i, len(slides))
                if input_path:
                    output_path = os.path.join(BASE_OUTPUT_DIR, platform, locale, f"slide_{i+1}.png")
                    process_screenshot(locale, i, slide_text[0], slide_text[1], input_path, output_path, platform=platform)
    
    print(f"\n🎉 Processamento concluído!")

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--platform", choices=["android", "ios", "all"], default="android")
    parser.add_argument("--locale", default="pt-BR")
    parser.add_argument("--slide", type=int, default=None, help="Renderizar somente o slide N (1-indexed)")
    args = parser.parse_args()

    target_platform = None if args.platform == "all" else args.platform
    target_locale = None if args.locale == "all" else args.locale
    run_factory(target_platform=target_platform, target_locale=target_locale, target_slide=args.slide)
