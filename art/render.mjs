// Render every svg/*.svg to png/ at the given size, then build a contact sheet.
import { Resvg } from '@resvg/resvg-js';
import sharp from 'sharp';
import fs from 'fs';
const size = Number(process.argv[2] || 256);
const dir = process.argv[3] || 'svg';
const out = process.argv[4] || 'png';
fs.mkdirSync(out, { recursive: true });
const names = fs.readdirSync(dir).filter((f) => f.endsWith('.svg')).map((f) => f.replace('.svg', ''));
for (const n of names) {
  const r = new Resvg(fs.readFileSync(`${dir}/${n}.svg`), { fitTo: { mode: 'width', value: size }, font: { loadSystemFonts: true }, background: 'rgba(0,0,0,0)' });
  fs.writeFileSync(`${out}/${n}.png`, r.render().asPng());
}
const order = ['H1', 'H2', 'H3', 'H4', 'L1', 'L2', 'L3', 'L4', 'L5', 'W', 'S', 'P'].filter((n) => names.includes(n));
if (order.length) {
  const cols = 6, cell = 200;
  const rows = Math.ceil(order.length / cols);
  const comps = await Promise.all(order.map(async (n, i) => ({ input: await sharp(`${out}/${n}.png`).resize(cell - 16, cell - 16).toBuffer(), left: (i % cols) * cell + 8, top: Math.floor(i / cols) * cell + 8 })));
  await sharp({ create: { width: cols * cell, height: rows * cell, channels: 4, background: '#17121c' } }).composite(comps).png().toFile('sheet.png');
}
console.log('rendered', names.length);
