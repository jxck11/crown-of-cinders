// Build-time recolouring for a theme. The game's components were written with the first theme's
// colours as literals (0xff7a2a, '#ffc65a', rgba(255, 122, 42, 0.5)). A theme that sets a palette
// has those literals rewritten while the code is bundled, so the components stay shared and a fix
// made for one theme reaches the other. The first theme has no palette and is left untouched.
// Files under src/themes are never rewritten: colours written there are already the theme's own.
import path from 'node:path';

const toHsl = (r, g, b) => {
	r /= 255; g /= 255; b /= 255;
	const max = Math.max(r, g, b), min = Math.min(r, g, b);
	const l = (max + min) / 2;
	if (max === min) return [0, 0, l];
	const d = max - min;
	const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
	const h = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
	return [h * 60, s, l];
};
const toRgb = (h, s, l) => {
	const f = (n) => {
		const k = (n + h / 30) % 12;
		return Math.round(255 * (l - s * Math.min(l, 1 - l) * Math.max(-1, Math.min(k - 3, 9 - k, 1))));
	};
	return [f(0), f(8), f(4)];
};

export const themePalette = (theme, palette) => {
	if (!palette) return { name: 'theme-palette-off' };
	const hex = (rgb) => rgb.map((v) => v.toString(16).padStart(2, '0')).join('');
	const map = (r, g, b) => {
		const key = hex([r, g, b]);
		if (palette.exact[key]) return palette.exact[key].match(/../g).map((v) => parseInt(v, 16));
		return toRgb(...palette.shift(...toHsl(r, g, b)));
	};
	const roots = palette.roots.map((root) => path.resolve(root));
	return {
		name: `theme-palette-${theme}`,
		enforce: 'pre',
		transform(code, id) {
			const file = id.split('?')[0];
			if (!/\.(svelte|ts|scss|css)$/.test(file)) return null;
			if (!roots.some((root) => file.startsWith(root)) || file.includes(`${path.sep}themes${path.sep}`)) return null;
			let out = code
				.replace(/0x([0-9a-fA-F]{6})\b/g, (_, v) => '0x' + hex(map(...v.match(/../g).map((x) => parseInt(x, 16)))))
				.replace(/#([0-9a-fA-F]{6})\b/g, (_, v) => '#' + hex(map(...v.match(/../g).map((x) => parseInt(x, 16)))))
				.replace(/rgba?\(\s*(\d+),\s*(\d+),\s*(\d+)/g, (m, r, g, b) => m.replace(/\d+,\s*\d+,\s*\d+/, map(+r, +g, +b).join(', ')));
			for (const [from, to] of palette.replace ?? []) out = out.split(from).join(to);
			return out === code ? null : { code: out, map: null };
		},
	};
};
