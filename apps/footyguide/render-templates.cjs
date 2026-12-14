// Render Share sheet template with platform-native backgrounds (Android 9:41 vs iOS 09:41).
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

  const filePath = path.join(__dirname, 'templates', 'share.html');
  const androidOut = path.join(__dirname, 'assets', 'android', 'slide-3-share.png');
  const iosOut = path.join(__dirname, 'assets', 'iphone', 'slide-3-share.png');

  await page.goto(`file://${filePath}`, { waitUntil: 'load' });
  await page.waitForTimeout(500);
  await page.screenshot({ path: androidOut });
  console.log(`✅ Saved Android Share screen -> ${androidOut}`);

  // Switch background to native iOS slide-2-game.png
  await page.evaluate(() => {
    document.getElementById('bg-img').src = '../assets/iphone/slide-2-game.png';
    document.getElementById('sb-img').src = '../assets/iphone/slide-2-game.png';
  });
  await page.waitForTimeout(500);
  await page.screenshot({ path: iosOut });
  console.log(`✅ Saved iOS Share screen -> ${iosOut}`);

  await browser.close();
}

render().catch((err) => {
  console.error('Failed to render share template:', err);
  process.exit(1);
});
