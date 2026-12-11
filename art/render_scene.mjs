import { Resvg } from '@resvg/resvg-js';
import fs from 'fs';
fs.mkdirSync('scene_png', { recursive: true });
for (const f of fs.readdirSync('scene').filter((f) => f.endsWith('.svg'))) {
  const r = new Resvg(fs.readFileSync('scene/' + f), { background: 'rgba(0,0,0,0)' });
  fs.writeFileSync('scene_png/' + f.replace('.svg', '.png'), r.render().asPng());
}
console.log('ok');
