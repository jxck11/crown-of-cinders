// How the first theme's colour literals are turned into the Coyote Canyon palette at build time.
// See ../palette-plugin.js. Gold stays gold and the fire colours stay warm (they read as sun and
// dynamite here); the cold near-blacks of the hall become walnut; greys warm up; cream stays.
export default {
	roots: ['src', '../../packages/components-ui-pixi/src', '../../packages/components-ui-html/src'],
	// colours that must land on an exact value
	exact: {
		'07040a': '1e0f14', // the page behind the art
	},
	shift: (h, s, l) => {
		if (l > 0.97 || l < 0.012) return [h, s, l];
		if (s < 0.14) return [24, l < 0.35 ? 0.28 : 0.14, l];
		if (l < 0.3 && h >= 28 && h <= 65 && s > 0.6) return [h, s, l];
		if (l < 0.3) return [348, Math.min(0.5, s * 0.5 + 0.22), Math.min(0.3, l * 1.25)];
		// pinks and magentas of the fire become clean reds and oranges
		if (h >= 300) return [8, s, l];
		return [h, s, l];
	},
	// plain text swaps in styles
	replace: [["'Cinzel', serif", "'Lilita One', sans-serif"]],
};
