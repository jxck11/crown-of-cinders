<script lang="ts" module>
	import type { PixiPoint } from 'pixi-svelte';

	export type Props = {
		key?: string;
		x?: number;
		y?: number;
		alpha?: number;
		scale?: number;
		anchor?: PixiPoint;
		width: number;
		height: number;
		borderRadius?: number;
		// kept from the SDK: grey means disabled, white means the light variant
		backgroundColor?: number;
		backgroundAlpha?: number;
		borderColor?: number;
		borderWidth?: number;
		hovered?: boolean;
		pressed?: boolean;
		active?: boolean;
	};
</script>

<script lang="ts">
	import type * as PIXI from 'pixi.js';
	import { Graphics, anchorToPivot } from 'pixi-svelte';

	import { UI_THEME as T } from '../theme';

	const props: Props = $props();

	const kind = $derived.by(() => {
		if (props.backgroundColor === 0xaaaaaa) return 'disabled' as const;
		if (props.key === 'bet') return 'primary' as const;
		if (props.key === 'buyBonus') return 'gold' as const;
		if (props.key === 'base_ticker') return 'readout' as const;
		return 'dark' as const;
	});

	const draw = (g: PIXI.Graphics) => {
		const w = props.width;
		const h = props.height;
		const r = Math.min(props.borderRadius ?? Infinity, Math.min(w, h) / 2);
		const shape = (inset: number) =>
			g.roundRect(inset, inset, w - inset * 2, h - inset * 2, Math.max(r - inset, 0));
		const lift = props.pressed ? 0 : props.hovered ? 1 : 0;

		if (kind === 'readout') {
			shape(0).fill({ color: 0x000000, alpha: 0.35 });
			shape(1).stroke({ color: T.gold, alpha: 0.45, width: 2 });
			return;
		}

		// drop shadow
		g.roundRect(0, 6, w, h, r).fill({ color: 0x000000, alpha: 0.45 });

		if (kind === 'primary') {
			shape(0).fill({ color: T.gold });
			shape(5).fill({ color: T.emberDeep });
			shape(9).fill({ color: lift ? 0xff6f2e : T.ember });
			// top glow
			g.ellipse(w / 2, h * 0.3, w * 0.3, h * 0.17).fill({ color: T.emberHi, alpha: 0.55 });
			shape(9).stroke({ color: 0xffe2a0, alpha: 0.35, width: 2 });
		} else if (kind === 'gold') {
			shape(0).fill({ color: T.goldDeep });
			shape(3).fill({ color: lift ? 0xffd57c : T.gold });
			g.roundRect(8, 6, w - 16, h * 0.38, Math.max(r - 8, 0)).fill({ color: 0xffffff, alpha: 0.22 });
		} else if (kind === 'disabled') {
			shape(0).fill({ color: T.disabled, alpha: 0.9 });
			shape(1.5).stroke({ color: T.disabledEdge, alpha: 0.8, width: 3 });
		} else {
			shape(0).fill({ color: lift ? T.panelHi : T.panel, alpha: 0.94 });
			g.roundRect(6, 5, w - 12, h * 0.42, Math.max(r - 6, 0)).fill({ color: 0xffffff, alpha: 0.05 });
			shape(1.5).stroke({ color: T.gold, alpha: 0.85, width: 3 });
		}

		if (props.active && kind !== 'disabled') {
			shape(-5).stroke({ color: T.emberHi, alpha: 0.9, width: 4 });
			if (kind === 'dark') shape(3).fill({ color: T.ember, alpha: 0.28 });
		}
	};
</script>

<Graphics
	x={props.x}
	y={(props.y ?? 0) + (props.pressed ? 3 : 0)}
	alpha={props.alpha}
	pivot={anchorToPivot({
		anchor: props.anchor,
		sizes: { width: props.width, height: props.height },
	})}
	{draw}
/>
