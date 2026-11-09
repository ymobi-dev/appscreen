// FootyGuide hero screenshot pipeline.
// Generates high-resolution App Store and Google Play screenshots via AppScreen & Playwright.
// Run with:
//   NODE_PATH=/Users/yuripacheco/Projetos/footy-guide/node_modules PLATFORM=android node apps/footyguide/generate-hero.cjs
//   NODE_PATH=/Users/yuripacheco/Projetos/footy-guide/node_modules PLATFORM=ios node apps/footyguide/generate-hero.cjs

const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const CFG = require('./hero-config.cjs');

const ROOT = path.join(__dirname, '..', '..');
const ASSETS = path.join(ROOT, 'apps/footyguide/assets', CFG.assetSource);
const OUT = path.join(ROOT, 'apps/footyguide/output', CFG.platform);

function loadSlides(locale) {
  const names = CFG.slideFiles;
  const availWidth = Math.floor(CFG.canvasW * (1 - 0.16));
  const baseSize = CFG.theme.headlineSize || 88;

  return (CFG.copy[locale] || []).map((c, i) => {
    const fileName = names[i];
    const filePath = path.join(ASSETS, fileName);
    const slideOverride = (CFG.slideSettings || [])[i] || {};
    const entry = {
      title: c.h,
      subtitle: c.s,
      accent: CFG.accents[i % CFG.accents.length],
      scale: slideOverride.scale,
      x: slideOverride.x,
      y: slideOverride.y,
      rotation3D: slideOverride.rotation3D
    };

    if (fs.existsSync(filePath)) {
      entry.imageDataUrl = 'data:image/png;base64,' +
        fs.readFileSync(filePath).toString('base64');
    } else {
      console.warn(`Asset not found: ${filePath}`);
    }

    return entry;
  });
}

async function main() {
  console.log(`Starting FootyGuide screenshot pipeline for ${CFG.platform.toUpperCase()} (${CFG.canvasW}x${CFG.canvasH})...`);
  const browser = await chromium.launch();
  const page = await browser.newPage();

  await page.goto(CFG.appUrl, { waitUntil: 'networkidle' });
  await page.addScriptTag({ path: path.join(__dirname, 'footyguide-automation.js') });
  await page.waitForFunction(() => typeof window.generateHeroScreenshots === 'function', { timeout: 30000 });

  for (const locale of CFG.locales) {
    const slides = loadSlides(locale);
    const count = await page.evaluate(
      ({ locale, slides, theme, outputDevice, device3D, frameColor }) =>
        window.generateHeroScreenshots({ locale, theme, slides, outputDevice, device3D, frameColor }),
      {
        locale,
        slides,
        theme: CFG.theme,
        outputDevice: CFG.outputDevice,
        device3D: CFG.device3D,
        frameColor: CFG.frameColor
      }
    );

    await page.waitForFunction(
      () => typeof phoneModelLoaded !== 'undefined' && phoneModelLoaded === true,
      { timeout: 30000 }
    );

    const dir = path.join(OUT, locale);
    fs.mkdirSync(dir, { recursive: true });

    for (let i = 0; i < count; i++) {
      await page.evaluate((idx) => {
        state.selectedIndex = idx;
        updateCanvas();
      }, i);
      await page.waitForTimeout(800); // 3D render settle
      const dataUrl = await page.evaluate(() => document.getElementById('preview-canvas').toDataURL('image/png'));
      const outPath = path.join(dir, `screenshot-${i + 1}.png`);
      fs.writeFileSync(outPath, Buffer.from(dataUrl.split(',')[1], 'base64'));

      const jpegDataUrl = await page.evaluate(() => document.getElementById('preview-canvas').toDataURL('image/jpeg', 0.92));
      const outJpegPath = path.join(dir, `screenshot-${i + 1}.jpg`);
      fs.writeFileSync(outJpegPath, Buffer.from(jpegDataUrl.split(',')[1], 'base64'));
      console.log(`  [${i + 1}/${count}] Generated ${outPath} & ${outJpegPath}`);
    }

    console.log(`✅ [${CFG.platform}] ${count} screenshots generated at: ${dir}`);
  }

  await browser.close();
}

main().catch((e) => {
  console.error('FAILED:', e);
  process.exit(1);
});
