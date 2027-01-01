type Pt = [number, number];
interface Fig {
  head: Pt;
  neck: Pt;
  hip: Pt;
  arms: [Pt, Pt][];
  legs: [Pt, Pt][];
}

// كل شخصية بإحداثيات محلية: القدم عند y=0 والرأس عند نحو -100.
const STAND: Fig = { head: [0, -92], neck: [0, -76], hip: [0, -44], arms: [[[-8, -60], [-9, -42]], [[8, -60], [9, -42]]], legs: [[[-5, -22], [-6, 0]], [[5, -22], [6, 0]]] };
const CROUCH: Fig = { head: [-12, -70], neck: [-9, -56], hip: [7, -30], arms: [[[4, -46], [18, -56]], [[8, -42], [22, -50]]], legs: [[[-11, -22], [-3, 0]], [[-7, -20], [4, 0]]] };
const LAUNCH: Fig = { head: [-3, -98], neck: [-2, -82], hip: [3, -48], arms: [[[-12, -96], [-14, -114]], [[9, -98], [8, -116]]], legs: [[[0, -24], [-2, 0]], [[9, -26], [14, -3]]] };
const APEX: Fig = { head: [0, -100], neck: [0, -83], hip: [0, -50], arms: [[[-20, -96], [-34, -114]], [[20, -96], [34, -114]]], legs: [[[-22, -44], [-38, -22]], [[22, -44], [40, -28]]] };
const LAND: Fig = { head: [8, -74], neck: [6, -60], hip: [-7, -33], arms: [[[20, -54], [32, -60]], [[16, -48], [29, -46]]], legs: [[[9, -23], [0, 0]], [[6, -21], [-6, 0]]] };

const line = (pts: Pt[], w: number) =>
  `<polyline points="${pts.map((p) => p.join()).join(' ')}" stroke-width="${w}"/>`;

const fig = (f: Fig, x: number, y: number, k: number, color: string) =>
  `<g transform="translate(${x} ${y}) scale(${k})" fill="none" stroke="${color}" stroke-linecap="round" stroke-linejoin="round">` +
  f.legs.map((l) => line([f.hip, ...l], 9)).join('') +
  f.arms.map((a) => line([f.neck, ...a], 7)).join('') +
  line([f.neck, f.hip], 15) +
  `<circle cx="${f.head[0]}" cy="${f.head[1]}" r="9.5" fill="${color}" stroke="none"/></g>`;

/** ملصق البداية: قفزة واحدة في خمس لحظات، والكاميرا تؤطر أعلاها. */
export function poster(): string {
  const floor = 262;
  const ghost = '#d93b24';
  const corner = (x: number, y: number, sx: number, sy: number) => `<path d="M${x + 20 * sx} ${y}H${x}V${y + 20 * sy}"/>`;
  return (
    `<rect x="-1500" y="${floor}" width="3400" height="900" fill="#ec4a32"/>` +
    `<path d="M104 ${floor - 62} Q194 -40 284 ${floor - 62}" fill="none" stroke="${ghost}" stroke-width="3" stroke-dasharray="1 9" stroke-linecap="round"/>` +
    fig(STAND, 372, floor, 1, ghost) +
    fig(CROUCH, 328, floor, 1, ghost) +
    fig(LAUNCH, 284, floor - 14, 1, ghost) +
    fig(LAND, 88, floor, 1, ghost) +
    fig(STAND, 30, floor, 1, ghost) +
    `<ellipse cx="200" cy="${floor + 9}" rx="46" ry="5" fill="${ghost}"/>` +
    fig(APEX, 200, 172, 1.18, '#fff') +
    `<g fill="none" stroke="#1b1210" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">` +
    corner(138, 18, 1, 1) + corner(262, 18, -1, 1) + corner(138, 166, 1, -1) + corner(262, 166, -1, -1) +
    `</g>`
  );
}
