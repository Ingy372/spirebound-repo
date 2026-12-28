/* The Spire Shop's stand-in pictures: every one is drawn here, pixel by pixel, by this file. No picture is read from
   anywhere. A real picture (website/public/img/shop/<item id>.png or .gif) takes a drawing's place by itself. */
const Art = (() => {
  'use strict';
  const TAU = Math.PI * 2, sin = Math.sin, cos = Math.cos, abs = Math.abs, max = Math.max, min = Math.min;
  const NIGHT = [22, 12, 38], WARM = [255, 228, 164], INK = [17, 10, 20];
  const seen = {};
  const rgb = c => typeof c !== 'string' ? c : seen[c] || (seen[c] = [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)));
  const mix = (a, b, k) => { a = rgb(a); b = rgb(b); return [0, 1, 2].map(i => a[i] + (b[i] - a[i]) * k); };
  // light from the hearth is warm, shadow is the night's violet: one rule for every material
  const tone = (c, v) => v < 0 ? mix(c, NIGHT, min(.85, -v * .27)) : v ? mix(c, WARM, min(.8, v * .21)) : rgb(c);
  const rnd = n => { const s = sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
  const fr = x => x - Math.floor(x);

  class Buf {
    constructor(w, h) { this.w = w; this.h = h; this.img = new ImageData(w, h); this.d = this.img.data; this.ox = this.oy = 0; }
    clear() { this.d.fill(0); return this; }
    px(x, y, c, a = 1) {
      x = Math.round(x + this.ox); y = Math.round(y + this.oy);
      if (x < 0 || y < 0 || x >= this.w || y >= this.h || a <= 0) return;
      c = rgb(c); const d = this.d, i = (y * this.w + x) * 4, ba = d[i + 3] / 255, oa = a + ba * (1 - a);
      for (let k = 0; k < 3; k++) d[i + k] = (c[k] * a + d[i + k] * ba * (1 - a)) / oa;
      d[i + 3] = oa * 255;
    }
    rect(x, y, w, h, c, a) { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.px(x + i, y + j, c, a); }
    // a block with a lit top and left and a shaded right and foot
    box(x, y, w, h, c) {
      for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.px(x + i, y + j, tone(c, j === 0 ? 2 : i === 0 ? 1 : i >= w - 1 - w / 7 ? -1 : j === h - 1 ? -1 : 0));
    }
    ell(x, y, rx, ry, c, flat, a = 1) {
      for (let j = -Math.ceil(ry); j <= ry; j++) for (let i = -Math.ceil(rx); i <= rx; i++) {
        const nx = i / (rx + .3), ny = j / (ry + .3);
        if (nx * nx + ny * ny > 1) continue;
        const l = -(nx * .55 + ny * .8);
        this.px(x + i, y + j, flat ? c : tone(c, l > .62 ? 2 : l > .2 ? 1 : l > -.25 ? 0 : l > -.62 ? -1 : -2), a);
      }
    }
    // pts: [x,y,x,y...]; how: 0 flat, 1 rounded like a limb or a cloth fold
    poly(pts, c, how = 1, a = 1) {
      let y0 = 1e9, y1 = -1e9; const n = pts.length / 2;
      for (let i = 0; i < n; i++) { y0 = min(y0, pts[i * 2 + 1]); y1 = max(y1, pts[i * 2 + 1]); }
      for (let y = Math.floor(y0); y <= y1; y++) {
        const xs = [];
        for (let i = 0, j = n - 1; i < n; j = i++) {
          const ax = pts[i * 2], ay = pts[i * 2 + 1], bx = pts[j * 2], by = pts[j * 2 + 1], s = y + .01;
          if ((ay > s) !== (by > s)) xs.push(ax + (s - ay) / (by - ay) * (bx - ax));
        }
        xs.sort((p, q) => p - q);
        for (let k = 0; k + 1 < xs.length; k += 2) {
          const l = Math.round(xs[k]), r = max(l, Math.round(xs[k + 1]) - 1);
          for (let x = l; x <= r; x++) { const u = (x - l + .5) / (r - l + 1); this.px(x, y, how ? tone(c, u < .22 ? 1 : u < .55 ? 0 : u < .82 ? -1 : -2) : c, a); }
        }
      }
    }
    line(x0, y0, x1, y1, c, w = 1, a = 1) {
      const n = Math.ceil(max(abs(x1 - x0), abs(y1 - y0))) || 1;
      for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, y = y0 + (y1 - y0) * i / n; if (w < 2) this.px(x, y, c, a); else this.rect(x - (w >> 1), y - (w >> 1), w, w, c, a); }
    }
    ring(x, y, rx, ry, c, a = 1, from = 0, to = 1) { const n = Math.ceil((rx + ry) * 4); let lx, ly; for (let i = from * n; i < to * n; i++) { const X = Math.round(x + cos(i / n * TAU) * rx), Y = Math.round(y + sin(i / n * TAU) * ry); if (X !== lx || Y !== ly) this.px(X, Y, c, a); lx = X; ly = Y; } }
    glow(x, y, r, c, a = .5) {
      for (let j = -Math.ceil(r); j <= r; j++) for (let i = -Math.ceil(r); i <= r; i++) {
        const k = 1 - Math.sqrt(i * i + j * j) / r; if (k > 0) this.px(x + i, y + j, c, Math.ceil(k * k * 6) / 6 * a);
      }
    }
    // draw into a clean sheet, ink its edge, lay it down here
    layer(fn, edge = INK) {
      const b = this.sub || (this.sub = new Buf(this.w, this.h)); b.clear(); b.ox = this.ox; b.oy = this.oy; fn(b);
      const { w, h } = this, s = b.d, d = this.d;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const i = (y * w + x) * 4; let a = s[i + 3], c = s, o = i;
        if (a < 90 && edge && ((x && s[i - 1] > 190) || (x < w - 1 && s[i + 7] > 190) || (y && s[i - w * 4 + 3] > 190) || (y < h - 1 && s[i + w * 4 + 3] > 190))) { a = 240; c = edge; o = 0; }
        if (!a) continue;
        a /= 255; const ba = d[i + 3] / 255, oa = a + ba * (1 - a);
        for (let k = 0; k < 3; k++) d[i + k] = (c[o + k] * a + d[i + k] * ba * (1 - a)) / oa;
        d[i + 3] = oa * 255;
      }
    }
    shadow(x, y, rx, ry = 3) { this.ell(x, y, rx, ry, INK, 1, .42); }
    text(s, x, y, c, k = 1) { for (const ch of s.toUpperCase()) { const m = FONT[ch]; if (m) for (let i = 0; i < 15; i++) if (m[i] === '1') this.rect(x + i % 3 * k, y + (i / 3 | 0) * k, k, k, c); x += 4 * k; } }
  }
  const FONT = {}; 'A010101111101101B110101110101110C011100100100011D110101101101110E111100110100111F111100110100100G011100101101011H101101111101101I111010010010111K101101110101101L100100100100111M101111111101101N110101101101101O010101101101010P110101110100100R110101110101101S011100010001110T111010010010010U101101101101111V101101101101010W101101111111101Y101101010010010'
    .replace(/([A-Z])([01]{15})/g, (_, k, v) => { FONT[k] = v; });

  /* ------------------------------------------------------------------------------------------------ the climber */
  const FIT = {
    climber: { body: 'coat', main: '#5b5870', trim: '#8a86a0', leg: '#3c3848', boot: '#4a3426', hair: '#6b3f22' },
    outfit_gilded_duelist: { body: 'coat', main: '#7c1f35', trim: '#f0c25a', leg: '#e6dcc4', boot: '#3a2018', hair: '#3a2320', glove: '#e6dcc4' },
    outfit_ashen_knight: { body: 'plate', main: '#45424e', trim: '#ff7a2c', leg: '#35323d', boot: '#2c2933', hair: '#c8c2bc', seam: 1 },
    outfit_starweaver: { body: 'robe', main: '#26307c', trim: '#9fd4ff', leg: '#1a1f52', boot: '#1a1f52', hair: '#e4e0f4', stars: 1 },
    outfit_frostpelt_hunter: { body: 'fur', main: '#dfe6ec', trim: '#8a6a4a', leg: '#a58b6c', boot: '#eef3f6', hair: '#4a2c1c' },
    outfit_brasswright: { body: 'apron', main: '#8a5a30', trim: '#e2a83c', leg: '#4a4038', boot: '#33241a', hair: '#b4502a', shirt: '#d9cdb0' },
    outfit_masquerade: { body: 'gown', main: '#6a2470', trim: '#e9c36a', leg: '#3a1440', boot: '#24101f', hair: '#1f1520' },
    outfit_lanternbearer: { body: 'coat', main: '#4d6048', trim: '#b28a4c', leg: '#4b3a2c', boot: '#3a291c', hair: '#8a5a34', patch: 1 },
    outfit_spire_regent: { body: 'regent', main: '#f1eee4', trim: '#efbc48', leg: '#cfc7b4', boot: '#c49a3c', hair: '#8a5c2a' },
    fa_outfit: { body: 'coat', main: '#b5612c', trim: '#e8d3a0', leg: '#5c4a38', boot: '#39281c', hair: '#2f211c', rope: 1 },
    supporter_mantle: { body: 'robe', main: '#7a1c2c', trim: '#f0c25a', leg: '#4a1220', boot: '#3a1a14', hair: '#d8d2c6', mantle: 1 },
    cook: { body: 'apron', main: '#efe9da', trim: '#c9a35a', leg: '#4a4450', boot: '#2f2520', hair: '#7a4424', shirt: '#b9493a', cook: 1 },
    door: { body: 'coat', main: '#2f4a6a', trim: '#e2b850', leg: '#2a2a38', boot: '#221a18', hair: '#b7b0a8', key: 1 },
    bard: { body: 'coat', main: '#3e7a5a', trim: '#f0c25a', leg: '#7a3050', boot: '#4a2c1c', hair: '#c07a34', lute: 1 },
    gardener: { body: 'apron', main: '#5a7a3c', trim: '#c79a4c', leg: '#5a4630', boot: '#3e2c1c', hair: '#8a4a28', shirt: '#e2d5b4', straw: 1 },
    livery: { body: 'coat', main: '#3a2f6a', trim: '#efbc48', leg: '#e6dcc4', boot: '#241c30', hair: '#5a3a24' },
  };
  function fig(g, cx, gy, id, o = {}) {
    const k = FIT[id] || FIT.climber, t = o.t || 0, a1 = o.a1 !== 0, a2 = o.a2 !== 0, f = o.f ? 1 : 0;
    const st = o.walk ? sin(t * 7) : 0, up = o.walk ? (abs(st) > .6 ? 1 : 0) : (sin(t * 2.1) > .2 ? 1 : 0), y = gy - up;
    const sw = sin(t * (o.walk ? 5 : 1.8)), M = k.main, T = k.trim, skin = '#e0a878', is = s => id === 'outfit_' + s;
    // behind the body: cloaks, trains, veils, long hair
    const back = (c, w, foot, rag) => g.layer(b => {
      const p = [cx - 7, y - 31, cx + 7, y - 31, cx + w + sw * 1.5, gy - foot];
      if (rag) for (let i = 4; i >= -4; i--) p.push(cx + i * w / 4.6 + sw * 1.5, gy - foot + (i & 1 ? 4 : -1));
      else p.push(cx + sw * 2, gy - foot + 2);
      p.push(cx - w + sw * 1.5, gy - foot); b.poly(p, c);
      for (let i = -1; i < 2; i++) b.line(cx + i * 4, y - 24, cx + i * w * .55 + sw * 1.5, gy - foot - 1, tone(c, -2));
    });
    if (is('ashen_knight') && a1) { back('#6a2420', 13, 5, 1); for (let i = 0; i < 6; i++) g.px(cx - 11 + i * 4.4 + sw, gy - 3 - (i & 1) * 3, '#ff9a3c', .6 + .4 * sin(t * 5 + i)); }
    if (is('starweaver') && a1) { back('#3b47b0', 14, 3); for (let i = 0; i < 9; i++) { const p = fr(t * .22 + rnd(i)); g.px(cx + (rnd(i + 9) - .5) * 24 * (.4 + p * .6), y - 28 + p * 28, '#eaf6ff', 1 - p); g.px(cx + (rnd(i + 9) - .5) * 24 * (.4 + p * .6), y - 30 + p * 28, '#8fb8ff', .5 - p / 2); } }
    if (is('spire_regent') && a1) { back('#a3202f', 15, -1); g.layer(b => { b.line(cx - 15 + sw * 1.5, gy, cx + 15 + sw * 1.5, gy + 1, '#f4efe2', 2); }, null); }
    if (is('frostpelt_hunter') && a1) back('#c9d3dc', 11, 12, 1);
    if (is('masquerade') && a1) back('#3b1244', 11, 10, 1);
    if (k.mantle) back('#9c2438', 14, 2);
    if (f) g.layer(b => b.poly([cx - 5, y - 40, cx + 5, y - 40, cx + 7 + sw, y - 24, cx - 7 + sw, y - 24], k.hair));

    g.layer(b => {
      const ll = max(0, st) * 2.4, rl = max(0, -st) * 2.4, w = 8 - f, plate = k.body === 'plate' || k.body === 'regent';
      b.poly([cx - 6, y - 17, cx - 1, y - 17, cx - 1, gy - 4 - ll, cx - 6, gy - 4 - ll], k.leg); b.poly([cx + 1, y - 17, cx + 6, y - 17, cx + 6, gy - 4 - rl, cx + 1, gy - 4 - rl], k.leg);
      b.box(cx - 7, gy - 7 - ll, 6, 7, k.boot); b.box(cx + 1, gy - 7 - rl, 6, 7, k.boot);
      if (!plate) { b.rect(cx - 7, gy - 8 - ll, 6, 1, T); b.rect(cx + 1, gy - 8 - rl, 6, 1, T); }
      // arms
      const arm = (s, sg) => { const x = cx + sg * (w + 1), d = s * 2; b.poly([x - 2, y - 30, x + 2, y - 30, x + 2 + sg, y - 16 + d, x - 2 + sg, y - 16 + d], k.shirt || M); b.ell(x + sg * .6, y - 14 + d, 2, 2, k.glove || (k.shirt ? skin : skin)); if (k.shirt) b.rect(x - 2 + sg, y - 21 + d, 4, 5, skin); else b.rect(x - 2 + sg, y - 18 + d, 5, 1, T); };
      arm(-st, -1); arm(st, 1);
      // trunk
      b.poly([cx - w, y - 31, cx + w, y - 31, cx + 6, y - 16, cx - 6, y - 16], k.shirt || M);
      if (k.body === 'coat') {
        b.poly([cx - 6, y - 18, cx, y - 18, cx - 1, gy - 6, cx - 10 + sw, gy - 6], M); b.poly([cx, y - 18, cx + 6, y - 18, cx + 10 + sw, gy - 6, cx + 1, gy - 6], tone(M, -.6));
        b.line(cx - 1, y - 17, cx - 2, gy - 7, T); b.line(cx + 1, y - 17, cx + 2, gy - 7, T); b.line(cx - 10 + sw, gy - 7, cx - 2, gy - 7, T); b.line(cx + 2, gy - 7, cx + 9 + sw, gy - 7, T);
        b.line(cx, y - 30, cx, y - 18, T); b.line(cx - 4, y - 31, cx, y - 26, T); b.line(cx + 4, y - 31, cx, y - 26, T); b.rect(cx - 6, y - 18, 13, 2, '#3a2418'); b.rect(cx - 1, y - 18, 3, 2, T);
        if (k.patch) { b.rect(cx - 7, gy - 13, 3, 3, '#8a6b48'); b.rect(cx + 4, y - 24, 3, 3, '#6d7f8a'); }
      } else if (k.body === 'robe') {
        b.poly([cx - 6, y - 18, cx + 6, y - 18, cx + 12 + sw, gy - 1, cx - 12 + sw, gy - 1], M); b.rect(cx - 12 + sw, gy - 3, 24, 2, T);
        b.line(cx - 3, y - 14, cx - 6 + sw, gy - 4, tone(M, -2)); b.line(cx + 3, y - 14, cx + 6 + sw, gy - 4, tone(M, -2)); b.rect(cx - 6, y - 19, 13, 2, T); b.line(cx, y - 31, cx, y - 20, T);
        for (const s of [-1, 1]) b.poly([cx + s * 7, y - 24, cx + s * 11, y - 24, cx + s * 14, y - 14, cx + s * 8, y - 14], tone(M, -s * .5 - .3));
        if (k.stars) for (let i = 0; i < 13; i++) { const v = rnd(i + 3), q = (rnd(i + 21) - .5) * (10 + v * 12); b.px(cx + q, y - 28 + v * 24, '#eaf3ff', .35 + .65 * abs(sin(t * 1.7 + i * 1.9))); }
      } else if (k.body === 'plate') {
        b.ell(cx, y - 25, 8, 7, M); b.poly([cx - 7, y - 18, cx + 7, y - 18, cx + 9, y - 11, cx - 9, y - 11], M); b.ell(cx - 9, y - 29, 4, 3.4, tone(M, .7)); b.ell(cx + 9, y - 29, 4, 3.4, M);
        b.rect(cx - 6, y - 10, 5, 4, tone(M, .8)); b.rect(cx + 2, y - 10, 5, 4, M);
        const h = .55 + .45 * sin(t * 2.4), c = mix('#c8331a', '#ffc04a', h); [[-1, -31, 0, -20], [1, -31, 0, -20], [-5, -22, 5, -22], [-6, -14, 6, -14], [-10, -27, -7, -26], [7, -26, 10, -27], [-5, -5, -3, -5], [3, -5, 5, -5]].forEach(q => b.line(cx + q[0], y + q[1], cx + q[2], y + q[3], c));
      } else if (k.body === 'fur') {
        for (let r = 0; r < 4; r++) for (let i = -8 - r; i <= 8 + r; i++) { const yy = y - 29 + r * 6, l = 5 + (i + r & 1) + (rnd(i * 3 + r) > .6 ? 1 : 0); for (let j = 0; j < l; j++) b.px(cx + i, yy + j, tone(M, j > l - 2 ? -2 : i < -3 ? 1 : i > 4 ? -1 : j < 2 ? 1 : 0)); }
        for (let i = 0; i < 3; i++) b.rect(cx - 2, y - 27 + i * 5, 4, 1, T); b.rect(cx - 8, y - 17, 17, 2, '#6a4830'); b.rect(cx - 1, y - 17, 3, 2, '#e9ddc0');
      } else if (k.body === 'apron') {
        b.poly([cx - 5, y - 29, cx + 5, y - 29, cx + 7, y - 17, cx + 9, gy - 6, cx - 9, gy - 6, cx - 7, y - 17], M); b.line(cx - 5, y - 31, cx - 4, y - 28, T); b.line(cx + 5, y - 31, cx + 4, y - 28, T);
        b.rect(cx - 7, y - 18, 15, 2, tone(M, -2)); b.rect(cx - 1, y - 18, 3, 2, T); b.rect(cx - 6, y - 13, 5, 4, tone(M, -1)); b.rect(cx + 2, y - 13, 5, 4, tone(M, -1.6));
        if (!k.cook) for (const i of [-4, 4]) b.px(cx + i, y - 27, T);
      } else if (k.body === 'gown') {
        b.poly([cx - 5, y - 19, cx + 5, y - 19, cx + 11, y - 12, cx + 14 + sw, gy - 1, cx - 14 + sw, gy - 1, cx - 11, y - 12], M);
        for (const i of [-8, -3, 3, 8]) b.line(cx + i * .5, y - 17, cx + i + sw, gy - 3, tone(M, i < 0 ? 1.6 : -2)); for (let i = -13; i < 14; i++) b.px(cx + i + sw, gy - 3 + (i & 1), T);
        b.poly([cx - 4, y - 31, cx + 4, y - 31, cx, y - 22], '#f0e6da'); b.rect(cx - 5, y - 19, 11, 1, T); b.px(cx, y - 27, '#ff6a8a');
      } else if (k.body === 'regent') {
        b.ell(cx, y - 25, 8, 7, M); b.ell(cx - 9, y - 29, 4.4, 3.6, T); b.ell(cx + 9, y - 29, 4.4, 3.6, tone(T, -.6));
        b.poly([cx - 5, y - 28, cx + 5, y - 28, cx + 6 + sw * .5, gy - 1, cx - 6 + sw * .5, gy - 1], '#fbf8ee'); b.line(cx - 5, y - 28, cx - 6 + sw * .5, gy - 2, T); b.line(cx + 4, y - 28, cx + 5 + sw * .5, gy - 2, T); b.rect(cx - 6 + sw * .5, gy - 3, 12, 2, T);
        b.poly([cx - 2, y - 13, cx, y - 23, cx + 2, y - 13], T, 0); b.rect(cx - 3, y - 12, 6, 1, T); b.rect(cx - 7, y - 18, 14, 2, T);
      }
      if (k.rope) { b.ring(cx, y - 23, 7, 6, '#f2dfae'); b.ring(cx, y - 23, 6, 5, '#b8935a'); for (const i of [-6, -3, 4]) { b.line(cx + i, y - 16, cx + i, y - 12, '#cfd6dd'); b.px(cx + i, y - 16, '#ffffff'); } }
      // addon 1, worn on the body
      if (is('gilded_duelist') && a1) { b.poly([cx - 11, y - 32, cx - 2, y - 32, cx - 5, y - 24, cx - 9 + sw, y - 11, cx - 15 + sw, y - 12], '#2c2a52'); b.line(cx - 14 + sw, y - 12, cx - 9 + sw, y - 11, T); b.ell(cx - 3, y - 30, 1.4, 1.4, T); }
      if (is('starweaver') && a1) b.poly([cx - 11, y - 28, cx - 6, y - 32, cx + 6, y - 32, cx + 11, y - 28, cx, y - 25], '#4d5cd0');
      if (is('frostpelt_hunter') && a1) for (let i = -11; i <= 11; i++) for (let j = 0; j < 5 + (i & 1) - abs(i) / 6; j++) b.px(cx + i, y - 33 + j + abs(i) / 4, tone('#b99d80', j < 2 ? 1 : i > 3 ? -2 : -1));
      if (is('brasswright') && a1) { b.line(cx - 7, y - 30, cx + 6, y - 18, '#3a2418', 2); b.line(cx + 7, y - 30, cx - 6, y - 18, '#3a2418', 2);[[-5, -26, '#6af0c0'], [4, -26, '#ff9a4a'], [-3, -21, '#7ac8ff']].forEach(q => { b.rect(cx + q[0], y + q[1], 2, 4, mix(q[2], '#ffffff', .3 + .3 * sin(t * 3 + q[0]))); b.px(cx + q[0], y + q[1] - 1, T); }); }
      if (is('masquerade') && a1) for (let i = 0; i < 9; i++) { b.line(cx - 10 + i * 1.6, y - 32 + abs(i - 4) * .4, cx - 13 + i * 1.6, y - 25 + (i & 1) * 2, tone('#d04a7a', i & 1 ? 1 : -1), 2); }
      if (is('spire_regent') && a1) for (let i = -9; i <= 9; i++) { b.rect(cx + i, y - 33 + abs(i) / 5, 1, 4, tone('#f7f2e6', i > 4 ? -1 : 0)); if (i % 4 === 0) b.px(cx + i, y - 31, '#2a2026'); }
      if (k.mantle) for (let i = -11; i <= 11; i++) { b.rect(cx + i, y - 33 + abs(i) / 4, 1, 5, tone('#f4ecd8', i > 4 ? -1 : 0)); if (i % 4 === 0) b.px(cx + i, y - 31 + abs(i) / 4, '#2a2026'); }
      // head
      b.rect(cx - 2, y - 33, 4, 3, tone(skin, -1)); b.ell(cx, y - 37, 4.6, 5.4, skin);
      b.ell(cx, y - 40, 5, 3, k.hair); b.rect(cx - 5, y - 40, 2, f ? 7 : 4, tone(k.hair, 1)); b.rect(cx + 4, y - 40, 2, f ? 7 : 4, tone(k.hair, -1));
      if (fr(t * .31 + cx * .01) > .035) { b.px(cx - 2, y - 36, '#2a1a24'); b.px(cx + 2, y - 36, '#2a1a24'); } b.px(cx, y - 34, tone(skin, -1)); b.rect(cx - 1, y - 33, 2, 1, tone(skin, -1.6));
      // addon 2, the crown of the look
      if (is('gilded_duelist') && a2) { b.ell(cx, y - 40, 11, 2.6, '#54172a'); b.ell(cx, y - 43, 5.5, 3.4, M); b.rect(cx - 5, y - 41, 11, 1, T); for (let i = 0; i < 9; i++) b.ell(cx + 4 + i * 1.1, y - 43 - sin(i * .42) * 6 + sw * i * .1, 1.7, 1.5, i & 1 ? '#fff6e2' : '#f3dca8'); }
      if (is('ashen_knight') && a2) { b.ell(cx, y - 38, 6, 6.6, M); b.poly([cx - 5, y - 41, cx - 12, y - 46, cx - 12, y - 51, cx - 8, y - 46, cx - 3, y - 44], '#d8cfc0'); b.poly([cx + 5, y - 41, cx + 12, y - 46, cx + 12, y - 51, cx + 8, y - 46, cx + 3, y - 44], '#a89c90'); b.rect(cx - 4, y - 38, 9, 2, mix('#ff6a1c', '#ffe08a', .5 + .5 * sin(t * 3))); b.line(cx, y - 36, cx, y - 32, INK); }
      if (is('starweaver') && a2) { b.rect(cx - 5, y - 40, 11, 1, '#e8f2ff'); b.ring(cx, y - 44, 3.4, 3.4, '#f4faff', 1, -.1, .6); b.px(cx, y - 44, '#ffffff'); b.poly([cx - 5, y - 35, cx + 5, y - 35, cx + 4, y - 30, cx - 4, y - 30], '#a8c4ff', 1, .75); }
      if (is('frostpelt_hunter') && a2) { b.ell(cx, y - 39, 7, 6.8, '#8a7058'); b.ring(cx, y - 37, 5, 5, '#f4efe4'); b.ell(cx, y - 36.5, 4, 4, skin); b.px(cx - 2, y - 36, '#2a1a24'); b.px(cx + 2, y - 36, '#2a1a24'); for (const s of [-1, 1]) { b.line(cx + s * 5, y - 44, cx + s * 9, y - 52, '#7a5638', 2); b.line(cx + s * 7, y - 48, cx + s * 12, y - 49, '#8f6a48'); b.line(cx + s * 9, y - 52, cx + s * 12, y - 55, '#8f6a48'); b.line(cx + s * 8, y - 51, cx + s * 6, y - 55, '#8f6a48'); } }
      if (is('brasswright') && a2) { b.rect(cx - 5, y - 41, 11, 2, '#3a2418'); for (const s of [-1, 1]) { b.ell(cx + s * 2.7, y - 40, 2.6, 2.6, T); b.px(cx + s * 2.7, y - 40, '#8affea'); } b.poly([cx - 4, y - 35, cx + 4, y - 35, cx + 3, y - 31, cx - 3, y - 31], '#b57f34'); b.ring(cx, y - 33, 1.6, 1.6, '#4a2e14'); }
      if (is('masquerade') && a2) { b.poly([cx - 6, y - 39, cx + 6, y - 39, cx + 5, y - 35, cx, y - 36, cx - 5, y - 35], T); b.px(cx - 2, y - 37, INK); b.px(cx + 2, y - 37, INK); b.px(cx, y - 38, '#ff4a7a'); for (let i = 0; i < 4; i++) b.line(cx + 4, y - 40, cx + 7 + i * 1.5, y - 48 + i * 2 + sw * .5, i & 1 ? '#d04a7a' : '#8a3a9a'); }
      if (is('lanternbearer') && a2) { b.poly([cx - 7, y - 31, cx - 8, y - 39, cx, y - 47, cx + 8, y - 39, cx + 7, y - 31], tone(M, -.6)); b.ell(cx, y - 36.5, 4, 4.4, '#241c22', 1); b.px(cx - 2, y - 37, '#ffd98a'); b.px(cx + 2, y - 37, '#ffd98a'); }
      if (is('spire_regent') && a2) { b.rect(cx - 6, y - 43, 13, 3, T); for (const i of [-6, -3, 0, 3, 6]) { b.line(cx + i, y - 43, cx + i, y - 47 - (i ? 0 : 3), T); b.px(cx + i, y - 48 - (i ? 0 : 3), '#fff4c0'); } b.px(cx, y - 42, '#4ab8ff'); b.px(cx - 4, y - 42, '#ff5a6a'); b.px(cx + 4, y - 42, '#ff5a6a'); }
      if (k.cook) { b.rect(cx - 5, y - 43, 11, 3, '#ded6c4'); b.ell(cx - 3, y - 46, 4, 3.4, '#ffffff'); b.ell(cx + 3, y - 46, 4, 3.4, '#f2ecdf'); b.line(cx + 12, y - 28, cx + 11, y - 14, '#b98a54'); b.ell(cx + 12, y - 30, 2, 2.6, '#d6a468'); }
      if (k.straw) { b.ell(cx, y - 41, 10, 2.6, '#d9b45c'); b.ell(cx, y - 43, 5, 3, '#e8c878'); b.rect(cx - 5, y - 42, 11, 1, '#a34a34'); }
      if (k.key) { b.ring(cx + 6, y - 15, 2.4, 2.4, T); b.line(cx + 6, y - 12, cx + 6, y - 8, T); b.px(cx + 7, y - 9, T); }
      if (k.lute) { b.ell(cx - 3, y - 19, 5.4, 4.6, '#b9753a'); b.ell(cx - 3, y - 19, 1.4, 1.4, '#3a1c10', 1); b.line(cx + 1, y - 21, cx + 12, y - 28, '#7a4424', 2); }
    });
    // light carried in front of the outfit
    if (is('ashen_knight')) { g.glow(cx, y - 22, 15, '#ff6a1c', .15 + .1 * sin(t * 2.4)); if (a2) g.glow(cx, y - 37, 6, '#ffb03a', .4); }
    if (is('lanternbearer') && a1) { const lx = cx + 9 + sw * .5; g.layer(b => { b.box(lx - 2, y - 17, 5, 6, '#ffcf6a'); b.rect(lx - 2, y - 18, 5, 1, '#6a4a24'); b.rect(lx - 2, y - 11, 5, 1, '#6a4a24'); }); g.glow(lx, y - 14, 17, '#ffb648', .5 + .08 * sin(t * 9)); }
    if (is('lanternbearer') && a2) g.glow(cx, y - 30, 4, '#ffd070', .7);
    if (is('brasswright') && a1) g.glow(cx, y - 24, 9, '#8affc8', .16);
  }

  /* ------------------------------------------------------------------------------------------------ wings */
  function wings(g, cx, gy, id, t) {
    const fl = sin(t * 2.3) * .13, y = gy - 27, r = id.replace('wings_', '');
    if (r === 'ember') g.glow(cx, y, 30, '#ff5a1c', .3 + .06 * sin(t * 6));
    const pen = (b, s, a, len, w, c0, c1, c2) => {
      const x0 = cx + s * 4, dx = cos(a) * s, dy = -sin(a), nx = -dy, ny = dx;
      const at = (p, q) => [x0 + dx * len * p + nx * w * q, y + dy * len * p + ny * w * q];
      b.poly([...at(0, -.5), ...at(.45, -1), ...at(.45, 1), ...at(0, .5)], c0); b.poly([...at(.4, -1), ...at(.75, -.9), ...at(.75, .9), ...at(.4, 1)], c1); b.poly([...at(.72, -.9), ...at(1, 0), ...at(.72, .9)], c2);
      b.line(...at(.1, 0), ...at(.92, 0), tone(c0, 1.4));
    };
    for (const s of [-1, 1]) {
      if (r === 'glass') {
        g.layer(b => [[1.15, 27, 4], [.62, 29, 4.4], [.08, 24, 4], [-.5, 18, 3.4]].forEach((q, i) => {
          const a = q[0] + fl, X = p => cx + s * (4 + cos(a) * q[1] * p), Y = p => y - sin(a) * q[1] * p, n = q[2];
          b.poly([X(0), Y(0), X(.55) - sin(a) * n, Y(.55) - cos(a) * n, X(1), Y(1), X(.6) + sin(a) * n, Y(.6) + cos(a) * n], ['#9fe8ff', '#b9b0ff', '#ffc4ea', '#a6ffe2'][i], 1, .62);
          b.line(X(0), Y(0), X(1), Y(1), '#ffffff', 1, .7); const p = fr(t * .5 + i * .2); b.line(X(p) - 1, Y(p) - 2, X(p) + 1, Y(p) + 2, '#ffffff', 1, .7);
        }), '#4a5f9c');
      } else if (r === 'autumn_leaf') {
        g.layer(b => { for (let i = 0; i < 17; i++) { const row = i % 3, a = 1.2 - (i / 17) * 1.95 + fl, l = 11 + row * 8 - i * .25, x = cx + s * (3 + cos(a) * l), yy = y - sin(a) * l, c = ['#d9541e', '#e98c24', '#f2bc3a', '#a8321e', '#c96a1c'][i % 5]; b.poly([x - s * 4, yy + 3, x - s, yy - 3, x + s * 5, yy - 3, x + s * 2, yy + 3], c); b.line(x - s * 4, yy + 3, x + s * 4, yy - 2, tone(c, 2)); } });
        for (let i = 0; i < 3; i++) { const p = fr(t * .2 + i * .33); g.rect(cx + s * (12 + i * 6 + sin(p * 9) * 3), y + p * 28, 2, 1, i & 1 ? '#f2bc3a' : '#d9541e', 1 - p * p); }
      } else {
        const P = r === 'raven' ? ['#7a72b4', '#4c4680', '#322c5c'] : r === 'midnight' ? ['#33419c', '#18205e', '#0a0e30'] : r === 'aurora' ? ['#f4f6ff', s < 0 ? '#e88ad8' : '#7ab8f4', '#8a5ad0'] : ['#ffe28a', '#ff8a2c', '#c4301c'];
        g.layer(b => { for (let i = 8; i >= 0; i--) pen(b, s, 1.25 - i * .245 + fl * (1 + i * .1), 30 - i * 1.7 + (i === 1 || i === 2 ? 2 : 0), 3, P[0], P[1], P[2]); for (let i = 5; i >= 0; i--) pen(b, s, 1.1 - i * .3 + fl, 15 - i, 2.6, tone(P[0], .6), P[0], P[1]); }, r === 'ember' ? '#5a1010' && [80, 18, 16] : INK);
        if (r === 'midnight') for (let i = 0; i < 5; i++) { const a = 1.15 - i * .42 + fl, d = 14 + (i * 7) % 13, l = max(0, sin(t * 1.6 + i * 2.2 + (s > 0 ? 1.1 : 0))), x = cx + s * (4 + cos(a) * d), v = y - sin(a) * d; g.px(x, v, '#ffffff', .35 + .65 * l); for (const e of [[1, 0], [-1, 0], [0, 1], [0, -1]]) g.px(x + e[0], v + e[1], '#9cc4ff', l); }
        if (r === 'raven') for (let i = 0; i < 5; i++) { const a = 1.1 - i * .4 + fl, p = .35 + .5 * fr(t * .35 + i * .13); g.px(cx + s * (4 + cos(a) * 27 * p), y - sin(a) * 27 * p, '#9a8cff', .9); }
        if (r === 'raven') { const p = fr(t * .16 + (s > 0 ? .5 : 0)); g.line(cx + s * (16 + sin(p * 9) * 3), y + 4 + p * 26, cx + s * (18 + sin(p * 9) * 3), y + 2 + p * 26, '#4a4470', 1, 1 - p); }
      }
    }
    if (r === 'ember') for (let i = 0; i < 22; i++) { const p = fr(t * (.35 + rnd(i) * .3) + rnd(i + 50)), x = cx + (rnd(i + 7) - .5) * 58 + sin(p * 7 + i) * 2; g.px(x, y + 10 - p * 36, p < .3 ? '#fff0b0' : p < .65 ? '#ffa23c' : '#d8431c', 1 - p); }
  }

  /* ------------------------------------------------------------------------------------------------ auras, trails */
  const flake = (g, x, y, a, big) => { g.px(x, y, '#ffffff', a); if (big) { for (const q of [[1, 0], [-1, 0], [0, 1], [0, -1]]) g.px(x + q[0], y + q[1], '#cfe9ff', a * .9); for (const q of [[2, 0], [-2, 0], [0, 2], [0, -2], [1, 1], [-1, -1], [1, -1], [-1, 1]]) g.px(x + q[0], y + q[1], '#9ccfff', a * .5); } };
  function aura(g, cx, gy, id, t, front) {
    const r = id.replace('aura_', '');
    if (r === 'rune_ring') {
      if (front) return; g.glow(cx, gy - 1, 27, '#5ad8ff', .22 + .06 * sin(t * 2));
      for (const [q, a] of [[25, .95], [23, .4], [15, .7]]) g.ring(cx, gy - 1, q, q * .36, '#8ff0ff', a);
      for (let i = 0; i < 10; i++) { const a = i / 10 * TAU + t * .35, x = cx + cos(a) * 19.5, y = gy - 1 + sin(a) * 7, l = .5 + .5 * sin(t * 2 + i * 1.7); g.line(x, y - 2, x, y + 1, '#e8fdff', 1, .4 + .6 * l); g.px(x + (i & 1 ? 1 : -1), y - 1, '#e8fdff', .4 + .6 * l); g.px(x, y - 3 - fr(t * .5 + i * .3) * 14, '#8ff0ff', .7 - .7 * fr(t * .5 + i * .3)); }
      return;
    }
    if (r === 'star_ring') {                       // a ring of stars turning round the climber
      for (let i = 0; i < 40; i++) { const a = i / 40 * TAU + t * .5, z = sin(a); if ((z > 0) === !!front) g.px(cx + cos(a) * 24, gy - 18 + z * 9, '#6f8cf0', .55); }
      for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + t * .5, z = sin(a); if ((z > 0) === !!front) flake(g, cx + cos(a) * 24, gy - 18 + z * 9, .7 + .3 * sin(t * 3 + i * 2), true); }
      return;
    }
    if (r === 'snow_crystals') {                   // four snow crystals turning round the climber, a little snow between them
      for (let i = 0; i < 24; i++) { const a = i / 24 * TAU + t * .5, z = sin(a); if ((z > 0) === !!front && rnd(i) > .4) g.px(cx + cos(a) * 22, gy - 16 + z * 8 + sin(t * 2 + i) * 2, '#e6f4ff', .7); }
      for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + t * .5, z = sin(a), x = cx + cos(a) * 22, y = gy - 16 + z * 8; if ((z > 0) !== !!front) continue; g.glow(x, y, 6, '#9ad4ff', .35); flake(g, x, y, 1, true); }
      return;
    }
    if (r === 'sunwheel') {                        // a golden wheel turning behind
      if (front) return; const y = gy - 24; g.glow(cx, y, 34, '#ffc24a', .3);
      for (const q of [26, 17, 8]) g.ring(cx, y, q, q, '#ffd45a', .9);
      for (let i = 0; i < 12; i++) { const a = i / 12 * TAU + t * .35, q = i % 3 ? 26 : 32; g.line(cx + cos(a) * 8, y + sin(a) * 8, cx + cos(a) * q, y + sin(a) * q, i % 3 ? '#e8a92c' : '#fff2b0', 1, .9); }
      return;
    }
    if (r === 'spirits') {                         // three pale spirits circling, tails behind them
      for (let i = 0; i < 3; i++) for (let j = 11; j >= 0; j--) { const a = t * 1.3 + i * TAU / 3 - j * .09, z = sin(a); if ((z > 0) !== !!front) continue; const x = cx + cos(a) * 23, y = gy - 14 - i * 9 + z * 7; g.ell(x, y, j < 2 ? 2.4 : 1.8 - j * .1, j < 2 ? 1.9 : 1.3 - j * .07, j < 3 ? '#dcfff8' : '#4cc8d0', 1, 1 - j / 13); if (!j) g.px(x, y - .5, '#123c44'); }
      return;
    }
    if (!front && r === 'gold_motes') { g.glow(cx, gy - 22, 30, '#ffc24a', .28); g.ring(cx, gy - 1, 17, 6, '#ffd070', .35); }
    if (!front && r === 'fireflies') g.glow(cx, gy - 20, 28, '#8fffb0', .1);
    const N = r === 'snow' ? 30 : r === 'fireflies' ? 11 : 20;
    for (let i = 0; i < N; i++) {
      if (r === 'snow') { if ((i & 1) === (front ? 1 : 0)) continue; const p = fr(t * (.12 + rnd(i) * .09) + rnd(i + 40)); flake(g, cx + (rnd(i + 3) - .5) * 50 + sin(t * .9 + i) * 3, gy - 52 + p * 54, min(1, sin(p * Math.PI) * 1.8), i % 3 === 0); if (i % 7 === 0) g.ell(cx + (rnd(i) - .5) * 44, gy + 1, 3, 1, '#e8f4ff', 1, .5); continue; }
      const a = t * (r === 'fireflies' ? .5 : .75) * (.6 + rnd(i) * .5) + i * 2.4, z = sin(a); if ((z > 0) !== !!front) continue;
      const R = 14 + rnd(i + 5) * 13, x = cx + cos(a) * R, y = gy - 4 - rnd(i + 9) * 42 + z * 4 + sin(t * 1.3 + i) * 2;
      if (r === 'fireflies') { const l = .5 + .5 * sin(t * 1.6 + i * 2.1); for (let j = 1; j < 6; j++) g.px(cx + cos(a - j * .07) * R, y + sin(a) * -.2 * j + j * .3, '#c8ff9a', l * (.5 - j * .08)); g.glow(x, y, 6, '#b8ff7a', .75 * l); g.px(x, y, '#ffffff', .3 + .7 * l); }
      else { const l = .55 + .45 * sin(t * 3 + i * 1.3); g.glow(x, y, 3.4, '#ffb52c', .6 * l); g.px(x, y, '#fff6cc', .4 + .6 * l); if (i % 4 === 0) { g.px(x - 1, y, '#ffe08a', l); g.px(x + 1, y, '#ffe08a', l); g.px(x, y - 1, '#ffe08a', l); g.px(x, y + 1, '#ffe08a', l); } }
    }
  }
  // the climber walks towards you, down and to the right; what they leave lies up and to the left
  function trail(g, cx, gy, id, t, len = 9, sl = 2.7) {
    if (id === 'trail_flowers' || id === 'trail_molten' || id === 'trail_ducklings') {
      const duck = id === 'trail_ducklings', m = fr(t * .75) * 2;
      for (let i = 0; i < (duck ? 3 : len); i++) {
        const q = duck ? 1.6 + i * 1.7 : i + m / 2, side = (i + Math.floor(t * .75) & 1) ? 2.4 : -1.4, x = cx - 3 - q * 6.2, y = gy + 1 - q * sl + (duck ? 0 : side), a = max(0, 1 - q / len);
        if (duck) { const h = abs(sin(t * 6 + i * 1.3)) * 1.6; g.ell(x, y - 3 - h, 3.2, 2.4, '#ffd23c'); g.ell(x + 2.4, y - 6.4 - h, 2, 1.9, '#ffe066'); g.px(x + 5, y - 6 - h, '#ff8a1c'); g.px(x + 3, y - 7 - h, INK); g.px(x, y, '#ff8a1c'); g.px(x + 2, y, '#ff8a1c'); }
        else if (id === 'trail_flowers') { for (const s of [[-2, 0], [2, 0], [0, -2], [0, 2]]) g.ell(x + s[0], y + s[1], 1.2, 1.1, i & 1 ? '#ffffff' : '#d8e8ff', 1, a); g.px(x, y, '#ffc83c', a); g.px(x - 3, y + 3, '#4f9a44', a); }
        else { g.glow(x, y, 6, '#ff6a1c', .5 * a); g.ell(x, y, 3.4, 1.8, '#2a1210', 1, a); g.line(x - 2, y, x + 2, y - .6, '#ffb03a', 1, a * a); g.px(x, y + 1, '#ff6a1c', a); }
      }
      return;
    }
    if (id === 'trail_comet') {
      for (let i = 0; i < 46; i++) { const q = fr(rnd(i) + t * .5) * len, w = 1 + q * 1.1, x = cx - 4 - q * 6.2, y = gy - 12 - q * sl + (rnd(i + 20) - .5) * w * 2, a = 1 - q / len; g.px(x, y, i % 3 ? '#8ab4ff' : '#ffffff', a); if (i % 6 === 0) { g.px(x - 1, y, '#cfe0ff', a * .7); g.px(x + 1, y, '#cfe0ff', a * .7); } }
      g.glow(cx - 6, gy - 13, 9, '#9ac0ff', .5);
      return;
    }
    if (id === 'trail_frost' || id === 'trail_ink' || id === 'trail_storm') {
      const storm = id === 'trail_storm', ink = storm ? '#2a1c54' : '#4a38c8', ice = id === 'trail_frost', m = fr(t * .75) * 2;
      for (let i = 0; i < len; i++) {
        const q = i + m / 2, x = cx - 3 - q * 6.2, y = gy + 1 - q * sl + (i + Math.floor(t * .75) & 1 ? 2.4 : -1.4), a = max(0, 1 - q / len);
        if (ice) { g.glow(x, y, 6, '#7ad4ff', .4 * a); g.ell(x, y, 2.6, 1.3, '#dff6ff', 1, a); g.px(x + 3.4, y + 1, '#ffffff', a); for (const s of [[-4, -1], [4, -1], [0, -3], [-2, 2], [3, 2]]) g.px(x + s[0], y + s[1], '#a8e4ff', a * (.5 + .5 * sin(t * 4 + i + s[0]))); }
        else { g.ell(x, y, 2.8, 1.5, ink, 1, a); g.px(x + 3.4, y + 1, ink, a); g.px(x - 1, y - .6, '#c4bcff', a); g.px(x - 4, y + 1, ink, a * .8); g.px(x + 1, y + 3, ink, a * .7); if (storm && fr(t * 1.7 + i * .37) < .55) { g.glow(x, y - 3, 5, '#7a9cff', .5 * a); g.line(x - 3, y, x - 1, y - 4, '#bfe4ff', 1, a); g.line(x - 1, y - 4, x + 2, y - 2, '#8a7cff', 1, a); g.line(x + 2, y - 2, x + 3, y - 7, '#ffffff', 1, a); } }
      }
      return;
    }
    if (id === 'fa_streamer') {
      const cs = ['#ff7a3c', '#ffe08a', '#6ad0ff'];
      for (let k = 0; k < 3; k++) for (let i = 0; i < len * 6; i++) { const q = i / (len * 6), x = cx - 4 - q * len * 6.4, y = gy - 14 - k * 9 - q * 12 + sin(i * .19 - t * 5 + k) * (1 + q * 5); g.rect(x, y, 1, 2, tone(cs[k], cos(i * .19 - t * 5 + k) * 1.4), 1 - q * .85); }
      return;
    }
    const pet = id === 'trail_petals';
    if (!pet) g.glow(cx - 8, gy - 4, 16, '#ffb03a', .35 + .2 * rnd(Math.floor(t * 9)));
    for (let i = 0; i < (pet ? 26 : 34); i++) {
      const p = fr(t * (pet ? .26 : .8) * (.8 + rnd(i) * .4) + rnd(i + 60)), q = (rnd(i + 30) * .75 + p * .25) * len, x = cx - 2 - q * 6 + (rnd(i + 8) - .5) * 8, g0 = gy - q * sl + (rnd(i + 70) - .5) * 5;
      if (pet) { const h = (1 - p) * (22 + rnd(i + 2) * 24), xx = x + sin(p * 8 + i) * 4, a = p > .85 ? (1 - p) / .15 : min(1, p * 8), c = ['#ff9ec4', '#ffc4dc', '#f0709c'][i % 3], f = sin(p * 14 + i); g.rect(xx, g0 - h, abs(f) > .5 ? 3 : 2, abs(f) > .5 ? 1 : 2, c, a); g.px(xx + (f > 0 ? 1 : 0), g0 - h - 1, tone(c, 2), a); g.px(xx + 1, g0 - h + 1, tone(c, -1), a * .8); }
      else { const h = sin(min(1, p * 1.2) * Math.PI) * (8 + rnd(i + 2) * 20), a = 1 - p, big = i % 5 === 0; g.px(x, g0 - h, p < .3 ? '#ffffff' : p < .6 ? '#ffe27a' : '#ff8a2c', a); g.px(x - .8, g0 - h + 1, '#ff8a2c', a * .6); if (big && p < .5) { for (const s of [1, 2, 3]) for (const e of [[s, 0], [-s, 0], [0, s], [0, -s]]) g.px(x + e[0], g0 - h + e[1], '#fff2b0', a * (1 - s / 4)); } }
    }
  }

  /* ------------------------------------------------------------------------------------------------ effects */
  const coin = (g, x, y, s, c) => { const w = abs(sin(s)) * 2.4; g.ell(x, y, max(.6, w), 2.4, c, 0); g.px(x - w * .4, y - 1, '#ffffff'); };
  function fx(g, cx, gy, id, t, front) {
    const u = fr(t / 2.8), k = id.split('_')[1];
    if (k === 'pillar') { const on = min(1, u * 9), off = max(0, (u - .32) / .3), a = on * max(0, 1 - off), h = 56 * on; if (front) { for (let x = -11; x <= 11; x++) { const e = 1 - abs(x) / 12; for (let j = 0; j < h; j++) g.px(cx + x, gy - j, e > .55 ? '#fffbe2' : '#ffd86a', a * e * (.55 + .4 * rnd(x * 7 + (j + Math.floor(t * 26) >> 2)))); } for (let i = 0; i < 26; i++) { const p = min(1, max(0, (u - .3 - rnd(i) * .1) / .55)); if (p > 0 && p < 1) g.px(cx + (rnd(i + 5) - .5) * (18 + p * 34), gy - rnd(i + 9) * 46 - p * 16, i & 1 ? '#fff4b8' : '#ffc04a', 1 - p); } } else { g.glow(cx, gy - 1, 24, '#ffd86a', a * .7); g.ring(cx, gy, 8 + u * 30, 3 + u * 10, '#fff0a8', max(0, 1 - u * 1.8)); } }
    if (k === 'banners') { for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + .5 + t * .25, z = sin(a); if ((z > 0) !== !!front) continue; const rise = min(1, max(0, u * 5 - i * .16)), fall = max(0, (u - .82) / .18), h = 27 * rise * (1 - fall), x = cx + cos(a) * 23, y = gy + z * 7, c = ['#c8342c', '#e9b23c', '#2f6ac0'][i % 3]; if (h < 3) continue; g.layer(b => { b.line(x, y, x, y - h, '#a47a44'); b.px(x, y - h - 1, '#ffe08a'); for (let j = 0; j < 9; j++) for (let q = 0; q < min(11, h * .5); q++) b.px(x + 1 + j, y - h + 1 + q + sin(t * 6 - j * .7 + i) * 1.2 + (j > 6 && q === 5 ? 9 : 0), tone(c, sin(t * 6 - j * .7 + i) * 1.4)); }); } }
    if (k === 'coins') { if (!front) { g.glow(cx, gy - 16, 28, '#ffc03a', .3); g.ell(cx, gy + 1, 21, 4, '#c98a1c', 0); for (let i = 0; i < 18; i++) g.rect(cx - 20 + rnd(i) * 40, gy - 2 + rnd(i + 5) * 5, 3, 1, i % 4 ? '#ffd75a' : i % 8 ? '#e6eef4' : '#8feaff'); } for (let i = 0; i < 30; i++) { if ((i & 1) === (front ? 0 : 1)) continue; const p = fr(t * (.7 + rnd(i) * .35) + rnd(i + 20)); coin(g, cx + (rnd(i + 3) - .5) * 54, gy - 60 + p * 60, t * 9 + i, i % 5 === 1 ? '#dfe8ee' : i % 5 === 3 ? '#79dcf4' : '#f7bf34'); } }
    if (id.startsWith('finisher')) {
      if (front) return; const hit = .34, p = max(0, (u - hit) / (1 - hit)), dummy = u < hit || (k === 'lightning' && u < hit + .1);
      g.shadow(cx, gy, 11); if (dummy) g.layer(b => { const s = u > hit - .06 ? 2 : 0; b.box(cx - 1, gy - 22, 3, 22, '#7a5232'); b.box(cx - 5, gy - 2, 11, 3, '#5a3a22'); b.box(cx - 12 + s, gy - 29, 25, 3, '#8a6038'); b.ell(cx + s, gy - 26, 7, 9, '#c9a25a'); b.ell(cx + s, gy - 40, 5, 5, '#d8b56c'); b.line(cx - 6 + s, gy - 26, cx + 6 + s, gy - 26, '#7a5232'); b.px(cx - 2 + s, gy - 41, INK); b.px(cx + 2 + s, gy - 41, INK); });
      if (u < hit) return; const fl = max(0, 1 - p * 6); g.glow(cx, gy - 24, 30, k === 'bloom' ? '#ff9ec4' : '#cfeaff', fl);
      if (k === 'glass') { for (let i = 0; i < 26; i++) { const a = rnd(i) * TAU, r = (6 + rnd(i + 4) * 28) * Math.sqrt(p), x = cx + cos(a) * r, y = gy - 25 + sin(a) * r * .9 + p * p * 22, z = 2 + rnd(i + 7) * 4, q = a + p * 5; g.poly([x + cos(q) * z, y + sin(q) * z, x + cos(q + 2.2) * z, y + sin(q + 2.2) * z, x + cos(q + 4) * z * .7, y + sin(q + 4) * z * .7], i % 3 ? '#a6e6ff' : '#ffffff', 1, 1 - p * p); } }
      if (k === 'lightning') { for (let s = 0; s < 4; s++) { let x = cx + (s - 1.5) * 9, y = gy - 62; const a = max(0, 1 - p * 2.2) * (rnd(Math.floor(t * 18) + s) > .2 ? 1 : .35); for (let j = 0; j < 9; j++) { const nx = j > 6 ? cx + (s - 1.5) * 3 : cx + (s - 1.5) * (10 - j) + (rnd(j * 5 + s + Math.floor(t * 9)) - .5) * 9, ny = y + 7; g.line(x, y, nx, ny, '#8fb4ff', 3, a * .45); g.line(x, y, nx, ny, '#ffffff', 1, a); x = nx; y = ny; } } g.glow(cx, gy - 4, 22, '#7aa4ff', max(0, .8 - p)); for (let i = 0; i < 12; i++) g.px(cx + cos(i * 2.3) * p * 26, gy - 3 - sin(p * 3.1) * rnd(i) * 18, '#dce8ff', 1 - p); }
      if (k === 'bloom') for (let i = 0; i < 44; i++) { const a = i * 2.4, r = Math.sqrt(i / 44) * 27 * min(1, p * 2.4), x = cx + cos(a + p) * r, y = gy - 25 + sin(a + p) * r + p * p * 12, c = ['#ff8ab8', '#ffc0d8', '#e85a90', '#fff0f6'][i % 4]; g.rect(x - 1, y, 3, 2, c, 1 - p * p); g.px(x, y - 1, tone(c, 2), 1 - p * p); }
    }
  }

  /* ------------------------------------------------------------------------------------------------ mounts */
  function mount(g, cx, gy, id, t, walk) {
    const s = t * (walk ? 6 : 0), br = sin(t * 1.9) > .3 ? 1 : 0, y = gy - 21 - br, P = {
      mount_emberstag: ['#4a3a48', 11, 6.5, 14, 14], mount_moonpelt_wolf: ['#a9b6c8', 13, 7, 14, 10], mount_glacier_ram: ['#e9ecee', 12, 8.5, 13, 11], fa_goat: ['#d8cdbb', 10.5, 7, 12, 14],
      mount_royal_charger: ['#f2efe6', 13, 7.5, 14, 16], supporter_courser: ['#5a2430', 13, 7, 14, 17], tack: ['#b08a5c', 12, 7.5, 13, 13] };
    g.shadow(cx, gy, 20, 3);
    if (id === 'mount_brass_strider') return g.layer(b => {
      for (const [i, c] of [[1, '#8a5c22'], [0, '#d79a38']]) { const a = sin(s + i * Math.PI) * 4, kx = cx - 4 + i * 5 + a * .5; b.line(cx - 2 + i * 3, gy - 24, kx - 4, gy - 13, c, 2); b.line(kx - 4, gy - 13, cx - 2 + i * 5 + a, gy - 1, c, 2); b.rect(cx - 3 + i * 5 + a, gy - 2, 7, 2, c); b.ell(kx - 4, gy - 13, 1.6, 1.6, '#ffe39a'); }
      for (let i = 0; i < 4; i++) b.poly([cx - 12, gy - 32 + i, cx - 24 + i, gy - 41 + i * 5, cx - 11, gy - 27 + i], i & 1 ? '#a86f28' : '#e0a644');
      b.ell(cx - 2, gy - 29, 13, 9, '#d79a38'); b.poly([cx + 5, gy - 34, cx + 11, gy - 34, cx + 16, gy - 47, cx + 12, gy - 48], '#b67c2e'); for (let i = 0; i < 4; i++) b.line(cx + 6 + i * 2, gy - 36 - i * 4, cx + 11 + i * 1.4, gy - 35 - i * 4, '#ffd98a');
      b.ell(cx + 15, gy - 49, 5, 4, '#e6ac48'); b.poly([cx + 18, gy - 51, cx + 28, gy - 47, cx + 18, gy - 46], '#8a5c22'); b.ell(cx + 16, gy - 50, 1.5, 1.5, '#6affe8', 1); b.poly([cx + 12, gy - 52, cx + 8, gy - 58, cx + 15, gy - 53], '#c23c2c');
      const G = (x, yy, r, d) => { for (let i = 0; i < 8; i++) { const a = i / 8 * TAU + t * d; b.rect(x + cos(a) * r - .5, yy + sin(a) * r - .5, 2, 2, '#5a3814'); } b.ell(x, yy, r - .8, r - .8, '#ffd27a'); b.ell(x, yy, 1.2, 1.2, '#5a3814', 1); }; G(cx - 5, gy - 29, 5.4, 1.4); G(cx + 4, gy - 27, 3.6, -2.1);
    });
    const tk = id.startsWith('tack'), [c, rx, ry, hx, hy] = P[id] || P.tack, big = id === 'mount_moonpelt_wolf', ram = id === 'mount_glacier_ram', goat = id === 'fa_goat', stag = id === 'mount_emberstag', horse = !big && !ram && !goat && !stag;
    const H = [cx + hx + 2, y - hy];
    if (stag) g.glow(H[0], H[1] - 11, 17, '#ff7a2a', .5 + .1 * sin(t * 7));
    g.layer(b => {
      const leg = (x, i, far) => { const a = sin(s + i * 1.7) * 4, col = tone(c, far ? -1.7 : -.4), w = big || ram ? 4 : 3; b.poly([x - w / 2, y + 2, x + w / 2 + 1, y + 2, x + a * .6 + w / 2, gy - 8, x + a * .6 - w / 2 + 1, gy - 8], col); b.poly([x + a * .6 - 1, gy - 9, x + a * .6 + w - 1, gy - 9, x + a + w - 1, gy, x + a - 1, gy], col); b.rect(x + a - 1, gy - 2, w + (big ? 1 : 0), 2, big ? tone(c, 1) : '#2a1c1c'); };
      leg(cx - rx + 5, 1, 1); leg(cx + rx - 5, 2, 1);
      const tw = sin(t * 2.2) * 2; if (big) b.poly([cx - rx, y - 4, cx - rx - 9, y - 9 + tw, cx - rx - 14, y - 4 + tw, cx - rx - 8, y + 3 + tw, cx - rx + 2, y + 1], tone(c, .4)); else if (horse) b.poly([cx - rx, y - 5, cx - rx - 6, y - 4, cx - rx - 8 + tw, y + 12, cx - rx - 4 + tw, y + 13, cx - rx + 1, y], tk ? '#5a3c26' : id === 'supporter_courser' ? '#241018' : '#d8cfba'); else b.poly([cx - rx, y - 5, cx - rx - 4, y - 8 + tw * .5, cx - rx - 1, y - 1], tone(c, 1.6));
      b.ell(cx, y, rx, ry, c); b.ell(cx - rx + 5, y, 6, ry * .95, c); b.ell(cx + rx - 5, y - 1, 6, ry, c);
      b.poly([cx + rx - 8, y - 5, cx + rx + 1, y + 1, H[0] + 1, H[1] + 4, H[0] - 5, H[1] + 1], c);
      if (big) for (let i = 0; i < 9; i++) b.poly([cx + 5 + i, y - 8 + i % 3, cx + 9 + i, y - 7, cx + 3 + i, y + 3 + i % 4], tone('#d5deea', i & 1 ? 0 : -1));
      if (ram) for (let i = 0; i < 26; i++) b.ell(cx - rx + rnd(i) * rx * 2, y - 6 + rnd(i + 9) * 16, 2.6, 2.4, tone(c, .4 - rnd(i + 9) * 2));
      if (goat) for (let i = 0; i < 12; i++) b.line(cx - rx + 2 + i * 1.8, y + 4, cx - rx + 1 + i * 1.8, y + 9 + i % 3, tone(c, i & 1 ? 0 : -1));
      leg(cx - rx + 3, 0, 0); leg(cx + rx - 3, 3, 0);
      b.ell(H[0], H[1], 4.6, 4, c); b.poly([H[0], H[1] - 2, H[0] + (big ? 9 : 8), H[1] + 1, H[0] + 8, H[1] + 5, H[0] - 1, H[1] + 4], tone(c, big ? 1 : -.2)); b.rect(H[0] + 7, H[1] + 1, 2, 2, '#1c1216'); b.px(H[0] + 2, H[1] - 1, big ? '#8ad8ff' : stag ? '#ffb03a' : INK);
      const ear = x => b.poly([H[0] + x, H[1] - 2, H[0] + x - 1, H[1] - (big ? 10 : 7), H[0] + x + 3, H[1] - 3], tone(c, big ? 0 : -.6)); ear(-3); ear(0);
      if (stag) for (const [d, col] of [[3, '#4a3438'], [0, '#8a5a48']]) { const X = H[0] - 2 + d, Y = H[1] - 3; b.line(X, Y, X - 4, Y - 7, col, 2); b.line(X - 4, Y - 7, X - 3 + d, Y - 16, col); b.line(X - 4, Y - 7, X - 10, Y - 12, col); b.line(X - 3, Y - 10, X + 4, Y - 14, col); }
      if (ram || goat) { const hc = ram ? '#6ab4e4' : '#7a6650'; if (ram) for (let i = 0; i < 26; i++) { const a = -2.2 - i * .24, r = 7 - i * .2; b.rect(H[0] - 2 + cos(a) * r, H[1] - 1 + sin(a) * r, 3, 3, tone(hc, i % 5 === 0 ? -1.5 : i < 12 ? 1.4 : 0)); } else for (let i = 0; i < 13; i++) b.rect(H[0] - 1 - i * .75 - i * i * .02, H[1] - 4 - i + i * i * .035, 2, 2, tone(hc, i % 3 ? .8 : -1)); }
      if (goat) b.line(H[0] + 3, H[1] + 5, H[0] + 2, H[1] + 10, '#efe6d4', 2);
      if (horse) for (let i = 0; i < 8; i++) b.poly([H[0] - 3 - i * .9, H[1] - 5 + i * 2, H[0] + 1 - i * .9, H[1] - 4 + i * 2, H[0] - 6 - i, H[1] + 3 + i * 2 + sin(t * 3 + i) * .8], tk ? '#5a3c26' : id === 'supporter_courser' ? '#241018' : '#d8cfba');
      // saddles, cloth, barding
      const cl = { mount_moonpelt_wolf: ['#2f56a8', '#d8e4f4'], mount_emberstag: ['#6a1c1c', '#ff9a3c'], mount_glacier_ram: ['#2f6a94', '#e0f4ff'], fa_goat: ['#b5612c', '#f2dfae'], mount_royal_charger: ['#e2ab34', '#fff0b0'], supporter_courser: ['#e8bb48', '#fff0b0'], tack_parade: ['#a3202f', '#f0c25a'], tack_war_barding: ['#6c7684', '#cfd8e0'], tack_festival: ['#3f8a5a', '#ffe08a'] }[id] || ['#6a4a30', '#c8a060'];
      b.poly([cx - 6, y - ry, cx + 6, y - ry, cx + 8, y + 5, cx - 7, y + 5], cl[0]); b.rect(cx - 7, y + 4, 15, 1, cl[1]); b.poly([cx - 6, y - ry - 1, cx - 7, y - ry - 5, cx - 3, y - ry - 2, cx + 4, y - ry - 2, cx + 6, y - ry - 4, cx + 6, y - ry], '#5a3420'); b.line(H[0] + 4, H[1] - 3, H[0] + 4, H[1] + 4, cl[1]); b.line(H[0] + 4, H[1] + 3, cx + 5, y - ry, '#4a2c1c');
      if (id === 'mount_royal_charger' || id === 'tack_war_barding' || id === 'supporter_courser') { b.poly([cx + rx - 9, y - 7, cx + rx + 2, y - 2, cx + rx + 1, y + 7, cx + rx - 8, y + 6], cl[0]); b.poly([cx - rx - 1, y - 5, cx - 6, y - 7, cx - 7, y + 7, cx - rx, y + 6], cl[0]); for (let i = 0; i < 4; i++) { b.line(cx + rx - 8, y - 4 + i * 3, cx + rx + 1, y - 1 + i * 2.4, cl[1]); b.poly([H[0] - 5 - i * 1.6, H[1] - 2 + i * 4, H[0] + 1 - i, H[1] + 1 + i * 4, H[0] - 5 - i, H[1] + 4 + i * 4], tone(cl[0], i & 1 ? -.6 : .8)); } b.poly([H[0] - 1, H[1] - 5, H[0] + 6, H[1], H[0] + 7, H[1] + 3, H[0] + 1, H[1] - 1], cl[1]); b.poly([H[0] - 1, H[1] - 5, H[0] + 1, H[1] - 14, H[0] + 3, H[1] - 4], id === 'tack_war_barding' ? '#c23c2c' : '#ffffff'); }
      if (id === 'tack_parade') for (let i = 0; i < 9; i++) b.line(cx - 7 + i * 1.8, y + 5, cx - 7 + i * 1.8, y + 8, i & 1 ? '#f0c25a' : '#a3202f'), b.px(cx + rx - 6 + i * .5, y - 5 + i * 1.3, '#f0c25a');
    });
    const tip = (x, yy, i) => { const h = 3.4 + 1.8 * sin(t * 9 + i * 2); g.glow(x, yy - 1, 5, '#ff8a2c', .6); g.poly([x - 1.6, yy + 1, x + sin(t * 7 + i), yy - h, x + 2, yy + 1], '#ffae3a', 0); g.px(x, yy, '#fff2b8'); };
    if (stag) { const X = H[0] - 2, Y = H[1] - 3;[[-3, -16], [-10, -12], [4, -14], [3, -16], [-6, -12], [7, -14]].forEach((q, i) => tip(X + q[0], Y + q[1], i)); for (let i = 0; i < 9; i++) { const p = fr(t * .5 + rnd(i)); g.px(X + (rnd(i + 3) - .5) * 20, Y - 10 - p * 16, '#ffa23c', 1 - p); } }
    if (id === 'tack_festival') for (let i = 0; i < 16; i++) { const on = fr(t * .9 + i * .29) > .4, col = ['#ff5a5a', '#ffd24a', '#5ae08a', '#5ab4ff'][(i + Math.floor(t * 1.4)) % 4], x = i < 9 ? cx - 11 + i * 2.8 : H[0] - 11 + (i - 9) * 1.6, yy = i < 9 ? y + 1 + sin(i / 8 * Math.PI) * 4 : H[1] + 12 - (i - 9) * 2.3; if (on) g.glow(x, yy, 3.6, col, .7); g.px(x, yy, on ? mix(col, '#ffffff', .45) : tone(col, -1)); }
  }

  /* ------------------------------------------------------------------------------------------------ things */
  const WOOD = '#85552e', DWOOD = '#5c3a24', GOLD = '#e6b040', STONE = '#8d8a96', RED = '#a82f35', IVORY = '#eee4ce';
  const flame = (g, x, y, t, s = 1) => { const h = (5 + 1.5 * sin(t * 11 + x)) * s; g.glow(x, y - 2, 11 * s, '#ff9a34', .42 + .06 * sin(t * 8 + x)); g.poly([x - 2 * s, y, x - 2.2 * s, y - 2 * s, x + sin(t * 9 + x) * s, y - h, x + 2.2 * s, y - 2 * s, x + 2 * s, y + .9], '#ff9a2c', 0); g.poly([x - 1 * s, y, x, y - h * .6, x + 1.2 * s, y + .9], '#fff0a8', 0); };
  const chair = (b, c, w = 14, back = 24) => { b.box(20 + (24 - w) / 2 - 1, 56 - back - 10, w + 2, back, WOOD); b.box(21 + (24 - w) / 2, 56 - back - 8, w - 1, back - 6, c); b.box(18 + (24 - w) / 2, 42, w + 4, 6, c); b.box(19 + (24 - w) / 2, 48, 3, 9, DWOOD); b.box(21 + (24 - w) / 2 + w - 2, 48, 3, 9, DWOOD); };
  const rug = (b, c, e, m) => { b.poly([14, 36, 50, 36, 60, 54, 4, 54], c); b.poly([17, 38, 47, 38, 55, 52, 9, 52], e, 0); b.poly([19, 39, 45, 39, 52, 51, 12, 51], c); if (m) m(b); for (let i = 0; i < 19; i++) b.rect(5 + i * 3, 55, 1, 2, e); };
  const books = (b, x, y, w, n) => { for (let i = 0; i < w; i += 3) { const h = 5 + Math.floor(rnd(i + n * 7) * 3); b.rect(x + i, y - h, 2, h, ['#a8403a', '#3f6a94', '#5a8a4a', '#c79a3c', '#7a4a8a'][Math.floor(rnd(i * 3 + n) * 5)]); } };
  const statue = (b, x, y, c, horn) => { b.box(x - 12, y - 6, 25, 6, tone(c, -.8)); b.box(x - 9, y - 9, 19, 3, c); b.poly([x - 7, y - 26, x + 7, y - 26, x + 6, y - 9, x - 6, y - 9], c); b.ell(x, y - 25, 9, 7, c); b.ell(x, y - 35, 5, 5, c); if (horn) { b.poly([x - 4, y - 37, x - 12, y - 41, x - 11, y - 46, x - 7, y - 41, x - 2, y - 40], tone(c, 1)); b.poly([x + 4, y - 37, x + 12, y - 41, x + 11, y - 46, x + 7, y - 41, x + 2, y - 40], tone(c, -.5)); b.ell(x, y - 32, 3, 2, tone(c, 1)); } else { b.poly([x - 4, y - 36, x - 12, y - 40, x - 4, y - 32], tone(c, .6)); b.poly([x + 4, y - 36, x + 12, y - 40, x + 4, y - 32], tone(c, -.6)); } b.px(x - 2, y - 36, INK); b.px(x + 2, y - 36, INK); };
  const animal = (b, c, t, cat) => { const w = sin(t * 2.6) * 3; b.poly(cat ? [22, 50, 13, 46 + w, 12, 34 + w, 15, 34 + w, 17, 44 + w, 24, 45] : [20, 42, 12, 34 + w, 14, 32 + w, 23, 38], c); b.ell(30, 45, 12, 8, c); b.box(22, 48, 4, 9, c); b.box(36, 48, 4, 9, c); b.ell(42, 34, cat ? 7 : 6.5, 6.5, c); if (cat) { b.poly([36, 31, 36, 22, 41, 28], c); b.poly([43, 28, 48, 22, 48, 31], c); b.px(39, 34, '#ffe04a'); b.px(45, 34, '#ffe04a'); b.px(42, 37, '#ff9aa8'); } else { b.poly([44, 32, 54, 35, 53, 39, 43, 39], tone(c, .6)); b.rect(53, 34, 2, 2, INK); b.poly([37, 28, 34, 40, 40, 36], tone(c, -1.4)); b.px(44, 33, INK); b.rect(37, 40, 8, 2, RED); } };
  const T = { // furniture and decoration: every piece has its own small drawing
    piece_hearth_armchair: b => { b.ell(32, 32, 13, 12, RED); b.box(19, 34, 26, 14, RED); b.box(15, 34, 7, 18, '#b8393d'); b.box(42, 34, 7, 18, '#8a262d'); b.box(22, 41, 20, 6, '#c4474a'); b.box(17, 52, 4, 4, DWOOD); b.box(43, 52, 4, 4, DWOOD); for (const i of [26, 32, 38]) b.px(i, 29, GOLD); },
    piece_hearth_rug: b => rug(b, '#a33a34', '#e8c070', q => { q.ell(32, 45, 11, 4, '#e8c070', 1); q.ell(32, 45, 8, 2.6, '#6a2030', 1); }),
    piece_hearth_mantel: (b, t, g) => { b.box(8, 12, 48, 5, WOOD); b.box(11, 17, 42, 39, STONE); for (let j = 0; j < 6; j++) for (let i = 0; i < 5; i++) b.rect(11 + i * 9 + (j & 1) * 4, 18 + j * 6, 1, 5, tone(STONE, -1.6)); b.poly([19, 56, 19, 32, 25, 26, 39, 26, 45, 32, 45, 56], '#1c1016', 0); b.box(22, 53, 20, 3, DWOOD); g.after.push(() => { flame(g, 28, 53, t, 1.5); flame(g, 36, 53, t + 1, 1.6); flame(g, 32, 53, t + 2, 2.1); }); b.box(14, 8, 3, 4, GOLD); b.ell(47, 9, 2.4, 3, '#4a7aa0'); },
    piece_hearth_kettle: (b, t, g) => { b.line(18, 56, 32, 14, DWOOD, 2); b.line(46, 56, 32, 14, DWOOD, 2); b.line(32, 14, 32, 28, STONE); b.ell(32, 36, 9, 8, '#4a4654'); b.rect(25, 28, 15, 2, '#77728a'); b.ring(32, 28, 7, 6, '#77728a', 1, .5, 1); b.poly([40, 33, 47, 29, 47, 32, 40, 38], '#4a4654'); g.after.push(() => { flame(g, 32, 56, t, 1.5); for (let i = 0; i < 4; i++) { const p = fr(t * .4 + i / 4); g.ell(48 + sin(p * 6) * 2, 28 - p * 18, 1 + p * 2, 1 + p * 2, '#e8e4f0', 1, .4 - p * .4); } }); },
    piece_hearth_footstool: b => { b.ell(32, 41, 16, 7, '#b8393d'); b.rect(16, 42, 33, 5, '#7c2028'); for (let i = 0; i < 16; i++) b.px(17 + i * 2, 47, GOLD); b.box(19, 48, 4, 8, DWOOD); b.box(42, 48, 4, 8, DWOOD); },
    piece_study_desk: b => { b.box(8, 32, 48, 5, WOOD); b.box(11, 37, 14, 19, DWOOD); b.box(39, 37, 14, 19, DWOOD); for (const x of [18, 46]) for (const y of [42, 49]) b.rect(x - 1, y, 3, 1, GOLD); b.poly([20, 29, 34, 27, 37, 32, 22, 32], IVORY); b.box(42, 27, 4, 5, '#2a3a5a'); b.line(45, 27, 49, 19, '#f0f0f0'); books(b, 11, 32, 9, 3); },
    piece_study_globe: (b, t) => { b.ell(32, 28, 13, 13, '#3f7aa4'); for (let i = 0; i < 40; i++) { const lat = (rnd(i >> 2) - .5) * 20 + (i & 3), a = fr(rnd(i >> 2) + t * .06 + (i % 4) * .02) * TAU, r = Math.sqrt(max(0, 144 - lat * lat)); if (cos(a) > 0) b.rect(32 + sin(a) * r, 28 + lat, 2, 2, '#7aa45a'); } b.ring(32, 28, 15, 15, GOLD, 1, -.3, .3); b.ring(32, 28, 16, 16, '#a87c28', 1, -.3, .3); b.box(31, 43, 3, 8, WOOD); b.box(23, 51, 19, 5, DWOOD); },
    piece_study_starchart: (b, t) => { b.box(12, 12, 40, 36, WOOD); b.rect(14, 14, 36, 32, '#1d2658'); b.ring(32, 30, 13, 13, '#5a6ac0'); b.ring(32, 30, 8, 8, '#5a6ac0'); const S = [[20, 20], [27, 24], [34, 19], [42, 25], [38, 34], [28, 38], [44, 40], [19, 34]]; S.forEach((q, i) => { if (i) b.line(...S[i - 1], ...q, '#7f8fe0', 1, .7); }); S.forEach((q, i) => { b.px(q[0], q[1], '#ffffff', .5 + .5 * sin(t * 2 + i)); b.px(q[0] + 1, q[1], '#cfe0ff', .6); }); },
    piece_study_ladder_shelf: b => { b.line(16, 56, 22, 8, WOOD, 2); b.line(48, 56, 42, 8, WOOD, 2); for (let i = 0; i < 4; i++) { const w = 20 + i * 4; b.box(32 - w / 2, 18 + i * 11, w, 2, WOOD); books(b, 34 - w / 2, 18 + i * 11, w - 7, i + 2); } b.ell(40, 14, 2.4, 3, '#5a8a4a'); },
    piece_study_bookcase: b => { b.box(12, 6, 40, 51, WOOD); for (let i = 0; i < 4; i++) { b.rect(15, 9 + i * 12, 34, 10, '#2a1a18'); books(b, 16, 19 + i * 12, 32, i + 5); } },
    piece_study_lamp: (b, t, g) => { b.box(26, 52, 13, 4, GOLD); b.box(31, 30, 3, 22, '#b88830'); b.poly([22, 30, 27, 17, 37, 17, 42, 30], '#4a9a6a'); g.after.push(() => { g.glow(32, 32, 20, '#ffd888', .4); g.rect(26, 31, 13, 1, '#fff4c8'); }); },
    piece_study_chair: b => chair(b, '#3f6a4a'),
    piece_lodge_antler_rack: b => { b.ell(32, 44, 9, 10, WOOD); b.ell(32, 44, 6, 7, DWOOD); for (const s of [-1, 1]) { b.line(32 + s * 3, 40, 32 + s * 14, 28, IVORY, 2); b.line(32 + s * 14, 28, 32 + s * 17, 12, IVORY, 2); b.line(32 + s * 12, 30, 32 + s * 24, 24, IVORY, 2); b.line(32 + s * 15, 22, 32 + s * 8, 14, IVORY, 2); b.line(32 + s * 16, 18, 32 + s * 23, 12, IVORY); } },
    piece_lodge_pelt_rug: b => { b.poly([22, 34, 42, 34, 46, 38, 58, 34, 60, 40, 48, 46, 58, 54, 52, 57, 42, 52, 22, 52, 12, 57, 6, 54, 16, 46, 4, 40, 6, 34, 18, 38], '#8a6644'); b.ell(32, 43, 12, 6, '#a8815a'); b.ell(32, 31, 5, 4, '#8a6644'); b.px(30, 30, INK); b.px(34, 30, INK); },
    piece_lodge_weapon_wall: b => { b.box(10, 10, 44, 42, DWOOD); b.box(13, 13, 38, 36, WOOD); b.line(19, 45, 44, 17, '#dfe6ee', 2); b.line(45, 45, 20, 17, '#aeb8c6', 2); b.line(17, 41, 23, 47, GOLD, 2); b.line(47, 41, 41, 47, GOLD, 2); b.ell(32, 31, 8, 8, RED); b.ring(32, 31, 8, 8, GOLD); b.ell(32, 31, 2.4, 2.4, GOLD); },
    piece_lodge_long_table: b => { b.poly([10, 30, 54, 30, 60, 38, 4, 38], '#a26a3a'); b.box(4, 38, 56, 4, WOOD); b.box(8, 42, 5, 14, DWOOD); b.box(51, 42, 5, 14, DWOOD); b.ell(22, 32, 4, 2, '#d8d0c0'); b.box(38, 26, 5, 7, GOLD); b.ell(30, 33, 3, 2, '#c8843c'); },
    piece_lodge_bench: b => { b.poly([10, 38, 54, 38, 58, 43, 6, 43], '#a26a3a'); b.box(6, 43, 52, 3, WOOD); b.box(12, 46, 5, 10, DWOOD); b.box(47, 46, 5, 10, DWOOD); },
    piece_lodge_hearth: (b, t, g) => { b.poly([20, 6, 44, 6, 50, 26, 14, 26], STONE); b.box(8, 26, 48, 30, STONE); for (let i = 0; i < 14; i++) b.ell(12 + rnd(i) * 40, 10 + i * 3.4, 3, 2, tone(STONE, rnd(i + 4) * 2 - 1)); b.poly([16, 56, 16, 40, 24, 33, 40, 33, 48, 40, 48, 56], '#1c1016', 0); b.line(20, 55, 44, 51, DWOOD, 3); b.line(20, 51, 44, 55, WOOD, 3); g.after.push(() => { for (const i of [24, 32, 40]) flame(g, i, 52, t + i, 2); }); },
    piece_lodge_lantern: (b, t, g) => { b.ring(32, 20, 7, 8, STONE, 1, .5, 1); b.poly([23, 24, 32, 17, 41, 24], '#4a4654'); b.box(24, 24, 17, 24, '#ffcf6a'); for (const x of [24, 32, 40]) b.rect(x, 24, 1, 24, '#4a4654'); b.box(22, 48, 21, 4, '#4a4654'); g.after.push(() => { g.glow(32, 37, 26, '#ffb23c', .4); flame(g, 32, 46, t, 1.6); }); },
    piece_lodge_stool: b => { b.ell(32, 38, 13, 4, '#a26a3a'); b.rect(19, 39, 27, 3, WOOD); b.line(22, 42, 18, 56, DWOOD, 3); b.line(42, 42, 46, 56, DWOOD, 3); b.line(32, 42, 32, 57, WOOD, 3); },
    piece_regent_throne: b => { b.poly([18, 16, 32, 5, 46, 16, 46, 44, 18, 44], GOLD); b.poly([22, 18, 32, 11, 42, 18, 42, 42, 22, 42], RED); b.box(14, 34, 7, 20, GOLD); b.box(43, 34, 7, 20, '#b8882c'); b.box(20, 42, 24, 7, '#c4363c'); b.box(17, 49, 30, 7, GOLD); b.ell(32, 8, 2, 2, '#5ac8ff'); for (const i of [27, 32, 37]) b.px(i, 26, GOLD); },
    piece_regent_banner: (b, t) => { b.box(14, 8, 36, 3, GOLD); for (let x = 0; x < 28; x++) { const w = sin(t * 2.4 + x * .28) * 1.4, l = 36 - abs(x - 14) * -.45; for (let y = 0; y < l; y++) b.px(18 + x, 11 + y + w * y / 40, x < 2 || x > 25 || y > l - 3 ? GOLD : tone(RED, cos(t * 2.4 + x * .28) * .9)); } b.poly([26, 34, 28, 20, 32, 14, 36, 20, 38, 34], GOLD, 0); },
    piece_regent_runner: b => { b.poly([24, 8, 40, 8, 54, 57, 10, 57], RED); b.line(25, 9, 13, 56, GOLD, 2); b.line(39, 9, 51, 56, GOLD, 2); for (let i = 0; i < 4; i++) b.ell(32, 16 + i * 11, 2 + i * .8, 1.5 + i * .5, GOLD, 1); },
    piece_regent_candelabrum: (b, t, g) => { b.box(31, 22, 3, 30, GOLD); b.ell(32, 53, 9, 3, GOLD); b.ring(32, 24, 14, 9, GOLD, 1, 0, .5); b.ring(32, 24, 7, 5, GOLD, 1, 0, .5); for (const x of [18, 25, 32, 39, 46]) b.box(x - 1, 17, 3, 8, IVORY); g.after.push(() => [18, 25, 32, 39, 46].forEach(x => flame(g, x, 16, t + x, .8))); },
    piece_regent_chest: b => { b.ell(32, 34, 20, 9, '#8a3438'); b.box(12, 34, 41, 20, '#7a2a30'); for (const x of [15, 31, 47]) b.box(x, 26, 3, 28, GOLD); b.rect(12, 35, 41, 2, GOLD); b.box(29, 34, 7, 7, '#ffd87a'); b.px(32, 38, INK); },
    piece_regent_vase: b => { b.ell(32, 40, 10, 12, '#e8e2f0'); b.box(27, 20, 11, 10, '#e8e2f0'); b.ell(32, 19, 8, 2.4, '#ffffff'); b.box(26, 50, 13, 5, GOLD); b.rect(24, 34, 17, 2, '#3a62b0'); b.ring(32, 41, 5, 5, '#3a62b0'); for (let i = 0; i < 5; i++) { b.line(32, 18, 24 + i * 4, 9 + abs(i - 2), '#5a8a4a'); b.ell(24 + i * 4, 8 + abs(i - 2), 2, 2, '#e86a8a'); } },
    piece_garden_fountain: (b, t, g) => { b.ell(32, 48, 26, 8, STONE); b.ell(32, 46, 22, 5, '#4aa0d0', 1); b.box(29, 26, 7, 20, STONE); b.ell(32, 27, 12, 4, STONE); b.ell(32, 26, 9, 2, '#6ac0ea', 1); b.box(31, 15, 3, 11, STONE); g.after.push(() => { for (let i = 0; i < 40; i++) { const p = fr(t * .8 + rnd(i)), s = i & 1 ? 1 : -1, w = 5 + rnd(i + 2) * 14; g.px(32 + s * w * p, 14 - sin(p * 2.4) * 6 + p * p * 30, '#cdf0ff', .9 - p * .5); } g.ring(32, 46, 6 + fr(t) * 14, 2 + fr(t) * 3, '#dff6ff', 1 - fr(t)); }); },
    piece_garden_tree: (b, t, g) => { b.poly([28, 56, 30, 34, 22, 26, 25, 24, 32, 31, 40, 22, 43, 24, 35, 36, 37, 56], '#c9bfd0'); for (let i = 0; i < 26; i++) { const a = i * 2.4, r = Math.sqrt(i / 26); b.ell(32 + cos(a) * r * 20, 20 + sin(a) * r * 13, 4.4, 3.6, tone(['#f2dcf0', '#ffc8e0', '#ffffff'][i % 3], sin(a) > .3 ? -1 : 0)); } g.after.push(() => { for (let i = 0; i < 7; i++) { const p = fr(t * .16 + rnd(i)); g.rect(14 + rnd(i + 4) * 36 + sin(p * 9) * 3, 26 + p * 30, 2, 1, '#ffd4e6', 1 - p * p); } }); },
    piece_garden_lantern_post: (b, t, g) => { b.box(31, 20, 3, 34, '#3a3a4c'); b.box(26, 54, 13, 3, '#3a3a4c'); b.box(27, 9, 11, 13, '#ffd884'); b.poly([25, 9, 32, 3, 40, 9], '#3a3a4c'); b.rect(32, 9, 1, 13, '#3a3a4c'); g.after.push(() => { g.glow(32, 15, 24, '#ffc860', .5 + .04 * sin(t * 6)); }); },
    piece_garden_bench: b => { b.box(10, 26, 44, 4, '#bcd0e4'); for (let i = 0; i < 7; i++) b.box(12 + i * 6, 30, 3, 10, '#9ab4d0'); b.box(8, 40, 48, 5, '#d4e4f4'); b.box(12, 45, 5, 11, '#8aa4c0'); b.box(47, 45, 5, 11, '#8aa4c0'); },
    piece_garden_flower_bed: (b, t, g) => { b.poly([8, 42, 56, 42, 60, 54, 4, 54], '#5a3c2c'); b.box(4, 52, 57, 5, STONE); for (let i = 0; i < 13; i++) { const x = 9 + i * 3.8, h = 10 + rnd(i) * 9, s = sin(t * 1.6 + i) * 1; b.line(x, 50, x + s, 50 - h, '#4a8a5a'); b.ell(x + s, 49 - h, 2.4, 2, i & 1 ? '#dfe8ff' : '#a8c0ff'); b.px(x + s, 49 - h, '#ffe9a0'); } g.after.push(() => g.glow(32, 36, 26, '#a8c4ff', .22)); },
    piece_music_piano: (b, t, g) => { b.poly([10, 22, 50, 14, 54, 30, 10, 32], '#3a2030'); b.box(8, 32, 48, 10, '#2c1826'); b.rect(10, 34, 44, 5, '#f8f4ea'); for (let i = 0; i < 14; i++) if (i % 7 !== 2 && i % 7 !== 6) b.rect(12 + i * 3, 34, 2, 3, INK); b.box(11, 42, 4, 14, '#2c1826'); b.box(49, 42, 4, 14, '#2c1826'); b.box(26, 20, 13, 10, IVORY); notes(g, t); },
    piece_music_harp: (b, t, g) => { b.poly([14, 56, 20, 50, 44, 54, 44, 57, 14, 57], GOLD); b.line(18, 52, 20, 12, GOLD, 3); b.line(42, 53, 48, 22, GOLD, 3); for (let i = 0; i < 28; i++) b.rect(20 + i, 11 + sin(i / 28 * 5) * 4 + i * .4, 2, 3, tone(GOLD, 1)); for (let i = 0; i < 8; i++) b.line(23 + i * 3, 16 + i, 22 + i * 2.6, 51, '#fff6d8', 1, .5 + .5 * abs(sin(t * 3 + i))); notes(g, t); },
    piece_music_box: (b, t, g) => { b.box(14, 36, 37, 19, '#7a3a5a'); b.rect(14, 44, 37, 2, GOLD); b.poly([14, 36, 18, 20, 48, 20, 51, 36], '#9a4a70'); b.poly([18, 34, 21, 23, 45, 23, 47, 34], '#e8c0d8', 0); const w = sin(t * 2) * 3; b.ell(32 + w * .2, 28, 2, 2.4, '#ffffff'); b.poly([32, 29, 36 + w, 35, 28 + w, 35], '#ffd4ea'); b.line(51, 46, 56, 46, GOLD); b.line(56, 46, 56, 42 + w, GOLD); notes(g, t); },
    piece_music_stand: b => { b.line(32, 34, 32, 50, '#4a4654', 2); b.line(32, 48, 22, 57, '#4a4654', 2); b.line(32, 48, 42, 57, '#4a4654', 2); b.poly([14, 14, 50, 14, 46, 36, 18, 36], WOOD); b.poly([18, 16, 31, 17, 31, 33, 20, 33], IVORY, 0); b.poly([33, 17, 46, 16, 44, 33, 33, 33], '#fff8e8', 0); for (let i = 0; i < 4; i++) { b.line(20, 20 + i * 4, 30, 20 + i * 4, '#9a8a78'); b.line(34, 20 + i * 4, 44, 20 + i * 4, '#9a8a78'); b.rect(22 + i * 2, 19 + i * 4, 2, 2, INK); b.rect(42 - i * 2, 19 + i * 4, 2, 2, INK); } },
    piece_music_chair: b => chair(b, '#6a2a5a', 16, 26),
    piece_music_rug: b => rug(b, '#3a2a5e', '#d8b050', q => { q.ell(28, 48, 3, 2, '#d8b050', 1); q.line(31, 48, 31, 41, '#d8b050'); q.line(31, 41, 38, 42, '#d8b050'); q.line(38, 42, 38, 47, '#d8b050'); q.ell(36, 47, 3, 2, '#d8b050', 1); }),
    piece_music_cabinet: b => { b.box(14, 12, 36, 42, '#6a3a2a'); b.box(12, 9, 40, 4, WOOD); for (let i = 0; i < 5; i++) { b.box(17, 15 + i * 7, 30, 6, '#8a5038'); b.rect(29, 17 + i * 7, 6, 1, GOLD); } b.poly([26, 9, 28, 4, 40, 3, 40, 9], IVORY); b.box(16, 54, 4, 3, DWOOD); b.box(44, 54, 4, 3, DWOOD); },
    trophy_stand: (b, t, g) => { b.box(18, 42, 28, 14, WOOD); b.box(15, 39, 34, 4, DWOOD); b.rect(26, 47, 13, 4, GOLD); b.poly([22, 14, 42, 14, 39, 28, 34, 32, 30, 32, 25, 28], GOLD); b.ring(21, 19, 4, 5, GOLD); b.ring(43, 19, 4, 5, GOLD); b.box(30, 32, 5, 5, GOLD); b.box(26, 36, 13, 3, GOLD); g.after.push(() => { const p = fr(t * .5); if (p < .4) flake(g, 27 + p * 30, 17, sin(p / .4 * 3.14), 1); }); },
    room_style: b => { b.rect(8, 8, 16, 28, '#7a3a44'); for (let i = 0; i < 12; i++) b.px(10 + i % 4 * 4, 11 + (i >> 2) * 8, GOLD); b.rect(24, 8, 16, 28, '#8a8896'); for (let i = 0; i < 6; i++) { b.rect(24, 13 + i * 5, 16, 1, '#5c5a68'); b.rect(28 + (i & 1) * 6, 9 + i * 5, 1, 4, '#5c5a68'); } b.rect(40, 8, 16, 28, '#6a4a30'); for (let i = 0; i < 4; i++) b.rect(43 + i * 4, 8, 1, 28, '#3f2a1c'); b.poly([8, 36, 24, 36, 21, 56, 2, 56], '#a87848'); b.poly([24, 36, 40, 36, 43, 56, 21, 56], '#c8c0b0'); b.poly([40, 36, 56, 36, 62, 56, 43, 56], '#5a3a5a'); for (let i = 0; i < 3; i++) { b.line(6, 41 + i * 5, 23, 41 + i * 5, '#7a5230'); b.line(23, 41 + i * 5, 42, 41 + i * 5, '#968e80'); } },
    aquarium: (b, t, g) => { b.box(8, 48, 49, 8, DWOOD); b.rect(8, 16, 48, 32, '#2f7ab0'); b.rect(8, 16, 48, 3, '#8fd8f4'); b.rect(8, 43, 48, 5, '#d8b878'); for (let i = 0; i < 6; i++) for (let j = 0; j < 14; j++) b.px(12 + i * 8 + sin(t * 2 + j * .5 + i) * 1.4, 43 - j, i & 1 ? '#3fa05a' : '#5ac07a'); for (let i = 0; i < 4; i++) { const p = fr(t * (.07 + i * .02) + i * .3), x = i & 1 ? 12 + p * 40 : 52 - p * 40, s = i & 1 ? 1 : -1, y = 23 + i * 5, c = ['#ff9a3c', '#ffe04a', '#ff6a8a', '#d8f0ff'][i]; b.ell(x, y, 3, 1.8, c); b.poly([x - s * 3, y, x - s * 6, y - 2, x - s * 6, y + 2], c); b.px(x + s * 2, y, INK); } for (let i = 0; i < 6; i++) b.px(44 + sin(i + t * 3), 42 - fr(t * .4 + i / 6) * 24, '#e8faff'); g.after.push(() => { g.line(14, 20, 20, 42, '#ffffff', 1, .3); g.glow(32, 30, 28, '#6ac8ff', .16); }); },
    fish_plaque: b => { b.ell(32, 33, 24, 15, WOOD); b.ell(32, 33, 21, 12, DWOOD); b.ell(30, 32, 14, 6, '#7aa8b8'); b.poly([42, 32, 53, 25, 51, 32, 53, 40], '#5a8a9c'); b.poly([26, 27, 34, 21, 37, 27], '#5a8a9c'); b.px(20, 31, INK); for (let i = 0; i < 5; i++) b.ring(26 + i * 3, 32, 1, 3, '#cfe8ee', .7, -.2, .2); b.rect(27, 44, 11, 3, GOLD); },
    pet_cat: (b, t) => animal(b, '#d88a3c', t, 1), pet_hound: (b, t) => animal(b, '#8a6848', t, 0),
    pet_owl: (b, t) => { const bl = fr(t * .3) < .05; b.box(12, 52, 41, 4, WOOD); b.ell(32, 38, 12, 15, '#9a7450'); b.ell(32, 42, 8, 10, '#e8d4b0'); for (let i = 0; i < 12; i++) b.px(26 + i % 4 * 4, 38 + (i >> 2) * 4, '#9a7450'); b.ell(32, 24, 11, 9, '#9a7450'); b.poly([22, 20, 21, 11, 28, 17], '#7a5638'); b.poly([36, 17, 43, 11, 42, 20], '#7a5638'); for (const s of [-1, 1]) { b.ell(32 + s * 5, 24, 4.4, 4.4, '#f8ecd0'); if (!bl) { b.ell(32 + s * 5, 24, 2.6, 2.6, '#ffb52c', 1); b.rect(31 + s * 5, 23, 2, 2, INK); } } b.poly([30, 26, 34, 26, 32, 31], '#e8a03c'); b.poly([20, 32, 24, 30, 24, 50, 19, 44], '#7a5638'); b.poly([40, 30, 44, 32, 45, 44, 40, 50], '#5c3e28'); },
    telescope: (b, t) => { b.line(32, 34, 20, 57, WOOD, 2); b.line(32, 34, 44, 57, WOOD, 2); b.line(32, 34, 33, 57, DWOOD, 2); b.poly([12, 34, 15, 40, 50, 20, 46, 11], GOLD); b.poly([44, 11, 52, 8, 57, 17, 49, 21], '#b8882c'); b.poly([10, 35, 14, 34, 16, 39, 12, 41], DWOOD); b.px(54, 12, '#e8faff', .6 + .4 * sin(t * 3)); },
    goblin_statue: b => statue(b, 32, 56, '#8fa08a'), minotaur_statue: b => statue(b, 32, 56, '#a89c94', 1),
    fa_flag: (b, t) => { b.poly([14, 57, 24, 46, 32, 50, 42, 44, 52, 57], '#dfe8f0'); b.poly([18, 57, 25, 50, 33, 57], '#9ab0c4'); b.box(27, 6, 2, 44, WOOD); b.px(27, 5, GOLD); for (let x = 0; x < 26; x++) for (let y = 0; y < 17 - x * .18; y++) { const w = sin(t * 5 - x * .32) * (x * .09); b.px(29 + x, 8 + y + w, y > 6 && y < 10 ? '#fff2d0' : tone('#d8602c', cos(t * 5 - x * .32) * 1.3)); } },
  };
  function notes(g, t) { g.after.push(() => { for (let i = 0; i < 4; i++) { const p = fr(t * .3 + i / 4), x = 16 + i * 9 + sin(p * 6 + i) * 3, y = 20 - p * 16, a = sin(p * Math.PI), c = i & 1 ? '#ffe08a' : '#bfe4ff'; g.ell(x, y, 1.4, 1, c, 1, a); g.line(x + 1, y, x + 1, y - 5, c, 1, a); g.px(x + 2, y - 5, c, a); g.px(x + 3, y - 4, c, a); } }); }

  function house(g, id, t) {
    const grand = /grand/.test(id), man = /manor/.test(id), town = /town/.test(id), h = [...id].reduce((a, c) => a * 31 + c.charCodeAt(0) >>> 0, 7), roof = ['#8a3c34', '#3f5a7c', '#5a4a7a', '#4a6a4a', '#94602c'][h % 5], wall = ['#d8c4a0', '#cbbfae', '#e2d4b8'][h % 3], st = man ? 3 : grand ? 3 : town ? 2 : 1, w = man ? 34 : grand ? 32 : town ? 26 : 30;
    g.glow(32, 44, 34, '#ffb648', .3);
    g.layer(b => {
      b.ell(32, 56, 30, 4, '#3f5a3a'); const H = 13 * st, x = 32 - w / 2, y = 56 - H; const win = (X, Y) => { b.rect(X, Y, 4, 5, '#4a2c1c'); b.rect(X + 1, Y + 1, 2, 3, fr(rnd(X + Y * 3) + t * .05) > .12 ? '#ffd67a' : '#8a6a4a'); };
      if (man) for (const s of [-1, 1]) { b.box(32 + s * 21 - 5, 20, 11, 36, tone(wall, s < 0 ? .4 : -.6)); b.poly([32 + s * 21 - 7, 20, 32 + s * 21, 5, 32 + s * 21 + 7, 20], roof); win(32 + s * 21 - 2, 26); win(32 + s * 21 - 2, 38); }
      b.box(x, y, w, H, wall); for (let i = 1; i < st; i++) b.rect(x, y + i * 13, w, 1, '#7a5634'); if (!man) for (const i of [x, x + w - 2]) b.rect(i, y, 2, H, '#7a5634');
      b.poly([x - 4, y, x + (town ? w / 2 : 7), y - (town ? 15 : 11), x + (town ? w / 2 : w - 7), y - (town ? 15 : 11), x + w + 4, y], roof); for (let i = 0; i < 4; i++) b.line(x - 2 + i * 2, y - 2 - i * 2.4, x + w + 2 - i * 2, y - 2 - i * 2.4, tone(roof, -1.4));
      b.box(x + w - 8, y - 15, 4, 9, STONE); for (let f = 0; f < st; f++) for (let i = 0; i < (w > 28 ? 4 : 3); i++) { const X = x + 3 + i * (w - 8) / (w > 28 ? 3 : 2); if (f === st - 1 && abs(X + 2 - 32) < 5) continue; win(X, y + 4 + f * 13); }
      b.box(29, 47, 7, 9, '#6a3a22'); b.px(34, 52, GOLD); if (man) { b.box(31, y - 22, 1, 12, DWOOD); for (let i = 0; i < 9; i++) b.rect(32 + i, y - 22 + sin(t * 5 - i * .6), 1, 5, GOLD); }
      if (!town && !man) for (let i = 0; i < 6; i++) b.ell([5, 9, 54, 58, 13, 50][i], [53, 55, 54, 52, 56, 56][i], 3, 3, i & 1 ? '#5a8a4a' : '#d8708a');
    });
    for (let i = 0; i < 4; i++) { const p = fr(t * .18 + i / 4); g.ell(32 + w / 2 - 6 + p * 6 + sin(p * 6), 56 - 13 * st - 16 - p * 12, 1 + p * 2.4, 1 + p * 2, '#cfc8d8', 1, .45 - p * .45); }
  }
  const NAMES = { amber: '#ffb63c', rose: '#ff8fa8', sage: '#a8c890', sky: '#86c8ff', lilac: '#c8a4ff', pearl: '#f4eee2', copper: '#e08a58', mint: '#8ff0c4' };
  const emblem = (b, k, x, y, t) => {
    if (k === 'lantern') { b.ring(x, y - 9, 5, 5, GOLD, 1, .5, 1); b.box(x - 6, y - 8, 13, 17, '#ffcf6a'); b.rect(x, y - 8, 1, 17, '#7a5020'); b.box(x - 8, y + 9, 17, 3, '#7a5020'); b.box(x - 8, y - 10, 17, 3, '#7a5020'); }
    else if (k === 'sword') { b.poly([x - 2, y + 4, x - 2, y - 13, x + .5, y - 17, x + 3, y - 13, x + 3, y + 4], '#dfe8f2'); b.box(x - 7, y + 4, 15, 3, GOLD); b.box(x - 1, y + 7, 3, 7, DWOOD); b.ell(x, y + 15, 2, 2, GOLD); }
    else if (k === 'tower') { b.poly([x - 8, y + 14, x - 5, y - 8, x + 6, y - 8, x + 9, y + 14], '#b8aecb'); b.box(x - 8, y - 12, 17, 4, '#d6cde4'); for (const i of [-8, -2, 4]) b.box(x + i, y - 16, 5, 4, '#d6cde4'); for (const i of [-4, 3]) b.rect(x - 1, y + i, 3, 4, '#ffcf6a'); b.box(x - 2, y + 9, 5, 5, DWOOD); }
    else { const p = []; for (let i = 0; i < 10; i++) { const r = i & 1 ? 6 : 15; p.push(x + sin(i * Math.PI / 5) * r, y - cos(i * Math.PI / 5) * r); } b.poly(p, '#ffd35a'); b.ell(x - 2, y - 2, 2, 2, '#fff6cc', 1, .5 + .5 * sin(t * 3)); }
  };
  const plate = (b, c, e) => { b.box(6, 24, 52, 17, e); b.rect(8, 26, 48, 13, '#1e1722'); b.text('CLIMBER', 18, 30, c); };
  const scroll = (b, c = IVORY) => { b.box(16, 14, 32, 38, c); b.ell(32, 14, 18, 3, tone(c, .5)); b.ell(32, 52, 18, 3, tone(c, -.6)); };
  const mote = (g, t, c) => { for (let i = 0; i < 9; i++) { const p = fr(t * .25 + rnd(i)); g.px(8 + rnd(i + 5) * 48, 54 - p * 46, c, sin(p * Math.PI) * .9); } };

  function identity(g, id, t) {
    const [a, k] = id.split('_');
    if (a === 'namecolour') { const c = NAMES[k] || IVORY; g.glow(32, 32, 30, c, .28); g.layer(b => { b.box(3, 21, 58, 22, WOOD); b.rect(5, 23, 54, 18, '#1b1420'); b.text('CLIMB', 13, 27, c, 2); }); const p = fr(t * .35) * 1.6; for (let y = 27; y < 37; y++) g.px(13 + p * 40 - (y - 27) * .5, y, '#ffffff', p < 1 ? .55 : 0); mote(g, t, c); }
    else if (a === 'frame') { const c = { gilt: GOLD, silver: '#c8d2de', ivy: '#5a9a54' }[k]; g.layer(b => { plate(b, IVORY, c); for (const x of [6, 57]) for (const y of [24, 40]) b.ell(x, y, 3, 3, c); if (k === 'ivy') for (let i = 0; i < 16; i++) b.ell(6 + i * 3.4, (i & 1 ? 23 : 41) + sin(i + t) * .8, 2.2, 1.7, i % 3 ? '#6ab45e' : '#3f7a44'); else for (let i = 0; i < 9; i++) b.px(12 + i * 5, 24, '#ffffff', .5 + .5 * sin(t * 3 - i)); b.ell(32, 23, 4, 3, c); b.px(32, 23, k === 'silver' ? '#6ab8ff' : '#ff6a5a'); }); }
    else if (a === 'emblem') { g.glow(32, 32, 28, '#ffcf6a', .2); g.layer(b => { b.ell(32, 32, 25, 25, '#4a3524'); b.ell(32, 32, 22, 22, '#2a1f30'); b.ring(32, 32, 24, 24, GOLD); emblem(b, k, 32, 32, t); }); mote(g, t, '#ffe08a'); }
    else { const P = { dawn: ['#ffb47a', '#f7d9a4', '#7a4a6a'], dusk: ['#3a2a6a', '#8a4a8a', '#1c1640'], parchment: ['#e6d3a4', '#cbb07a', '#7a5a34'] }[k] || ['#445', '#667', '#223']; g.layer(b => { b.box(6, 10, 52, 44, P[2]); for (let y = 0; y < 36; y++) b.rect(8, 16 + y, 48, 1, mix(P[0], P[1], Math.round(y / 36 * 6) / 6)); b.rect(8, 12, 48, 4, P[2]); for (const i of [0, 1, 2]) b.rect(10 + i * 4, 13, 2, 2, ['#ff8a6a', '#ffd06a', '#9ad08a'][i]); if (k === 'dawn') { b.ell(44, 40, 8, 8, '#fff0b8', 1); b.poly([8, 52, 8, 44, 20, 36, 32, 45, 46, 39, 56, 46, 56, 52], '#a8607a', 0); } if (k === 'dusk') { b.ell(46, 24, 5, 5, '#f4ecff', 1); b.ell(44, 23, 4, 4, P[0], 1); for (let i = 0; i < 9; i++) b.px(10 + rnd(i) * 44, 18 + rnd(i + 3) * 18, '#ffffff', .4 + .6 * abs(sin(t + i))); b.poly([8, 52, 8, 46, 22, 40, 36, 47, 56, 42, 56, 52], '#1c1640', 0); } b.rect(11, 20, 13, 16, P[2]); b.ell(17, 25, 3, 3, '#e0a878'); b.poly([13, 35, 15, 29, 20, 29, 22, 35], '#a83a3a'); for (let i = 0; i < 4; i++) b.rect(28, 21 + i * 4, 20 - i * 3, 2, P[2]); }); }
  }
  const SERV = {
    service_name_change: b => { scroll(b); b.line(21, 23, 40, 23, '#8a7458'); b.line(21, 23, 40, 23, '#b03a3a'); b.text('NEW', 21, 28, '#3a2a5a', 2); b.poly([38, 50, 54, 14, 58, 18, 42, 50, 37, 53], '#f4f0ff'); b.line(38, 52, 54, 18, '#8a86a0'); },
    service_house_move: b => { b.box(8, 34, 36, 12, WOOD); b.line(44, 42, 60, 38, DWOOD, 2); for (const x of [16, 36]) { b.ell(x, 50, 7, 7, DWOOD); b.ell(x, 50, 4.6, 4.6, '#c89a5c'); b.line(x - 5, 50, x + 5, 50, DWOOD); b.line(x, 45, x, 55, DWOOD); } b.box(10, 22, 11, 12, RED); b.box(23, 26, 9, 8, GOLD); b.box(34, 18, 5, 16, '#4a7a5a'); b.ell(36, 15, 5, 5, '#5a9a54'); b.box(24, 17, 7, 9, '#6a86a8'); },
    service_guild_name: b => { b.box(12, 8, 3, 48, DWOOD); b.box(12, 11, 42, 3, DWOOD); b.line(22, 14, 22, 19, STONE); b.line(46, 14, 46, 19, STONE); b.box(17, 19, 35, 23, WOOD); b.text('GUILD', 25, 28, '#ffe08a'); b.rect(20, 22, 29, 1, GOLD); b.rect(20, 38, 29, 1, GOLD); },
    service_depot_chest: b => { for (const [x, y, c] of [[8, 34, '#8a5a30'], [32, 34, '#7a4c28'], [20, 14, '#a8743c']]) { b.box(x, y + 6, 25, 15, c); b.ell(x + 12, y + 6, 12, 5, tone(c, .5)); b.rect(x, y + 7, 25, 1, GOLD); b.box(x + 10, y + 6, 5, 5, GOLD); } },
    service_character_slot: b => { for (const [x, c] of [[16, '#5b5870'], [48, '#5b5870'], [32, '#e6b040']]) { b.ell(x, 26, 6, 7, c); b.poly([x - 10, 54, x - 9, 40, x - 4, 34, x + 4, 34, x + 9, 40, x + 10, 54], c); } b.rect(30, 40, 5, 11, '#3a2410'); b.rect(27, 43, 11, 5, '#3a2410'); },
    starter_set: b => { b.poly([14, 16, 32, 11, 50, 16, 48, 38, 32, 54, 16, 38], '#7a86a0'); b.poly([18, 19, 32, 15, 46, 19, 44, 36, 32, 48, 20, 36], '#4a6a9a'); b.poly([30, 17, 34, 17, 34, 46, 32, 48, 30, 46], GOLD, 0); b.line(12, 52, 52, 10, '#e6eef6', 3); b.line(12, 44, 21, 53, GOLD, 3); b.line(9, 55, 14, 50, DWOOD, 3); },
    mastery_respec: b => { scroll(b, '#e6d6b0'); b.ring(32, 32, 10, 10, '#7a3ab0'); b.ring(32, 32, 9, 9, '#a86ae0'); b.poly([38, 20, 47, 24, 38, 29], '#7a3ab0', 0); b.poly([26, 36, 17, 41, 26, 45], '#7a3ab0', 0); b.ell(32, 32, 3, 3, GOLD); },
    memorial_epitaph: b => { b.poly([14, 56, 14, 22, 22, 12, 42, 12, 50, 22, 50, 56], STONE); for (let i = 0; i < 5; i++) b.line(21, 24 + i * 5, 43 - (i === 4 ? 10 : i % 2 * 3), 24 + i * 5, '#fff0c0'); b.line(44, 50, 56, 32, '#cfd8e0', 2); b.line(52, 38, 57, 30, WOOD, 3); },
  };
  const grave = (b, c, gilt) => { b.ell(32, 56, 25, 4, '#3f5a3a'); b.poly([16, 56, 16, 24, 23, 12, 41, 12, 48, 24, 48, 56], c); b.poly([20, 52, 20, 26, 25, 17, 39, 17, 44, 26, 44, 52], tone(c, -.7)); const l = gilt ? '#ffd35a' : tone(c, 2.6); b.text('REST', 24, 28, l); for (let i = 0; i < 3; i++) b.line(24, 38 + i * 4, 40, 38 + i * 4, l, 1, .7); b.box(12, 53, 41, 4, tone(c, -.4)); };
  const banner = (b, t, c, e, k) => { b.box(12, 6, 41, 3, GOLD); for (let x = 0; x < 34; x++) { const l = 34 + (x < 17 ? x : 33 - x) * .6, w = sin(t * 2.4 + x * .26); for (let y = 0; y < l; y++) b.px(15 + x, 9 + y + w * y / 40, x < 2 || x > 31 || y > l - 3 ? e : tone(c, cos(t * 2.4 + x * .26) * .8)); } emblem(b, k, 32, 27, t); };

  /* room sets: a small lit room holding the set's own pieces */
  const ROOM = {
    set_hearthside: ['#6a3a34', '#8a5a38', [['piece_hearth_rug', 16, 30], ['piece_hearth_mantel', 16, -6], ['piece_hearth_armchair', -8, 14], ['piece_hearth_armchair', 42, 14], ['piece_hearth_kettle', 58, 2, .7], ['piece_hearth_footstool', 20, 30, .7]]],
    set_scholars_study: ['#34465a', '#6a4a34', [['piece_study_bookcase', -8, -4], ['piece_study_bookcase', 54, -4], ['piece_study_starchart', 22, -8, .8], ['piece_study_ladder_shelf', 24, 8, .5], ['piece_study_desk', 6, 24], ['piece_study_lamp', 58, 30, .7], ['piece_study_globe', -4, 32, .7], ['piece_study_chair', 40, 26, .9]]],
    set_hunters_lodge: ['#5a4430', '#7a5434', [['piece_lodge_hearth', 14, -8], ['piece_lodge_weapon_wall', -6, -10, .8], ['piece_lodge_antler_rack', 58, -10, .75], ['piece_lodge_pelt_rug', -8, 24], ['piece_lodge_long_table', 16, 18], ['piece_lodge_bench', 24, 34, .8], ['piece_lodge_lantern', 64, 12, .5], ['piece_lodge_stool', 2, 38, .5]]],
    set_regents_hall: ['#4a3458', '#8a8292', [['piece_regent_banner', -8, -12, .8], ['piece_regent_banner', 60, -12, .8], ['piece_regent_runner', 16, 26], ['piece_regent_throne', 16, -4], ['piece_regent_candelabrum', 0, 12, .8], ['piece_regent_candelabrum', 44, 12, .8], ['piece_regent_chest', 58, 34, .6], ['piece_regent_vase', -2, 36, .6]]],
    set_moon_garden: ['#1f2c58', '#35563f', [['piece_garden_tree', -12, -6], ['piece_garden_tree', 48, -8], ['piece_garden_fountain', 16, 6], ['piece_garden_lantern_post', -2, 14, .8], ['piece_garden_lantern_post', 50, 14, .8], ['piece_garden_flower_bed', -8, 34, .7], ['piece_garden_bench', 52, 34, .6]]],
    set_music_room: ['#52325a', '#7a5040', [['piece_music_cabinet', 60, -8, .9], ['piece_music_box', -4, -6, .6], ['piece_music_rug', 14, 28], ['piece_music_piano', 6, 2], ['piece_music_harp', 48, 14, .9], ['piece_music_stand', 32, 26, .7], ['piece_music_chair', -6, 26, .8]]],
  };
  function room(g, id, t) { // 128 wide, 74 high
    const R = ROOM[id]; if (!R) return parcel(g, t); const out = id === 'set_moon_garden', W = g.w, H = g.h;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const wall = y < 38, k = Math.round((1 - min(1, Math.hypot((x - W / 2) / W * 1.7, (y - 34) / H * 1.5))) * 5) / 5; g.px(x, y, tone(wall ? R[0] : R[1], k * 2 - 1.8 - (wall ? 0 : (out ? (rnd(x * 3 + y * 7) > .8 ? .5 : 0) : (y - 38) % 7 === 0 || (x + (((y - 38) / 7 | 0) & 1) * 9) % 18 === 0 ? .9 : 0)))); }
    if (out) { for (let i = 0; i < 26; i++) g.px(rnd(i) * W, rnd(i + 40) * 30, '#ffffff', .3 + .7 * abs(sin(t + i))); g.glow(98, 11, 14, '#dfe8ff', .5); g.ell(98, 11, 5, 5, '#f4f6ff', 1); } else { g.rect(0, 36, W, 2, tone(R[0], -2)); g.rect(0, 0, W, 2, tone(R[0], -2.4)); }
    for (const [p, x, y, k = .75] of R[2]) { const s = small || (small = new Buf(64, 64)); s.clear(); piece(s, p, t); for (let j = 0; j < 64 * k; j++) for (let i = 0; i < 64 * k; i++) { const q = ((j / k | 0) * 64 + (i / k | 0)) * 4, a = s.d[q + 3]; if (a) g.px(Math.round(x * 1.2 + 13) + i + 32 * (.75 - k), Math.round(y * .64 + 12) + j + 64 * (.75 - k) * .9, [s.d[q], s.d[q + 1], s.d[q + 2]], a / 255); } }
  }
  let small = null;
  function piece(g, id, t) { g.after = []; g.shadow(32, 56, 22, 3); g.layer(b => T[id](b, t, g)); g.after.forEach(f => f()); }
  function parcel(g, t) { g.shadow(32, 55, 18); g.layer(b => { b.box(16, 28, 33, 27, '#7a4a6a'); b.box(14, 23, 37, 7, '#94587e'); b.rect(30, 23, 5, 32, GOLD); b.ell(27, 19, 5, 3.4, GOLD); b.ell(38, 19, 5, 3.4, GOLD); }); mote(g, t, '#ffe08a'); }

  /* One item, drawn into a 64 by 64 sheet (room sets: 128 by 74). o: a1, a2, f, bare (the look alone). */
  function item(g, id, t, o = {}) {
    g.clear(); g.ox = g.oy = 0; g.after = []; const cx = 32, gy = 57, [a] = id.split('_');
    if (T[id]) return piece(g, id, t);
    if (id === 'mannequin') { g.shadow(cx, gy, 12); g.layer(b => { b.box(23, 54, 19, 3, DWOOD); }); return fig(g, cx, gy - 2, 'outfit_gilded_duelist', { t: 0, a2: 0, ...o }); }
    if (ROOM[id] || a === 'set') return room(g, id, t);
    if (FIT[id]) { g.shadow(cx, gy, 13); return fig(g, cx, gy, id, { t, ...o }); }
    if (a === 'mount' || a === 'tack' || id === 'fa_goat' || id === 'supporter_courser') return mount(g, cx - 2, id === 'mount_emberstag' || id === 'mount_brass_strider' ? 61 : gy, id, t, 0);
    if (a === 'wings') { g.shadow(cx, gy, 12); wings(g, cx, gy, id, t); return fig(g, cx, gy, 'climber', { t, f: o.f }); }
    if (a === 'aura') { g.shadow(cx, gy, 12); aura(g, cx, gy, id, t, 0); fig(g, cx, gy, 'climber', { t, f: o.f }); return aura(g, cx, gy, id, t, 1); }
    if (a === 'trail' || id === 'fa_streamer') { g.shadow(46, gy, 10); trail(g, 46, gy, id, t, 7); return fig(g, 46, gy, 'climber', { t, walk: 1, f: o.f }); }
    if (a === 'levelup') { g.shadow(cx, gy, 12); fx(g, cx, gy, id, t, 0); fig(g, cx, gy, 'climber', { t, f: o.f }); return fx(g, cx, gy, id, t, 1); }
    if (a === 'finisher') return fx(g, cx, gy, id, t, 0);
    if (a === 'namecolour' || a === 'frame' || a === 'emblem' || a === 'profile') return identity(g, id, t);
    if (a === 'spire' || a === 'estate' || a === 'house') return house(g, id + (o.grade || ''), t);
    if (id === 'fa_bundle') { mount(g, 36, 52, 'fa_goat', t, 0); g.ox = -20; piece(g, 'fa_flag', t); g.ox = 0; g.ox = -16; g.oy = 1; fig(g, cx, gy, 'fa_outfit', { t }); g.ox = g.oy = 0; return; }
    if (a === 'staff') {
      const m = { staff_cook: 'cook', staff_doorkeeper: 'door', staff_bard: 'bard', staff_gardener: 'gardener', staff_livery: 'livery', staff_outfit_cook: 'cook', staff_outfit_doorkeeper: 'door', staff_outfit_bard: 'bard', staff_outfit_gardener: 'gardener' }[id];
      if (id.includes('_outfit_')) { g.shadow(cx, gy, 13); g.layer(b => { b.line(32, 8, 32, 14, STONE); b.ring(32, 7, 3, 3, STONE, 1, .5, 1.2); }); FIT._alt = { ...FIT[m], main: tone(FIT[m].trim, -.6), trim: tone(FIT[m].main, 1.6) }; return fig(g, cx, gy, '_alt', { t }); }
      if (id === 'staff_livery') { for (const x of [-15, 15]) { g.ox = x; g.shadow(cx, gy - 5, 8); fig(g, cx, gy - 5, 'livery', { t: t + x, f: x > 0 }); } g.ox = 0; }
      g.shadow(cx, gy, 13); fig(g, cx, gy, m || 'livery', { t, f: id === 'staff_gardener' }); if (id === 'staff_bard') { notes(g, t); g.after.forEach(f => f()); } return;
    }
    if (id === 'service_change_sex') { for (const [x, f] of [[-13, 0], [13, 1]]) { g.ox = x; g.shadow(cx, gy, 9); fig(g, cx, gy, 'climber', { t: t + x, f }); } g.ox = 0; return; }
    if (id === 'service_new_face') { const F = ['#6b3f22', '#d8a848', '#b8432c'], S = ['#e0a878', '#c4845a', '#f0c8a0']; g.layer(b => { b.box(9, 6, 47, 52, GOLD); b.rect(12, 9, 41, 46, '#2f3a58'); const n = Math.floor(t * .5) % 3; b.poly([20, 55, 23, 44, 42, 44, 45, 55], '#5b5870'); b.rect(28, 40, 9, 6, tone(S[n], -1)); b.ell(32, 30, 12, 14, S[n]); b.ell(32, 20, 13, 7, F[n]); b.rect(19, 20, 4, 14, F[n]); b.rect(42, 20, 4, 14, tone(F[n], -1)); for (const x of [26, 37]) { b.rect(x, 30, 3, 3, '#ffffff'); b.rect(x + 1, 30, 2, 3, '#2a3a5a'); b.rect(x - 1, 27, 5, 1, tone(F[n], -1)); } b.rect(29, 39, 7, 1, '#a04a48'); b.rect(31, 34, 3, 1, tone(S[n], -1)); }); const p = fr(t * .5); if (p < .18) g.rect(12, 9, 41, 46, '#fff8e0', 1 - p / .18); return; }
    if (SERV[id]) { g.shadow(32, 56, 20); g.layer(b => SERV[id](b, t)); return mote(g, t, id === 'mastery_respec' ? '#c89aff' : '#ffe08a'); }
    if (a === 'rod') { const c = id === 'rod_glowing' ? '#6affd8' : '#b0743c'; g.ell(48, 54, 13, 3, '#2f6a94', 1, .8); g.ring(48, 54, 4 + fr(t * .6) * 9, 1 + fr(t * .6) * 2, '#cfeeff', 1 - fr(t * .6)); g.layer(b => { for (let i = 0; i < 46; i++) { const x = 8 + i * .84, y = 55 - i * 1.02 + i * i * .004; b.rect(x, y, i < 14 ? 4 : i < 30 ? 3 : 2, i < 14 ? 4 : 3, i % 9 === 0 ? GOLD : tone(c, i & 1 ? .6 : -.4)); } b.ell(17, 45, 4, 4, GOLD); if (id === 'rod_carved') for (let i = 0; i < 6; i++) b.ring(20 + i * 4, 40 - i * 5, 2, 2, '#4a2c18'); }); g.line(47, 15, 48, 53, '#e8f4ff', 1, .7); if (id === 'rod_glowing') for (let i = 0; i < 10; i++) g.glow(10 + i * 4, 53 - i * 4.2, 6, '#5affd0', .2 + .16 * sin(t * 4 - i)); return; }
    if (a === 'bobber') { const y = 38 + sin(t * 2) * 1.6, L = id === 'bobber_lantern'; for (let i = 0; i < 17; i++) g.rect(4, 40 + i, 56, 1, mix('#3f86b8', '#152a50', i / 17), .92); for (let i = 0; i < 9; i++) g.rect(6 + rnd(i) * 46 + sin(t + i) * 2, 42 + i * 1.6, 5, 1, '#9ad8f4', .5); g.ring(32, 42, 7 + fr(t * .5) * 15, 2 + fr(t * .5) * 4, '#dff6ff', 1 - fr(t * .5)); g.line(32, 4, 32, y - 14, '#e8f4ff', 1, .6); g.glow(32, y - 7, 22, L ? '#ffb23c' : '#ffe9a0', .55); g.layer(b => { if (L) { b.box(27, y - 13, 11, 14, '#ffcf6a'); b.rect(32, y - 13, 1, 14, '#7a4c20'); b.box(25, y - 16, 15, 3, '#a83a34'); b.box(25, y + 1, 15, 3, '#a83a34'); } else emblem(b, 'star', 32, y - 6, t); }); if (!L) for (let i = 0; i < 14; i++) g.px(33 + i * 1.6, y - 16 - i * 1.7 + sin(t * 5 + i), '#ffe9a0', 1 - i / 14); return; }
    if (a === 'grave') { g.layer(b => grave(b, { grave_granite: '#8d8a96', grave_marble: '#34303e', grave_gilt: '#ece6da' }[id], id === 'grave_gilt')); return mote(g, t, '#bfe0ff'); }
    if (id === 'memorial_candles') { g.layer(b => { for (let i = 0; i < 9; i++) { const q = i / 9 * TAU - .3, x = 32 + cos(q) * 22, y = 44 + sin(q) * 9, h = 6 + rnd(i) * 6; b.box(x - 2, y - h, 5, h + 2, IVORY); } }); for (let i = 0; i < 9; i++) { const q = i / 9 * TAU - .3; flame(g, 32 + cos(q) * 22, 43 + sin(q) * 9 - 6 - rnd(i) * 6, t + i, .9); } return; }
    if (id === 'memorial_statue' || id === 'supporter_plinth') { g.shadow(32, 58, 20); g.layer(b => { b.box(14, 48, 37, 10, STONE); b.box(18, 44, 29, 4, tone(STONE, .6)); if (id === 'supporter_plinth') { b.rect(21, 50, 23, 6, GOLD); b.text('PATRON', 21, 51, '#3a2410'); } }); FIT._stone = { body: 'plate', main: '#a8a4b4', trim: '#c8c4d4', leg: '#94909e', boot: '#84808e', hair: '#a8a4b4' }; g.oy = -13; fig(g, 32, 57, '_stone', { t: 0 }); g.oy = 0; for (let i = 0; i < g.d.length / 4; i++) { const y = i / 64 | 0; if (y < 44 && g.d[i * 4 + 3] > 200) { const v = (g.d[i * 4] + g.d[i * 4 + 1] + g.d[i * 4 + 2]) / 3; g.d[i * 4] = v; g.d[i * 4 + 1] = v; g.d[i * 4 + 2] = min(255, v * 1.1); } } return mote(g, t, '#ffe08a'); }
    if (id === 'guild_banner') return g.layer(b => banner(b, t, '#2f4f94', GOLD, 'tower'));
    if (id === 'guild_emblems') { [['sword', 17, 22], ['star', 47, 22], ['tower', 32, 44]].forEach(([k, x, y]) => g.layer(b => { b.ell(x, y, 14, 14, '#4a3524'); b.ell(x, y, 12, 12, '#2f2440'); b.ring(x, y, 13, 13, GOLD); emblem2(b, k, x, y, t); })); return; }
    if (id === 'guild_castle_skin') { g.shadow(32, 57, 28); g.layer(b => { b.box(12, 30, 40, 27, '#7f7a92'); for (const x of [6, 46]) { b.box(x, 20, 13, 37, '#9690aa'); for (let i = 0; i < 3; i++) b.box(x - 1 + i * 5, 16, 4, 5, '#a8a2bc'); b.rect(x + 5, 28, 3, 6, '#ffcf6a'); } for (let i = 0; i < 5; i++) b.box(20 + i * 5, 26, 4, 5, '#8f89a4'); b.poly([26, 57, 26, 46, 32, 40, 38, 46, 38, 57], '#2a1c1c', 0); for (const x of [12, 52]) { b.rect(x, 4, 1, 13, DWOOD); for (let i = 0; i < 11; i++) b.rect(x + 1 + i, 4 + sin(t * 5 - i * .6 + x), 1, 7 - i * .3, tone('#3a62b8', cos(t * 5 - i * .6) * 1.2)); } b.rect(22, 32, 5, 10, '#3a62b8'); b.rect(38, 32, 5, 10, '#3a62b8'); }); return; }
    if (id === 'supporter_patron') { g.glow(32, 32, 30, '#ffcf6a', .3); g.layer(b => { b.box(5, 34, 54, 17, GOLD); b.rect(7, 36, 50, 13, '#3a1420'); b.text('PATRON', 9, 38, '#ffe08a', 2); }); g.layer(b => { b.ell(32, 19, 12, 12, GOLD); b.ell(32, 19, 9, 9, '#7a1c2c'); emblem2(b, 'star', 32, 19, t); }); return mote(g, t, '#ffe08a'); }
    parcel(g, t);
  }
  function emblem2(b, k, x, y, t) { const s = small || (small = new Buf(64, 64)); s.clear(); s.ox = s.oy = 0; emblem(s, k, 32, 32, t); for (let j = -9; j < 10; j++) for (let i = -9; i < 10; i++) { const q = ((32 + j * 2) * 64 + 32 + i * 2) * 4; if (s.d[q + 3] > 100) b.px(x + i, y + j, [s.d[q], s.d[q + 1], s.d[q + 2]]); } }

  /* A whole look on one climber. L: {outfit, wings, aura, trail, level, mount, a1, a2, f} (ids); cx, gy in the sheet. */
  function look(g, cx, gy, L, t, walk, slope) {
    const o = { t, walk, a1: L.a1 === false ? 0 : 1, a2: L.a2 === false ? 0 : 1, f: L.f };
    if (L.trail) trail(g, cx, gy, L.trail, t, 11, slope); if (L.level) fx(g, cx, gy, L.level, t, 0); if (L.aura) aura(g, cx, gy, L.aura, t, 0);
    g.shadow(cx, gy, 12); if (L.wings) wings(g, cx, gy, L.wings, t); fig(g, cx, gy, L.outfit || 'climber', o);
    if (L.aura) aura(g, cx, gy, L.aura, t, 1); if (L.level) fx(g, cx, gy, L.level, t, 1);
  }
  return { Buf, item, look, mount, wear: Object.keys(FIT), flame, mix, tone, rnd, fr, size: id => id.startsWith('set_') ? [128, 74] : [64, 64] };
})();
