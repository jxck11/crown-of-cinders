<script lang="ts" module>
	import type * as PIXI_TYPES from 'pixi.js';

	import type { Position } from '../game/types';

	export type KingPose = 'spin' | 'win_big' | 'trigger' | 'phoenix' | 'round_end';
	export type EmitterEventAshKing =
		| { type: 'kingPose'; name: KingPose }
		// he throws fire from the sceptre at these cells (book rows: 1 is the top row in view);
		// power 1 to 3 picks how hard, see KING_CAST_LANDS for when the fire arrives
		| { type: 'kingCast'; cells: Position[]; power: 1 | 2 | 3; win?: boolean }
		// a Crown has landed: his fire jumps
		| { type: 'kingScatter' };
	// AshKingFront lends him two higher layers: 'over' is above the board, 'front' is above the dark
	// overlay of the big win banner.
	export const kingStage: { front: PIXI_TYPES.Container | null; over: PIXI_TYPES.Container | null } = { front: null, over: null };
</script>

<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';
	import { stateBet, stateBetDerived } from 'state-shared';

	import { getContext } from '../game/context';
	import { SYMBOL_SIZE, KING_CAST_AT, KING_CAST_FLIGHT } from '../game/constants';
	import rig from '$themeStatic/assets/sprites/king_rig.json';

	// The Ash King stands beside the board (behind it on upright phones) as a jointed puppet.
	// king_rig.json holds the parts and where they join; this file moves them.
	//
	// He does a few things, and each one means something:
	//   - at rest he faces the player and breathes, with fire always burning on his crown and sceptre;
	//   - a spin starts: he strikes the step, turns to the board and watches it until the round is over;
	//   - a win: he levels the sceptre and throws fire at the winning cells, harder for bigger wins and
	//     for wins deep in a run of tumbles; that fire is what lights the embers;
	//   - a reel still turning with the bonus in reach: he leans in and holds;
	//   - free spins are won, a Phoenix lands, the big win banner: his three big moments.
	// His fire is a gauge. It climbs with every Crown that lands, with every ember alight and with
	// how hot the hottest ember is, and it burns a notch higher while Ember Spins is switched on.
	// In free spins he changes: a mantle of fire on his back, wings out, eyes lit, body glowing.
	// His cape, the cloth at his belt and his crown are not keyed: they trail behind him on springs.
	type Channels = Record<string, number>;
	type Keys = Record<string, number[][]>;
	type Loop = Record<string, number[]>;

	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;
	const radians = (degrees: number) => (degrees * Math.PI) / 180;
	const REST = { ...rig.rest, 'mantle.alpha': 0 } as Channels;

	// Every move, in pixels of the puppet and degrees, as [ms, value] keys that end back at rest.
	// Each one winds up the other way first and settles past its mark, so it never starts or stops dead.
	const MOVES: Record<string, { keys: Keys }> = {
		// a spin starts: he lifts the sceptre and strikes the step with it
		spin_strike: {
			keys: {
				'arm.y': [[0, 0], [80, 10], [220, -150], [290, -158], [380, 16], [470, -8], [600, 0]],
				'arm.rotation': [[0, 0], [220, -7], [380, 1], [600, 0]],
				'root.y': [[0, 0], [80, 6], [220, -14], [380, 10], [520, -3], [660, 0]],
				'shoulders.y': [[0, 0], [220, -12], [380, 8], [660, 0]],
				'head.y': [[0, 0], [220, -8], [380, 12], [660, 0]],
				'flare.alpha': [[0, 0], [380, 0], [430, 0.9], [950, 0]],
				'flames.scale': [[0, 1], [380, 1], [440, 1.6], [1000, 1]],
			},
		},
		// a small win: a quick tip of the sceptre at the board
		cast_1: {
			keys: {
				'arm.rotation': [[0, 0], [80, -5], [240, 18], [400, 14], [760, 0]],
				'arm.y': [[0, 0], [80, 6], [240, -50], [400, -44], [760, 0]],
				'arm.x': [[0, 0], [240, 20], [760, 0]],
				'head.rotation': [[0, 0], [240, 5], [760, 0]],
				'root.rotation': [[0, 0], [80, -0.8], [240, 1.6], [760, 0]],
				'flare.alpha': [[0, 0], [240, 0.6], [760, 0]],
				'flames.scale': [[0, 1], [250, 1.4], [760, 1]],
			},
		},
		// a good win: he levels the sceptre at the board and holds it there
		cast_2: {
			keys: {
				'arm.rotation': [[0, 0], [100, -7], [300, 28], [390, 24], [850, 25], [1200, 0]],
				'arm.y': [[0, 0], [100, 10], [300, -90], [850, -86], [1200, 0]],
				'arm.x': [[0, 0], [300, 34], [850, 32], [1200, 0]],
				'head.rotation': [[0, 0], [300, 8], [850, 7], [1200, 0]],
				'root.rotation': [[0, 0], [100, -1.2], [300, 3], [850, 2.5], [1200, 0]],
				'root.x': [[0, 0], [300, 14], [850, 12], [1200, 0]],
				'shoulders.y': [[0, 0], [300, -8], [850, -7], [1200, 0]],
				'jaw.y': [[0, 0], [300, 12], [800, 8], [1100, 0]],
				'flare.alpha': [[0, 0], [300, 0.85], [900, 0.8], [1200, 0]],
				'flames.scale': [[0, 1], [320, 1.8], [850, 1.6], [1200, 1]],
			},
		},
		// a great win: he rears up with the sceptre over his head, wings flashing out, and hurls it forward
		cast_3: {
			keys: {
				'root.y': [[0, 0], [110, 10], [360, -36], [470, -32], [600, 12], [760, -4], [950, 0]],
				'root.scale': [[0, 1], [110, 0.98], [360, 1.07], [900, 1.05], [1650, 1]],
				'root.rotation': [[0, 0], [360, -2.2], [540, 4.5], [1250, 4], [1650, 0]],
				'root.x': [[0, 0], [540, 22], [1250, 20], [1650, 0]],
				'arm.y': [[0, 0], [110, 16], [360, -240], [450, -236], [560, -80], [1250, -72], [1650, 0]],
				'arm.rotation': [[0, 0], [360, -11], [450, -12], [560, 32], [650, 27], [1250, 28], [1650, 0]],
				'arm.x': [[0, 0], [560, 40], [1250, 36], [1650, 0]],
				'head.rotation': [[0, 0], [360, -5], [560, 10], [1250, 9], [1650, 0]],
				'head.y': [[0, 0], [360, -22], [560, 8], [1650, 0]],
				'jaw.y': [[0, 0], [440, 0], [580, 34], [1150, 28], [1450, 0]],
				'shoulders.y': [[0, 0], [360, -22], [560, 6], [1650, 0]],
				'flare.alpha': [[0, 0], [360, 1], [1300, 1], [1650, 0]],
				'heat.alpha': [[0, 0], [360, 0.8], [1250, 0.7], [1700, 0]],
				'wings.alpha': [[0, 0], [300, 0], [450, 0.9], [1200, 0.85], [1650, 0]],
				'wings.rotation': [[0, 22], [450, -10], [800, 3], [1650, 14]],
				'flames.scale': [[0, 1], [360, 1.9], [560, 2.3], [1250, 1.9], [1700, 1]],
			},
		},
		// a reel is still turning with the bonus in reach: he leans in, sceptre levelled at it, and holds
		near_miss: {
			keys: {
				'root.rotation': [[0, 0], [120, -1.5], [520, 7]],
				'root.x': [[0, 0], [520, 36]],
				'head.rotation': [[0, 0], [600, 10]],
				'head.y': [[0, 0], [600, 12]],
				'arm.rotation': [[0, 0], [600, 16]],
				'arm.y': [[0, 0], [600, -50]],
				'flare.alpha': [[0, 0], [600, 0.6]],
				'flames.scale': [[0, 1], [600, 1.6]],
			},
		},
		// free spins are won: a great strike of the sceptre, the body heats up and the wings burst out
		trigger: {
			keys: {
				'arm.y': [[0, 0], [120, 16], [380, -240], [470, -250], [600, 20], [700, -10], [850, 0]],
				'arm.rotation': [[0, 0], [380, -9], [600, 1], [850, 0]],
				'root.y': [[0, 0], [380, -30], [600, 14], [760, -4], [900, 0]],
				'root.scale': [[0, 1], [380, 1.04], [600, 1.1], [1700, 1.08], [2400, 1]],
				'head.rotation': [[0, 0], [380, -4], [600, 8], [1700, 6], [2200, 0]],
				'head.y': [[0, 0], [380, -14], [600, -20], [1700, -16], [2200, 0]],
				'jaw.y': [[0, 0], [600, 34], [1700, 30], [2100, 0]],
				'shoulders.y': [[0, 0], [380, -18], [600, 6], [900, -10], [2200, 0]],
				'flare.alpha': [[0, 0], [600, 1], [1800, 1], [2400, 0.35]],
				'heat.alpha': [[0, 0], [600, 1], [2400, 0.6]],
				'wings.alpha': [[0, 0], [600, 0], [850, 1]],
				'wings.rotation': [[0, 24], [600, 24], [950, -10], [1300, 4], [1700, 0]],
				'mantle.alpha': [[0, 0], [600, 0], [900, 1]],
				'flames.scale': [[0, 1], [600, 2.3], [2400, 1.4]],
			},
		},
		// the big win banner: he rears up and roars, wings out, sceptre raised, then strikes
		win_big: {
			keys: {
				'root.y': [[0, 0], [120, 10], [420, -50], [1900, -46], [2150, 12], [2400, 0]],
				'root.scale': [[0, 1], [120, 0.98], [420, 1.08], [1900, 1.07], [2400, 1]],
				'head.rotation': [[0, 0], [120, -4], [420, 8], [1900, 7], [2400, 0]],
				'head.y': [[0, 0], [420, -34], [1900, -30], [2400, 0]],
				'jaw.y': [[0, 0], [300, 0], [500, 40], [1800, 34], [2100, 0]],
				'shoulders.y': [[0, 0], [420, -26], [1900, -24], [2400, 0]],
				'arm.y': [[0, 0], [120, 16], [460, -260], [1850, -250], [2050, 20], [2200, -8], [2400, 0]],
				'arm.rotation': [[0, 0], [460, -11], [1850, -10], [2050, 0]],
				'flare.alpha': [[0, 0], [420, 1], [1900, 1], [2600, 0]],
				'heat.alpha': [[0, 0], [420, 1], [1900, 1], [2800, 0]],
				'wings.alpha': [[0, 0], [300, 1], [1900, 1], [2600, 0]],
				'wings.rotation': [[0, 22], [460, -12], [800, 2], [1900, -6], [2600, 10]],
				'mantle.alpha': [[0, 0], [300, 1], [1900, 1], [2600, 0]],
				'flames.scale': [[0, 1], [420, 2], [1900, 1.8], [2600, 1]],
			},
		},
	};
	const CASTS = ['cast_1', 'cast_2', 'cast_3'];
	// when the sceptre lands in a move, ms in: sparks fly from its foot
	const STRIKES: Record<string, number> = { spin_strike: 380, trigger: 600, win_big: 2050 };
	const BIG = ['win_big', 'trigger'];
	const STANDING = rig.poses as unknown as Record<string, { loop?: Loop; rest?: Channels }>;

	const sprite = (key: keyof typeof rig.parts, textureKey: string = key) => {
		const part = rig.parts[key];
		const item = new PIXI.Sprite(texture(textureKey));
		item.anchor.set(part.anchor.x, part.anchor.y);
		item.position.set(part.position.x, part.position.y);
		return item;
	};
	const glow = (x: number, y: number, tint: number) => {
		const item = new PIXI.Sprite(texture('glow.png'));
		item.anchor.set(0.5);
		item.blendMode = 'add';
		item.tint = tint;
		item.position.set(x, y);
		return item;
	};
	// One tongue of fire. `from` is the fire level at which it starts to show: 0 always burns.
	type Tongue = { item: PIXI.Sprite; core: PIXI.Sprite; x: number; y: number; height: number; phase: number; from: number };
	const tongue = (x: number, y: number, height: number, from = 0): Tongue => {
		const make = () => {
			const item = new PIXI.Sprite(texture('flame_0.png'));
			item.anchor.set(0.5, 0.96);
			item.blendMode = 'add';
			item.position.set(x, y);
			return item;
		};
		return { item: make(), core: make(), x, y, height, phase: Math.random() * 8, from };
	};

	// build the puppet in the rig's drawing order
	const home = new PIXI.Container();
	const ground = new PIXI.Container(); // the step he stands on; it does not move with him
	const floorGlow = glow(rig.floor.x, rig.floor.y + 10, 0xff6a1e);
	ground.addChild(sprite('king_dais.png'), floorGlow);
	const root = new PIXI.Container();
	const aura = glow(0, -330, 0xff4a14);
	const wingLeft = sprite('king_wing.png');
	wingLeft.scale.x = -1;
	wingLeft.x = -rig.parts['king_wing.png'].position.x;
	const wingRight = sprite('king_wing.png');
	// free spins: a mantle of fire rises off his back and shoulders, behind the cape
	const mantle = [
		tongue(-330, -250, 520),
		tongue(-215, -330, 700),
		tongue(-85, -380, 620),
		tongue(85, -380, 640),
		tongue(215, -330, 720),
		tongue(330, -250, 540),
	];
	const cape = sprite('king_cape.png');
	const sleeveLeft = sprite('king_sleeve.png');
	const sleeveRight = sprite('king_sleeve.png');
	const torso = sprite('king_torso.png');
	const tabard = sprite('king_tabard.png');
	const hand = sprite('king_hand.png');
	const shoulderLeft = sprite('king_shoulder_l.png');
	const shoulderRight = sprite('king_shoulder_r.png');
	const chain = sprite('king_chain.png');
	const heat = sprite('king_heat.png');
	heat.blendMode = 'add';

	const head = new PIXI.Container();
	head.pivot.set(rig.head_pivot.x, rig.head_pivot.y);
	// The crown burns all the time: five tongues behind it, and taller ones that join as the fire climbs.
	const CROWN_Y = -905;
	// the fire rises straight up however he tilts his head, so it sits in a box that is turned back
	const crownBox = new PIXI.Container();
	crownBox.position.set(0, CROWN_Y);
	const crownGlow = glow(0, -60, 0xff7a2a);
	const crownFire = [
		tongue(-150, 0, 290),
		tongue(-76, -14, 340),
		tongue(0, -18, 390),
		tongue(76, -14, 340),
		tongue(150, 0, 290),
		tongue(-112, -10, 460, 0.3),
		tongue(112, -10, 460, 0.3),
		tongue(0, -20, 540, 0.6),
	];
	crownBox.addChild(crownGlow, ...crownFire.flatMap(({ item, core }) => [item, core]));
	// a figure with nothing on its head to burn (the coyote's hat) says so in its rig; its staff fire still climbs
	crownBox.visible = (rig as { crown_fire?: boolean }).crown_fire !== false;
	const headSprite = sprite('king_head.png');
	const mouth = sprite('king_mouth.png');
	const jaw = sprite('king_jaw.png');
	const eyes = sprite('king_eyes.png');
	const eyeFlare = sprite('king_eye_flare.png');
	eyeFlare.blendMode = 'add';
	const crown = sprite('king_crown.png');
	head.addChild(crownBox, headSprite, mouth, jaw, eyes, eyeFlare, crown);

	const armPivot = rig.parts['king_arm.png'].position;
	const arm = new PIXI.Container();
	arm.pivot.set(armPivot.x, armPivot.y);
	// the fire in the head of the sceptre; it stands upright however the sceptre is tilted
	const STAFF_HEAD = { x: rig.staff_flame.x, y: rig.staff_flame.y + 40 };
	const staffFire = new PIXI.Container();
	staffFire.position.set(STAFF_HEAD.x, STAFF_HEAD.y);
	const staffGlow = glow(0, -40, 0xff8a2e);
	const staffTongues = [tongue(0, 0, 210), tongue(-26, 6, 150), tongue(26, 6, 150), tongue(0, 0, 380, 0.45)];
	staffFire.addChild(staffGlow, ...staffTongues.flatMap(({ item, core }) => [item, core]));
	const armSprite = sprite('king_arm.png');
	arm.addChild(armSprite, staffFire);

	root.addChild(
		aura,
		wingLeft,
		wingRight,
		...mantle.flatMap(({ item, core }) => [item, core]),
		cape,
		sleeveLeft,
		sleeveRight,
		torso,
		tabard,
		hand,
		shoulderLeft,
		shoulderRight,
		chain,
		heat,
		head,
		arm,
	);
	home.addChild(ground, root);
	// in free spins the dark armour takes the colour of the fire
	const tinted = [cape, sleeveLeft, sleeveRight, torso, tabard, hand, shoulderLeft, shoulderRight, chain, headSprite, jaw, armSprite];

	// sparks that lift off the crown and the sceptre, in the puppet's own units
	const sparkLayer = new PIXI.Container();
	root.addChild(sparkLayer);
	const sparks = Array.from({ length: 72 }, () => {
		const item = new PIXI.Sprite(texture('spark.png'));
		item.anchor.set(0.5);
		item.blendMode = 'add';
		item.visible = false;
		sparkLayer.addChild(item);
		return { item, x: 0, y: 0, vx: 0, vy: 0, life: 0, span: 1, size: 0 };
	});
	const throwSpark = (x: number, y: number, power: number) => {
		const spark = sparks.find((entry) => entry.life <= 0);
		if (!spark) return;
		spark.x = x + (Math.random() - 0.5) * 50;
		spark.y = y - 30;
		spark.vx = (Math.random() - 0.5) * 120 * power;
		spark.vy = -(120 + Math.random() * 240) * power;
		spark.span = spark.life = 0.7 + Math.random() * 0.9;
		spark.size = 16 + Math.random() * 26;
	};

	// The fire he throws: bolts that leave the head of the sceptre and land on cells of the board.
	// They are drawn above the board, in the main layout's units.
	const boltLayer = new PIXI.Container();
	const bits = Array.from({ length: 280 }, () => {
		const item = new PIXI.Sprite(texture('spark.png'));
		item.anchor.set(0.5);
		item.blendMode = 'add';
		item.visible = false;
		boltLayer.addChild(item);
		return { item, x: 0, y: 0, vx: 0, vy: 0, life: 0, span: 1, from: 0, to: 0, pull: 0 };
	});
	const bit = (key: string, x: number, y: number, vx: number, vy: number, life: number, from: number, to: number, pull = 0, tint = 0xffffff) => {
		const free = bits.find((entry) => entry.life <= 0);
		if (!free) return;
		free.item.texture = texture(key);
		free.item.tint = tint;
		Object.assign(free, { x, y, vx, vy, life, span: life, from, to, pull });
	};
	type Bolt = { fromX: number; fromY: number; viaX: number; viaY: number; toX: number; toY: number; wait: number; at: number; span: number; size: number; head: PIXI.Sprite };
	const boltHeads = Array.from({ length: 16 }, () => {
		const item = glow(0, 0, 0xffc040);
		item.visible = false;
		boltLayer.addChild(item);
		return item;
	});
	let bolts: Bolt[] = [];
	let sparkDebt = 0;
	let strikeAt = -1; // ms into a move at which the sceptre lands
	let castAt = -1; // ms into a move at which the fire leaves the sceptre
	let aimed: { cells: Position[]; power: number } | null = null; // what the next cast is thrown at
	let wins = 0; // wins so far in this spin
	let scatters = 0; // Crowns landed in this spin
	let fire = 0; // how high his fire burns: 0 at rest, about 1.5 at its hottest
	let surge = 0; // a jump of the fire that dies away
	let blinkIn = 3000;
	let blink = 0;
	let watching = false; // a round is in play: he faces the board
	let watchMix = 0;
	let gloating = false; // the big win banner is up
	let gloatMix = 0;

	let baseScale = 0.4;
	let mirror = -1;

	// Where his belt is, in the main layout's units. On wide screens he stands left of the board with
	// the sceptre on the board's side, and is drawn over the board so the sceptre can reach across it.
	const placement = $derived.by(() => {
		const type = context.stateLayoutDerived.layoutType();
		if (type === 'portrait') return { x: 400, y: 459, scale: 0.39, mirror: false, over: false };
		if (type === 'tablet') return { x: 500, y: 318, scale: 0.3, mirror: false, over: false };
		if (type === 'landscape') return { x: 190, y: 590, scale: 0.4, mirror: false, over: true };
		return { x: 184, y: 518, scale: 0.385, mirror: false, over: true };
	});

	$effect(() => {
		root.visible = ground.visible = !!placement;
		if (!placement) return;
		baseScale = placement.scale;
		mirror = placement.mirror ? -1 : 1;
		ground.position.set(placement.x, placement.y);
		ground.scale.set(baseScale * mirror, baseScale);
	});

	let time = 0;
	let featureMix = 0;
	let pose: { name: string; keys: Keys; elapsed: number; length: number; hold: '' | 'reel'; fade: number; big: boolean; rate: number } | null = null;

	// What the last pose added on top of the standing loop. When a pose is replaced or ends away from
	// rest, this is carried over and eased out, so the puppet never jumps from one frame to the next.
	let offsets: Record<string, number> = {};
	let carry: { offsets: Record<string, number>; left: number } | null = null;
	const CARRY_MS = 320;
	const RELEASE_MS = 650;
	const smooth = (amount: number) => amount * amount * (3 - 2 * amount);
	const clamp = (amount: number) => Math.max(0, Math.min(1, amount));
	const handOver = () => {
		const next: Record<string, number> = { ...offsets };
		if (carry) {
			const weight = smooth(carry.left);
			Object.entries(carry.offsets).forEach(([channel, offset]) => {
				next[channel] = (next[channel] ?? 0) + offset * weight;
			});
		}
		carry = Object.values(next).some((offset) => Math.abs(offset) > 0.001) ? { offsets: next, left: 1 } : null;
		offsets = {};
	};

	// Things that hang from him follow on springs: pushed by his movement, they swing past and settle.
	const spring = (stiffness: number, damping: number) => {
		let at = 0;
		let speed = 0;
		return (target: number, seconds: number) => {
			speed += (stiffness * (target - at) - damping * speed) * seconds;
			at += speed * seconds;
			return at;
		};
	};
	const capeSpring = spring(38, 5);
	const tabardSpring = spring(55, 5.5);
	const crownSpring = spring(260, 14);
	const wingSpring = spring(70, 8);
	const handSpring = spring(48, 6);
	let lastRootX = 0;

	const start = (name: string, hold: '' | 'reel' = '', rate = 1) => {
		const keys = MOVES[name]?.keys;
		if (!keys) return;
		// fire he was about to throw is not lost when another move takes over
		if (aimed && castAt >= 0) launch(aimed.cells, aimed.power);
		aimed = null;
		strikeAt = STRIKES[name] ?? -1;
		castAt = CASTS.includes(name) ? KING_CAST_AT[(CASTS.indexOf(name) + 1) as 1 | 2 | 3] : -1;
		const length = Math.max(...Object.values(keys).map((track) => track[track.length - 1][0]));
		handOver();
		pose = { name, keys, elapsed: 0, length, hold, fade: 1, big: BIG.includes(name), rate };
	};
	const casting = () => !!pose && CASTS.includes(pose.name) && castAt >= 0;

	// the head of the sceptre in the puppet's units, wherever the arm has carried it
	const sceptreHead = () => {
		const offsetX = STAFF_HEAD.x - armPivot.x;
		const offsetY = STAFF_HEAD.y - 50 - armPivot.y;
		const cos = Math.cos(arm.rotation);
		const sin = Math.sin(arm.rotation);
		return new PIXI.Point(arm.x + offsetX * cos - offsetY * sin, arm.y + offsetX * sin + offsetY * cos);
	};
	// the middle of a cell of the board in the main layout's units (book rows: 1 is the top row in view)
	const cellPoint = (cell: Position) => {
		const layout = context.stateGameDerived.boardLayout();
		return {
			x: layout.x + ((cell.reel + 0.5) * SYMBOL_SIZE - layout.pivot.x) * layout.scale,
			y: layout.y + ((cell.row - 0.5) * SYMBOL_SIZE - layout.pivot.y) * layout.scale,
		};
	};
	const MAX_BOLTS = 14;
	const launch = (cells: Position[], power: number) => {
		if (cells.length === 0 || !root.visible || !boltLayer.parent) return;
		const from = boltLayer.toLocal(root.toGlobal(sceptreHead()));
		// more cells than bolts: thin them evenly, so the fire still covers the whole win
		const step = Math.max(1, cells.length / MAX_BOLTS);
		const picked = Array.from({ length: Math.min(cells.length, MAX_BOLTS) }, (unused, index) => cells[Math.floor(index * step)]);
		const speed = stateBetDerived.timeScale();
		const flight = KING_CAST_FLIGHT[power as 1 | 2 | 3] / speed;
		picked.forEach((cell, index) => {
			const to = cellPoint(cell);
			const reach = Math.hypot(to.x - from.x, to.y - from.y);
			// each bolt arcs up and over on its own curve
			const lift = reach * (0.22 + Math.random() * 0.2);
			const side = (Math.random() - 0.5) * reach * 0.25;
			const late = (index / picked.length) * 110;
			bolts.push({
				fromX: from.x,
				fromY: from.y,
				viaX: (from.x + to.x) / 2 + side,
				viaY: Math.min(from.y, to.y) - lift,
				toX: to.x,
				toY: to.y,
				wait: late / speed,
				at: 0,
				span: flight - late / speed,
				size: 48 + power * 12,
				head: boltHeads[bolts.length % boltHeads.length],
			});
		});
		// the muzzle: a flash and a puff of sparks at the head of the sceptre
		bit('glow.png', from.x, from.y, 0, 0, 0.22, 90 + power * 40, 30, 0, 0xffb040);
		for (let index = 0; index < 6 + power * 3; index += 1) {
			const angle = Math.random() * Math.PI * 2;
			const pace = 80 + Math.random() * 200;
			bit('spark.png', from.x, from.y, Math.cos(angle) * pace, Math.sin(angle) * pace - 60, 0.3 + Math.random() * 0.3, 14, 2, 260);
		}
		surge = Math.max(surge, 0.5 + power * 0.2);
	};

	const cast = ({ cells, power, win }: { cells: Position[]; power: 1 | 2 | 3; win?: boolean }) => {
		if (win) wins += 1;
		// in the middle of a big move he does not break off: the fire simply leaves the sceptre
		if (pose && pose.big && pose.elapsed < pose.length) {
			launch(cells, power);
			return;
		}
		start(CASTS[power - 1], '', stateBetDerived.timeScale());
		aimed = { cells, power };
	};

	const play = (asked: KingPose) => {
		if (asked === 'round_end') {
			watching = false;
			return;
		}
		if (asked === 'spin') {
			watching = true;
			wins = 0;
			scatters = 0;
			// a big move is not cut short, and neither is fire he is about to throw
			if ((pose && pose.big && pose.elapsed < pose.length) || casting()) return;
			start('spin_strike', '', stateBetDerived.timeScale());
			return;
		}
		if (asked === 'phoenix') {
			surge = 1.4;
			start('cast_3');
			return;
		}
		if (asked === 'win_big') gloating = true;
		start(asked);
	};

	const sample = (track: number[][], at: number) => {
		if (at <= track[0][0]) return track[0][1];
		for (let index = 1; index < track.length; index += 1) {
			const [time1, value1] = track[index];
			if (at <= time1) {
				const [time0, value0] = track[index - 1];
				const progress = (at - time0) / (time1 - time0 || 1);
				const eased = progress * progress * (3 - 2 * progress);
				return value0 + (value1 - value0) * eased;
			}
		}
		return track[track.length - 1][1];
	};

	context.eventEmitter.subscribeOnMount({
		kingPose: ({ name }) => play(name),
		kingCast: (emitterEvent) => cast(emitterEvent),
		kingScatter: () => {
			scatters += 1;
			surge = Math.max(surge, 1);
		},
		winHide: () => (gloating = false),
	});

	const parentContext = getContextParent();
	parentContext.addToParent(home);

	// a tongue of fire: it flickers through the flame strip, sways, and has a brighter core
	const burn = (entry: Tongue, level: number, lift: number, alpha: number) => {
		const shown = (entry.from > 0 ? clamp((level - entry.from) / 0.3) : 1) * alpha;
		entry.item.visible = entry.core.visible = shown > 0.01;
		if (shown <= 0.01) return;
		const frame = Math.floor(time / 62 + entry.phase) % 8;
		const flicker = 1 + 0.11 * Math.sin(time / 97 + entry.phase * 2.3) + 0.06 * Math.sin(time / 41 + entry.phase);
		const height = entry.height * lift * flicker;
		const sway = 0.09 * Math.sin(time / 310 + entry.phase * 1.7);
		entry.item.texture = texture(`flame_${frame}.png`);
		entry.item.height = height;
		entry.item.width = entry.height * 0.6 * (1 + (lift - 1) * 0.35);
		entry.item.skew.x = sway;
		entry.item.alpha = shown;
		entry.core.texture = texture(`flame_${(frame + 3) % 8}.png`);
		entry.core.height = height * 0.62;
		entry.core.width = entry.item.width * 0.6;
		entry.core.skew.x = sway;
		entry.core.alpha = shown * clamp(0.35 + level * 0.5);
	};

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			// in front of the dark overlay while the big win banner is up, over the board on wide screens,
			// behind it otherwise; the fire he throws is always above the board
			const stage = kingStage.front ?? (placement?.over ? kingStage.over : null) ?? home;
			const top = kingStage.over ?? home;
			if (root.parent !== stage) {
				stage.addChild(ground, root);
				top.addChild(boltLayer);
			}
			if (boltLayer.parent !== top) top.addChild(boltLayer);
			if (!root.visible) return;
			const delta = Math.min(ticker.deltaMS, 50);
			const seconds = delta / 1000;
			// moves keep to the clock even when frames are slow, so his fire lands when the game expects it
			const clock = Math.min(ticker.deltaMS, 250);
			time += delta;

			// the free spins form eases in and out instead of switching
			const feature = context.stateGame.gameType === 'freegame';
			featureMix = clamp(featureMix + ((feature ? 1 : -1) * delta) / 600);
			gloatMix = clamp(gloatMix + ((gloating ? 1 : -1) * delta) / 500);
			watchMix = clamp(watchMix + ((watching ? 1 : -1) * delta) / 300);
			const mix = smooth(featureMix);
			const gloat = smooth(gloatMix);
			const watch = smooth(watchMix);
			const value: Channels = { ...REST };
			Object.entries(STANDING.free_spins.rest ?? {}).forEach(([channel, rest]) => {
				value[channel] += ((rest as number) - REST[channel]) * Math.max(mix, gloat);
			});
			value['mantle.alpha'] += mix;
			(
				[
					[STANDING.idle, 1 - mix],
					[STANDING.free_spins, mix],
				] as const
			).forEach(([standing, weight]) => {
				if (weight <= 0) return;
				Object.entries(standing.loop ?? {}).forEach(([channel, [amount, period]]) => {
					value[channel] += amount * Math.sin((time / period) * Math.PI * 2) * weight;
				});
			});

			// Standing: he breathes through the whole body, sways a little and blinks.
			const breath = Math.sin(time / 610);
			value['torso.scale'] += 0.008 * breath;
			value['shoulders.y'] += -5 * breath;
			value['head.y'] += -4 * Math.sin(time / 610 - 0.5);
			value['head.rotation'] += (1.8 * Math.sin(time / 2900) + 0.9 * Math.sin(time / 1730)) * (1 - 0.6 * watch);
			value['root.rotation'] += 0.6 * Math.sin(time / 4700);
			value['arm.rotation'] += 1.1 * Math.sin(time / 2300);
			value['arm.y'] += -4 * Math.sin(time / 610 - 0.8);
			value['hand.rotation'] += 2.5 * Math.sin(time / 1900 + 2);
			// a round is in play: he turns to the board and leans toward it, sceptre a little forward
			value['head.rotation'] += 9 * watch;
			value['head.x'] += 14 * watch;
			value['head.y'] += 5 * watch;
			value['root.rotation'] += 1.8 * watch;
			value['root.x'] += 12 * watch;
			value['arm.rotation'] += 4 * watch;
			value['hand.rotation'] += -6 * watch;
			value['flare.alpha'] += 0.18 * watch;
			// the banner is up: he laughs over it for as long as it stays
			if (gloat > 0) {
				const laugh = Math.max(0, Math.sin(time / 95));
				value['head.rotation'] += 6 * gloat;
				value['head.y'] += (-14 - 10 * laugh) * gloat;
				value['jaw.y'] += (10 + 12 * laugh) * gloat;
				value['shoulders.y'] += (-10 - 8 * laugh) * gloat;
				value['arm.y'] += (-40 - 14 * laugh) * gloat;
				value['flare.alpha'] += 0.5 * gloat;
				value['mantle.alpha'] += gloat;
			}
			blinkIn -= delta;
			if (blinkIn <= 0) {
				blinkIn = 2600 + Math.random() * 3800;
				blink = 1;
			}
			blink = Math.max(0, blink - delta / 170);
			value['eyes.alpha'] -= 0.85 * Math.sin(Math.min(1, blink) * Math.PI);

			// How high the fire burns: Crowns landed, embers alight and how hot the hottest one is, wins in
			// a row, free spins, and Ember Spins switched on. It climbs fast and sinks slowly.
			let lit = 0;
			let hottest = 0;
			context.stateGame.embers.forEach((reel) =>
				reel.forEach((ember) => {
					if (ember > 0) lit += 1;
					if (ember > hottest) hottest = ember;
				}),
			);
			const emberLevel = lit > 0 ? Math.min(1, 0.2 + (Math.log2(hottest) / 8) * 0.5 + (lit / 30) * 0.3) : 0;
			const ante = stateBet.activeBetModeKey.toUpperCase() === 'EMBER' ? 0.18 : 0;
			const wanted = Math.min(1.5, ante + 0.4 * mix + 0.65 * emberLevel + 0.24 * Math.min(scatters, 4) + 0.08 * Math.min(wins, 5) + 0.4 * gloat);
			fire += (wanted - fire) * Math.min(1, delta / (wanted > fire ? 240 : 1100));
			surge = Math.max(0, surge - delta / 520);
			const level = fire + surge * 0.45;
			value['heat.alpha'] += Math.min(0.5, fire * 0.4);
			value['flare.alpha'] += Math.min(0.5, fire * 0.35) + surge * 0.3;

			// a reel still turning with a bonus in reach: lean in and hold until it stops
			const anticipating = context.stateGame.board.some((reel) => reel.reelState.anticipating);
			if (anticipating && pose?.hold !== 'reel' && !pose?.big) start('near_miss', 'reel');

			if (carry) {
				carry.left = Math.max(0, carry.left - delta / CARRY_MS);
				const weight = smooth(carry.left);
				Object.entries(carry.offsets).forEach(([channel, offset]) => {
					value[channel] += offset * weight;
				});
				if (carry.left <= 0) carry = null;
			}

			if (pose) {
				if (pose.hold === 'reel' && !anticipating) pose.fade = Math.max(0, pose.fade - delta / RELEASE_MS);
				else pose.elapsed += clock * pose.rate;
				const current = pose;
				const weight = smooth(current.fade);
				offsets = {};
				Object.entries(current.keys).forEach(([channel, track]) => {
					offsets[channel] = (sample(track, current.elapsed) - REST[channel]) * weight;
					value[channel] += offsets[channel];
				});
				// the sceptre shakes in his grip while he waits on the last reel
				if (current.hold === 'reel') value['arm.rotation'] += 1.2 * Math.sin(time / 38) * weight;
				if (strikeAt >= 0 && current.elapsed >= strikeAt) {
					strikeAt = -1;
					surge = Math.max(surge, 0.5);
					for (let index = 0; index < 22; index += 1) throwSpark(rig.staff_foot.x, rig.staff_foot.y + 20, 2.4);
					for (let index = 0; index < 8; index += 1) throwSpark(STAFF_HEAD.x, STAFF_HEAD.y, 2);
				}
				const finished = current.hold === 'reel' ? current.fade <= 0 : !current.hold && current.elapsed >= current.length;
				if (finished) {
					handOver();
					pose = null;
				}
			}

			// what trails: the cape and the belt cloth swing against his lean and his sideways speed,
			// the crown sits a beat behind the head, the free hand keeps swinging after it is turned
			const sideSpeed = (value['root.x'] - lastRootX) / Math.max(seconds, 0.001);
			lastRootX = value['root.x'];
			const lean = value['root.rotation'] + value['head.rotation'] * 0.15;
			const capeSkew = capeSpring(-lean * 1.6 - sideSpeed * 0.02 + 1.4 * Math.sin(time / 2100), seconds);
			const tabardTurn = tabardSpring(-lean * 2.2 - sideSpeed * 0.03 + 1.2 * Math.sin(time / 1700 + 1), seconds);
			const crownLag = crownSpring(value['head.y'], seconds) - value['head.y'];
			const handTurn = value['hand.rotation'];
			const handSwing = handSpring(handTurn, seconds) - handTurn;
			const wingTurn = wingSpring(value['wings.rotation'], seconds);

			// he turns and grows about his feet, so they stay planted on the step
			root.pivot.set(rig.floor.x, rig.floor.y);
			root.x = (placement?.x ?? 0) + (rig.floor.x + value['root.x']) * baseScale * mirror;
			root.y = (placement?.y ?? 0) + (rig.floor.y + value['root.y']) * baseScale;
			root.rotation = radians(value['root.rotation']) * mirror;
			root.scale.set(baseScale * value['root.scale'] * mirror, baseScale * value['root.scale']);

			cape.skew.x = radians(capeSkew);
			torso.scale.y = value['torso.scale'];
			tabard.rotation = radians(tabardTurn);
			head.position.set(rig.head_pivot.x + value['head.x'], rig.head_pivot.y + value['head.y']);
			head.rotation = radians(value['head.rotation']);
			jaw.y = rig.parts['king_jaw.png'].position.y + value['jaw.y'];
			mouth.y = rig.parts['king_mouth.png'].position.y + value['jaw.y'] / 2;
			const crownY = value['crown.y'] - crownLag * 0.5;
			crown.y = rig.parts['king_crown.png'].position.y + crownY;
			shoulderLeft.y = rig.parts['king_shoulder_l.png'].position.y + value['shoulders.y'];
			shoulderRight.y = rig.parts['king_shoulder_r.png'].position.y + value['shoulders.y'];
			chain.y = rig.parts['king_chain.png'].position.y + value['shoulders.y'] / 2;
			arm.position.set(armPivot.x + value['arm.x'], armPivot.y + value['arm.y']);
			arm.rotation = radians(value['arm.rotation']);
			// the fire leaves the sceptre at the moment the move levels it at the board
			if (pose && castAt >= 0 && pose.elapsed >= castAt) {
				castAt = -1;
				if (aimed) launch(aimed.cells, aimed.power);
				aimed = null;
			}
			const elbow = rig.sleeve.elbow_l;
			hand.position.set(elbow.x + value['hand.x'], elbow.y + value['hand.y']);
			hand.rotation = radians(handTurn - handSwing * 0.6);

			// a sleeve from each shoulder to its elbow, stretched to fit wherever the arm has gone
			const sleeve = (item: PIXI.Sprite, shoulder: { x: number; y: number }, toX: number, toY: number) => {
				const fromY = shoulder.y + value['shoulders.y'];
				const reach = Math.hypot(toX - shoulder.x, toY - fromY);
				item.position.set(shoulder.x, fromY);
				item.rotation = Math.atan2(toY - fromY, toX - shoulder.x) - Math.PI / 2;
				item.scale.y = (reach + 30) / rig.sleeve.length;
			};
			sleeve(sleeveLeft, rig.sleeve.shoulder_l, hand.x, hand.y);
			const offsetX = rig.sleeve.elbow_r.x - armPivot.x;
			const offsetY = rig.sleeve.elbow_r.y - armPivot.y;
			const cos = Math.cos(arm.rotation);
			const sin = Math.sin(arm.rotation);
			sleeve(sleeveRight, rig.sleeve.shoulder_r, arm.x + offsetX * cos - offsetY * sin, arm.y + offsetX * sin + offsetY * cos);

			wingLeft.alpha = wingRight.alpha = clamp(value['wings.alpha']);
			wingLeft.visible = wingRight.visible = wingRight.alpha > 0.01;
			wingRight.rotation = radians(wingTurn);
			wingLeft.rotation = -radians(wingTurn);
			eyes.alpha = clamp(value['eyes.alpha']);
			eyeFlare.alpha = clamp(value['flare.alpha']);
			heat.alpha = clamp(value['heat.alpha']);

			// the fire: the crown and the sceptre always burn, higher with the fire level and with the move
			const flicker = Math.max(0.4, value['flames.scale']);
			const lift = (1 + 0.38 * level) * (1 + (flicker - 1) * 0.22);
			crownBox.y = CROWN_Y + crownY;
			crownBox.rotation = -(head.rotation + root.rotation * mirror) * 0.75;
			crownFire.forEach((entry) => burn(entry, level, lift, 1));
			const pulse = 1 + 0.06 * Math.sin(time / 170);
			crownGlow.width = crownGlow.height = (560 + 420 * level) * pulse;
			crownGlow.alpha = Math.min(0.75, 0.3 + 0.3 * level);
			staffFire.rotation = -(arm.rotation + root.rotation * mirror) * 0.75;
			staffTongues.forEach((entry) => burn(entry, level, lift, 1));
			staffGlow.width = staffGlow.height = (330 + 280 * level) * pulse;
			staffGlow.alpha = Math.min(0.8, 0.4 + 0.3 * level);

			// free spins: the mantle of fire, the glow around him and under his feet, the armour lit by it
			const blaze = clamp(value['mantle.alpha']);
			mantle.forEach((entry) => burn(entry, 1, 0.85 + 0.25 * level, blaze * 0.9));
			aura.visible = blaze > 0.01;
			aura.width = 1750 * pulse;
			aura.height = 2100 * pulse;
			aura.alpha = blaze * 0.55;
			floorGlow.width = 1000 + 500 * level;
			floorGlow.height = 150 + 70 * level;
			floorGlow.alpha = Math.min(0.9, 0.12 + 0.3 * level + 0.4 * blaze);
			const warm = Math.max(mix, gloat * 0.6);
			const tint = (0xff << 16) | (Math.round(255 - 62 * warm) << 8) | Math.round(255 - 104 * warm);
			tinted.forEach((item) => (item.tint = tint));
		};
		const sparkTick = (ticker: PIXI.Ticker) => {
			if (!root.visible) return;
			const seconds = Math.min(ticker.deltaMS, 50) / 1000;
			const level = fire + surge * 0.45;
			sparkDebt += seconds * (5 + level * 16 + gloatMix * 10);
			while (sparkDebt >= 1) {
				sparkDebt -= 1;
				const roll = Math.random();
				// crown sparks follow the head: close enough at this size without tracking its tilt
				if (roll < 0.3 || (!crownBox.visible && roll < 0.75)) throwSpark(STAFF_HEAD.x, STAFF_HEAD.y - 60, 1);
				else if (roll < 0.75 || featureMix < 0.5) throwSpark((Math.random() - 0.5) * 300, CROWN_Y - 80, 1);
				else throwSpark((Math.random() - 0.5) * 640, -420, 1.3);
			}
			sparks.forEach((spark) => {
				if (spark.life <= 0) {
					spark.item.visible = false;
					return;
				}
				spark.life -= seconds;
				spark.vx *= 1 - seconds * 1.2;
				spark.vy += 60 * seconds;
				spark.x += (spark.vx + Math.sin(time / 300 + spark.size) * 30) * seconds;
				spark.y += spark.vy * seconds;
				const left = Math.max(0, spark.life / spark.span);
				spark.item.visible = true;
				spark.item.position.set(spark.x, spark.y);
				spark.item.width = spark.item.height = spark.size * (0.4 + 0.6 * left);
				spark.item.alpha = Math.min(1, left * 2);
			});

			// the fire in flight: each bolt runs its curve, faster at the end, shedding sparks, and bursts
			const delta = Math.min(ticker.deltaMS, 250);
			bolts = bolts.filter((bolt) => {
				if (bolt.wait > 0) {
					bolt.wait -= delta;
					return true;
				}
				bolt.at = Math.min(1, bolt.at + delta / Math.max(60, bolt.span));
				const along = bolt.at * bolt.at * 0.55 + bolt.at * 0.45;
				const back = 1 - along;
				const x = back * back * bolt.fromX + 2 * back * along * bolt.viaX + along * along * bolt.toX;
				const y = back * back * bolt.fromY + 2 * back * along * bolt.viaY + along * along * bolt.toY;
				if (bolt.at >= 1) {
					bolt.head.visible = false;
					bit('ring.png', x, y, 0, 0, 0.3, 30, bolt.size * 2.6, 0, 0xffd27a);
					bit('glow.png', x, y, 0, 0, 0.26, bolt.size * 2.4, bolt.size, 0, 0xff9a30);
					for (let index = 0; index < 7; index += 1) {
						const angle = Math.random() * Math.PI * 2;
						const pace = 90 + Math.random() * 230;
						bit('spark.png', x, y, Math.cos(angle) * pace, Math.sin(angle) * pace - 40, 0.3 + Math.random() * 0.35, 15, 2, 380);
					}
					return false;
				}
				bolt.head.visible = true;
				bolt.head.position.set(x, y);
				bolt.head.width = bolt.head.height = bolt.size * (0.9 + 0.2 * Math.sin(time / 30));
				for (let index = 0; index < 2; index += 1) {
					bit('spark.png', x + (Math.random() - 0.5) * 10, y + (Math.random() - 0.5) * 10, (Math.random() - 0.5) * 50, (Math.random() - 0.5) * 50 - 20, 0.2 + Math.random() * 0.22, bolt.size * 0.55, 3, 0);
				}
				return true;
			});
			bits.forEach((entry) => {
				if (entry.life <= 0) {
					entry.item.visible = false;
					return;
				}
				entry.life -= seconds;
				entry.vy += entry.pull * seconds;
				entry.x += entry.vx * seconds;
				entry.y += entry.vy * seconds;
				const left = Math.max(0, entry.life / entry.span);
				entry.item.visible = true;
				entry.item.position.set(entry.x, entry.y);
				entry.item.width = entry.item.height = entry.to + (entry.from - entry.to) * left;
				entry.item.alpha = Math.min(1, left * 1.6);
			});
		};
		PIXI.Ticker.shared.add(tick);
		PIXI.Ticker.shared.add(sparkTick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
			PIXI.Ticker.shared.remove(sparkTick);
			boltLayer.removeFromParent();
			boltLayer.destroy({ children: true });
		};
	});
</script>
