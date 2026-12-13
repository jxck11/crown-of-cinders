// A theme's own animations. A theme may keep its own version of any file in src/components under
// src/themes/<theme>/components, with the same file name; while that theme is built, every import of
// the shared file is answered with the theme's file. The shared components are never edited for
// this, so the other themes keep animating exactly as they did.
//   CLASSIC_ANIMATIONS=1   builds the theme with the shared animations instead of its own
// A theme's file may still import the shared one it replaces (imports made from inside the theme's
// folder are left alone), for example to reuse its exports.
import fs from 'node:fs';
import path from 'node:path';

export const themeOverrides = (theme) => {
	const shared = path.resolve('src/components');
	const own = path.resolve('src/themes', theme, 'components');
	if (process.env.CLASSIC_ANIMATIONS || !fs.existsSync(own)) return { name: 'theme-overrides-off' };
	const names = new Set(fs.readdirSync(own));
	return {
		name: `theme-overrides-${theme}`,
		enforce: 'pre',
		resolveId(source, importer) {
			if (!importer || !source.startsWith('.')) return null;
			const from = importer.split('?')[0];
			if (from.startsWith(own + path.sep)) return null;
			const [file, query] = source.split('?');
			const target = path.resolve(path.dirname(from), file);
			if (path.dirname(target) !== shared || !names.has(path.basename(target))) return null;
			return path.join(own, path.basename(target)) + (query ? `?${query}` : '');
		},
	};
};
