// Ribbon sets of the deck background: control points [x px, y px, width px, twist in turns], then options.
export const SETS = {
  // abstract cover: ribbons stay at the edges, the middle right is left calm for the 3D object
  bia2: {
    glow: 0.8,
    ribbons: [
      [[[1180, -110, 150, 0.1], [1560, 20, 170, 0.3], [2040, -10, 150, 0.5]], { hue: 0.1, bend: 0.18, gain: 0.75 }],
      [[[-120, 930, 170, 0.1], [320, 1020, 190, 0.3], [820, 990, 175, 0.5], [1240, 1150, 160, 0.7]], { hue: 0.72, bend: 0.2, gain: 0.85 }],
      [[[1500, 1170, 140, 0.2], [1820, 1030, 155, 0.4], [2060, 1060, 130, 0.6]], { hue: 0.5, bend: 0.16, gain: 0.6 }],
    ],
  },
  // content pages: two quiet ribbons at the corners, away from the text
  trang: {
    glow: 0.5,
    ribbons: [
      [[[1320, -90, 120, 0.1], [1640, 30, 135, 0.3], [2010, 20, 125, 0.5]], { hue: 0.1, bend: 0.16, gain: 0.6 }],
      [[[1460, 1160, 135, 0.2], [1780, 1020, 145, 0.4], [2030, 1050, 125, 0.6]], { hue: 0.72, bend: 0.16, gain: 0.55 }],
    ],
  },
};
