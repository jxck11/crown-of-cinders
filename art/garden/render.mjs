// Render every SVG in a folder to PNG. usage: node render.mjs <svgDir> <pngDir> [scale] [only,names]
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(here, '..', 'package.json'));
const { Resvg } = require('@resvg/resvg-js');
const [dir, out, scaleArg, only] = process.argv.slice(2);
const scale = Number(scaleArg || 1);
fs.mkdirSync(out, { recursive: true });
const fontFiles = [path.join(here, 'fonts', 'titanone-TitanOne-Regular.ttf')];
let n = 0;
for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.svg'))) {
	if (only && !only.split(',').includes(f.replace('.svg', ''))) continue;
	const r = new Resvg(fs.readFileSync(path.join(dir, f)), {
		fitTo: { mode: 'zoom', value: scale },
		font: { fontFiles, loadSystemFonts: false, defaultFontFamily: 'Titan One' },
		background: 'rgba(0,0,0,0)',
	});
	fs.writeFileSync(path.join(out, f.replace('.svg', '.png')), r.render().asPng());
	n++;
}
console.log('rendered', n);
