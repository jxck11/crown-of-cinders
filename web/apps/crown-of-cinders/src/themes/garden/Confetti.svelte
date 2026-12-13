<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../game/context';
	import { random } from './kit';

	// Ember maple leaves, stars and sparks shaken down over a big win. More of them, and faster,
	// the higher the win has climbed (level 0 to 4).
	type Props = { emit: boolean; level: number };
	const props: Props = $props();
	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;

	const root = new PIXI.Container();
	type Piece = { item: PIXI.Sprite; live: boolean; x: number; y: number; vx: number; vy: number; spin: number; phase: number; size: number; leaf: boolean };
	const pieces: Piece[] = [];

	const drop = (width: number, height: number, burst: boolean) => {
		let piece = pieces.find((entry) => !entry.live);
		if (!piece) {
			if (pieces.length >= 150) return;
			const item = new PIXI.Sprite();
			item.anchor.set(0.5);
			root.addChild(item);
			piece = { item } as Piece;
			pieces.push(piece);
		}
		const kind = Math.random();
		piece.leaf = kind < 0.6;
		piece.item.texture = texture(piece.leaf ? `g_maple_${Math.floor(random(0, 3))}.png` : kind < 0.85 ? 'g_spark.png' : 'g_ember.png');
		piece.item.blendMode = piece.leaf ? 'normal' : 'add';
		piece.live = true;
		piece.phase = random(0, 6.28);
		piece.size = (piece.leaf ? random(30, 58) : random(14, 30)) * Math.max(0.6, Math.min(width, height) / 800);
		if (burst) {
			// thrown up from behind the lettering
			const angle = random(-Math.PI * 0.9, -Math.PI * 0.1);
			const speed = random(0.5, 1.2) * height;
			piece.x = width / 2 + random(-0.2, 0.2) * width;
			piece.y = height * 0.46;
			piece.vx = Math.cos(angle) * speed;
			piece.vy = Math.sin(angle) * speed;
		} else {
			piece.x = random(-0.05, 1.05) * width;
			piece.y = -40;
			piece.vx = random(-30, 30);
			piece.vy = random(0.18, 0.4) * height;
		}
		piece.spin = random(-4, 4);
	};

	getContextParent().addToParent(root);

	onMount(() => {
		let time = 0;
		let next = 0;
		let seenLevel = -1;
		const tick = (ticker: PIXI.Ticker) => {
			const seconds = Math.min(ticker.deltaMS, 50) / 1000;
			time += seconds;
			const { width, height } = context.stateLayoutDerived.canvasSizes();
			if (props.level !== seenLevel) {
				// each new tier throws a fresh handful
				seenLevel = props.level;
				for (let index = 0; index < 26 + props.level * 8; index += 1) drop(width, height, true);
			}
			next -= seconds;
			if (props.emit && next <= 0) {
				next = 0.07 / (1 + props.level * 0.5);
				drop(width, height, false);
			}
			pieces.forEach((piece) => {
				if (!piece.live) return;
				piece.vy += height * 0.9 * seconds * (piece.vy < 0 ? 1.6 : 0.25);
				piece.vy = Math.min(piece.vy, height * 0.55);
				piece.x += (piece.vx + Math.sin(time * 2 + piece.phase) * 40) * seconds;
				piece.vx *= 1 - 1.2 * seconds;
				piece.y += piece.vy * seconds;
				if (piece.y > height + 60) {
					piece.live = false;
					piece.item.visible = false;
					return;
				}
				piece.item.visible = true;
				piece.item.position.set(piece.x, piece.y);
				piece.item.rotation += piece.spin * seconds;
				piece.item.width = piece.size * (piece.leaf ? 0.5 + 0.5 * Math.abs(Math.sin(time * 3 + piece.phase)) : 1);
				piece.item.height = piece.size;
				piece.item.alpha = piece.leaf ? 1 : 0.6 + 0.4 * Math.sin(time * 12 + piece.phase);
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => PIXI.Ticker.shared.remove(tick);
	});
</script>
