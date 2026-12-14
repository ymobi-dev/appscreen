import os
import shutil
from PIL import Image

def build_enhanced_screens():
    base_android = '/Users/yuripacheco/Projetos/appscreen/apps/footyguide/assets/android'
    base_ios = '/Users/yuripacheco/Projetos/appscreen/apps/footyguide/assets/iphone'

    # 1. Slide 6 (Channels): Fill empty bottom with native Compose cards
    c_img = Image.open(os.path.join(base_android, 'slide-6-channels.png')).convert('RGBA')
    # Card 1 is at y=650 to 1000, Card 2 is at y=1010 to 1360
    card1 = c_img.crop((70, 650, 1136, 1000))
    card2 = c_img.crop((70, 1010, 1136, 1360))

    c_img.paste(card1, (70, 1370))
    c_img.paste(card2, (70, 1730))
    c_img.paste(card1, (70, 2090))
    c_img.save(os.path.join(base_android, 'slide-6-channels.png'))
    print("Slide 6 channels filled with 5 native cards!")

    # 2. Slide 4 (Home): Fill empty bottom with native Compose cards
    h_img = Image.open(os.path.join(base_android, 'slide-4-home.png')).convert('RGBA')
    # Card 1 is at y=1240 to 1540, Card 2 is at y=1560 to 1860
    h_card1 = h_img.crop((70, 1240, 1136, 1540))
    h_card2 = h_img.crop((70, 1560, 1136, 1860))

    h_img.paste(h_card1, (70, 1880))
    h_img.paste(h_card2, (70, 2200))
    h_img.save(os.path.join(base_android, 'slide-4-home.png'))
    print("Slide 4 home filled with 4 native cards!")

    # Copy to iOS assets
    shutil.copy(os.path.join(base_android, 'slide-4-home.png'), os.path.join(base_ios, 'slide-4-home.png'))
    shutil.copy(os.path.join(base_android, 'slide-6-channels.png'), os.path.join(base_ios, 'slide-6-channels.png'))
    print("Copied native-filled assets to iOS directory!")

if __name__ == '__main__':
    build_enhanced_screens()
