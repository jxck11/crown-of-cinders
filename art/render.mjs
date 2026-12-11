// Render every SVG in a folder to PNG. usage: node render.mjs <svgDir> <pngDir> [scale]
import { Resvg } from '@resvg/resvg-js';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const [dir, out, scaleArg, only] = process.argv.slice(2);
const scale = Number(scaleArg || 1);
fs.mkdirSync(out, { recursive: true });
const fontFiles = fs.readdirSync(path.join(here, 'build', 'fonts')).filter((f) => /\.(ttf|otf)$/.test(f)).map((f) => path.join(here, 'build', 'fonts', f));
let n = 0;
for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.svg'))) {
	if (only && !only.split(',').includes(f.replace('.svg', ''))) continue;
	const r = new Resvg(fs.readFileSync(path.join(dir, f)), {
		fitTo: { mode: 'zoom', value: scale },
		font: { fontFiles, loadSystemFonts: false, defaultFontFamily: 'Cinzel' },
		background: 'rgba(0,0,0,0)',
	});
	fs.writeFileSync(path.join(out, f.replace('.svg', '.png')), r.render().asPng());
	n++;
}
console.log('rendered', n);
