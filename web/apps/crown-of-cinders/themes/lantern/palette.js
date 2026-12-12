// How the first theme's colour literals are turned into the lantern festival palette at build time.
// See ../palette-plugin.js. Gold stays gold; fire (orange, red, pink) becomes foxfire teal; the warm
// near-blacks of the hall become night indigo; warm greys become cool greys; paper cream stays.
export default {
	roots: ['src', '../../packages/components-ui-pixi/src', '../../packages/components-ui-html/src'],
	// colours that must land on an exact value
	exact: {
		'07040a': '0b0f26', // the page behind the art
	},
	shift: (h, s, l) => {
		if (l > 0.97 || l < 0.012) return [h, s, l];
		if (s < 0.14) return [228, l < 0.35 ? 0.3 : 0.12, l];
		if (l < 0.3 && h >= 28 && h <= 65 && s > 0.6) return [h, s, l];
		if (l < 0.3) return [232, Math.min(0.62, s * 0.6 + 0.25), Math.min(0.3, l * 1.2)];
		const warm = h < 32 || h >= 300;
		if (!warm) return [h, s, l];
		if (s < 0.3) return [228, 0.14, l];
		if (l > 0.8) return [h < 32 ? 40 : h, s, l];
		return [176, Math.min(0.72, s * 0.75), l];
	},
	// plain text swaps in styles
	replace: [["'Cinzel', serif", "'RocknRoll One', sans-serif"]],
};
