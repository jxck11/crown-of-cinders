<script lang="ts">
	// ANTICIPATION: two Braziers are down and the remaining reels fall slowly (the engine sets
	// reelState.anticipating on them). Over each waiting reel a column of heat rises out of the bed,
	// its slabs' seams tremble and glow, sparks climb, the board hums; when the reel stops the column
	// either bursts (a Brazier came) or sinks back with a breath of smoke (it did not). Starts and
	// stops the anticipation sound. Board units, drawn below the symbols.
	// stateGame.anticipationPreview (debug panel) shows the effect on chosen reels without a spin.
	import { onDestroy } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContext } from '../../../game/context';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import { createAnim, EASE } from '../anim';
	import { CELL, BOARD_UNITS } from '../layout';
	import { PAL } from '../palette';
	import { stage, rand } from './stage';
	import Attach from './Attach.svelte';

	const context = getContext();
	const anim = createAnim();
	const tex = (key: string) => (context.stateApp.loadedAssets[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;
	const REELS = context.stateGame.board.length;
	const ROWS = BOARD_UNITS.height / CELL;

	const reels = $derived(
		context.stateGame.anticipationPreview ??
			context.stateGame.board.map((reel, index) => (reel.reelState.anticipating ? index : -1)).filter((index) => index >= 0),
	);

	// the reel utils leave the flag on, so clear it when the reel has stopped
	$effect(() => {
		context.stateGame.board.forEach((reel) => {
			if (reel.reelState.anticipating && reel.reelState.motion === 'stopped') reel.reelState.anticipating = false;
		});
	});
	$effect(() => {
		if (reels.length === 0) return;
		context.eventEmitter.broadcast({ type: 'soundLoop', name: 'sfx_anticipation' });
		return () => context.eventEmitter.broadcast({ type: 'soundStop', name: 'sfx_anticipation' });
	});

	type Column = { root: PIXI.Container; wide: PIXI.Sprite; core: PIXI.Sprite; foot: PIXI.Sprite; seams: PIXI.Sprite[]; on: boolean; rise: number; power: number; burst: number; phase: number; sparkIn: number; timeline: ReturnType<typeof anim.timeline> | null };
	const columns: Column[] = [];
	const make = (root: PIXI.Container) => {
		for (let reel = 0; reel < REELS; reel += 1) {
			const column = new PIXI.Container();
			column.position.set(reel * CELL + CELL / 2, BOARD_UNITS.height);
			column.visible = false;
			const add = (key: string, anchorY: number) => {
				const sprite = new PIXI.Sprite(tex(key));
				sprite.anchor.set(0.5, anchorY);
				sprite.blendMode = 'add';
				column.addChild(sprite);
				return sprite;
			};
			const seams = Array.from({ length: ROWS }, (_, row) => {
				const seam = add('scene_cell_win.png', 0.5);
				seam.y = -BOARD_UNITS.height + row * CELL + CELL / 2;
				seam.tint = PAL.ember1;
				return seam;
			});
			const foot = add('fx_glow.png', 0.5);
			foot.tint = PAL.ember1;
			const wide = add('fx_heat_column.png', 1);
			wide.tint = PAL.ember1;
			const core = add('fx_heat_column.png', 1);
			core.tint = PAL.ember3;
			root.addChild(column);
			columns.push({ root: column, wide, core, foot, seams, on: false, rise: 0, power: 0, burst: 0, phase: Math.random() * 6, sparkIn: 0, timeline: null });
		}
	};

	const start = (column: Column) => {
		column.on = true;
		if (column.timeline) anim.kill(column.timeline);
		// anticipation of the anticipation: the foot glows first, then the column climbs
		column.timeline = anim.timeline({ skippable: false }).to(column, { power: 1, duration: 0.25, ease: EASE.out }).to(column, { rise: 1, duration: 0.55, ease: EASE.out }, 0.08);
	};
	const stop = (column: Column, reel: number) => {
		column.on = false;
		if (column.timeline) anim.kill(column.timeline);
		const x = reel * CELL + CELL / 2;
		const hit = !context.stateGame.anticipationPreview && context.stateGame.board[reel].reelState.symbols.slice(1, -1).some((symbol) => symbol.rawSymbol.name === 'S');
		if (hit) {
			// HIT: the column flashes white and is drawn up and away
			stage.ring(x, BOARD_UNITS.height / 2, 420, { tint: PAL.ember3, alpha: 0.6, life: 0.5 });
			stage.sparks(x, BOARD_UNITS.height - 30, 16, { tint: PAL.ember3, speed: [260, 620], up: 260, spread: 0.5, life: [0.4, 0.8] });
			column.timeline = anim
				.timeline({ skippable: false })
				.to(column, { burst: 1, duration: 0.08, ease: EASE.out })
				.to(column, { burst: 0, power: 0, duration: 0.5, ease: EASE.outSoft })
				.set(column, { rise: 0 });
		} else {
			// MISS: the heat sinks back into the bed and leaves smoke
			[0.25, 0.5, 0.75].forEach((share, index) => stage.smoke(x + rand(-16, 16), BOARD_UNITS.height * share, { size: 110, alpha: 0.2, vy: -60, life: 1.1, delay: 0.1 + index * 0.07 }));
			column.timeline = anim
				.timeline({ skippable: false })
				.to(column, { rise: 0, duration: 0.5, ease: EASE.in })
				.to(column, { power: 0, duration: 0.6, ease: EASE.inOut }, 0.05);
		}
	};

	$effect(() => {
		const active = new Set(reels);
		columns.forEach((column, reel) => {
			if (active.has(reel) && !column.on) start(column);
			else if (!active.has(reel) && column.on) stop(column, reel);
		});
	});

	const holder = new PIXI.Container();
	make(holder);
	let humming = false;
	onDestroy(() => holder.destroy({ children: true }));

	anim.tick((dt, time) => {
		let hum = 0;
		columns.forEach((column, reel) => {
			const live = column.power > 0.003 || column.rise > 0.003;
			column.root.visible = live;
			stage.state.tremble[reel] = column.on ? column.power : 0;
			if (!live) return;
			hum = Math.max(hum, column.on ? column.power : 0);
			// fire never burns evenly: two beats and a fast shiver
			const flicker = 0.78 + 0.14 * Math.sin(time * 9 + column.phase) + 0.08 * Math.sin(time * 23.7 + column.phase * 3);
			const height = BOARD_UNITS.height * 1.06 * column.rise;
			column.wide.width = CELL * (1.5 + 0.3 * column.burst);
			column.wide.height = height;
			column.wide.alpha = Math.min(1, column.power * (0.95 * flicker + column.burst * 0.5));
			column.core.width = CELL * (0.8 + 0.08 * Math.sin(time * 5 + column.phase) + 0.9 * column.burst);
			column.core.height = height * (0.9 + 0.06 * Math.sin(time * 6.1 + column.phase));
			column.core.alpha = Math.min(1, column.power * (0.8 * flicker + column.burst * 0.6));
			column.foot.width = CELL * 2.4;
			column.foot.height = CELL * 1.1;
			column.foot.alpha = column.power * 0.6 * flicker;
			// trembling slabs: their seams glow and jitter
			column.seams.forEach((seam, row) => {
				const reached = Math.max(0, Math.min(1, column.rise * ROWS - (ROWS - 1 - row)));
				seam.width = seam.height = CELL * 1.28;
				seam.x = Math.sin(time * 61 + row * 2.1 + column.phase) * 0.9 * column.power;
				seam.alpha = column.power * reached * (0.32 + 0.2 * Math.sin(time * 13 + row * 1.7 + column.phase));
			});
			if (!column.on) return;
			column.sparkIn -= dt;
			if (column.sparkIn <= 0) {
				column.sparkIn = rand(0.03, 0.09);
				const x = reel * CELL + CELL / 2 + rand(-40, 40);
				stage.emit('fx_spark.png', { layer: 'under', x, y: BOARD_UNITS.height - rand(0, 60), vx: rand(-20, 20), vy: -rand(380, 760), drag: 0.4, align: true, from: rand(10, 20), to: 6, life: rand(0.5, 0.9), tint: PAL.ember3, fadeIn: 0.1, fadeOut: 0.6 });
				// fire climbs the column from the coals
				if (Math.random() < 0.55) {
					const size = rand(60, 96) * column.rise;
					stage.emit(stage.frames('fx_flame_', 24), { layer: 'under', x: reel * CELL + CELL / 2 + rand(-30, 30), y: BOARD_UNITS.height + 8 - rand(0, 40), vy: -rand(160, 420), from: size, to: size * 0.6, life: rand(0.7, 1.1), fps: 24, loop: true, alpha: 0.85, fadeIn: 0.15, fadeOut: 0.45 });
				}
				if (Math.random() < 0.35) stage.emit('fx_ember_dot.png', { x, y: BOARD_UNITS.height - rand(0, 200), vx: rand(-25, 25), vy: -rand(120, 260), from: rand(4, 8), to: 2, life: rand(0.8, 1.3), tint: PAL.ember3, fadeIn: 0.15, fadeOut: 0.5 });
			}
		});
		// the whole bed hums while a reel is awaited
		if (hum > 0.01) {
			context.stateGame.shake.x = Math.sin(time * 47) * 0.7 * hum;
			context.stateGame.shake.y = Math.cos(time * 53) * 0.5 * hum;
			humming = true;
		} else if (humming) {
			humming = false;
			context.stateGame.shake.x = 0;
			context.stateGame.shake.y = 0;
		}
	});
</script>

<BoardContainer>
	<Attach node={holder} />
</BoardContainer>
