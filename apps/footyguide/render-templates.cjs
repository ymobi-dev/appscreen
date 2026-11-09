// Render HTML templates (Mosaic, Share with OG image, Calendar Notification) to PNGs.
// Run with: NODE_PATH=$(npm root -g) node apps/footyguide/render-templates.cjs

const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

async function render() {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({
    viewport: { width: 1206, height: 2622 },
    deviceScaleFactor: 1
  });
  const page = await ctx.newPage();

  const templates = [
    {
      file: 'mosaic.html',
      outAndroid: 'slide-1-mosaic.png',
      outIos: 'slide-1-mosaic.png'
    },
    {
      file: 'share.html',
      outAndroid: 'slide-3-share.png',
      outIos: 'slide-3-share.png'
    },
    {
      file: 'calendar-alert.html',
      outAndroid: 'slide-7-calendar.png',
      outIos: 'slide-7-calendar.png'
    }
  ];

  const baseDir = path.join(__dirname, 'templates');
  const androidDir = path.join(__dirname, 'assets', 'android');
  const iosDir = path.join(__dirname, 'assets', 'iphone');

  fs.mkdirSync(androidDir, { recursive: true });
  fs.mkdirSync(iosDir, { recursive: true });

  for (const t of templates) {
    const filePath = path.join(baseDir, t.file);
    console.log(`Rendering ${t.file}...`);
    await page.goto(`file://${filePath}`, { waitUntil: 'load' });
    await page.waitForTimeout(1000);

    const androidOut = path.join(androidDir, t.outAndroid);
    const iosOut = path.join(iosDir, t.outIos);

    await page.screenshot({ path: androidOut });
    await page.screenshot({ path: iosOut });
    console.log(`  -> Saved ${androidOut}`);
  }

  // Also copy the 4 static app screens to iphone assets
  const staticScreens = [
    'slide-2-game.png',
    'slide-4-home.png',
    'slide-5-standings.png',
    'slide-6-channels.png'
  ];

  for (const s of staticScreens) {
    const src = path.join(androidDir, s);
    const dst = path.join(iosDir, s);
    if (fs.existsSync(src)) {
      fs.copyFileSync(src, dst);
      console.log(`  -> Copied ${s} to iOS assets`);
    }
  }

  await browser.close();
  console.log('✅ All template assets generated successfully.');
}

render().catch((err) => {
  console.error('Failed to render templates:', err);
  process.exit(1);
});
