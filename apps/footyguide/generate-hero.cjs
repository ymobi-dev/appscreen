// FootyGuide hero screenshot pipeline (Studio Editorial Edition).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const CFG = require('./hero-config.cjs');

const ROOT = path.join(__dirname, '..', '..');
const ASSETS = path.join(ROOT, 'apps/footyguide/assets', CFG.assetSource);
const OUT = path.join(ROOT, 'apps/footyguide/output', CFG.platform);

function loadSlides(locale) {
  const names = CFG.slideFiles;
  return (CFG.copy[locale] || []).map((c, i) => {
    const fileName = names[i];
    const filePath = path.join(ASSETS, fileName);
    const slideOverride = (CFG.slideSettings || [])[i] || {};
    const entry = {
      // Empty strings for app.js built-in text so we draw studio editorial typography directly on canvas
      title: '',
      subtitle: '',
      kicker: c.kicker,
      h: c.h,
      s1: c.s1,
      s2: c.s2,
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
  console.log(`Starting FootyGuide Studio pipeline for ${CFG.platform.toUpperCase()} (${CFG.canvasW}x${CFG.canvasH})...`);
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

    if (!['flat', 'bare'].includes(CFG.device3D)) {
      await page.waitForFunction(
        () => typeof phoneModelLoaded !== 'undefined' && phoneModelLoaded === true,
        { timeout: 30000 }
      );
    }

    const dir = path.join(OUT, locale);
    fs.mkdirSync(dir, { recursive: true });

    for (let i = 0; i < count; i++) {
      await page.evaluate((idx) => {
        state.selectedIndex = idx;
        updateCanvas();
      }, i);
      await page.waitForTimeout(850); // 3D render settle

      // Draw Studio Editorial Header Block (Eyebrow Kicker + 1-Line Headline + Balanced 2-Line Subheadline)
      await page.evaluate(({ slide, accent, isAndroid }) => {
        const canvas = document.getElementById('preview-canvas');
        if (!canvas || !slide) return;
        const ctx = canvas.getContext('2d');
        const w = canvas.width;
        const h = canvas.height;

        ctx.save();

        // 1. Subtle top ambient studio light
        const topGlow = ctx.createRadialGradient(w * 0.5, 0, 10, w * 0.5, 0, w * 0.65);
        topGlow.addColorStop(0, 'rgba(255, 255, 255, 0.055)');
        topGlow.addColorStop(1, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = topGlow;
        ctx.fillRect(0, 0, w, isAndroid ? 420 : 600);

        // 2. Frosted Glass Kicker Pill (Top Eyebrow)
        const kickerText = slide.kicker || '';
        const kickerFontSize = isAndroid ? 21 : 27;
        ctx.font = `700 ${kickerFontSize}px Montserrat, -apple-system, sans-serif`;
        if ('letterSpacing' in ctx) ctx.letterSpacing = isAndroid ? '2.2px' : '2.8px';

        const dotRadius = isAndroid ? 5.5 : 7;
        const dotGap = isAndroid ? 14 : 18;
        const textMetrics = ctx.measureText(kickerText);
        const contentW = dotRadius * 2 + dotGap + textMetrics.width;
        const padX = isAndroid ? 26 : 34;
        const pillW = contentW + padX * 2;
        const pillH = isAndroid ? 46 : 60;
        const pillX = (w - pillW) / 2;
        const pillY = isAndroid ? 58 : 96;

        // Pill background
        ctx.fillStyle = 'rgba(255, 255, 255, 0.065)';
        ctx.beginPath();
        ctx.roundRect(pillX, pillY, pillW, pillH, pillH / 2);
        ctx.fill();

        // Pill border
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.16)';
        ctx.lineWidth = isAndroid ? 1.5 : 2;
        ctx.stroke();

        // Glowing accent dot inside pill
        const dotX = pillX + padX + dotRadius;
        const dotY = pillY + pillH / 2;
        ctx.save();
        ctx.shadowColor = accent || '#00e676';
        ctx.shadowBlur = isAndroid ? 10 : 14;
        ctx.fillStyle = accent || '#00e676';
        ctx.beginPath();
        ctx.arc(dotX, dotY, dotRadius, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Kicker text
        ctx.fillStyle = 'rgba(248, 250, 252, 0.94)';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';
        ctx.fillText(kickerText, dotX + dotRadius + dotGap, dotY + 1);

        // 3. Single-Line High-Impact Headline (Auto-fit so zero 1-word orphans ever occur)
        if ('letterSpacing' in ctx) ctx.letterSpacing = isAndroid ? '-1.2px' : '-1.6px';
        let headSize = isAndroid ? 64 : 84;
        const maxHeadW = w * 0.90;
        ctx.font = `800 ${headSize}px Montserrat, -apple-system, sans-serif`;
        while (ctx.measureText(slide.h).width > maxHeadW && headSize > 44) {
          headSize -= 1;
          ctx.font = `800 ${headSize}px Montserrat, -apple-system, sans-serif`;
        }

        const headY = isAndroid ? 164 : 250;
        ctx.save();
        ctx.shadowColor = 'rgba(0, 0, 0, 0.55)';
        ctx.shadowBlur = isAndroid ? 20 : 28;
        ctx.shadowOffsetY = isAndroid ? 6 : 8;

        const headGrad = ctx.createLinearGradient(0, headY - headSize * 0.6, 0, headY + headSize * 0.4);
        headGrad.addColorStop(0, '#FFFFFF');
        headGrad.addColorStop(1, '#E2E8F0');
        ctx.fillStyle = headGrad;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(slide.h, w / 2, headY);
        ctx.restore();

        // 4. Balanced 2-Line Subheadline
        if ('letterSpacing' in ctx) ctx.letterSpacing = '-0.2px';
        const subSize = isAndroid ? 32 : 42;
        const subLineH = isAndroid ? 43 : 56;
        const subY1 = isAndroid ? 228 : 342;
        const subY2 = subY1 + subLineH;

        ctx.font = `500 ${subSize}px Montserrat, -apple-system, sans-serif`;
        ctx.fillStyle = 'rgba(226, 232, 240, 0.82)';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        if (slide.s1) ctx.fillText(slide.s1, w / 2, subY1);
        if (slide.s2) ctx.fillText(slide.s2, w / 2, subY2);

        // 5. Subtle bottom edge vignette for smooth grounding
        const botH = isAndroid ? 65 : 95;
        const botGrad = ctx.createLinearGradient(0, h - botH, 0, h);
        botGrad.addColorStop(0, 'rgba(4, 5, 4, 0)');
        botGrad.addColorStop(1, 'rgba(4, 5, 4, 0.55)');
        ctx.fillStyle = botGrad;
        ctx.fillRect(0, h - botH, w, botH);

        ctx.restore();
      }, {
        slide: {
          kicker: slides[i].kicker,
          h: slides[i].h,
          s1: slides[i].s1,
          s2: slides[i].s2
        },
        accent: slides[i].accent,
        isAndroid: CFG.platform === 'android'
      });

      // JPEG only: the stores take the JPG and the lossless PNG was 1.3 MB of unused weight per slide.
      const jpegDataUrl = await page.evaluate(() => document.getElementById('preview-canvas').toDataURL('image/jpeg', 0.92));
      const outJpegPath = path.join(dir, `screenshot-${i + 1}.jpg`);
      fs.writeFileSync(outJpegPath, Buffer.from(jpegDataUrl.split(',')[1], 'base64'));
      console.log(`  [${i + 1}/${count}] Generated ${outJpegPath}`);
    }

    console.log(`✅ [${CFG.platform}] ${count} screenshots generated at: ${dir}`);
  }

  await browser.close();
}

main().catch((e) => {
  console.error('FAILED:', e);
  process.exit(1);
});
