<script lang="ts" module>
	import type * as PIXI_TYPES from 'pixi.js';

	// KingLayer.svelte lends him two higher layers: "over" is above the board, where the embers he
	// flicks fly; "front" is above the veil of the big win banner, where he celebrates.
	export const kingStage: { front: PIXI_TYPES.Container | null; over: PIXI_TYPES.Container | null } = { front: null, over: null };
</script>

<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';
	import { stateBet, stateBetDerived } from 'state-shared';

	import { getContext } from '../../game/context';
	import { SYMBOL_SIZE, BOARD_SIZES, KING_CAST_AT, KING_CAST_FLIGHT } from '../../game/constants';
	import type { Position } from '../../game/types';
	import rig from '$themeStatic/assets/sprites/king_rig.json';
	import { LAYOUTS, type LayoutType } from './layout';
	import { PAL, approach, clamp, lerp, mixColor, random, smooth, spring } from './kit';

	// The Ash King of the garden: a small old king with a crown full of fire, who tends the cinders
	// with a fire iron. He is a jointed puppet (king_rig.json lists the parts and their joints) and
	// everything he does is worked out here, frame by frame.
	//   at rest      he breathes, blinks, shifts his weight, and now and then taps the iron on his stone
	//   a spin       he plants the iron and turns his eyes to the board until the round is over
	//   a win        he hooks embers out of the air with the iron and flicks them onto the winning
	//                cells, harder for bigger wins; the cells light where they land
	//   a near miss  a reel still turning with the bonus in reach: he leans in, brows up, fire climbing
	//   a Crown      his fire jumps with every Crown that lands
	//   free spins   won: he leaps with both arms up. During them the garden is dark and he is the light
	//   a Phoenix    he thrusts the iron at the sky
	//   a big win    he bounces for as long as the banner is up
	// The fire in his crown is a gauge: it stands higher with every lit cell and with how hot the
	// hottest is. His beard, cloak and crown are not posed: they trail behind him on springs.
	type Channels = Record<string, number>;
	type Move = { length: number; big?: boolean; loop?: boolean; keys: Record<string, number[][]> };

	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;
	const radians = (degrees: number) => (degrees * Math.PI) / 180;

	// [ms, value] keys; every move starts and ends at rest. Angles in degrees: an arm's angle is how
	// far it is raised outward, the iron's is how far its hook leans toward the board.
	const MOVES: Record<string, Move> = {
		plant: {
			length: 520,
			keys: {
				'iron.lift': [[0, 0], [150, 34], [250, 38], [330, -5], [420, 2], [520, 0]],
				armR: [[0, 0], [150, 12], [330, -2], [520, 0]],
				'head.turn': [[0, 0], [200, 5], [520, 0]],
				squash: [[0, 0], [330, 0], [380, 0.035], [520, 0]],
			},
		},
		tap: {
			length: 900,
			keys: {
				'iron.lift': [[0, 0], [140, 20], [230, -3], [330, 0], [470, 16], [560, -3], [680, 0]],
				armR: [[0, 0], [140, 7], [230, -1], [470, 6], [560, -1], [680, 0]],
				'head.turn': [[0, 0], [200, 6], [700, 6], [900, 0]],
				brow: [[0, 0], [200, 3], [700, 3], [900, 0]],
			},
		},
		cast_1: {
			length: 640,
			keys: {
				'iron.turn': [[0, 0], [150, -16], [240, 34], [380, 10], [640, 0]],
				'iron.lift': [[0, 0], [150, 26], [240, 44], [420, 12], [640, 0]],
				armR: [[0, 0], [150, 16], [240, 44], [420, 14], [640, 0]],
				'head.turn': [[0, 0], [240, 6], [640, 0]],
				brow: [[0, 0], [240, 5], [640, 0]],
			},
		},
		cast_2: {
			length: 760,
			keys: {
				'iron.turn': [[0, 0], [190, -26], [300, 54], [440, 22], [760, 0]],
				'iron.lift': [[0, 0], [190, 40], [300, 70], [480, 20], [760, 0]],
				armR: [[0, 0], [190, 26], [300, 74], [480, 24], [760, 0]],
				armL: [[0, 0], [190, 10], [300, 26], [760, 0]],
				lean: [[0, 0], [190, -3], [300, 4.5], [760, 0]],
				hop: [[0, 0], [200, 0], [300, 16], [400, 0]],
				squash: [[0, 0], [190, 0.04], [300, -0.03], [420, 0.04], [560, 0]],
				'head.turn': [[0, 0], [300, 8], [760, 0]],
				brow: [[0, 0], [300, 7], [760, 0]],
			},
		},
		cast_3: {
			length: 1040,
			keys: {
				'iron.turn': [[0, 0], [340, -40], [520, 72], [680, 30], [1040, 0]],
				'iron.lift': [[0, 0], [340, 70], [520, 96], [720, 30], [1040, 0]],
				armR: [[0, 0], [340, 50], [520, 104], [720, 40], [1040, 0]],
				armL: [[0, 0], [340, 34], [520, 70], [720, 20], [1040, 0]],
				lean: [[0, 0], [340, -6], [520, 7], [1040, 0]],
				hop: [[0, 0], [380, 0], [520, 44], [660, 0]],
				squash: [[0, 0], [340, 0.07], [520, -0.05], [690, 0.07], [860, 0]],
				'head.turn': [[0, 0], [520, 10], [1040, 0]],
				brow: [[0, 0], [340, -4], [520, 9], [1040, 0]],
				fire: [[0, 0], [520, 0.5], [1040, 0]],
			},
		},
		// free spins are won: three leaps with both arms up and the iron overhead
		trigger: {
			length: 1900,
			big: true,
			keys: {
				hop: [[0, 0], [120, 0], [330, 86], [540, 0], [600, 0], [800, 70], [1000, 0], [1060, 0], [1250, 52], [1440, 0]],
				squash: [[0, 0], [120, 0.09], [330, -0.06], [560, 0.1], [800, -0.05], [1020, 0.09], [1250, -0.04], [1460, 0.07], [1700, 0]],
				armR: [[0, 0], [120, 10], [330, 128], [1440, 118], [1900, 0]],
				armL: [[0, 0], [120, 10], [330, 132], [540, 116], [800, 134], [1000, 116], [1250, 132], [1440, 110], [1900, 0]],
				'iron.turn': [[0, 0], [330, -14], [800, 10], [1250, -8], [1900, 0]],
				'iron.lift': [[0, 0], [330, 150], [1440, 140], [1900, 0]],
				brow: [[0, 0], [330, 12], [1500, 10], [1900, 0]],
				fire: [[0, 0], [330, 1], [1500, 0.8], [1900, 0]],
			},
		},
		// a Phoenix lands: the iron goes up at the sky and holds
		phoenix: {
			length: 1300,
			big: true,
			keys: {
				armR: [[0, 0], [220, 20], [420, 138], [950, 132], [1300, 0]],
				'iron.turn': [[0, 0], [220, 18], [420, -16], [950, -12], [1300, 0]],
				'iron.lift': [[0, 0], [420, 170], [950, 160], [1300, 0]],
				armL: [[0, 0], [420, 30], [950, 26], [1300, 0]],
				hop: [[0, 0], [260, 0], [420, 30], [580, 0]],
				squash: [[0, 0], [220, 0.06], [420, -0.05], [600, 0.06], [760, 0]],
				'head.turn': [[0, 0], [420, -6], [950, -6], [1300, 0]],
				brow: [[0, 0], [420, 12], [950, 10], [1300, 0]],
				fire: [[0, 0], [420, 1.2], [950, 1], [1300, 0]],
			},
		},
		// the big win banner: he bounces, arms up, for as long as it shows
		bounce: {
			length: 760,
			big: true,
			loop: true,
			keys: {
				hop: [[0, 0], [90, 0], [300, 62], [520, 0], [760, 0]],
				squash: [[0, 0.06], [90, 0.09], [300, -0.05], [540, 0.1], [760, 0.06]],
				armR: [[0, 118], [300, 134], [540, 108], [760, 118]],
				armL: [[0, 120], [300, 136], [540, 106], [760, 120]],
				'iron.turn': [[0, -10], [300, 12], [760, -10]],
				'iron.lift': [[0, 140], [300, 156], [760, 140]],
				brow: [[0, 11], [760, 11]],
				fire: [[0, 0.9], [760, 0.9]],
			},
		},
		// a Crown lands: a start, brows up
		start: {
			length: 420,
			keys: {
				hop: [[0, 0], [120, 12], [240, 0]],
				squash: [[0, 0], [60, 0.03], [120, -0.02], [260, 0.03], [420, 0]],
				brow: [[0, 0], [100, 10], [300, 8], [420, 0]],
			},
		},
	};
	const CASTS = ['cast_1', 'cast_2', 'cast_3'] as const;

	const sample = (track: number[][], at: number) => {
		if (at <= track[0][0]) return track[0][1];
		for (let index = 1; index < track.length; index += 1) {
			const [time1, value1] = track[index];
			if (at <= time1) {
				const [time0, value0] = track[index - 1];
				return lerp(value0, value1, smooth((at - time0) / (time1 - time0 || 1)));
			}
		}
		return track[track.length - 1][1];
	};

	// --- the puppet -------------------------------------------------------------------------
	const home = new PIXI.Container();
	const root = new PIXI.Container(); // at his feet
	const boltLayer = new PIXI.Container(); // embers in flight, in the units of the main area
	const part = (name: string) => {
		const entry = (rig.parts as Record<string, { anchor: number[]; at: number[] }>)[`${name}.png`];
		const item = new PIXI.Sprite(texture(`${name}.png`));
		item.anchor.set(entry.anchor[0], entry.anchor[1]);
		item.position.set(entry.at[0], entry.at[1]);
		return Object.assign(item, { rest: { x: entry.at[0], y: entry.at[1] } });
	};
	const [neckX, neckY] = rig.neck;
	const headPart = (name: string) => {
		const item = part(name);
		item.rest.x -= neckX;
		item.rest.y -= neckY;
		item.position.set(item.rest.x, item.rest.y);
		return item;
	};

	const aura = new PIXI.Sprite(texture('g_glow.png'));
	aura.anchor.set(0.5);
	aura.blendMode = 'add';
	aura.tint = PAL.lava1;
	aura.position.set(0, -300);
	const shadow = part('k_shadow');
	const figure = new PIXI.Container(); // everything that leaves the ground when he hops
	const cloak = part('k_cloak');
	const bootL = part('k_boot_l');
	const bootR = part('k_boot_r');
	const tunic = part('k_tunic');
	const armL = part('k_arm_l');
	const armR = part('k_arm_r');
	const iron = part('k_poker');
	const ironGlow = new PIXI.Sprite(texture('g_glow.png'));
	ironGlow.anchor.set(0.5);
	ironGlow.blendMode = 'add';
	ironGlow.tint = PAL.lava2;
	const collar = part('k_collar');
	const head = new PIXI.Container();
	head.position.set(neckX, neckY);
	const skull = headPart('k_head');
	const eyeL = headPart('k_eye_l');
	const eyeR = headPart('k_eye_r');
	const lidL = headPart('k_lid_l');
	const lidR = headPart('k_lid_r');
	const beard = headPart('k_beard');
	const nose = headPart('k_nose');
	const browL = headPart('k_brow_l');
	const browR = headPart('k_brow_r');
	const crown = headPart('k_crown');
	const eyeGlow = [eyeL, eyeR].map((eye) => {
		const item = new PIXI.Sprite(texture('g_glow.png'));
		item.anchor.set(0.5);
		item.blendMode = 'add';
		item.tint = PAL.lava2;
		item.position.set(eye.rest.x, eye.rest.y);
		item.width = item.height = 110;
		return item;
	});
	// the fire in his crown: three tongues, each a brighter core inside a wider flame
	const fire = (rig.crown_fire as number[][]).map(([x, y, width, height], index) => {
		const make = () => {
			const item = new PIXI.Sprite(texture('g_flame_0.png'));
			item.anchor.set(0.5, 0.95);
			item.position.set(x - neckX, y - neckY + 8);
			item.rotation = x < -10 ? -0.2 : x > 10 ? 0.18 : 0;
			return item;
		};
		return { flame: make(), width, height, phase: index * 2.3 };
	});
	const fireGlow = new PIXI.Sprite(texture('g_glow.png'));
	fireGlow.anchor.set(0.5);
	fireGlow.blendMode = 'add';
	fireGlow.tint = PAL.lava2;
	fireGlow.position.set(0, -240);
	head.addChild(skull, eyeL, eyeR, lidL, lidR, ...eyeGlow, beard, nose, browL, browR, fireGlow, ...fire.map((entry) => entry.flame), crown);
	figure.addChild(cloak, bootL, bootR, tunic, armL, iron, ironGlow, armR, collar, head);
	root.addChild(aura, shadow, figure);
	home.addChild(root);
	lidL.visible = lidR.visible = false;

	const [handX, handY] = rig.hand_r; // from his feet, with the arm at rest
	const shoulder = { x: armR.rest.x, y: armR.rest.y };
	const [tipX, tipY] = rig.poker_tip; // from the grip, with the iron upright

	// --- sparks and embers --------------------------------------------------------------------
	type Bit = { item: PIXI.Sprite; age: number; life: number; x: number; y: number; vx: number; vy: number; gravity: number; size: number; grow: number };
	const bits: Bit[] = [];
	const bit = (key: string, x: number, y: number, options: Partial<Bit> & { tint?: number; add?: boolean }) => {
		let entry = bits.find((item) => item.age >= item.life);
		if (!entry) {
			if (bits.length >= 160) return;
			const item = new PIXI.Sprite();
			item.anchor.set(0.5);
			boltLayer.addChild(item);
			entry = { item } as Bit;
			bits.push(entry);
		}
		Object.assign(entry, { age: 0, life: 0.5, x, y, vx: 0, vy: 0, gravity: 0, size: 12, grow: -0.8, ...options });
		entry.item.texture = texture(key);
		entry.item.tint = options.tint ?? 0xffffff;
		entry.item.blendMode = options.add === false ? 'normal' : 'add';
	};
	type Bolt = { coal: PIXI.Sprite; glow: PIXI.Sprite; from: { x: number; y: number }; to: { x: number; y: number }; wait: number; age: number; flight: number; arc: number; size: number };
	const bolts: Bolt[] = [];

	// --- what he is doing -----------------------------------------------------------------------
	let placement = LAYOUTS.desktop.king;
	let pose: { move: Move; elapsed: number; speed: number } | null = null;
	let aimed: { cells: Position[]; power: 1 | 2 | 3; at: number } | null = null;
	let watching = false;
	let gloating = false;
	let surge = 0; // extra fire that dies away
	let blink = 2;
	let blinkFor = 0;
	let fidget = 6;
	let glance = 0;
	let glanceIn = 3;
	let time = 0;
	let watchMix = 0;
	let darkMix = 0;
	let nearMix = 0;
	let fireLevel = 0.3;
	let lastHop = 0;
	const beardSwing = spring(90, 9);
	const cloakSwing = spring(60, 8);
	const crownBob = spring(160, 10);

	const start = (name: string, speed = 1) => {
		pose = { move: MOVES[name], elapsed: 0, speed };
	};
	const busy = () => !!pose && !!pose.move.big;

	const cellPoint = (cell: Position) => {
		const board = context.stateGameDerived.boardLayout();
		return {
			x: board.x + ((cell.reel + 0.5) * SYMBOL_SIZE - BOARD_SIZES.width / 2) * board.scale,
			y: board.y + ((cell.row - 0.5) * SYMBOL_SIZE - BOARD_SIZES.height / 2) * board.scale,
		};
	};
	const tipPoint = () => {
		const point = boltLayer.toLocal(iron.toGlobal({ x: tipX + 26, y: tipY + 10 }));
		return { x: point.x, y: point.y };
	};

	// embers leave the hook of the iron and arc over to the cells
	const launch = (cells: Position[], power: 1 | 2 | 3) => {
		const speed = stateBetDerived.timeScale();
		const from = tipPoint();
		const flight = KING_CAST_FLIGHT[power] / 1000 / speed;
		cells.forEach((cell, index) => {
			const coal = new PIXI.Sprite(texture('g_ember.png'));
			const glow = new PIXI.Sprite(texture('g_glow.png'));
			[coal, glow].forEach((item) => {
				item.anchor.set(0.5);
				item.blendMode = 'add';
				item.visible = false;
			});
			glow.tint = PAL.lava1;
			boltLayer.addChild(glow, coal);
			const to = cellPoint(cell);
			// later embers leave a touch later and fly a touch faster, so all of them land together
			const wait = Math.min(0.12, index * 0.012) / speed;
			bolts.push({ coal, glow, from, to, wait, age: 0, flight: flight - wait, arc: random(50, 110) + Math.abs(to.x - from.x) * 0.12, size: 16 + power * 5 });
		});
		for (let index = 0; index < 5 + power * 3; index += 1) {
			bit('g_ember.png', from.x, from.y, { vx: random(-60, 220), vy: random(-240, -40), gravity: 500, life: random(0.3, 0.6), size: random(6, 12) });
		}
		surge = Math.max(surge, 0.25 * power);
	};

	const cast = ({ cells, power }: { cells: Position[]; power: 1 | 2 | 3 }) => {
		// embers he was about to flick are not lost when the next win comes straight after
		if (aimed) launch(aimed.cells, aimed.power);
		aimed = null;
		// in the middle of a leap he does not break off: the embers simply leave the iron
		if (busy()) {
			launch(cells, power);
			return;
		}
		start(CASTS[power - 1], stateBetDerived.timeScale());
		aimed = { cells, power, at: KING_CAST_AT[power] };
	};

	context.eventEmitter.subscribeOnMount({
		kingPose: ({ name }) => {
			if (name === 'round_end') watching = false;
			else if (name === 'spin') {
				watching = true;
				if (!busy() && !aimed) start('plant', stateBetDerived.timeScale());
			} else if (name === 'trigger') start('trigger');
			else if (name === 'phoenix') {
				surge = 1.2;
				start('phoenix');
			} else if (name === 'win_big') {
				gloating = true;
				start('bounce');
			}
		},
		kingCast: (emitterEvent) => cast(emitterEvent),
		kingScatter: () => {
			surge = Math.max(surge, 0.8);
			if (!busy() && !aimed) start('start');
		},
		winHide: () => {
			gloating = false;
			if (pose?.move.loop) pose = null;
		},
	});

	getContextParent().addToParent(home);

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			// in front of the veil while the big win banner is up; his embers always fly above the board
			// (he steps forward only once the banner has faded in: inside a fading layer he would turn to glass)
			let frontAlpha = 1;
			for (let node: PIXI.Container | null = kingStage.front; node; node = node.parent) frontAlpha *= node.alpha;
			const stage = (gloating && frontAlpha > 0.98 ? kingStage.front : null) ?? home;
			const top = kingStage.over ?? home;
			if (root.parent !== stage) stage.addChild(root);
			if (boltLayer.parent !== top) top.addChild(boltLayer);

			const delta = Math.min(ticker.deltaMS, 50);
			const seconds = delta / 1000;
			// moves keep to the clock even when frames are slow, so his embers land when the game expects
			const clock = Math.min(ticker.deltaMS, 250);
			time += seconds;

			const type = context.stateLayoutDerived.layoutType() as LayoutType;
			placement = LAYOUTS[type].king;
			root.position.set(placement.x, placement.y);
			root.scale.set(placement.scale);

			const dark = context.stateGame.gameType === 'freegame';
			const near = context.stateGame.board.some((reel) => reel.reelState.anticipating);
			darkMix = approach(darkMix, dark ? 1 : 0, 2.4, seconds);
			watchMix = approach(watchMix, watching || near ? 1 : 0, 7, seconds);
			nearMix = approach(nearMix, near ? 1 : 0, 6, seconds);

			// --- the move in hand, laid over rest ---
			const value: Channels = { hop: 0, squash: 0, lean: 0, armL: 0, armR: 0, 'iron.turn': 0, 'iron.lift': 0, 'head.turn': 0, brow: 0, fire: 0 };
			if (pose) {
				pose.elapsed += clock * pose.speed;
				if (aimed && pose.elapsed >= aimed.at) {
					launch(aimed.cells, aimed.power);
					aimed = null;
				}
				if (pose.elapsed >= pose.move.length) {
					if (pose.move.loop) pose.elapsed %= pose.move.length;
					else pose = null;
				}
				if (pose) {
					const { keys } = pose.move;
					Object.keys(keys).forEach((channel) => (value[channel] = sample(keys[channel], pose!.elapsed)));
				}
			} else if (aimed) {
				launch(aimed.cells, aimed.power);
				aimed = null;
			}

			// now and then, with nothing going on, he taps the iron on his stone
			if (!pose && !watching && !near) {
				fidget -= seconds;
				if (fidget <= 0) {
					fidget = random(7, 12);
					start('tap');
				}
			}

			// --- life under every move ---
			const breath = Math.sin(time * 1.9);
			const sway = Math.sin(time * 0.8);
			const tremble = nearMix * Math.sin(time * 38) * 0.6;
			const lean = value.lean + sway * 0.7 + 4 * nearMix + 1.5 * watchMix;
			const hop = value.hop;
			const squash = value.squash + 0.012 * breath;

			// his feet meet the stone again: a puff, and the springs get a kick
			if (lastHop > 4 && hop <= 4) {
				const foot = boltLayer.toLocal(root.toGlobal({ x: 0, y: 0 }));
				for (let side = -1; side <= 1; side += 2) {
					bit(`g_puff_${side < 0 ? 0 : 1}.png`, foot.x + side * 34 * placement.scale, foot.y, { vx: side * random(50, 90), vy: -14, life: 0.42, size: 14, grow: 2.2, tint: 0x9a94c4, add: false });
				}
				beardSwing.kick(1.6);
				crownBob.kick(-90);
				cloakSwing.kick(1.2);
			}
			lastHop = hop;

			figure.position.set(tremble, -hop);
			figure.rotation = radians(lean);
			figure.scale.set(1 + squash * 0.7, 1 - squash);
			shadow.scale.set(1 - hop / 260);
			shadow.alpha = 1 - hop / 200;

			tunic.scale.set(1 + 0.008 * breath, 1 + 0.014 * breath);
			cloak.skew.x = cloakSwing.step(radians(-lean * 0.9) + 0.02 * sway, seconds);
			cloak.scale.x = 1 + squash * 0.5 + 0.01 * breath;

			// arms: the right one carries the iron
			const raiseR = value.armR + 2 * breath + 10 * nearMix;
			const raiseL = value.armL + 2 * breath;
			armR.rotation = radians(-raiseR);
			armL.rotation = radians(raiseL);
			armR.y = armR.rest.y - 2 * breath;
			armL.y = armL.rest.y - 2 * breath;
			const reach = { x: handX - shoulder.x, y: handY - shoulder.y };
			const cos = Math.cos(armR.rotation);
			const sin = Math.sin(armR.rotation);
			iron.position.set(armR.x + reach.x * cos - reach.y * sin, armR.y + reach.x * sin + reach.y * cos - value['iron.lift'] * 0.25);
			// the iron hangs upright from the hand; only a flick tips it
			iron.rotation = radians(value['iron.turn'] + raiseR * 0.12 + 1.2 * sway);
			const hook = { x: iron.x + (tipX + 30) * Math.cos(iron.rotation) - (tipY + 20) * Math.sin(iron.rotation), y: iron.y + (tipX + 30) * Math.sin(iron.rotation) + (tipY + 20) * Math.cos(iron.rotation) };
			ironGlow.position.set(hook.x, hook.y);

			// head: looks at the board while a round runs, at the player otherwise, with a glance now and then
			glanceIn -= seconds;
			if (glanceIn <= 0) {
				glanceIn = random(2.5, 6);
				glance = watching ? 0 : random(-1, 1) > 0.3 ? 1 : 0;
			}
			if (glance > 0) glance = Math.max(0, glance - seconds * 0.9);
			const board = context.stateGameDerived.boardLayout();
			const aside = clamp((board.x - placement.x) / 300, -1, 1); // which way the board lies
			const below = clamp((board.y - (placement.y - 150)) / 300, -1, 1);
			const look = Math.max(watchMix, smooth(clamp(glance)) * 0.6);
			const turn = value['head.turn'] * aside + 3.5 * look * aside + 0.8 * sway;
			head.rotation = radians(turn - lean * 0.35);
			head.y = neckY - 2.6 * breath - squash * 40 + crownBob.step(0, seconds) * 0.05;
			const eyeShift = { x: 5 * look * aside, y: 4 * look * Math.max(0, below) };
			[eyeL, eyeR].forEach((eye) => eye.position.set(eye.rest.x + eyeShift.x, eye.rest.y + eyeShift.y));
			eyeGlow.forEach((item, index) => {
				item.position.set((index ? eyeR : eyeL).x, (index ? eyeR : eyeL).y);
				item.alpha = 0.16 + 0.34 * darkMix + 0.3 * nearMix;
			});

			blink -= seconds;
			if (blink <= 0) {
				blink = random(2.2, 5.2);
				blinkFor = Math.random() < 0.2 ? 0.34 : 0.13;
			}
			blinkFor = Math.max(0, blinkFor - seconds);
			// a double blink opens for a moment in the middle
			const shut = blinkFor > 0 && !(blinkFor > 0.14 && blinkFor < 0.2) && nearMix < 0.5;
			eyeL.visible = eyeR.visible = !shut;
			lidL.visible = lidR.visible = shut;

			const browLift = value.brow + 7 * nearMix + (shut ? -2 : 0);
			browL.position.set(browL.rest.x, browL.rest.y - browLift);
			browR.position.set(browR.rest.x, browR.rest.y - browLift);
			browL.rotation = radians(-browLift * 0.8);
			browR.rotation = radians(browLift * 0.8);

			beard.rotation = beardSwing.step(radians(-turn * 0.5 - lean * 0.5), seconds);
			beard.scale.set(1 + 0.01 * breath, 1 + 0.02 * breath - squash * 0.3);
			crown.y = crown.rest.y + crownBob.value * 0.12;
			crown.rotation = radians(-turn * 0.15);

			// --- fire ---
			let lit = 0;
			let hottest = 0;
			context.stateGame.embers.forEach((reel) =>
				reel.forEach((cell) => {
					if (cell > 0) lit += 1;
					hottest = Math.max(hottest, cell);
				}),
			);
			surge = Math.max(0, surge - seconds * 0.8);
			const boost = stateBet.activeBetModeKey?.toUpperCase() === 'EMBER' ? 0.12 : 0;
			const wanted = 0.3 + boost + 0.25 * darkMix + Math.min(0.3, lit * 0.02) + Math.min(0.25, Math.log2(Math.max(1, hottest)) * 0.04) + 0.3 * nearMix + value.fire * 0.5 + surge * 0.5;
			fireLevel = approach(fireLevel, Math.min(1.1, wanted), 5, seconds);
			fire.forEach((entry) => {
				const frame = Math.floor(time * 13 + entry.phase) % 6;
				const flicker = 1 + 0.1 * Math.sin(time * 9.7 + entry.phase * 2.3) + 0.06 * Math.sin(time * 23 + entry.phase);
				entry.flame.texture = texture(`g_flame_${frame}.png`);
				entry.flame.height = entry.height * (0.55 + fireLevel * 0.95) * flicker;
				entry.flame.width = entry.width * (0.9 + fireLevel * 0.3);
				entry.flame.skew.x = 0.1 * Math.sin(time * 3.1 + entry.phase * 1.7) - radians(turn) * 0.6 + beardSwing.value * 0.3;
				entry.flame.tint = mixColor(0xffffff, 0xfff0b0, clamp(fireLevel - 0.6));
			});
			fireGlow.alpha = 0.2 + 0.3 * fireLevel + 0.2 * darkMix;
			fireGlow.width = fireGlow.height = 340 + 260 * fireLevel;
			ironGlow.alpha = 0.3 + 0.25 * darkMix + 0.3 * Math.max(0, value['iron.turn'] / 60) + 0.1 * Math.sin(time * 5);
			ironGlow.width = ironGlow.height = 150 + 60 * fireLevel;
			// after dark he is the light of the garden
			aura.alpha = 0.34 * darkMix + 0.12 * fireLevel;
			aura.width = aura.height = 900 + 200 * fireLevel + 40 * breath;
			const cool = mixColor(0xffffff, 0xc8cdf2, darkMix * 0.6);
			[cloak, bootL, bootR, tunic, armL, armR, iron, collar].forEach((item) => (item.tint = cool));

			// --- embers in flight ---
			for (let index = bolts.length - 1; index >= 0; index -= 1) {
				const bolt = bolts[index];
				if (bolt.wait > 0) {
					bolt.wait -= seconds;
					continue;
				}
				bolt.age += seconds;
				const t = clamp(bolt.age / bolt.flight);
				const eased = t * t * (3 - 2 * t) * 0.5 + t * 0.5;
				const x = lerp(bolt.from.x, bolt.to.x, eased);
				const y = lerp(bolt.from.y, bolt.to.y, eased) - bolt.arc * 4 * eased * (1 - eased);
				bolt.coal.visible = bolt.glow.visible = true;
				bolt.coal.position.set(x, y);
				bolt.glow.position.set(x, y);
				bolt.coal.width = bolt.coal.height = bolt.size * (1 + 0.2 * Math.sin(time * 40));
				bolt.glow.width = bolt.glow.height = bolt.size * 4.2;
				bolt.glow.alpha = 0.6;
				if (Math.random() < 0.7) bit('g_ember.png', x, y, { vx: random(-24, 24), vy: random(-10, 40), life: random(0.2, 0.42), size: bolt.size * random(0.3, 0.6) });
				if (t >= 1) {
					bit('g_ringsoft.png', bolt.to.x, bolt.to.y, { life: 0.3, size: 40, grow: 2.6, tint: PAL.lava3 });
					for (let spark = 0; spark < 4; spark += 1) {
						bit('g_ember.png', bolt.to.x, bolt.to.y, { vx: random(-150, 150), vy: random(-220, -40), gravity: 600, life: random(0.3, 0.5), size: random(6, 11) });
					}
					bolt.coal.destroy();
					bolt.glow.destroy();
					bolts.splice(index, 1);
				}
			}
			bits.forEach((entry) => {
				if (entry.age >= entry.life) {
					entry.item.visible = false;
					return;
				}
				entry.age += seconds;
				const t = clamp(entry.age / entry.life);
				entry.vy += entry.gravity * seconds;
				entry.x += entry.vx * seconds;
				entry.y += entry.vy * seconds;
				entry.item.visible = true;
				entry.item.position.set(entry.x, entry.y);
				entry.item.width = entry.item.height = entry.size * Math.max(0.05, 1 + entry.grow * t);
				entry.item.alpha = (1 - t * t) * (entry.grow > 0 ? 0.5 : 1);
			});
		};
		tick({ deltaMS: 0 } as PIXI.Ticker);
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
			[root, boltLayer].forEach((item) => {
				item.parent?.removeChild(item);
				item.destroy({ children: true });
			});
		};
	});
</script>
