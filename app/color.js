/* Color math for the app.
 * Same formulas as truecolor/color.py and truecolor/versions.py.
 * tests/test_color_js.py checks that both give the same numbers.
 * Colors are sRGB values from 0 to 1 unless a name says "linear".
 */
(function (root) {
  'use strict';

  const VERSIONS = ['original', 'halfway', 'classic', 'bluer', 'yellower', 'pinker'];
  const SHIFT = 8;
  const ITEM_DISTANCE = 10; // Lab distance that separates the item from the rest
  const MIN_REST = 0.08; // below this share, there is no background to trust
  const TO_XYZ = [
    [0.412453, 0.35758, 0.180423],
    [0.212671, 0.71516, 0.072169],
    [0.019334, 0.119193, 0.950227],
  ];
  const FROM_XYZ = [
    [3.24048134, -1.53715152, -0.49853633],
    [-0.96925495, 1.87599, 0.04155593],
    [0.05564664, -0.20404134, 1.05731107],
  ];
  const WHITE = [0.95047, 1, 1.08883];

  const clip = (v) => Math.min(1, Math.max(0, v));
  const toLinear = (v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
  const fromLinear = (v) =>
    v <= 0.0031308 ? 12.92 * v : 1.055 * Math.max(v, 1e-9) ** (1 / 2.4) - 0.055;
  const multiply = (m, v) => m.map((r) => r[0] * v[0] + r[1] * v[1] + r[2] * v[2]);

  function toLab(color) {
    const [x, y, z] = multiply(TO_XYZ, color.map(toLinear)).map((v, i) => {
      const t = v / WHITE[i];
      return t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116;
    });
    return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
  }

  function fromLab([L, a, b]) {
    const y = (L + 16) / 116;
    const xyz = [y + a / 500, y, Math.max(0, y - b / 200)].map(
      (v, i) => (v > 0.2068966 ? v ** 3 : (v - 16 / 116) / 7.787) * WHITE[i],
    );
    return multiply(FROM_XYZ, xyz).map((v) => clip(fromLinear(v)));
  }

  /** Correction for the light in some pixels: shades of gray, power 6. */
  function gainsFrom(sum) {
    if (sum.some((v) => v <= 0)) return [1, 1, 1];
    const light = sum.map((v) => v ** (1 / 6));
    const mean = (light[0] + light[1] + light[2]) / 3;
    return light.map((v) => mean / v);
  }

  /** Estimate the light and return the fix.
   * The item's own color can look like a tint, so the light is estimated twice, with
   * and without the item, and the smaller correction wins. Overexposed pixels count:
   * without them, a red shirt on white would be the only clue and would turn gray.
   */
  function lightGains(data, width) {
    const height = data.length / 4 / width;
    const item = itemColor(data, width, height);
    const all = [0, 0, 0];
    const rest = [0, 0, 0];
    let restCount = 0;
    for (let i = 0; i < data.length; i += 4) {
      const color = [data[i] / 255, data[i + 1] / 255, data[i + 2] / 255];
      const [L, a, b] = toLab(color);
      const isRest =
        Math.hypot(a - item[1], b - item[2]) + 0.35 * Math.abs(L - item[0]) > ITEM_DISTANCE;
      if (isRest) restCount++;
      for (let c = 0; c < 3; c++) {
        const power = toLinear(color[c]) ** 6;
        all[c] += power;
        if (isRest) rest[c] += power;
      }
    }
    if (restCount < MIN_REST * width * height) return [1, 1, 1];
    const options = [gainsFrom(all), gainsFrom(rest)];
    const strength = options.map((g) => Math.log(Math.max(...g) / Math.min(...g)));
    return options[strength[0] <= strength[1] ? 0 : 1];
  }

  /** Median Lab color of the middle of the photo, where the item is expected. */
  function itemColor(data, width, height) {
    const labs = [];
    for (let y = Math.ceil(height * 0.36); y < height * 0.64; y++)
      for (let x = Math.ceil(width * 0.36); x < width * 0.64; x++) {
        const i = 4 * (y * width + x);
        labs.push(toLab([data[i] / 255, data[i + 1] / 255, data[i + 2] / 255]));
      }
    return [0, 1, 2].map((c) => labs.map((lab) => lab[c]).sort((p, q) => p - q)[labs.length >> 1]);
  }

  /** Return a function that changes RGBA bytes in place into one version. */
  function makeVersion(name, gains) {
    const classic = gains.map((g) =>
      Float32Array.from({ length: 256 }, (_, v) => fromLinear(clip(toLinear(v / 255) * g))),
    );
    if (name === 'original') return () => {};
    if (name === 'classic' || name === 'halfway') {
      const table = classic.map((t) =>
        Uint8ClampedArray.from(t, (v, i) => 255 * (name === 'classic' ? v : (v + i / 255) / 2)),
      );
      return (data, start, end) => {
        for (let i = start; i < end; i += 4) {
          data[i] = table[0][data[i]];
          data[i + 1] = table[1][data[i + 1]];
          data[i + 2] = table[2][data[i + 2]];
        }
      };
    }
    const a = name === 'pinker' ? SHIFT : 0;
    const b = name === 'yellower' ? SHIFT : name === 'bluer' ? -SHIFT : 0;
    return (data, start, end) => {
      for (let i = start; i < end; i += 4) {
        const lab = toLab([classic[0][data[i]], classic[1][data[i + 1]], classic[2][data[i + 2]]]);
        const out = fromLab([lab[0], lab[1] + a, lab[2] + b]);
        for (let c = 0; c < 3; c++) data[i + c] = Math.round(255 * out[c]);
      }
    };
  }

  /** Share of the photo's border that differs clearly from its middle.
   * A low share means the item fills the photo, which makes the fix unreliable.
   */
  function backgroundShare(data, size) {
    const labs = [];
    for (let i = 0; i < data.length; i += 4)
      labs.push(toLab([data[i] / 255, data[i + 1] / 255, data[i + 2] / 255]));
    const inside = (v, edge) => v >= edge && v < size - edge;
    const middle = labs.filter(
      (_, i) => inside(i % size, size * 0.36) && inside(Math.floor(i / size), size * 0.36),
    );
    const median = [0, 1, 2].map((c) => {
      const values = middle.map((lab) => lab[c]).sort((p, q) => p - q);
      return values[values.length >> 1];
    });
    const border = labs.filter(
      (_, i) => !(inside(i % size, size / 8) && inside(Math.floor(i / size), size / 8)),
    );
    return border.filter((lab) => deltaE(lab, median) > 12).length / border.length;
  }

  /** CIEDE2000 color difference between two Lab colors. */
  function deltaE([L1, a1, b1], [L2, a2, b2]) {
    const rad = Math.PI / 180;
    const chroma7 = (c) => Math.sqrt(c ** 7 / (c ** 7 + 25 ** 7));
    const G = 0.5 * (1 - chroma7((Math.hypot(a1, b1) + Math.hypot(a2, b2)) / 2));
    const p1 = a1 * (1 + G);
    const p2 = a2 * (1 + G);
    const C1 = Math.hypot(p1, b1);
    const C2 = Math.hypot(p2, b2);
    const hue = (x, y) => (x || y ? (Math.atan2(y, x) / rad + 360) % 360 : 0);
    const h1 = hue(p1, b1);
    const h2 = hue(p2, b2);
    let dh = C1 * C2 ? h2 - h1 : 0;
    if (dh > 180) dh -= 360;
    if (dh < -180) dh += 360;
    const Lm = (L1 + L2) / 2;
    const Cm = (C1 + C2) / 2;
    let hm = h1 + h2;
    if (C1 * C2) {
      if (Math.abs(h1 - h2) > 180) hm += hm < 360 ? 360 : -360;
      hm /= 2;
    }
    const T =
      1 -
      0.17 * Math.cos((hm - 30) * rad) +
      0.24 * Math.cos(2 * hm * rad) +
      0.32 * Math.cos((3 * hm + 6) * rad) -
      0.2 * Math.cos((4 * hm - 63) * rad);
    const L = (L2 - L1) / (1 + (0.015 * (Lm - 50) ** 2) / Math.sqrt(20 + (Lm - 50) ** 2));
    const C = (C2 - C1) / (1 + 0.045 * Cm);
    const H = (2 * Math.sqrt(C1 * C2) * Math.sin((dh / 2) * rad)) / (1 + 0.015 * Cm * T);
    const turn = -Math.sin(60 * Math.exp(-(((hm - 275) / 25) ** 2)) * rad) * 2 * chroma7(Cm);
    return Math.sqrt(L * L + C * C + H * H + turn * C * H);
  }

  root.TrueColor = { VERSIONS, lightGains, makeVersion, backgroundShare, deltaE, toLab };
})(typeof window === 'undefined' ? module.exports : window);
