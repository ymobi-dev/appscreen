import os
from PIL import Image, ImageDraw, ImageFont

BASE = '/Users/yuripacheco/Projetos/appscreen/apps/footyguide'
AND_DIR = os.path.join(BASE, 'assets', 'android')
IOS_DIR = os.path.join(BASE, 'assets', 'iphone')

def ensure_size(img, w=1206, h=2622):
    if img.size != (w, h):
        return img.resize((w, h), Image.Resampling.LANCZOS)
    return img

def rounded_mask(size, radius):
    mask = Image.new('L', size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return mask

def build_all():
    and_check = ensure_size(Image.open('/tmp/and_941_check.png').convert('RGBA'))
    and_statusbar = and_check.crop((0, 0, 1206, 135))
    and_bottomnav = and_check.crop((0, 2380, 1206, 2622))

    ios_meutime = ensure_size(Image.open('/tmp/ios_941_meutime.png').convert('RGBA'))
    ios_statusbar = ios_meutime.crop((0, 0, 1206, 155))
    ios_bottomnav = ios_meutime.crop((0, 2380, 1206, 2622))

    # =========================================================================
    # SLIDE 1: O Guia do Seu Clube (100% standardized with Flamengo selected)
    # =========================================================================
    ios_s1_raw = ensure_size(Image.open('/tmp/ios_941_clubes.png').convert('RGBA'))
    modal_clubes = ios_s1_raw.crop((42, 622, 1164, 2000))
    mask_clubes = rounded_mask(modal_clubes.size, radius=68)

    # Clean the sliced "Flamengo" text line at y=460..540 in the background before dimming
    base_meutime = ios_meutime.copy()
    draw_bg = ImageDraw.Draw(base_meutime)
    draw_bg.rectangle((330, 440, 950, 560), fill=(255, 255, 255, 255))

    ios_s1_bg = Image.alpha_composite(base_meutime.copy(), Image.new('RGBA', (1206, 2622), (0, 0, 0, 110)))
    ios_s1_bg.paste(modal_clubes, (42, 510), mask_clubes)
    ios_s1_bg.save(os.path.join(IOS_DIR, 'slide-1-mosaic.png'))

    and_s1_bg = base_meutime.copy()
    and_s1_bg.paste(and_statusbar, (0, 0))
    and_s1_bg.paste(and_bottomnav, (0, 2380))
    and_s1_bg = Image.alpha_composite(and_s1_bg, Image.new('RGBA', (1206, 2622), (0, 0, 0, 110)))
    and_s1_bg.paste(modal_clubes, (42, 510), mask_clubes)
    and_s1_bg.save(os.path.join(AND_DIR, 'slide-1-mosaic.png'))
    print("✅ Slide 1 (20 Clubes + Flamengo) standardized for Android & iOS")

    # =========================================================================
    # SLIDE 2: Onde Assistir ao Vivo (100% standardized with • EM ANDAMENTO)
    # =========================================================================
    and_s2 = ensure_size(Image.open(os.path.join(AND_DIR, 'slide-2-game.png')).convert('RGBA'))
    and_s2.paste(and_statusbar, (0, 0))
    and_s2.save(os.path.join(AND_DIR, 'slide-2-game.png'))

    # iOS Slide 2: exact same live match body + iOS 09:41 status bar + iOS bottom action buttons
    ios_s2_raw = ensure_size(Image.open('/tmp/ios_941_game.png').convert('RGBA'))
    ios_s2 = and_s2.copy()
    ios_s2.paste(ios_statusbar, (0, 0))
    ios_s2.paste(ios_s2_raw.crop((0, 2200, 1206, 2622)), (0, 2200))
    ios_s2.save(os.path.join(IOS_DIR, 'slide-2-game.png'))
    print("✅ Slide 2 (Onde Assistir) standardized for Android & iOS")

    # =========================================================================
    # SLIDE 4: Jogos de Hoje e da Semana (100% standardized with 5 DISTINCT matches, ZERO overlap)
    # =========================================================================
    # 5 distinct authentic matches on Home:
    # 1. MIR x CAM (Mirassol x Atlético-MG | 35a Rodada 18:30 | PRIME VIDEO +2) [native]
    # 2. CHA x VAS (Chapecoense x Vasco | 21a Rodada 20:30 | PREMIERE +2) [native]
    # 3. PAL x FLA (Palmeiras x Flamengo | 36a Rodada 16:30 | TV GLOBO +1) [authentic]
    # 4. BAH x CFC (Bahia x Coritiba | 36a Rodada 17:30 | SPORTV +1) [authentic]
    # 5. CHA x CRU (Chapecoense x Cruzeiro | 36a Rodada 21:00 | SPORTV +1) [authentic]
    c3 = Image.open('/tmp/and_home_c1.png').convert('RGBA').resize((1104, 305), Image.Resampling.LANCZOS)
    c4 = Image.open('/tmp/and_home_c2.png').convert('RGBA').resize((1104, 305), Image.Resampling.LANCZOS)
    c5 = Image.open('/tmp/and_home_c3.png').convert('RGBA').resize((1104, 305), Image.Resampling.LANCZOS)

    ios_s4 = ensure_size(Image.open('/tmp/ios_home_fla_941.png').convert('RGBA'))
    ios_s4.paste(c3, (51, 1408), c3)
    ios_s4.paste(c4, (51, 1743), c4)
    ios_s4.paste(c5, (51, 2078), c5)
    ios_s4.paste(ios_bottomnav, (0, 2380))
    ios_s4.save(os.path.join(IOS_DIR, 'slide-4-home.png'))

    and_s4 = ios_s4.copy()
    and_s4.paste(and_statusbar, (0, 0))
    and_s4.paste(and_bottomnav, (0, 2380))
    and_s4.save(os.path.join(AND_DIR, 'slide-4-home.png'))
    print("✅ Slide 4 (Home com 5 Jogos Distintos sem sobreposição) standardized for Android & iOS")

    # =========================================================================
    # SLIDE 5: Tabela da Série A (100% standardized with Campeonato Brasileiro pill & Flamengo crimson)
    # =========================================================================
    and_s5 = ensure_size(Image.open(os.path.join(AND_DIR, 'slide-5-standings.png')).convert('RGBA'))
    and_s5.paste(and_statusbar, (0, 0))
    and_s5.save(os.path.join(AND_DIR, 'slide-5-standings.png'))

    ios_s5 = and_s5.copy()
    ios_s5.paste(ios_statusbar, (0, 0))
    ios_s5.paste(ios_bottomnav, (0, 2380))
    ios_s5.save(os.path.join(IOS_DIR, 'slide-5-standings.png'))
    print("✅ Slide 5 (Tabela Série A) standardized for Android & iOS")

    # =========================================================================
    # SLIDE 6: Programação por Canal (100% standardized with 4 DISTINCT matches)
    # =========================================================================
    ios_s6 = ensure_size(Image.open('/tmp/ios_941_canais.png').convert('RGBA'))
    ch_card1 = ios_s6.crop((36, 580, 1170, 995)).copy()
    ch_card2 = ios_s6.crop((36, 1025, 1170, 1440)).copy()

    # 4 distinct matches on Channels:
    # 1. MIR x CAM (Mirassol x Atlético-MG | Prime Video)
    # 2. CHA x VAS (Chapecoense x Vasco | SportV & Premiere)
    # 3. FLA x PAL (Flamengo x Palmeiras | Globo & Premiere)
    # 4. COR x SAO (Corinthians x São Paulo | CazéTV & SportV)
    font_ch_bold = ImageFont.truetype('/Users/yuripacheco/Projetos/footy-guide/app/android/build/intermediates/assets/debug/mergeDebugAssets/composeResources/app.footyguide.mobile.generated.resources/font/inter_bold.ttf', 38)
    font_ch_med = ImageFont.truetype('/Users/yuripacheco/Projetos/footy-guide/app/android/build/intermediates/assets/debug/mergeDebugAssets/composeResources/app.footyguide.mobile.generated.resources/font/inter_medium.ttf', 30)
    font_ch_time = ImageFont.truetype('/Users/yuripacheco/Projetos/footy-guide/app/android/build/intermediates/assets/debug/mergeDebugAssets/composeResources/app.footyguide.mobile.generated.resources/font/inter_bold.ttf', 32)
    font_ch_tag = ImageFont.truetype('/Users/yuripacheco/Projetos/footy-guide/app/android/build/intermediates/assets/debug/mergeDebugAssets/composeResources/app.footyguide.mobile.generated.resources/font/inter_bold.ttf', 24)
    font_ch_sm = ImageFont.truetype('/Users/yuripacheco/Projetos/footy-guide/app/android/build/intermediates/assets/debug/mergeDebugAssets/composeResources/app.footyguide.mobile.generated.resources/font/inter_regular.ttf', 28)

    # Clean card template (pure white rounded container)
    clean_card = Image.open('/tmp/pure_white_card.png').convert('RGBA')
    clean_pill = Image.open('/tmp/clean_pill_sportv_pure.png').convert('RGBA')
    pill_bottom = Image.open('/tmp/pill_bottom.png').convert('RGBA')

    fla_b = Image.open('/tmp/badge_fla_transparent.png').convert('RGBA').resize((66, 66))
    pal_b = Image.open('/tmp/badge_pal_transparent.png').convert('RGBA').resize((66, 66))
    cor_b = Image.open('/tmp/badge_cor_transparent.png').convert('RGBA').resize((66, 66))
    sao_b = Image.open('/tmp/badge_sao_transparent.png').convert('RGBA').resize((66, 66))

    ch_card3 = clean_card.copy()
    d3 = ImageDraw.Draw(ch_card3)
    ch_card3.paste(clean_pill, (48, 40), clean_pill)
    d3.text((955, 48), '21:30', fill=(24, 24, 27, 255), font=font_ch_time)
    ch_card3.paste(fla_b, (48, 145), fla_b)
    d3.text((135, 155), 'FLA × PAL', fill=(24, 24, 27, 255), font=font_ch_bold)
    ch_card3.paste(pal_b, (380, 145), pal_b)
    d3.text((475, 160), 'Flamengo x Palmeiras', fill=(82, 82, 91, 255), font=font_ch_med)
    d3.text((48, 335), 'Maracanã', fill=(161, 161, 170, 255), font=font_ch_sm)
    ch_card3.paste(pill_bottom, (700, 310), pill_bottom)

    ch_card4 = clean_card.copy()
    d4 = ImageDraw.Draw(ch_card4)
    ch_card4.paste(clean_pill, (48, 40), clean_pill)
    d4.text((955, 48), '16:00', fill=(24, 24, 27, 255), font=font_ch_time)
    ch_card4.paste(cor_b, (48, 145), cor_b)
    d4.text((135, 155), 'COR × SAO', fill=(24, 24, 27, 255), font=font_ch_bold)
    ch_card4.paste(sao_b, (380, 145), sao_b)
    d4.text((475, 160), 'Corinthians x São Paulo', fill=(82, 82, 91, 255), font=font_ch_med)
    d4.text((48, 335), 'Neo Química Arena', fill=(161, 161, 170, 255), font=font_ch_sm)
    ch_card4.paste(pill_bottom, (700, 310), pill_bottom)

    ios_s6.paste(ch_card1, (36, 580))
    ios_s6.paste(ch_card2, (36, 1025))
    ios_s6.paste(ch_card3, (36, 1470))
    ios_s6.paste(ch_card4, (36, 1915))
    ios_s6.paste(ios_bottomnav, (0, 2380))
    ios_s6.save(os.path.join(IOS_DIR, 'slide-6-channels.png'))

    and_s6 = ios_s6.copy()
    and_s6.paste(and_statusbar, (0, 0))
    and_s6.paste(and_bottomnav, (0, 2380))
    and_s6.save(os.path.join(AND_DIR, 'slide-6-channels.png'))
    print("✅ Slide 6 (Guia de Canais com 4 Jogos Distintos) standardized for Android & iOS")

    # =========================================================================
    # SLIDE 7: Lembretes e Calendário (100% native & clean modal without artifacts)
    # =========================================================================
    ios_s7 = ensure_size(Image.open('/tmp/ios_941_calendario.png').convert('RGBA'))
    ios_s7.save(os.path.join(IOS_DIR, 'slide-7-calendar.png'))

    and_s7 = ios_s7.copy()
    and_s7.paste(and_statusbar, (0, 0))
    and_s7.paste(and_bottomnav, (0, 2380))
    and_s7.save(os.path.join(AND_DIR, 'slide-7-calendar.png'))
    print("✅ Slide 7 (Calendário Nativo Limpo) standardized for Android & iOS")

if __name__ == '__main__':
    build_all()
