export const WF_WIDTH = 1920;
export const WF_HEIGHT = 1080;
export const WF_FPS = 30;
export const WF_TOTAL_FRAMES = 517; // 17.233s exact match to 7.mp4

export const WF_COLORS = {
  mintPaper: '#DEF0EF',
  paperLight: '#E8E7E8',
  paperWarm: '#CFCECE',
  paperMuted: '#D1D1D1',
  paperEdge: '#AFABA9',
  charcoalA: '#252022',
  charcoalB: '#272223',
  charcoalC: '#262122',
  eclipseDark: '#2B2222',
  penumbra: '#967D77',
  coral: '#E85D43',
  neonGreen: '#22C55E',
  oliveGold: '#9E9866',
  magenta: '#D91E85',
  thermalAmber: '#DE881D',
  crimson: '#EF4444',
  optCyan: '#38BDF8',
  optTeal: '#0F766E',
  skyBlue: '#7AC7E8',
  ochre: '#C87D20',
  indigo: '#161458',
  voidBlack: '#000000',
  inkDark: '#1E232A',
  pureWhite: '#FFFFFF',
} as const;

export const WF_BEATS = {
  b1WireframePan: { start: 0, end: 82 },
  b2IrisPullback: { start: 82, end: 131 },
  b3StarEye: { start: 131, end: 175 },
  b4MusicStaff: { start: 175, end: 217 },
  b5SplineIcons: { start: 217, end: 258 },
  b6BrainPillars: { start: 258, end: 296 },
  b7CascadeCards: { start: 296, end: 340 },
  b7Triptych: { start: 340, end: 378 },
  b8EclipseSeeds: { start: 378, end: 419 },
  b9ThermalEmber: { start: 419, end: 458 },
  b10BlackHold: { start: 458, end: 517 },
} as const;

export const WF_ASSETS = {
  audioMaster: 'assets/audio/wireframe_optimum_17s_master.mp3',
  logo3dClean: 'assets/ios_optimum_sunday/optimum_logo_3d_clean.png',
  wordmarkWhite: 'assets/ios_optimum_sunday/optimum_wordmark_white.png',
  poses: {
    // Exact 11 unique hero poses across Beat 3 -> Beat 7B (0% reuse)
    optimumSlash: 'assets/ios_optimum_sunday/optimum_slash.png',
    sundayCoatConductor: 'assets/ios_optimum_sunday/sunday_coat_conductor.png',
    sorosWindDash: 'assets/ios_optimum_sunday/soros_wind_dash.png',
    flashSprintDash: 'assets/ios_optimum_sunday/flash_sprint_dash.png',
    optimumNoirWatch: 'assets/ios_optimum_sunday/optimum_noir_watch.png',
    sundayCoatGogglesTip: 'assets/ios_optimum_sunday/sunday_coat_goggles_tip.png',
    sorosPeaceGourd: 'assets/ios_optimum_sunday/soros_peace_gourd.png',
    flashHypeFist: 'assets/ios_optimum_sunday/flash_hype_fist.png',
    optimumDjHype: 'assets/ios_optimum_sunday/optimum_dj_hype.png',
    sundayCoatStrideLeap: 'assets/ios_optimum_sunday/sunday_coat_stride_leap.png',
    sorosAirSpinSlash: 'assets/ios_optimum_sunday/soros_air_spin_slash.png',
  },
} as const;

export const WF_OPTIMUM_COPY = {
  releaseTag: 'MIT RLNC · OCT 20, 2026',
  foundersShort: 'Prof. Muriel Médard',
  teamShort: 'Dr. Kishori Konwar · Kent Lin',
  seedTag: 'deRAM · PEER-TURBO · $11M SEED (1KX)',
  domain: 'getoptimum.xyz',
} as const;
