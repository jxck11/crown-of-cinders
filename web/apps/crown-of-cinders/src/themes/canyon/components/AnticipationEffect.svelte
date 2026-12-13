<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE } from '../../../game/constants';
	import { getSymbolX } from '../../../game/utils';

	// Coyote Canyon's highlight for a reel that is still spinning with a bonus in reach: a lit fuse.
	// back: the reel's frame with a spark racing round its edge and a trail behind it, a glow that
	//       throbs in a heartbeat (two beats, a rest) and a bar of light sweeping down the reel
	// front: a dark veil over the other reels so the lit one stands out
	type Props = { layer: 'back' | 'front' };

	const props: Props = $props();
	const context = getContext();
	const parentContext = getContextParent();

	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;
	const root = new PIXI.Container();
	const reels = context.stateGame.board.map((_, reelIndex) => {
		const group = new PIXI.Container();
		group.x = getSymbolX(reelIndex);
		group.alpha = 0;
		group.visible = false;
		root.addChild(group);

		if (props.layer === 'front') {
			const veil = new PIXI.Graphics()
				.rect(-SYMBOL_SIZE / 2, 0, SYMBOL_SIZE, BOARD_SIZES.height)
				.fill(0x05020a);
			group.addChild(veil);
			return { group, heat: null, chevrons: [], flames: [], column: null };
		}

		const sprite = (key: string, width: number, height: number, add = false) => {
			const item = new PIXI.Sprite(texture(key));
			item.anchor.set(0.5);
			item.width = width;
			item.height = height;
			if (add) item.blendMode = 'add';
			return item;
		};

		const frame = sprite('antic_frame.png', 120, 520);
		frame.y = BOARD_SIZES.height / 2;
		const heat = sprite('antic_heat.png', 120, 520, true);
		heat.y = BOARD_SIZES.height / 2;

		const lane = new PIXI.Container();
		const mask = new PIXI.Graphics()
			.rect(-SYMBOL_SIZE / 2, 0, SYMBOL_SIZE, BOARD_SIZES.height)
			.fill(0xffffff);
		lane.addChild(mask);
		lane.mask = mask;
		const column = sprite('glow.png', SYMBOL_SIZE * 1.6, 150, true);
		lane.addChild(column);
		// the spark and its trail run round the edge of the reel; drawn outside the mask
		const fuse = new PIXI.Container();
		const chevrons = Array.from({ length: 14 }, (_, index) => {
			const ember = sprite(index === 0 ? 'flare.png' : 'spark.png', 16, 16, true);
			fuse.addChild(ember);
			return Object.assign(ember, { lane: 0, speed: 0, offset: index, girth: index === 0 ? 46 : 20 - index });
		});
		const flames: { flame: PIXI.Sprite; phase: number }[] = [];

		group.addChild(frame, heat, lane, fuse);
		return { group, heat, chevrons, flames, column };
	});

	parentContext.addToParent(root);

	onMount(() => {
		let time = 0;
		const tick = (ticker: PIXI.Ticker) => {
			const delta = Math.min(ticker.deltaMS, 50) / 1000;
			time += delta;
			const board = context.stateGame.board;
			const levels = reels.map(({ group }, reelIndex) => {
				const lit = board[reelIndex]?.reelState.anticipating ? 1 : 0;
				return { group, lit };
			});
			const anyLit = levels.some(({ lit }) => lit);
			reels.forEach((reel, reelIndex) => {
				const lit = levels[reelIndex].lit;
				// front veils cover the reels that are not lit, back effects show on the lit reel
				const target = props.layer === 'front' ? (anyLit && !lit ? 0.38 : 0) : lit;
				const step = delta / 0.15;
				const alpha = reel.group.alpha;
				reel.group.alpha =
					alpha < target ? Math.min(target, alpha + step) : Math.max(target, alpha - step);
				reel.group.visible = reel.group.alpha > 0.001;
				if (!reel.group.visible || props.layer === 'front') return;

				// heartbeat: two quick beats and a rest, a little faster the longer it lasts
				const beat = (time * 1.5) % 1;
				const throb = Math.max(0, Math.sin(beat * Math.PI * 5)) * (beat < 0.4 ? 1 : 0);
				if (reel.heat) reel.heat.alpha = 0.45 + 0.5 * throb;
				reel.group.scale.x = 1 + 0.025 * throb;
				// the spark goes round the edge once every 0.9 s
				const w = SYMBOL_SIZE - 6;
				const h = BOARD_SIZES.height - 6;
				const around = 2 * (w + h);
				reel.chevrons.forEach((ember) => {
					let d = ((((time / 0.9) * around - ember.offset * 13) % around) + around) % around;
					let x: number;
					let y: number;
					if (d < w) [x, y] = [-w / 2 + d, 3];
					else if ((d -= w) < h) [x, y] = [w / 2, 3 + d];
					else if ((d -= h) < w) [x, y] = [w / 2 - d, 3 + h];
					else [x, y] = [-w / 2, 3 + h - (d - w)];
					ember.position.set(x, y);
					const flicker = ember.offset === 0 ? 1 + 0.25 * Math.sin(time * 40) : 1;
					ember.width = ember.height = ember.girth * flicker;
					ember.alpha = ember.offset === 0 ? 1 : 0.9 - ember.offset * 0.06;
					ember.rotation = time * 6;
				});
				if (reel.column) {
					const wave = (time / 0.7) % 1;
					reel.column.y = BOARD_SIZES.height * (wave * 1.2 - 0.1);
					reel.column.alpha = 0.3 * Math.sin(wave * Math.PI);
				}
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
