// Ribbon sets of the deck background: control points [x px, y px, width px, twist in turns], then options.
export const SETS = {
  // cover and closing page: ribbons sweep around the 3D picture on the right
  bia: {
    ribbons: [
      [[[2060, 150, 230, 0.05], [1690, 70, 250, 0.2], [1290, 230, 225, 0.4], [1150, 520, 240, 0.56], [1430, 770, 255, 0.72],
        [1880, 840, 235, 0.9], [2100, 720, 200, 1.02]], { hue: 0.1, bend: 0.22, wave: 0.05 }],
      [[[960, -70, 105, 0.3], [1160, 150, 115, 0.44], [1540, 290, 110, 0.6], [1990, 370, 120, 0.8]], { hue: 0.5, bend: 0.12, gain: 0.75 }],
      [[[-110, 905, 165, 0.1], [300, 1005, 185, 0.3], [760, 965, 175, 0.5], [1160, 1130, 165, 0.7]], { hue: 0.72, bend: 0.2, gain: 0.9 }],
    ],
  },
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
