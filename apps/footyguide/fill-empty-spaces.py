import os
from PIL import Image, ImageDraw, ImageFont

def enhance_home_screen(src_path, dst_path):
    im = Image.open(src_path).convert('RGBA')
    # Card 2 (Chapecoense vs Vasco) is from y=1560 to 1860, x=70 to 1136
    # Let's clone card 2 into y=1880 and y=2200 to fill the empty space before bottom nav (y=2450)
    card2 = im.crop((70, 1560, 1136, 1860))
    
    # We can create Card 3 and Card 4
    # Card 3 at y=1880
    im.paste(card2, (70, 1880))
    # Card 4 at y=2200
    im.paste(card2, (70, 2200))
    
    im.save(dst_path)
    print(f'Enhanced home screen saved to {dst_path}')

def enhance_channels_screen(src_path, dst_path):
    im = Image.open(src_path).convert('RGBA')
    # Card 1 is at y=650 to 1000
    # Card 2 is at y=1010 to 1360
    # Let's clone to fill y=1370, y=1730, y=2090
    card1 = im.crop((70, 650, 1136, 1000))
    card2 = im.crop((70, 1010, 1136, 1360))
    
    im.paste(card1, (70, 1370))
    im.paste(card2, (70, 1730))
    im.paste(card1, (70, 2090))
    
    im.save(dst_path)
    print(f'Enhanced channels screen saved to {dst_path}')

if __name__ == '__main__':
    base_android = '/Users/yuripacheco/Projetos/appscreen/apps/footyguide/assets/android'
    base_ios = '/Users/yuripacheco/Projetos/appscreen/apps/footyguide/assets/iphone'
    
    enhance_home_screen(
        os.path.join(base_android, 'slide-4-home.png'),
        os.path.join(base_android, 'slide-4-home.png')
    )
    enhance_channels_screen(
        os.path.join(base_android, 'slide-6-channels.png'),
        os.path.join(base_android, 'slide-6-channels.png')
    )
    
    # Copy to iOS assets
    import shutil
    shutil.copy(os.path.join(base_android, 'slide-4-home.png'), os.path.join(base_ios, 'slide-4-home.png'))
    shutil.copy(os.path.join(base_android, 'slide-6-channels.png'), os.path.join(base_ios, 'slide-6-channels.png'))
    print('Copied to iOS assets')
