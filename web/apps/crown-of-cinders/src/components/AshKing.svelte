<script lang="ts" module>
	import type * as PIXI_TYPES from 'pixi.js';

	export type KingPose = 'win_small' | 'win_big' | 'trigger' | 'spin' | 'tumble' | 'round_win' | 'round_miss';
	export type EmitterEventAshKing = { type: 'kingPose'; name: KingPose };
	// AshKingFront lends him two higher layers: 'over' is above the board, 'front' is above the dark
	// overlay of the big win banner.
	export const kingStage: { front: PIXI_TYPES.Container | null; over: PIXI_TYPES.Container | null } = { front: null, over: null };
</script>

<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import rig from '../../static/assets/sprites/king_rig.json';

	// The Ash King stands beside the board (behind it on upright phones) as a jointed puppet.
	// king_rig.json holds the parts and where they join; this file moves them. He breathes and sways
	// while he waits, strikes his sceptre or waves the reels on when a spin starts, answers every win
	// with one of several moves, leans in while a bonus column is still turning, sags after a run of
	// dead spins, and spreads his wings for big wins and for the whole of free spins. His cape, the
	// cloth at his belt and his crown are not keyed: they trail behind his movement on springs.
	type Channels = Record<string, number>;
	type Keys = Record<string, number[][]>;
	type Loop = Record<string, number[]>;

	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;
	const radians = (degrees: number) => (degrees * Math.PI) / 180;
	const REST = rig.rest as Channels;

	// Every move, in pixels of the puppet and degrees, as [ms, value] keys that end back at rest.
	// Each one winds up the other way first and settles past its mark, so it never starts or stops dead.
	const MOVES: Record<string, { keys: Keys }> = {
		// a spin starts: he lifts the sceptre and strikes the step with it
		spin_strike: {
			keys: {
				'arm.y': [[0, 0], [90, 10], [250, -150], [320, -158], [420, 16], [510, -8], [640, 0]],
				'arm.rotation': [[0, 0], [250, -7], [420, 1], [640, 0]],
				'root.y': [[0, 0], [90, 6], [250, -14], [420, 10], [560, -3], [700, 0]],
				'shoulders.y': [[0, 0], [250, -12], [420, 8], [700, 0]],
				'head.rotation': [[0, 0], [250, 4], [420, -6], [800, 0]],
				'head.y': [[0, 0], [250, -8], [420, 12], [700, 0]],
				'flare.alpha': [[0, 0], [420, 0], [470, 0.9], [1000, 0]],
				'flames.scale': [[0, 1], [420, 1], [480, 1.8], [1100, 1]],
			},
		},
		// a spin starts: he tips the sceptre at the board and embers jump from it, ordering the reels on
		spin_point: {
			keys: {
				'arm.rotation': [[0, 0], [110, -6], [320, 24], [480, 20], [880, 0]],
				'arm.y': [[0, 0], [110, 8], [320, -70], [480, -64], [880, 0]],
				'arm.x': [[0, 0], [320, 26], [880, 0]],
				'head.rotation': [[0, 0], [320, 8], [600, 6], [950, 0]],
				'root.rotation': [[0, 0], [110, -1], [320, 2.5], [900, 0]],
				'flare.alpha': [[0, 0], [320, 0.6], [900, 0]],
				'flames.scale': [[0, 1], [330, 1.7], [900, 1]],
			},
		},
		// a win: he levels the sceptre at the board and holds it there
		win_point: {
			keys: {
				'arm.rotation': [[0, 0], [100, -7], [300, 28], [390, 24], [900, 25], [1300, 0]],
				'arm.y': [[0, 0], [100, 10], [300, -90], [900, -86], [1300, 0]],
				'arm.x': [[0, 0], [300, 34], [900, 32], [1300, 0]],
				'head.rotation': [[0, 0], [300, 10], [900, 9], [1300, 0]],
				'root.rotation': [[0, 0], [100, -1.2], [300, 3], [900, 2.5], [1300, 0]],
				'shoulders.y': [[0, 0], [300, -8], [900, -7], [1300, 0]],
				'flare.alpha': [[0, 0], [300, 0.8], [1300, 0]],
				'flames.scale': [[0, 1], [320, 1.8], [900, 1.6], [1300, 1]],
			},
		},
		// a win: he holds the sceptre high, then brings it down
		win_raise: {
			keys: {
				'arm.y': [[0, 0], [110, 14], [330, -230], [420, -210], [900, -214], [1100, 14], [1200, -6], [1320, 0]],
				'arm.rotation': [[0, 0], [330, -10], [900, -8], [1100, 0]],
				'shoulders.y': [[0, 0], [330, -16], [900, -14], [1100, 6], [1320, 0]],
				'head.rotation': [[0, 0], [330, 6], [900, 5], [1320, 0]],
				'head.y': [[0, 0], [330, -14], [900, -12], [1100, 8], [1320, 0]],
				'root.y': [[0, 0], [110, 6], [330, -18], [900, -16], [1100, 8], [1320, 0]],
				'flames.scale': [[0, 1], [350, 1.9], [900, 1.7], [1320, 1]],
				'heat.alpha': [[0, 0], [350, 0.5], [1320, 0]],
				'flare.alpha': [[0, 0], [350, 0.7], [1320, 0]],
			},
		},
		// a win: he throws his head back and laughs
		win_laugh: {
			keys: {
				'head.rotation': [[0, 0], [200, -9], [340, -5], [480, -9], [620, -5], [760, -9], [1150, 0]],
				'head.y': [[0, 0], [200, -18], [340, -8], [480, -18], [620, -8], [760, -18], [1150, 0]],
				'jaw.y': [[0, 0], [180, 18], [320, 6], [460, 18], [600, 6], [740, 18], [1050, 0]],
				'shoulders.y': [[0, 0], [200, -14], [340, -2], [480, -14], [620, -2], [760, -14], [1150, 0]],
				'root.y': [[0, 0], [200, -6], [340, 0], [480, -6], [620, 0], [760, -6], [1150, 0]],
				'arm.y': [[0, 0], [200, -16], [340, -4], [480, -16], [620, -4], [760, -16], [1150, 0]],
				'flare.alpha': [[0, 0], [220, 0.7], [1150, 0]],
				'flames.scale': [[0, 1], [220, 1.5], [1150, 1]],
			},
		},
		// a win: he leans over the board, weight forward on the sceptre
		win_lean: {
			keys: {
				'root.rotation': [[0, 0], [120, -1.5], [380, 6], [900, 5.5], [1300, 0]],
				'root.x': [[0, 0], [380, 30], [900, 28], [1300, 0]],
				'head.rotation': [[0, 0], [380, 8], [900, 7], [1300, 0]],
				'head.y': [[0, 0], [380, 10], [1300, 0]],
				'arm.rotation': [[0, 0], [380, 6], [900, 5], [1300, 0]],
				'heat.alpha': [[0, 0], [400, 0.4], [1300, 0]],
				'flare.alpha': [[0, 0], [380, 0.6], [1300, 0]],
				'flames.scale': [[0, 1], [400, 1.4], [1300, 1]],
			},
		},
		// a win: he draws himself up and the fire swells
		win_swell: {
			keys: {
				'root.scale': [[0, 1], [100, 0.985], [360, 1.05], [800, 1.045], [1200, 1]],
				'shoulders.y': [[0, 0], [360, -16], [800, -14], [1200, 0]],
				'head.y': [[0, 0], [360, -12], [1200, 0]],
				'arm.rotation': [[0, 0], [360, -5], [1200, 0]],
				'arm.y': [[0, 0], [360, -30], [800, -26], [1200, 0]],
				'heat.alpha': [[0, 0], [360, 0.6], [1200, 0]],
				'flare.alpha': [[0, 0], [300, 1], [1200, 0]],
				'flames.scale': [[0, 1], [360, 1.8], [1200, 1]],
			},
		},
		// a win: one slow, heavy nod
		win_nod: {
			keys: {
				'head.y': [[0, 0], [100, -10], [260, 30], [440, -5], [620, 0]],
				'head.rotation': [[0, 0], [260, -4], [620, 0]],
				'shoulders.y': [[0, 0], [260, 10], [620, 0]],
				'root.y': [[0, 0], [260, 6], [620, 0]],
				'flare.alpha': [[0, 0], [260, 0.7], [800, 0]],
				'flames.scale': [[0, 1], [280, 1.4], [800, 1]],
			},
		},
		// symbols burn away: he pumps the sceptre and the fire jumps
		tumble_pump: {
			keys: {
				'arm.y': [[0, 0], [90, 12], [250, -110], [370, 12], [470, -6], [620, 0]],
				'arm.rotation': [[0, 0], [250, -5], [620, 0]],
				'root.y': [[0, 0], [90, 8], [250, -14], [370, 8], [620, 0]],
				'shoulders.y': [[0, 0], [90, 6], [250, -12], [620, 0]],
				'head.rotation': [[0, 0], [250, 6], [620, 0]],
				'jaw.y': [[0, 0], [250, 12], [540, 0]],
				'flare.alpha': [[0, 0], [250, 0.8], [800, 0]],
				'flames.scale': [[0, 1], [260, 1.7], [900, 1]],
			},
		},
		// symbols burn away: he sweeps the sceptre across at the board
		tumble_sweep: {
			keys: {
				'arm.rotation': [[0, 0], [140, -9], [360, 22], [520, 16], [820, 0]],
				'arm.x': [[0, 0], [360, 34], [820, 0]],
				'arm.y': [[0, 0], [360, -60], [820, 0]],
				'root.rotation': [[0, 0], [140, -1], [360, 3], [820, 0]],
				'head.rotation': [[0, 0], [360, 7], [820, 0]],
				'flare.alpha': [[0, 0], [300, 0.7], [850, 0]],
				'flames.scale': [[0, 1], [320, 1.7], [900, 1]],
			},
		},
		// symbols burn away: he roars and shakes the sceptre
		tumble_roar: {
			keys: {
				'head.rotation': [[0, 0], [90, 3], [220, -9], [650, 0]],
				'head.y': [[0, 0], [90, 6], [220, -18], [650, 0]],
				'jaw.y': [[0, 0], [200, 24], [520, 20], [750, 0]],
				'shoulders.y': [[0, 0], [220, -14], [700, 0]],
				'arm.y': [[0, 0], [220, -50], [330, -30], [440, -50], [700, 0]],
				'arm.rotation': [[0, 0], [220, 8], [700, 0]],
				'heat.alpha': [[0, 0], [220, 0.6], [900, 0]],
				'flames.scale': [[0, 1], [240, 1.9], [950, 1]],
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
				'head.rotation': [[0, 0], [380, -4], [600, 8], [1700, 6], [2200, 0]],
				'head.y': [[0, 0], [380, -14], [600, -20], [1700, -16], [2200, 0]],
				'jaw.y': [[0, 0], [600, 34], [1700, 30], [2100, 0]],
				'shoulders.y': [[0, 0], [380, -18], [600, 6], [900, -10], [2200, 0]],
				'flare.alpha': [[0, 0], [600, 1], [1800, 1], [2400, 0.35]],
				'heat.alpha': [[0, 0], [600, 1], [2400, 0.6]],
				'wings.alpha': [[0, 0], [600, 0], [850, 1]],
				'wings.rotation': [[0, 24], [600, 24], [950, -10], [1300, 4], [1700, 0]],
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
				'flames.scale': [[0, 1], [420, 2], [1900, 1.8], [2600, 1]],
			},
		},
		// a run of dead spins: his shoulders drop and the fire sinks for a moment, then he gathers himself
		slump: {
			keys: {
				'shoulders.y': [[0, 0], [300, -6], [1000, 18], [2300, 16], [3100, 0]],
				'head.y': [[0, 0], [300, -5], [1000, 24], [2300, 22], [3100, 0]],
				'head.rotation': [[0, 0], [1000, 6], [2300, 5], [3100, 0]],
				'root.y': [[0, 0], [1000, 7], [2300, 7], [3100, 0]],
				'arm.rotation': [[0, 0], [1000, 3], [2300, 3], [3100, 0]],
				'flames.scale': [[0, 1], [1000, 0.55], [2300, 0.6], [3100, 1]],
				'eyes.alpha': [[0, 1], [1000, 0.6], [2300, 0.65], [3100, 1]],
			},
		},
		// idle: taps the sceptre on the step
		fidget_tap: {
			keys: {
				'arm.y': [[0, 0], [300, -60], [400, 10], [500, -24], [590, 8], [720, 0]],
				'root.y': [[0, 0], [400, 0], [450, 4], [700, 0]],
				'flames.scale': [[0, 1], [400, 1], [460, 1.45], [1000, 1]],
				'flare.alpha': [[0, 0], [400, 0], [460, 0.5], [1000, 0]],
			},
		},
		// idle: turns to look across the hall, then back
		fidget_look: {
			keys: {
				'head.rotation': [[0, 0], [150, 2], [550, -11], [1500, -10], [1900, 1.5], [2100, 0]],
				'head.x': [[0, 0], [550, -10], [1500, -10], [2000, 0]],
				'root.rotation': [[0, 0], [600, -2.2], [1500, -2.2], [2100, 0]],
				'flare.alpha': [[0, 0], [600, 0.3], [1400, 0.3], [2000, 0]],
			},
		},
		// idle: draws himself up and lets the fire swell
		fidget_swell: {
			keys: {
				'root.scale': [[0, 1], [600, 1.035], [1300, 1.035], [1900, 1]],
				'shoulders.y': [[0, 0], [600, -14], [1300, -14], [1900, 0]],
				'head.y': [[0, 0], [600, -10], [1300, -10], [1900, 0]],
				'heat.alpha': [[0, 0], [700, 0.5], [1300, 0.5], [2100, 0]],
				'flames.scale': [[0, 1], [700, 1.6], [1300, 1.5], [2100, 1]],
			},
		},
	};
	const SPIN_MOVES = ['spin_strike', 'spin_point'];
	const WIN_MOVES = ['win_point', 'win_raise', 'win_laugh', 'win_lean', 'win_swell', 'win_nod'];
	const TUMBLE_MOVES = ['tumble_pump', 'tumble_sweep', 'tumble_roar'];
	const FIDGETS = ['fidget_tap', 'fidget_look', 'fidget_swell'];
	// when the sceptre lands in a move, ms in: sparks fly from its foot
	const STRIKES: Record<string, number> = { spin_strike: 420, win_raise: 1100, tumble_pump: 370, trigger: 600, win_big: 2050, fidget_tap: 400 };
	// when the sceptre is levelled at the board in a move: embers fly from its head toward the board
	const CASTS: Record<string, number> = { spin_point: 320, win_point: 300, tumble_sweep: 360 };
	const BIG = ['win_big', 'trigger'];
	const DEAD_SPINS_PER_SLUMP = 6;
	const last: Record<string, string> = {};
	const vary = (group: string, moves: string[]) => {
		const open = moves.filter((move) => move !== last[group]);
		last[group] = open[Math.floor(Math.random() * open.length)];
		return last[group];
	};
	const STANDING = rig.poses as unknown as Record<string, { loop?: Loop; rest?: Channels }>;

	const sprite = (key: keyof typeof rig.parts, textureKey: string = key) => {
		const part = rig.parts[key];
		const item = new PIXI.Sprite(texture(textureKey));
		item.anchor.set(part.anchor.x, part.anchor.y);
		item.position.set(part.position.x, part.position.y);
		return item;
	};
	const flame = (point: { x: number; y: number; height: number }) => {
		const item = new PIXI.Sprite(texture('flame_0.png'));
		item.anchor.set(0.5, 1);
		item.blendMode = 'add';
		item.position.set(point.x, point.y);
		return { item, ...point, phase: Math.floor(Math.random() * 8) };
	};

	// build the puppet in the rig's drawing order
	const home = new PIXI.Container();
	const ground = new PIXI.Container(); // the step he stands on; it does not move with him
	ground.addChild(sprite('king_dais.png'));
	const root = new PIXI.Container();
	const wingLeft = sprite('king_wing.png');
	wingLeft.scale.x = -1;
	wingLeft.x = -rig.parts['king_wing.png'].position.x;
	const wingRight = sprite('king_wing.png');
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
	const crownFlames = rig.crown_flames.map(flame);
	const headSprite = sprite('king_head.png');
	const mouth = sprite('king_mouth.png');
	const jaw = sprite('king_jaw.png');
	const eyes = sprite('king_eyes.png');
	const eyeFlare = sprite('king_eye_flare.png');
	eyeFlare.blendMode = 'add';
	const crown = sprite('king_crown.png');
	head.addChild(...crownFlames.map(({ item }) => item), headSprite, mouth, jaw, eyes, eyeFlare, crown);

	const armPivot = rig.parts['king_arm.png'].position;
	const arm = new PIXI.Container();
	arm.pivot.set(armPivot.x, armPivot.y);
	const staffFlame = flame(rig.staff_flame);
	arm.addChild(sprite('king_arm.png'), staffFlame.item);

	root.addChild(wingLeft, wingRight, cape, sleeveLeft, sleeveRight, torso, tabard, hand, shoulderLeft, shoulderRight, chain, heat, head, arm);
	home.addChild(ground, root);

	// sparks that lift off the crown and the sceptre, in the puppet's own units
	const sparkLayer = new PIXI.Container();
	root.addChild(sparkLayer);
	const sparks = Array.from({ length: 64 }, () => {
		const item = new PIXI.Sprite(texture('spark.png'));
		item.anchor.set(0.5);
		item.blendMode = 'add';
		item.visible = false;
		sparkLayer.addChild(item);
		return { item, x: 0, y: 0, vx: 0, vy: 0, life: 0, span: 1, size: 0, pull: 60 };
	});
	const throwSpark = (x: number, y: number, power: number, aim?: { x: number; y: number }) => {
		const spark = sparks.find((entry) => entry.life <= 0);
		if (!spark) return;
		spark.x = x + (Math.random() - 0.5) * 50;
		spark.y = y - (aim ? 0 : 30);
		spark.vx = aim ? aim.x * (0.6 + Math.random() * 0.8) : (Math.random() - 0.5) * 120 * power;
		spark.vy = aim ? aim.y + (Math.random() - 0.5) * 260 : -(120 + Math.random() * 240) * power;
		spark.pull = aim ? 200 : 60;
		spark.span = spark.life = 0.7 + Math.random() * 0.9;
		spark.size = 16 + Math.random() * 26;
	};
	let sparkDebt = 0;
	let strikeAt = -1; // ms into a move at which the sceptre lands
	let castAt = -1; // ms into a move at which the claw throws embers
	let tumbles = 0; // tumbles so far in this spin; the fire builds with each one
	let chainHeat = 0;
	let blinkIn = 3000;
	let blink = 0;
	let fidgetIn = 6000;
	let deadSpins = 0;
	let gloating = false; // the big win banner is up
	let gloatMix = 0;
	let casting = 0; // embers still to leave the sceptre head, a few each frame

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
	let pose: { name: string; keys: Keys; elapsed: number; length: number; hold: '' | 'reel'; fade: number; big: boolean } | null = null;

	// What the last pose added on top of the standing loop. When a pose is replaced or ends away from
	// rest, this is carried over and eased out, so the puppet never jumps from one frame to the next.
	let offsets: Record<string, number> = {};
	let carry: { offsets: Record<string, number>; left: number } | null = null;
	const CARRY_MS = 320;
	const RELEASE_MS = 650;
	const smooth = (amount: number) => amount * amount * (3 - 2 * amount);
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

	const start = (name: string, hold: '' | 'reel' = '') => {
		const keys = MOVES[name]?.keys;
		if (!keys) return;
		strikeAt = STRIKES[name] ?? -1;
		castAt = CASTS[name] ?? -1;
		fidgetIn = 7000 + Math.random() * 6000;
		const length = Math.max(...Object.values(keys).map((track) => track[track.length - 1][0]));
		handOver();
		pose = { name, keys, elapsed: 0, length, hold, fade: 1, big: BIG.includes(name) };
	};

	const play = (asked: KingPose) => {
		if (asked === 'round_win') {
			deadSpins = 0;
			return;
		}
		if (asked === 'round_miss') {
			if (context.stateGame.gameType !== 'basegame') return;
			deadSpins += 1;
			if (deadSpins % DEAD_SPINS_PER_SLUMP === 0 && !pose?.big) start('slump');
			return;
		}
		const small = asked === 'spin' || asked === 'tumble' || asked === 'win_small';
		// a big move is not cut short by a small one
		if (pose && pose.big && pose.elapsed < pose.length && small) return;
		if (asked === 'spin') {
			tumbles = 0;
			start(vary('spin', SPIN_MOVES));
			return;
		}
		if (asked === 'tumble') {
			tumbles += 1;
			start(vary('tumble', TUMBLE_MOVES));
			return;
		}
		if (asked === 'win_small') {
			deadSpins = 0;
			start(vary('win', WIN_MOVES));
			return;
		}
		if (asked === 'win_big') gloating = true;
		deadSpins = 0;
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
		kingPose: ({ name }: EmitterEventAshKing) => play(name),
		winHide: () => (gloating = false),
	});

	const parentContext = getContextParent();
	parentContext.addToParent(home);

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			// in front of the dark overlay while the big win banner is up, over the board on wide screens,
			// behind it otherwise
			const stage = kingStage.front ?? (placement?.over ? kingStage.over : null) ?? home;
			if (root.parent !== stage) stage.addChild(ground, root);
			if (!root.visible) return;
			const delta = Math.min(ticker.deltaMS, 50);
			const seconds = delta / 1000;
			time += delta;

			// the free spins stance (wings out, eyes lit) eases in and out instead of switching
			const feature = context.stateGame.gameType === 'freegame';
			featureMix = Math.max(0, Math.min(1, featureMix + ((feature ? 1 : -1) * delta) / 600));
			gloatMix = Math.max(0, Math.min(1, gloatMix + ((gloating ? 1 : -1) * delta) / 500));
			const mix = smooth(featureMix);
			const gloat = smooth(gloatMix);
			const value: Channels = { ...REST };
			Object.entries(STANDING.free_spins.rest ?? {}).forEach(([channel, rest]) => {
				value[channel] += ((rest as number) - REST[channel]) * Math.max(mix, gloat);
			});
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

			// Standing: he breathes through the whole body, sways, shifts the sceptre, flexes the free
			// hand, blinks, and now and then does something of his own.
			const breath = Math.sin(time / 610);
			value['torso.scale'] += 0.008 * breath;
			value['shoulders.y'] += -5 * breath;
			value['head.y'] += -4 * Math.sin(time / 610 - 0.5);
			value['head.rotation'] += 1.8 * Math.sin(time / 2900) + 0.9 * Math.sin(time / 1730);
			value['root.rotation'] += 0.6 * Math.sin(time / 4700);
			value['arm.rotation'] += 1.1 * Math.sin(time / 2300);
			value['arm.y'] += -4 * Math.sin(time / 610 - 0.8);
			value['hand.rotation'] += 2.5 * Math.sin(time / 1900 + 2);
			// the banner is up: he laughs over it for as long as it stays
			if (gloat > 0) {
				const laugh = Math.max(0, Math.sin(time / 95));
				value['head.rotation'] += 6 * gloat;
				value['head.y'] += (-14 - 10 * laugh) * gloat;
				value['jaw.y'] += (10 + 12 * laugh) * gloat;
				value['shoulders.y'] += (-10 - 8 * laugh) * gloat;
				value['arm.y'] += (-40 - 14 * laugh) * gloat;
				value['flare.alpha'] += 0.5 * gloat;
			}
			blinkIn -= delta;
			if (blinkIn <= 0) {
				blinkIn = 2600 + Math.random() * 3800;
				blink = 1;
			}
			blink = Math.max(0, blink - delta / 170);
			value['eyes.alpha'] -= 0.85 * Math.sin(Math.min(1, blink) * Math.PI);
			// each tumble in a row stokes him; it dies down once the spin is over
			chainHeat += (Math.min(tumbles, 6) / 6 - chainHeat) * Math.min(1, delta / 400);
			value['flames.scale'] += chainHeat * 0.7;
			value['heat.alpha'] += chainHeat * 0.8;
			value['flare.alpha'] += chainHeat * 0.5;
			value['root.scale'] += chainHeat * 0.03;
			fidgetIn -= delta;
			if (fidgetIn <= 0 && !pose && !feature) start(FIDGETS[Math.floor(Math.random() * FIDGETS.length)]);

			// a reel still turning with a bonus in reach: lean in and hold until it stops
			const anticipating = context.stateGame.board.some((reel) => reel.reelState.anticipating);
			if (anticipating && pose?.hold !== 'reel') start('near_miss', 'reel');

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
				else pose.elapsed += delta;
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
					for (let index = 0; index < 22; index += 1) throwSpark(rig.staff_foot.x, rig.staff_foot.y + 20, 2.4);
					for (let index = 0; index < 8; index += 1) throwSpark(rig.staff_flame.x, rig.staff_flame.y, 2);
				}
				if (castAt >= 0 && current.elapsed >= castAt) {
					castAt = -1;
					casting = 14;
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

			const clamp = (alpha: number) => Math.max(0, Math.min(1, alpha));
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
			if (casting > 0) {
				// from the head of the sceptre, wherever the arm has carried it, across to the board
				const headX = rig.staff_flame.x - armPivot.x;
				const headY = rig.staff_flame.y - 60 - armPivot.y;
				const turn = arm.rotation;
				const fromX = arm.x + headX * Math.cos(turn) - headY * Math.sin(turn);
				const fromY = arm.y + headX * Math.sin(turn) + headY * Math.cos(turn);
				for (let index = 0; index < 3 && casting > 0; index += 1, casting -= 1) {
					throwSpark(fromX, fromY, 1, { x: 900, y: 260 });
				}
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

			const flames = Math.max(0.3, value['flames.scale']);
			const frame = Math.floor(time / 70);
			[...crownFlames, staffFlame].forEach((entry, index) => {
				entry.item.texture = texture(`flame_${(frame + entry.phase) % 8}.png`);
				entry.item.height = entry.height * flames;
				entry.item.width = entry.height * (128 / 192) * (1 + (flames - 1) * 0.4);
				if (index < crownFlames.length) entry.item.y = entry.y + crownY;
			});
		};
		const sparkTick = (ticker: PIXI.Ticker) => {
			if (!root.visible) return;
			const seconds = Math.min(ticker.deltaMS, 50) / 1000;
			sparkDebt += seconds * (5 + chainHeat * 14 + featureMix * 6 + gloatMix * 14);
			while (sparkDebt >= 1) {
				sparkDebt -= 1;
				const from = Math.random() < 0.3 ? rig.staff_flame : rig.crown_flames[Math.floor(Math.random() * rig.crown_flames.length)];
				// crown sparks follow the head: close enough at this size without tracking its tilt
				throwSpark(from.x, from.y, 1);
			}
			sparks.forEach((spark) => {
				if (spark.life <= 0) {
					spark.item.visible = false;
					return;
				}
				spark.life -= seconds;
				spark.vx *= 1 - seconds * 1.2;
				spark.vy += spark.pull * seconds;
				spark.x += (spark.vx + Math.sin(time / 300 + spark.size) * 30) * seconds;
				spark.y += spark.vy * seconds;
				const left = Math.max(0, spark.life / spark.span);
				spark.item.visible = true;
				spark.item.position.set(spark.x, spark.y);
				spark.item.width = spark.item.height = spark.size * (0.4 + 0.6 * left);
				spark.item.alpha = Math.min(1, left * 2);
			});
		};
		PIXI.Ticker.shared.add(tick);
		PIXI.Ticker.shared.add(sparkTick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
			PIXI.Ticker.shared.remove(sparkTick);
		};
	});
</script>
