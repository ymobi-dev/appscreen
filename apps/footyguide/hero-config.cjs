// FootyGuide hero screenshot pipeline config.
// Style: Studio Editorial Dark Premium (deep obsidian + subtle rim lighting + zero-orphan typography).

const str = (v, d) => process.env[v] || d;

const copy = {
  'pt-BR': [
    {
      kicker: 'PERSONALIZAÇÃO · 20 CLUBES',
      h: 'O Guia do Seu Clube',
      s1: 'Personalize o app com as cores e a',
      s2: 'programação do seu time do coração.'
    },
    {
      kicker: 'TRANSMISSÕES · TV E STREAMING',
      h: 'Onde Assistir ao Vivo',
      s1: 'Canais confirmados na TV aberta, fechada,',
      s2: 'streaming e YouTube em tempo real.'
    },
    {
      kicker: 'COMPARTILHAMENTO · WHATSAPP',
      h: 'Compartilhe com a Galera',
      s1: 'Envie horários e canais com card oficial',
      s2: 'da partida direto no WhatsApp.'
    },
    {
      kicker: 'AGENDA · HOJE E DA SEMANA',
      h: 'Jogos de Hoje e da Semana',
      s1: 'Navegue pela régua diária de datas para',
      s2: 'não perder nenhum grande confronto.'
    },
    {
      kicker: 'CLASSIFICAÇÃO · SÉRIE A',
      h: 'Tabela da Série A',
      s1: 'Classificação atualizada dos 20 clubes',
      s2: 'com pontuação, vitórias e saldo.'
    },
    {
      kicker: 'PROGRAMAÇÃO · GUIA DE TV',
      h: 'Programação por Canal',
      s1: 'Grade completa de transmissões filtrada',
      s2: 'por emissora e plataforma esportiva.'
    },
    {
      kicker: 'ALERTAS · AGENDA NATIVA',
      h: 'Lembretes e Calendário',
      s1: 'Sincronize os jogos com a sua agenda e',
      s2: 'receba avisos antes da bola rolar.'
    }
  ]
};

const platformName = str('PLATFORM', 'android');
const isAndroid = platformName === 'android';

const defaultScale = isAndroid ? 110 : 92;
const defaultY = isAndroid ? 78 : 69;

const VARIANTS = {
  'footy-dark': {
    accents: ['#00e676', '#00e676', '#25d366', '#00e676', '#38bdf8', '#f59e0b', '#00e676'],
    theme: {
      bgStops: [
        { color: '#050605', position: 0 },
        { color: '#0d100e', position: 35 },
        { color: '#141916', position: 62 },
        { color: '#0b0e0c', position: 85 },
        { color: '#040504', position: 100 }
      ],
      bgAngle: 165,
      glow: { x: 0.5, y: 0.65, radius: 0.62, opacity: 36, color: '#00e676' },
      noise: true,
      noiseIntensity: 3,
      headlineSize: isAndroid ? 64 : 82,
      headlineWeight: '800',
      headlineColor: '#FFFFFF',
      offsetY: isAndroid ? 4.0 : 4.2,
      lineHeight: 110,
      subheadlineSize: isAndroid ? 33 : 43,
      subheadlineWeight: '500',
      subheadlineColor: '#FFFFFF',
      subheadlineOpacity: 82,
      scale: defaultScale,
      x: 50,
      y: defaultY,
      rotation3D: { x: -1, y: 0, z: 0 },
      cornerRadius: 32
    }
  }
};

const slideSettings = [
  // Slide 1: O Guia do Seu Clube - frontal e nítido
  { scale: defaultScale, x: 50, y: defaultY, rotation3D: { x: -1, y: 0, z: 0 } },
  // Slide 2: Onde Assistir - perspectiva sutil
  { scale: defaultScale, x: 50, y: defaultY, rotation3D: { x: -1.5, y: -2.5, z: 0.4 } },
  // Slide 3: Compartilhar - perspectiva sutil espelhada
  { scale: defaultScale, x: 50, y: defaultY, rotation3D: { x: -1.5, y: 2.5, z: -0.4 } },
  // Slide 4: Jogos de Hoje e da Semana - frontal direto
  { scale: defaultScale, x: 50, y: defaultY, rotation3D: { x: -1, y: 0, z: 0 } },
  // Slide 5: Tabela da Série A - frontal direto para números e colunas
  { scale: defaultScale, x: 50, y: defaultY, rotation3D: { x: -1, y: 0, z: 0 } },
  // Slide 6: Guia por Canal - ângulo sutil
  { scale: defaultScale, x: 50, y: defaultY, rotation3D: { x: -1.5, y: -2, z: 0.3 } },
  // Slide 7: Calendário Nativo - frontal limpo
  { scale: defaultScale, x: 50, y: defaultY, rotation3D: { x: -1, y: 0, z: 0 } }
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
  },
  // Duo assets already include Apple's bezel ('bare'); iPad uses the flat 2D frame. No Duo/iPad 3D model exists.
  'ios-duo-outer': { outputDevice: 'iphone-duo-outer', device3D: 'bare', assetSource: 'iphone-duo-outer', frameColor: 'natural' },
  'ios-duo-inner': { outputDevice: 'iphone-duo-inner', device3D: 'bare', assetSource: 'iphone-duo-inner', frameColor: 'natural' },
  ipad: { outputDevice: 'ipad-13', device3D: 'flat', assetSource: 'ipad', frameColor: 'natural' }
};

const plat = PLATFORMS[platformName] || PLATFORMS.android;
const outDevice = str('OUTPUT_DEVICE', plat.outputDevice);
const canvasDims = {
  'android-phone': { w: 1080, h: 1920 },
  'iphone-6.9': { w: 1320, h: 2868 },
  'iphone-duo-outer': { w: 1398, h: 2034 },
  'iphone-duo-inner': { w: 2007, h: 2853 },
  'ipad-13': { w: 2064, h: 2752 }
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
