// Packs symbols and effects into one atlas (Pixi spritesheet JSON) and writes the backgrounds/frames as webp.
import sharp from 'sharp';
import fs from 'fs';
const out = process.argv[2];
const items = [];
for (const n of ['H1','H2','H3','H4','L1','L2','L3','L4','L5','W','S','P']) items.push({ name: n + '.png', file: `png/${n}.png`, w: 256, h: 256 });
for (const [n, w, h] of [['ember_low',128,128],['ember_mid',128,128],['ember_high',128,128],['win_frame',128,128],['spark',64,64],['glow',256,256],['flame',128,192],['panel',800,320]]) items.push({ name: n + '.png', file: `scene_png/${n}.png`, w, h });
const W = 2048; let x = 0, y = 0, rowH = 0; const pad = 4;
for (const it of items) { if (x + it.w + pad > W) { x = 0; y += rowH + pad; rowH = 0; } it.x = x; it.y = y; x += it.w + pad; rowH = Math.max(rowH, it.h); }
const H = y + rowH;
await sharp({ create: { width: W, height: H, channels: 4, background: { r: 0, g: 0, b: 0, alpha: 0 } } })
  .composite(items.map((it) => ({ input: it.file, left: it.x, top: it.y }))).webp({ quality: 90, alphaQuality: 95 }).toFile(`${out}/assets/sprites/game.webp`);
const frames = {};
for (const it of items) frames[it.name] = { frame: { x: it.x, y: it.y, w: it.w, h: it.h }, rotated: false, trimmed: false, spriteSourceSize: { x: 0, y: 0, w: it.w, h: it.h }, sourceSize: { w: it.w, h: it.h } };
fs.writeFileSync(`${out}/assets/sprites/game.json`, JSON.stringify({ frames, meta: { image: 'game.webp', format: 'RGBA8888', size: { w: W, h: H }, scale: '1' } }));
for (const n of ['bg_base', 'bg_feature']) await sharp(`scene_png/${n}.png`).webp({ quality: 82 }).toFile(`${out}/assets/sprites/${n}.webp`);
for (const n of ['frame_bg', 'frame_edge']) await sharp(`scene_png/${n}.png`).webp({ quality: 90, alphaQuality: 95 }).toFile(`${out}/assets/sprites/${n}.webp`);
console.log('packed', W, H);
