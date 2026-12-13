// How the first style's colour literals in the shared interface (buttons, menus, pay table) are
// turned into the garden's palette at build time. See ../palette-plugin.js. The warm near-blacks of
// the hall become indigo ash, gold becomes pale cream-gold, crimson and pink become lava orange,
// warm greys become cool slate. The garden's own components are not touched.
export default {
	roots: ['src', '../../packages/components-ui-pixi/src', '../../packages/components-ui-html/src'],
	exact: {
		'07040a': '1b1224', // the page behind the art
	},
	shift: (h, s, l) => {
		if (l > 0.97 || l < 0.012) return [h, s, l];
		if (s < 0.14) return [245, l < 0.35 ? 0.26 : 0.14, l];
		if (l < 0.3 && h >= 28 && h <= 65 && s > 0.6) return [h, s, l];
		if (l < 0.3) return [258, Math.min(0.5, s * 0.5 + 0.22), Math.min(0.3, l * 1.25)];
		if (h >= 300 || h < 12) return [16, Math.min(0.95, s), l];
		if (h >= 30 && h <= 58 && s > 0.45) return [42, Math.min(1, s * 1.05), Math.min(0.92, l * 0.55 + 0.42)];
		if (s < 0.3) return [245, 0.16, l];
		return [h, s, l];
	},
	// plain text swaps in styles
	replace: [["'Cinzel', serif", "'Titan One', sans-serif"]],
};
