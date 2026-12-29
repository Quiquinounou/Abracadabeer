// Petits outils : hasard reproductible, bruit, bornes.
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const wrapPi = a => { a = (a + Math.PI) % (2 * Math.PI); return (a < 0 ? a + 2 * Math.PI : a) - Math.PI; };
export function rng(seed) { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const P = new Float32Array(65536); { const r = rng(1234); for (let i = 0; i < 65536; i++) P[i] = r(); }
const h2 = (x, y) => P[(Math.imul(x, 73856093) ^ Math.imul(y, 19349663)) & 65535];
export function noise(x, y) { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g);
  return lerp(lerp(h2(i, j), h2(i + 1, j), u), lerp(h2(i, j + 1), h2(i + 1, j + 1), u), v); }
export function fbm(x, y, o = 4) { let s = 0, a = .5, n = 0; for (let k = 0; k < o; k++) { s += a * noise(x + k * 17.3, y - k * 9.1); n += a; a *= .5; x *= 2.03; y *= 2.03; } return s / n; }
// bruit qui se répète sur [0,1] (pour les textures)
export function tn(u, v, p, q = p, s = 0) { const x = u * p, y = v * q, i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, a = f * f * (3 - 2 * f), b = g * g * (3 - 2 * g), m = (k, n) => ((k % n) + n) % n;
  const i0 = m(i, p) + s * 131, i1 = m(i + 1, p) + s * 131, j0 = m(j, q), j1 = m(j + 1, q); return lerp(lerp(h2(i0, j0), h2(i1, j0), a), lerp(h2(i0, j1), h2(i1, j1), a), b); }
export const tf = (u, v, p, q = p, o = 4, s = 0) => { let r = 0, a = .5, n = 0; for (let k = 0; k < o; k++) { r += a * tn(u, v, p << k, q << k, s + k); n += a; a *= .5; } return r / n; };
