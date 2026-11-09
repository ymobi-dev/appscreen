// FootyGuide hero screenshot pipeline config.
// Style: FootyGuide Dark Premium (deep charcoal/gold-tinted black + electric neon-green accent).

const str = (v, d) => process.env[v] || d;

const copy = {
  'pt-BR': [
    {
      h: 'O Guia do Seu Clube',
      s: 'Personalize com as cores e programação do seu time do coração.'
    },
    {
      h: 'Onde Assistir ao Vivo',
      s: 'Canais confirmados na TV aberta, fechada, streaming e YouTube.'
    },
    {
      h: 'Compartilhe com a Galera',
      s: 'Envie horários e transmissões com preview oficial direto no WhatsApp.'
    },
    {
      h: 'Jogos de Hoje e da Semana',
      s: 'Régua de datas diária para você não perder nenhum confronto.'
    },
    {
      h: 'Tabela da Série A',
      s: 'Classificação atualizada dos 20 clubes com pontuação e saldo.'
    },
    {
      h: 'Programação por Canal',
      s: 'Guia de transmissões organizado por emissora esportiva.'
    },
    {
      h: 'Lembretes e Calendário',
      s: 'Sincronize com a sua agenda nativa e receba avisos antes da bola rolar.'
    }
  ]
};

const VARIANTS = {
  'footy-dark': {
    accents: ['#00e676', '#00e676', '#25d366', '#00e676', '#38bdf8', '#f59e0b', '#00e676'],
    theme: {
      bgStops: [
        { color: '#050504', position: 0 },
        { color: '#11100d', position: 35 },
        { color: '#1a1813', position: 60 },
        { color: '#11100d', position: 85 },
        { color: '#050504', position: 100 }
      ],
      bgAngle: 160,
      glow: { x: 0.5, y: 0.70, radius: 0.6, opacity: 40, color: '#00e676' },
      noise: true,
      noiseIntensity: 4,
      headlineSize: 76,
      headlineWeight: '800',
      headlineColor: '#FFFFFF',
      offsetY: 4.8,
      lineHeight: 110,
      subheadlineSize: 38,
      subheadlineWeight: '600',
      subheadlineColor: '#FFFFFF',
      subheadlineOpacity: 100,
      scale: 80,
      x: 50,
      y: 132,
      rotation3D: { x: -1, y: 0, z: 0 },
      cornerRadius: 32
    }
  }
};

const slideSettings = [
  // Slide 1: O Guia do Seu Clube - frontal e nítido
  { scale: 80, x: 50, y: 132, rotation3D: { x: -1, y: -1, z: 0 } },
  // Slide 2: Onde Assistir - perspectiva 3D dinâmica
  { scale: 80, x: 50, y: 132, rotation3D: { x: -2, y: -4, z: 1 } },
  // Slide 3: Compartilhar - perspectiva 3D espelhada
  { scale: 80, x: 50, y: 132, rotation3D: { x: -2, y: 4, z: -1 } },
  // Slide 4: Jogos de Hoje e da Semana - frontal direto para máxima legibilidade
  { scale: 80, x: 50, y: 132, rotation3D: { x: -1, y: 0, z: 0 } },
  // Slide 5: Tabela da Série A - frontal para números e colunas
  { scale: 80, x: 50, y: 132, rotation3D: { x: -1, y: 0, z: 0 } },
  // Slide 6: Guia por Canal - ângulo esportivo sutil
  { scale: 80, x: 50, y: 132, rotation3D: { x: -2, y: -3, z: 0.5 } },
  // Slide 7: Calendário Nativo - ângulo sutil
  { scale: 80, x: 50, y: 132, rotation3D: { x: -2, y: 3, z: -0.5 } }
];

const PLATFORMS = {
  android: {
    outputDevice: 'android-phone',
    device3D: 'samsung',
    assetSource: 'android',
    frameColor: 'black',
    w: 1080,
    h: 1920
  },
  ios: {
    outputDevice: 'iphone-6.9',
    device3D: 'iphone',
    assetSource: 'iphone',
    frameColor: 'natural',
    w: 1320,
    h: 2868
  }
};

const platformName = str('PLATFORM', 'android');
const plat = PLATFORMS[platformName] || PLATFORMS.android;
const outDevice = str('OUTPUT_DEVICE', plat.outputDevice);
const canvasDims = {
  'android-phone': { w: 1080, h: 1920 },
  'iphone-6.9': { w: 1320, h: 2868 }
}[outDevice] || { w: 1080, h: 1920 };

const variantName = str('VARIANT', 'footy-dark');
const active = VARIANTS[variantName];

const fontStack = 'Montserrat';
active.theme.headlineFont = active.theme.headlineFont || fontStack;
active.theme.subheadlineFont = active.theme.subheadlineFont || fontStack;

module.exports = {
  appUrl: str('APP_URL', 'http://localhost:8000'),

  variant: variantName,
  variants: VARIANTS,

  platform: platformName,
  outputDevice: outDevice,
  device3D: str('DEVICE_3D', plat.device3D),
  assetSource: str('ASSET_SOURCE', plat.assetSource),
  frameColor: str('FRAME_COLOR', plat.frameColor),
  canvasW: canvasDims.w,
  canvasH: canvasDims.h,

  locales: str('LOCALES', 'pt-BR').split(',').map((s) => s.trim()).filter(Boolean),

  slideFiles: [
    'slide-1-mosaic.png',
    'slide-2-game.png',
    'slide-3-share.png',
    'slide-4-home.png',
    'slide-5-standings.png',
    'slide-6-channels.png',
    'slide-7-calendar.png'
  ],

  accents: active.accents,
  theme: active.theme,
  slideSettings,
  copy
};
