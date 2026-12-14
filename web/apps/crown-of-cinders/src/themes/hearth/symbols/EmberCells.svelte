<script lang="ts">
	// THE EMBER CELLS and the board's effect stage. A slab of the bed that has become a multiplier
	// (x2..x256) cracks and glows hotter with each step. Mounted twice by the Scene:
	//   layer="under"  below the symbols: shows stage.under (ember slabs, glow, cell highlights, ghosts)
	//   layer="over"   above the symbols: shows stage.over (multiplier numbers, sparks, dust, rings)
	//                  and RUNS everything: steps the stage, watches stateGame.embers, handles events.
	// Plain Pixi (30 cells, each a handful of sprites made once). Reads stateGame.embers[reel][row]
	// (0 = cold); handles 'stageCast' (heat runs to cells that are about to light) and broadcasts
	// 'fxEmber' when a cell changes (the audio map listens). Nothing here is awaited.
	//
	// Per cell, bottom to top:   under: slab (previous state, crossfading) > slab > additive glow pass
	//                                   > dark pool under the symbol (so a symbol on a white-hot slab reads)
	//                            over:  heat halo (x64+) > forged plate > number in type_mult glyphs
	import { onDestroy } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../../../game/context';
	import { CAST_LANDS } from '../../../game/constants';
	import { createAnim, EASE } from '../anim';
	import { cellCentre, CELL } from '../layout';
	import { PAL } from '../palette';
	import { stage, rand } from './stage';

	type Props = { layer: 'under' | 'over' };
	const props: Props = $props();
	const context = getContext();
	const anim = createAnim();
	const tex = (key: string) => (context.stateApp.loadedAssets[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;
	stage.setTextures(tex);

	const layer = props.layer === 'under' ? stage.under : stage.over;
	getContextParent().addToParent(layer);
	onDestroy(() => layer.parent?.removeChild(layer));

	const STATES = [2, 4, 8, 16, 32, 64, 128, 256];
	const LADDER = [2, 3, 5, 10, 20, 50, 128, 256]; // the values the math uses: one rendered state each
	const stateOf = (value: number) => (LADDER.includes(value) ? LADDER.indexOf(value) : Math.max(0, Math.min(7, Math.round(Math.log2(Math.max(2, value))) - 1)));
	const SLAB = CELL * 1.28; // 256 px frames, 200 px = one cell
	const GLYPH_H = 25;
	const TINTS = [PAL.ember1, PAL.ember1, PAL.ember2, PAL.ember2, PAL.ember3, PAL.ember3, PAL.white, PAL.white];

	type Cell = {
		reel: number;
		row: number;
		x: number;
		y: number;
		value: number; // what is drawn
		level: number; // 0..7
		phase: number;
		slab: PIXI.Sprite;
		previous: PIXI.Sprite;
		glow: PIXI.Sprite;
		pool: PIXI.Sprite;
		halo: PIXI.Sprite;
		label: PIXI.Container;
		plate: PIXI.Sprite;
		glyphs: PIXI.Sprite[];
		// animated values
		on: number; // 0 cold .. 1 lit
		mix: number; // crossfade previous -> slab
		flash: number; // extra glow after a step
		pop: number; // scale of the number
		white: number; // number flashes white as it changes
		moteIn: number;
		timeline: ReturnType<typeof anim.timeline> | null;
	};

	if (props.layer === 'over') {
		const REELS = context.stateGame.embers.length;
		const ROWS = context.stateGame.embers[0].length;
		const cells: Cell[] = [];
		const sprite = (key: string, parent: PIXI.Container, add = false) => {
			const item = new PIXI.Sprite(tex(key));
			item.anchor.set(0.5);
			if (add) item.blendMode = 'add';
			item.visible = false;
			parent.addChild(item);
			return item;
		};
		for (let reel = 0; reel < REELS; reel += 1) {
			for (let row = 0; row < ROWS; row += 1) {
				const centre = cellCentre(reel, row);
				const previous = sprite('scene_ember_x2.png', stage.cellsUnder);
				const slab = sprite('scene_ember_x2.png', stage.cellsUnder);
				const glow = sprite('scene_ember_glow_x2.png', stage.cellsUnder, true);
				const pool = sprite('fx_glow.png', stage.cellsUnder);
				const halo = sprite('fx_glow.png', stage.cellsOver, true);
				const label = new PIXI.Container();
				const plate = new PIXI.Sprite(tex('scene_ember_plate.png'));
				plate.anchor.set(0.5);
				label.addChild(plate);
				label.visible = false;
				stage.cellsOver.addChild(label);
				pool.tint = 0x0a0606;
				[previous, slab, glow, pool, halo].forEach((item) => item.position.set(centre.x, centre.y));
				cells.push({ reel, row, ...centre, value: 0, level: 0, phase: Math.random() * 6.28, slab, previous, glow, pool, halo, label, plate, glyphs: [], on: 0, mix: 1, flash: 0, pop: 1, white: 0, moteIn: rand(0, 1), timeline: null });
			}
		}
		onDestroy(() => {
			stage.cellsUnder.removeChildren().forEach((child) => child.destroy({ children: true }));
			stage.cellsOver.removeChildren().forEach((child) => child.destroy({ children: true }));
			stage.clear();
		});

		// the number: 'x' and digits from the forged type_mult set, right-aligned in the cell's lower corner
		const write = (cell: Cell, value: number) => {
			const text = `x${value}`;
			while (cell.glyphs.length < text.length) {
				const glyph = new PIXI.Sprite();
				glyph.anchor.set(0.5);
				cell.label.addChild(glyph);
				cell.glyphs.push(glyph);
			}
			let width = 0;
			const widths: number[] = [];
			[...text].forEach((char, index) => {
				const glyph = cell.glyphs[index];
				glyph.texture = tex(`type_mult_00${char === 'x' ? '78' : `3${char}`}.png`);
				const scale = ((text.length > 3 ? GLYPH_H : GLYPH_H + 4) * (char === 'x' ? 0.8 : 1)) / (glyph.texture.orig.height || 196);
				glyph.scale.set(scale);
				const advance = (glyph.texture.orig.width || 125) * scale * 0.8;
				widths.push(advance);
				width += advance;
			});
			cell.glyphs.forEach((glyph, index) => (glyph.visible = index < text.length));
			let x = -width / 2;
			[...text].forEach((char, index) => {
				cell.glyphs[index].position.set(x + widths[index] / 2, char === 'x' ? 2 : 0);
				x += widths[index];
			});
			cell.plate.width = width + 16;
			cell.plate.height = (text.length > 3 ? GLYPH_H : GLYPH_H + 4) + 7;
			// lower right corner, clear of the symbol's centre; wide numbers move in so they never leave the cell
			cell.label.position.set(cell.x + CELL / 2 - 5 - (width + 10) / 2, cell.y + CELL / 2 - 16);
		};

		const change = (cell: Cell, value: number, delay: number) => {
			const before = cell.value;
			cell.value = value;
			const { x, y } = cell;
			if (cell.timeline) anim.kill(cell.timeline);
			if (value <= 0) {
				// COOLING at the end of the round: the heat drains, the number sinks, a breath of smoke
				const tl = anim.timeline({ delay });
				cell.timeline = tl;
				tl.to(cell, { pop: 0, duration: 0.22, ease: EASE.anticipate })
					.to(cell, { on: 0, flash: 0, duration: 0.7, ease: EASE.inOut }, 0)
					.call(() => stage.smoke(x, y - 4, { size: 70 + cell.level * 6, alpha: 0.22 + cell.level * 0.03, vy: -45, life: 1.1 }), [], 0.12);
				return;
			}
			const level = stateOf(value);
			const hot = level / 7;
			const start = () => {
				cell.previous.texture = cell.slab.texture;
				cell.level = level;
				cell.slab.texture = tex(`scene_ember_x${STATES[level]}.png`);
				cell.glow.texture = tex(`scene_ember_glow_x${STATES[level]}.png`);
				cell.mix = before > 0 ? 0 : 1;
				context.eventEmitter.broadcast({ type: 'fxEmber', x, y, value });
				const tint = TINTS[level];
				if (before <= 0) {
					// IGNITE: the slab cracks open from cold
					cell.on = 0;
					cell.pop = 0;
					write(cell, value);
					stage.flash(x, y, 170, tint, { alpha: 0.8, life: 0.4 });
					stage.ring(x, y, 150, { tint, alpha: 0.7 });
					stage.debris(x, y + 10, 3, 0.8);
					stage.sparks(x, y, 6, { tint: PAL.ember3, speed: [120, 280], up: 80 });
				} else {
					// STEP UP: crack, flare, ring; the old number is punched out by the new one
					stage.flash(x, y, 190 + 90 * hot, tint, { alpha: 0.9, life: 0.4 + 0.2 * hot });
					stage.flash(x, y, 90, PAL.white, { alpha: 0.5 + 0.4 * hot, life: 0.2 });
					stage.ring(x, y, 170 + 130 * hot, { tint, alpha: 0.85 });
					if (level >= 4) stage.ring(x, y, 240 + 160 * hot, { tint: PAL.ember1, alpha: 0.5, delay: 0.08, life: 0.55 });
					stage.debris(x, y + 6, 3 + Math.round(4 * hot), 0.9 + 0.5 * hot);
					stage.sparks(x, y, 6 + Math.round(12 * hot), { tint: PAL.ember3, speed: [140, 300 + 240 * hot], up: 90 });
					if (level >= 5) {
						stage.motes(x, y - 20, 6, PAL.ember3, 40);
						stage.shake(1.2 + (level - 5) * 1.3, 0.28);
						stage.state.bedFlare = Math.max(stage.state.bedFlare, 0.3 + 0.2 * (level - 5));
					}
				}
			};
			const tl = anim.timeline({ delay });
			cell.timeline = tl;
			tl.call(start)
				.to(cell, { mix: 1, on: 1, duration: 0.18, ease: EASE.inOut })
				.fromTo(cell, { flash: 1.6 }, { flash: 0, duration: 0.75, ease: EASE.linger }, 0)
				.fromTo(cell, { white: 1 }, { white: 0, duration: 0.5, ease: EASE.outSoft }, 0.08);
			if (before <= 0) tl.to(cell, { pop: 1, duration: 0.4, ease: 'back.out(2.6)' }, 0.08);
			else {
				// anticipation -> punch -> settle
				tl.to(cell, { pop: 0.72, duration: 0.07, ease: EASE.in }, 0)
					.call(() => write(cell, value), [], 0.07)
					.to(cell, { pop: 1.75 + 0.35 * hot, duration: 0.1, ease: EASE.out }, 0.07)
					.to(cell, { pop: 1, duration: 0.55, ease: EASE.settle }, 0.17);
			}
		};

		const draw = (cell: Cell, time: number, dt: number) => {
			const lit = cell.on > 0.002;
			cell.slab.visible = cell.glow.visible = lit;
			cell.previous.visible = lit && cell.mix < 0.999;
			cell.label.visible = cell.pop > 0.01 && (cell.value > 0 || lit);
			const hot = cell.level / 7;
			cell.pool.visible = lit && cell.level >= 3;
			cell.halo.visible = lit && cell.level >= 5;
			if (!lit) return;
			const kick = 1 + cell.flash * 0.03;
			cell.slab.width = cell.slab.height = SLAB * kick;
			cell.previous.width = cell.previous.height = SLAB;
			cell.glow.width = cell.glow.height = SLAB * kick;
			cell.slab.alpha = cell.on * cell.mix;
			cell.previous.alpha = cell.on;
			// slow +-12 % pulse, faster for hotter states, each cell out of step
			const pulse = 1 + 0.12 * Math.sin(time * (1.6 + 2.6 * hot) + cell.phase) + 0.04 * Math.sin(time * 7.3 + cell.phase * 2);
			cell.glow.alpha = Math.min(1, cell.on * ((0.5 + 0.25 * hot) * pulse + cell.flash * 0.6));
			// a symbol on a bright slab stands on a dark pool
			cell.pool.width = cell.pool.height = CELL * 1.2;
			cell.pool.alpha = cell.on * Math.min(1, Math.max(0, (cell.level - 2) / 4)) * 0.92;
			if (cell.halo.visible) {
				// x64 and up radiates: a halo over its neighbours, flames licking its edge, rising motes
				cell.halo.tint = cell.level >= 7 ? PAL.ember3 : PAL.ember1;
				cell.halo.width = cell.halo.height = CELL * (2.1 + 0.5 * (cell.level - 5)) * (0.96 + 0.04 * pulse);
				cell.halo.alpha = cell.on * (0.1 + 0.06 * (cell.level - 5)) * pulse;
				cell.moteIn -= dt * (1 + (cell.level - 5) * 0.8);
				if (cell.moteIn <= 0) {
					cell.moteIn = rand(0.16, 0.42);
					stage.emit('fx_ember_dot.png', { x: cell.x + rand(-44, 44), y: cell.y + rand(-46, 30), vx: rand(-12, 12), vy: rand(-80, -40), gravity: -40, from: rand(4, 8), to: 2, life: rand(0.7, 1.2), tint: PAL.ember3, fadeIn: 0.2, fadeOut: 0.5 });
					if (Math.random() < 0.3 + 0.2 * (cell.level - 5)) {
						stage.emit(stage.frames('fx_flame_', 24), { layer: 'under', x: cell.x + rand(-38, 38), y: cell.y - 40, from: 26, to: 34 + 6 * (cell.level - 5), life: rand(0.6, 0.9), fps: 24, loop: true, alpha: 0.8, fadeIn: 0.25, fadeOut: 0.5 });
					}
				}
			}
			cell.label.scale.set(cell.pop);
		};

		anim.tick((dt, time) => {
			stage.state.focusTarget = context.stateGame.winFocus ? 1 : 0;
			stage.update(dt);
			// what changed since the last frame: many at once (feature start, the Phoenix) run as a wave
			const changed: [Cell, number][] = [];
			for (const cell of cells) {
				const value = context.stateGame.embers[cell.reel][cell.row];
				if (value !== cell.value) changed.push([cell, value]);
			}
			const wave = changed.length > 4;
			changed.forEach(([cell, value]) => change(cell, value, wave ? (cell.reel + cell.row) * 0.03 : 0));
			for (const cell of cells) draw(cell, time, dt);
		});

		// big moments jolt the whole board
		const off = stage.on('shake', ({ intensity, duration }) => anim.shake(context.stateGame.shake, { intensity, duration }));
		onDestroy(off);

		context.eventEmitter.subscribeOnMount({
			// HEAT RUNS THROUGH THE BED to the cells and arrives as they light (book rows: 1 = top row in view)
			stageCast: ({ cells: targets, power, win }) => {
				const seconds = CAST_LANDS[power] / 1000;
				targets.forEach((target) => {
					const { x, y } = cellCentre(target.reel, target.row - 1);
					stage.emit('fx_glow.png', { layer: 'under', x, y, from: 50, to: 150, life: seconds + 0.25, alpha: win ? 0.35 : 0.7, tint: PAL.ember1, fadeIn: 0.75, fadeOut: 0.8 });
					if (win) return;
					stage.emit('scene_cell_win.png', { layer: 'under', x, y, from: 128, life: seconds + 0.3, alpha: 0.7, tint: PAL.ember2, fadeIn: 0.7, fadeOut: 0.8 });
					// sparks drawn in from the coals below
					for (let index = 0; index < 4 + power * 2; index += 1) {
						const angle = Math.PI / 2 + rand(-1.1, 1.1);
						const distance = rand(60, 110);
						const life = seconds * rand(0.7, 1);
						stage.emit('fx_spark.png', { x: x + Math.cos(angle) * distance, y: y + Math.sin(angle) * distance, vx: (-Math.cos(angle) * distance) / life, vy: (-Math.sin(angle) * distance) / life, align: true, from: 16, to: 8, life, delay: seconds - life, tint: PAL.ember3, fadeIn: 0.3, fadeOut: 0.85 });
					}
				});
			},
			// the symbols report their own impact to the stage (they know how hard they fell)
			fxLand: () => {},
			specialLand: ({ name, count }) => (stage.state.special[name] = count),
		});
	}
</script>
