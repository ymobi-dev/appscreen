/**
 * FootyGuide hero automation script.
 * Configures the Three.js 3D canvas and renders the 7 slides with FootyGuide's Dark Premium theme.
 */

async function loadAppFonts() {
    const faces = [
        ['Montserrat', 400, 'apps/biblia365/fonts/montserrat.ttf'],
        ['Montserrat', 600, 'apps/biblia365/fonts/montserrat_semibold.ttf'],
        ['Montserrat', 700, 'apps/biblia365/fonts/montserrat_bold.ttf']
    ];
    for (const [name, weight, path] of faces) {
        const weightStr = String(weight);
        const registered = [...document.fonts].some(
            (f) => f.family === name && String(f.weight) === weightStr && f.status === 'loaded'
        );
        if (registered) continue;
        try {
            const resp = await fetch(path);
            if (!resp.ok) continue;
            const ff = new FontFace(name, await resp.arrayBuffer(), { weight: weightStr });
            await ff.load();
            document.fonts.add(ff);
        } catch (e) {
            /* fall back to system font if unavailable */
        }
    }
}

async function generateHeroScreenshots(config) {
    if (typeof state === 'undefined') return 0;

    const locale = config.locale;
    const theme = config.theme || {};
    const slides = config.slides || [];

    state.screenshots = [];
    state.projectLanguages = [locale];
    state.currentLanguage = locale;
    if (config.outputDevice) state.outputDevice = config.outputDevice;

    await loadAppFonts();

    const loads = [];

    slides.forEach((slide, i) => {
        const text = JSON.parse(JSON.stringify(state.defaults.text));
        text.currentHeadlineLang = locale;
        text.headlineLanguages = [locale];
        text.headlines = { [locale]: slide.title || '' };
        text.currentSubheadlineLang = locale;
        text.subheadlineLanguages = [locale];
        text.subheadlines = { [locale]: slide.subtitle || '' };
        text.headlineEnabled = true;
        text.headlineSize = slide.hSize || theme.headlineSize || 84;
        text.headlineWeight = theme.headlineWeight || '700';
        text.headlineColor = theme.headlineColor || '#FFFFFF';
        if (theme.headlineFont) text.headlineFont = theme.headlineFont;
        if (theme.subheadlineFont) text.subheadlineFont = theme.subheadlineFont;
        text.position = theme.position || 'top';
        text.offsetY = theme.offsetY ?? 5.5;
        text.lineHeight = theme.lineHeight || 112;
        text.subheadlineEnabled = !!(slide.subtitle);
        text.subheadlineSize = theme.subheadlineSize || 42;
        text.subheadlineWeight = theme.subheadlineWeight || '600';
        text.subheadlineColor = theme.subheadlineColor || '#F1F5F9';
        text.subheadlineOpacity = theme.subheadlineOpacity ?? 100;

        const screenshot = JSON.parse(JSON.stringify(state.defaults.screenshot));
        // 'flat' = no 3D model (none exists for Duo/iPad): the capture with a thin bezel and rounded corners.
        const bare = config.device3D === 'bare'; // asset already contains Apple's bezel (scripts/store/bezel.mjs)
        const flat = config.device3D === 'flat' || bare;
        screenshot.use3D = !flat;
        screenshot.device3D = flat ? 'iphone' : (config.device3D || theme.device3D || 'iphone');
        screenshot.scale = slide.scale ?? theme.scale ?? 84;
        screenshot.x = slide.x ?? theme.x ?? 50;
        screenshot.y = slide.y ?? theme.y ?? 80;
        screenshot.cornerRadius = theme.cornerRadius ?? 28;
        screenshot.rotation3D = { ...(slide.rotation3D || theme.rotation3D || { x: -4, y: -6, z: 0 }) };
        screenshot.frame.enabled = flat && !bare;
        if (bare) {
            screenshot.shadow.enabled = false; // 2D shadow follows the rectangle, not the device outline
            screenshot.cornerRadius = 0;
            screenshot.rotation = 0;
            // Gap of ~8% of the canvas height below the subtitle, like the iPhone set; the taller inner canvas needs a different fit.
            const inner = config.outputDevice === 'iphone-duo-inner';
            screenshot.scale = inner ? 76 : 72;
            screenshot.x = 50;
            screenshot.y = inner ? 78 : 81;
        } else if (flat) {
            screenshot.frame.color = '#0b0b0c';
            screenshot.frame.width = 16;
            screenshot.cornerRadius = 56;
            screenshot.rotation = 0;
            // Same canvas aspect as the capture: 66% wide sits below the headline block.
            screenshot.scale = 66;
            screenshot.x = 50;
            screenshot.y = 65;
        }
        if (config.frameColor || theme.frameColor) {
            screenshot.frameColor = config.frameColor || theme.frameColor;
        }

        const background = JSON.parse(JSON.stringify(state.defaults.background));
        background.type = 'gradient';
        if (theme.bgStops) {
            background.gradient.stops = theme.bgStops.map(s => ({ ...s }));
            if (theme.accentInBgStops && slide.accent && background.gradient.stops.length >= 5) {
                background.gradient.stops[2].color = slide.accent;
            }
        }
        if (theme.glow) {
            background.gradient.glow = { ...theme.glow, color: slide.accent || theme.glow.color };
        }
        if (theme.bgAngle) background.gradient.angle = theme.bgAngle;
        background.noise = !!theme.noise;
        if (theme.noiseIntensity) background.noiseIntensity = theme.noiseIntensity;

        const entry = {
            image: null,
            name: slide.name || 'Slide ' + (i + 1),
            deviceType: screenshot.device3D,
            localizedImages: {},
            background: background,
            screenshot: screenshot,
            text: text,
            elements: [],
            popouts: [],
            overrides: {}
        };

        if (slide.imageDataUrl) {
            loads.push(new Promise((resolve) => {
                const img = new Image();
                img.onload = () => {
                    entry.localizedImages[locale] = { image: img, src: slide.imageDataUrl, name: entry.name };
                    resolve();
                };
                img.onerror = () => resolve();
                img.src = slide.imageDataUrl;
            }));
        }
        state.screenshots.push(entry);
    });

    await Promise.all(loads);

    if (typeof renderSidebar === 'function') renderSidebar();
    if (typeof selectScreenshot === 'function') selectScreenshot(0);
    if (typeof updateSidePreviews === 'function') updateSidePreviews();
    if (typeof updateCanvas === 'function') updateCanvas();

    return state.screenshots.length;
}

window.generateHeroScreenshots = generateHeroScreenshots;
