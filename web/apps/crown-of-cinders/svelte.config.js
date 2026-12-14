// @ts-ignore
import config from 'config-svelte';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

// THEME picks the look of the game: "cinders" (the default, Crown of Cinders) or any folder under
// ./themes, such as "lantern". The rules, the math and the components are the same for every theme.
//   $theme        the theme's names, texts, colours and own components (src/themes/<theme>)
//   $themeStatic  the static folder that is served: ./static for cinders; for another theme
//                 ./static with the theme's own files (themes/<theme>/static) laid over it
const theme = process.env.THEME || 'cinders';
const here = path.dirname(fileURLToPath(import.meta.url));
let assets = 'static';
let appTemplate = 'src/app.html';
// static/demo holds the sampled rounds of the play-money preview: a release build (vite build
// without VITE_DEMO) leaves them out. The dev server keeps them (scripts/dev-demo.mjs needs them).
const stripDemo = process.argv.includes('build') && !process.env.VITE_DEMO;
if (theme !== 'cinders' || stripDemo) {
	if (!fs.existsSync(path.join(here, 'src', 'themes', theme))) throw new Error(`Unknown THEME "${theme}"`);
	assets = `.static-${theme}`;
	fs.rmSync(path.join(here, assets), { recursive: true, force: true });
	fs.cpSync(path.join(here, 'static'), path.join(here, assets), { recursive: true });
	if (stripDemo) fs.rmSync(path.join(here, assets, 'demo'), { recursive: true, force: true });
}
if (theme !== 'cinders') {
	fs.cpSync(path.join(here, 'themes', theme, 'static'), path.join(here, assets), { recursive: true });
	// theme.json: the page title and backdrop, and first-theme files this theme does not use
	const meta = JSON.parse(fs.readFileSync(path.join(here, 'themes', theme, 'theme.json'), 'utf8'));
	(meta.remove ?? []).forEach((file) => fs.rmSync(path.join(here, assets, file), { force: true }));
	appTemplate = `.app-${theme}.html`;
	const page = fs.readFileSync(path.join(here, 'src', 'app.html'), 'utf8');
	fs.writeFileSync(path.join(here, appTemplate), page.replace(/<title>.*?<\/title>/, `<title>${meta.title}</title>`).replace('#07040a', meta.background));
}

const base = config();
export default {
	...base,
	kit: {
		...base.kit,
		files: { assets, appTemplate },
		alias: { $theme: `src/themes/${theme}`, $themeStatic: assets },
	},
};
