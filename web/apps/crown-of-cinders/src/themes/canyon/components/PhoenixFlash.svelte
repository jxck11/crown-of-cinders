<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';
	import { MainContainer } from 'components-layout';
	import { waitForTimeout } from 'utils-shared/wait';

	import { getContext } from '../../../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE } from '../../../game/constants';
	import { getSymbolX, getSymbolY } from '../../../game/utils';
	import type { Position } from '../../../game/types';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import Anchor from './Anchor.svelte';

	// Coyote Canyon's Golden Eagle moment. The shadow of a great eagle crosses the board from the
	// top right to the bottom left, beating its wings, with gold streaks in its wake; as it passes,
	// two rings go out from every Golden Eagle on the board. Show only: it changes nothing on the
	// board itself.
	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const PASS = 0.72; // seconds for the shadow to cross
	let layer = $state<PIXI.Container | null>(null);
	let positions: Position[] = [];
	let time = -1;

	const root = new PIXI.Container();
	root.visible = false;
	// the shadow is the eagle symbol's own parts in black; each part is drawn on a 256 box
	const shadow = new PIXI.Container();
	const part = (key: string, pivot = { x: 0.5, y: 0.5 }) => {
		const item = new PIXI.Sprite(texture(key));
		item.anchor.set(pivot.x, pivot.y);
		item.position.set((pivot.x - 0.5) * 256, (pivot.y - 0.5) * 256);
		item.tint = 0x1a0a08;
		shadow.addChild(item);
		return item;
	};
	part('p_tail.png');
	const wingL = part('p_wing_l.png', { x: 0.3983, y: 0.4746 });
	const wingR = part('p_wing_r.png', { x: 0.6017, y: 0.4746 });
	part('p_body.png');
	const streaks = Array.from({ length: 12 }, (_, index) => {
		const item = new PIXI.Sprite(texture('streak.png'));
		item.anchor.set(0.5);
		item.blendMode = 'add';
		item.tint = 0xffd56b;
		root.addChild(item);
		return { item, lane: (index + 0.5) / 12, lag: Math.random() * 0.25 };
	});
	root.addChild(shadow);
	const rings: PIXI.Sprite[] = [];

	context.eventEmitter.subscribeOnMount({
		phoenixFlash: async (emitterEvent) => {
			positions = emitterEvent.positions;
			while (rings.length < positions.length * 2) {
				const item = new PIXI.Sprite(texture('shock.png'));
				item.anchor.set(0.5);
				item.blendMode = 'add';
				root.addChildAt(item, 0);
				rings.push(item);
			}
			time = 0;
			await waitForTimeout(720);
		},
	});

	$effect(() => {
		if (!layer) return;
		layer.addChild(root);
		return () => {
			root.removeFromParent();
		};
	});

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			if (time < 0) return;
			time += Math.min(ticker.deltaMS, 50) / 1000;
			if (time > PASS + 0.7) {
				time = -1;
				root.visible = false;
				return;
			}
			root.visible = true;
			const run = Math.min(1, time / PASS);
			const eased = run * run * (3 - 2 * run);
			const { width, height } = BOARD_SIZES;
			shadow.position.set(width * (1.35 - 1.7 * eased), height * (-0.35 + 1.7 * eased));
			shadow.scale.set(2.6);
			shadow.rotation = -0.75;
			shadow.alpha = 0.42 * Math.sin(Math.min(1, run) * Math.PI) ** 0.6;
			const beat = Math.sin(time * 15) * 0.42;
			wingR.rotation = beat;
			wingL.rotation = -beat;
			streaks.forEach((streak) => {
				const at = Math.min(1, Math.max(0, (time - streak.lag) / (PASS * 0.8)));
				streak.item.visible = at > 0 && at < 1;
				streak.item.rotation = -Math.PI / 4;
				streak.item.x = width * (1.2 - 1.4 * at) + (streak.lane - 0.5) * width * 0.9;
				streak.item.y = height * (-0.2 + 1.4 * at) + (streak.lane - 0.5) * height * 0.9;
				streak.item.width = 240;
				streak.item.height = 7;
				streak.item.alpha = Math.sin(at * Math.PI) * 0.8;
			});
			rings.forEach((ring, index) => {
				const position = positions[Math.floor(index / 2)];
				if (!position) {
					ring.visible = false;
					return;
				}
				const at = Math.min(1, Math.max(0, (time - 0.3 - (index % 2) * 0.16) / 0.6));
				ring.visible = at > 0 && at < 1;
				ring.position.set(getSymbolX(position.reel), getSymbolY(position.row - 1));
				ring.width = ring.height = SYMBOL_SIZE * (0.8 + 4.2 * (1 - (1 - at) ** 3));
				ring.alpha = (1 - at) * 0.95;
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});

	// a plain container inside the board's own space, to hang the effect on
	const hold = (node: PIXI.Container) => (layer = node);
</script>

<MainContainer>
	<BoardContainer>
		<Anchor onready={hold} />
	</BoardContainer>
</MainContainer>
