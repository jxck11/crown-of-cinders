<script lang="ts" module>
	export type UiIconName =
		| 'decrease'
		| 'increase'
		| 'menu'
		| 'turbo'
		| 'autoSpin'
		| 'payTable'
		| 'info'
		| 'settings'
		| 'soundOn'
		| 'soundOff'
		| 'menuExit'
		| 'spin'
		| 'stop'
		| 'chevron';
</script>

<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Graphics } from 'pixi-svelte';

	type Props = {
		name: UiIconName;
		size: number; // diameter of the button the icon sits in
		color?: number;
		alpha?: number;
		x?: number;
		y?: number;
		rotation?: number;
	};

	const { name, size, color = 0xffffff, alpha = 1, ...rest }: Props = $props();

	const arrowHead = (g: PIXI.Graphics, r: number, angle: number, head: number, clockwise = true) => {
		// triangle at the end of an arc, pointing along the tangent
		const px = Math.cos(angle) * r;
		const py = Math.sin(angle) * r;
		const t = angle + (clockwise ? Math.PI / 2 : -Math.PI / 2);
		const tx = Math.cos(t);
		const ty = Math.sin(t);
		const nx = Math.cos(angle);
		const ny = Math.sin(angle);
		g.poly([
			px + tx * head,
			py + ty * head,
			px + nx * head * 0.8 - tx * head * 0.15,
			py + ny * head * 0.8 - ty * head * 0.15,
			px - nx * head * 0.8 - tx * head * 0.15,
			py - ny * head * 0.8 - ty * head * 0.15,
		]).fill({ color, alpha });
	};

	const arc = (g: PIXI.Graphics, r: number, from: number, to: number, w: number) => {
		g.moveTo(Math.cos(from) * r, Math.sin(from) * r);
		g.arc(0, 0, r, from, to);
		g.stroke({ color, alpha, width: w, cap: 'round' });
	};

	const line = (g: PIXI.Graphics, x1: number, y1: number, x2: number, y2: number, w: number) => {
		g.moveTo(x1, y1).lineTo(x2, y2).stroke({ color, alpha, width: w, cap: 'round' });
	};

	const draw = (g: PIXI.Graphics) => {
		const s = size;
		const w = s * 0.07;
		const D = Math.PI / 180;

		switch (name) {
			case 'menu': {
				for (const y of [-0.15, 0, 0.15]) line(g, -s * 0.2, s * y, s * 0.2, s * y, w);
				break;
			}
			case 'decrease': {
				line(g, -s * 0.18, 0, s * 0.18, 0, w * 1.15);
				break;
			}
			case 'increase': {
				line(g, -s * 0.18, 0, s * 0.18, 0, w * 1.15);
				line(g, 0, -s * 0.18, 0, s * 0.18, w * 1.15);
				break;
			}
			case 'menuExit': {
				line(g, -s * 0.15, -s * 0.15, s * 0.15, s * 0.15, w * 1.1);
				line(g, s * 0.15, -s * 0.15, -s * 0.15, s * 0.15, w * 1.1);
				break;
			}
			case 'turbo': {
				g.poly([
					s * 0.07, -s * 0.27,
					-s * 0.16, s * 0.04,
					-s * 0.02, s * 0.04,
					-s * 0.08, s * 0.27,
					s * 0.16, -s * 0.05,
					s * 0.02, -s * 0.05,
				]).fill({ color, alpha });
				break;
			}
			case 'autoSpin': {
				const r = s * 0.2;
				arc(g, r, -60 * D, 100 * D, w);
				arrowHead(g, r, 100 * D, s * 0.085);
				arc(g, r, 120 * D, 280 * D, w);
				arrowHead(g, r, 280 * D, s * 0.085);
				break;
			}
			case 'spin': {
				const r = s * 0.21;
				arc(g, r, -50 * D, 105 * D, w * 1.2);
				arrowHead(g, r, 105 * D, s * 0.1);
				arc(g, r, 130 * D, 285 * D, w * 1.2);
				arrowHead(g, r, 285 * D, s * 0.1);
				break;
			}
			case 'stop': {
				g.roundRect(-s * 0.15, -s * 0.15, s * 0.3, s * 0.3, s * 0.05).fill({ color, alpha });
				break;
			}
			case 'chevron': {
				g.moveTo(-s * 0.14, -s * 0.07)
					.lineTo(0, s * 0.08)
					.lineTo(s * 0.14, -s * 0.07)
					.stroke({ color, alpha, width: w * 1.1, cap: 'round', join: 'round' });
				break;
			}
			case 'info': {
				g.circle(0, -s * 0.17, s * 0.045).fill({ color, alpha });
				line(g, 0, -s * 0.04, 0, s * 0.2, w * 1.2);
				break;
			}
			case 'payTable': {
				// crown
				g.poly([
					-s * 0.22, s * 0.12,
					-s * 0.25, -s * 0.14,
					-s * 0.11, -s * 0.02,
					0, -s * 0.2,
					s * 0.11, -s * 0.02,
					s * 0.25, -s * 0.14,
					s * 0.22, s * 0.12,
				]).fill({ color, alpha });
				g.roundRect(-s * 0.22, s * 0.16, s * 0.44, s * 0.06, s * 0.02).fill({ color, alpha });
				break;
			}
			case 'settings': {
				// sliders
				const rows: [number, number][] = [
					[-0.15, 0.08],
					[0, -0.1],
					[0.15, 0.04],
				];
				for (const [y, knob] of rows) {
					line(g, -s * 0.2, s * y, s * 0.2, s * y, w * 0.75);
					g.circle(s * knob, s * y, s * 0.06).fill({ color, alpha });
				}
				break;
			}
			case 'soundOn':
			case 'soundOff': {
				g.poly([
					-s * 0.22, -s * 0.07,
					-s * 0.12, -s * 0.07,
					s * 0.0, -s * 0.18,
					s * 0.0, s * 0.18,
					-s * 0.12, s * 0.07,
					-s * 0.22, s * 0.07,
				]).fill({ color, alpha });
				if (name === 'soundOn') {
					arcAt(g, s * 0.02, s * 0.1, w * 0.8);
					arcAt(g, s * 0.04, s * 0.19, w * 0.8);
				} else {
					line(g, s * 0.09, -s * 0.08, s * 0.24, s * 0.08, w * 0.9);
					line(g, s * 0.24, -s * 0.08, s * 0.09, s * 0.08, w * 0.9);
				}
				break;
			}
		}
	};

	const arcAt = (g: PIXI.Graphics, cx: number, r: number, w: number) => {
		const a = Math.PI / 4;
		g.moveTo(cx + Math.cos(-a) * r, Math.sin(-a) * r);
		g.arc(cx, 0, r, -a, a);
		g.stroke({ color, alpha, width: w, cap: 'round' });
	};
</script>

<Graphics {...rest} {draw} />
