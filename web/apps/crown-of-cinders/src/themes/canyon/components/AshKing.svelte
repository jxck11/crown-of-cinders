<script lang="ts" module>
	// Coyote Canyon's own figure. It takes the place of the shared AshKing.svelte while this theme is
	// built (see themes/override-plugin.js), so it hands on the same stage the other components use.
	import { kingStage as sharedStage } from '../../../components/AshKing.svelte';

	export const kingStage = sharedStage;
</script>

<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';
	import { stateBet, stateBetDerived } from 'state-shared';

	import { getContext } from '../../../game/context';
	import { SYMBOL_SIZE, KING_CAST_AT, KING_CAST_FLIGHT } from '../../../game/constants';
	import type { Position } from '../../../game/types';
	import type { KingPose } from '../../../components/AshKing.svelte';
	import rig from '$themeStatic/assets/sprites/king_rig.json';

	// The coyote outlaw stands beside the board (behind it on upright phones) as a jointed puppet.
	// king_rig.json holds the parts and where they join; this file moves them. He listens to the same
	// game events as the first theme's figure, but every move here is his own and is built the way a
	// cartoon moves: he squashes before he springs, stretches in the air and squashes again when he
	// lands, and his hat is its own actor.
	//
	//   - at rest he bobs on his heels, tail swishing, the fuse on his dynamite fizzing;
	//   - a spin starts: he drops, springs up (the hat hops off his head and back) and turns to watch
	//     the board, bouncing on his toes with his tail going until the round is over;
	//   - a win: he tips his hat at the board and sheriff's stars fly out of it onto the winning
	//     cells. That is what lights them. A good win throws the hat up for one turn, a great win
	//     takes him off the ground with it;
	//   - a reel still turning with the bonus in reach: up on tiptoe, hat lifted, shaking; if it
	//     misses he sags and the hat drops over his eyes;
	//   - free spins are won: he leaps, the dynamite goes off, the hat is blown sky high and comes
	//     back down, and the showdown poncho whips out;
	//   - the big win banner: a leap and then a jig for as long as it is up, coins jumping out of
	//     his loot pouch;
	//   - the Golden Eagle sweeps in: he ducks under his hat.
	// The fuse is a gauge: it burns taller with every Dynamite landed, every star alight, how big
	// the biggest star is, and with Star Spins switched on. In free spins he stands differently:
	// hat low, eyes lit, poncho out and blowing.
	type Channels = Record<string, number>;
	type Keys = Record<string, number[][]>;

	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;
	const radians = (degrees: number) => (degrees * Math.PI) / 180;
	const REST: Channels = {
		'root.x': 0, 'root.y': 0, 'root.rotation': 0, 'root.sx': 1, 'root.sy': 1,
		'head.x': 0, 'head.y': 0, 'head.rotation': 0, 'jaw.y': 0,
		'hat.x': 0, 'hat.y': 0, 'hat.rotation': 0,
		'shoulders.y': 0, 'arm.x': 0, 'arm.y': 0, 'arm.rotation': 0, 'hand.rotation': 0,
		tail: 0, pouch: 0, 'wings.alpha': 0, 'wings.rotation': 0,
		'eyes.alpha': 1, 'flare.alpha': 0, 'heat.alpha': 0, fuse: 1,
	}; // prettier-ignore

	// Every move as [ms, value] keys, in pixels of the puppet and degrees. Each ends back at rest
	// (a whole number of hat turns counts as rest).
	const MOVES: Record<string, Keys> = {
		// a spin starts: squash, spring, the hat hops
		spin_hop: {
			'root.sy': [[0, 1], [90, 0.92], [210, 1.07], [340, 0.96], [460, 1.02], [600, 1]],
			'root.sx': [[0, 1], [90, 1.06], [210, 0.95], [340, 1.03], [600, 1]],
			'root.y': [[0, 0], [90, 0], [220, -50], [340, 0], [600, 0]],
			'hat.y': [[0, 0], [110, 8], [270, -110], [430, -20], [510, 10], [640, 0]],
			'hat.rotation': [[0, 0], [270, -9], [510, 4], [640, 0]],
			'head.rotation': [[0, 0], [210, 6], [600, 0]],
			'hand.rotation': [[0, 0], [220, -24], [420, 8], [640, 0]],
			'jaw.y': [[0, 0], [220, 12], [520, 0]],
			fuse: [[0, 1], [220, 1.5], [700, 1]],
		},
		// a small win: a tip of the hat toward the board
		tip_1: {
			'hat.y': [[0, 0], [70, 8], [240, -120], [430, -104], [640, 8], [780, 0]],
			'hat.x': [[0, 0], [240, 34], [430, 30], [780, 0]],
			'hat.rotation': [[0, 0], [70, -4], [240, 26], [430, 22], [780, 0]],
			'head.rotation': [[0, 0], [70, -3], [240, 7], [780, 0]],
			'root.sy': [[0, 1], [70, 0.97], [240, 1.03], [520, 0.99], [780, 1]],
			'root.sx': [[0, 1], [70, 1.02], [240, 0.98], [780, 1]],
			'jaw.y': [[0, 0], [240, 14], [700, 0]],
			'flare.alpha': [[0, 0], [240, 0.5], [780, 0]],
		},
		// a good win: the hat goes up for one full turn and he catches it on his head
		tip_2: {
			'root.sy': [[0, 1], [90, 0.93], [300, 1.06], [560, 1], [820, 0.95], [940, 1.02], [1080, 1]],
			'root.sx': [[0, 1], [90, 1.05], [300, 0.96], [820, 1.04], [1080, 1]],
			'root.y': [[0, 0], [90, 6], [300, -36], [470, 0], [1080, 0]],
			'hat.y': [[0, 0], [90, 10], [300, -250], [470, -310], [800, 0], [880, 16], [1080, 0]],
			'hat.x': [[0, 0], [300, 40], [800, 0]],
			'hat.rotation': [[0, 0], [90, -6], [300, 50], [800, 360], [1080, 360]],
			'head.rotation': [[0, 0], [90, -4], [300, 9], [800, 5], [880, -2], [1080, 0]],
			'head.y': [[0, 0], [800, 0], [880, 14], [1080, 0]],
			'arm.rotation': [[0, 0], [300, -6], [1080, 0]],
			'hand.rotation': [[0, 0], [300, -40], [800, -20], [1080, 0]],
			'jaw.y': [[0, 0], [300, 24], [820, 16], [1080, 0]],
			'flare.alpha': [[0, 0], [300, 0.8], [900, 0.6], [1080, 0]],
			fuse: [[0, 1], [300, 1.7], [1080, 1]],
		},
		// a great win: he leaves the ground, the hat goes up for two turns and stars pour out of it
		tip_3: {
			'root.sy': [[0, 1], [130, 0.86], [330, 1.12], [640, 1.05], [930, 0.88], [1060, 1.05], [1240, 1]],
			'root.sx': [[0, 1], [130, 1.1], [330, 0.93], [640, 0.98], [930, 1.09], [1060, 0.98], [1240, 1]],
			'root.y': [[0, 0], [130, 14], [430, -160], [640, -176], [920, 0], [1240, 0]],
			'hat.y': [[0, 0], [130, 12], [520, -430], [820, -480], [1290, -20], [1380, 18], [1540, 0]],
			'hat.x': [[0, 0], [520, 50], [1290, 0]],
			'hat.rotation': [[0, 0], [130, -8], [520, 210], [1290, 720], [1540, 720]],
			'head.rotation': [[0, 0], [130, -6], [430, 10], [1290, 6], [1380, -3], [1540, 0]],
			'head.y': [[0, 0], [1290, 0], [1380, 18], [1540, 0]],
			'arm.y': [[0, 0], [130, 14], [430, -120], [920, 12], [1240, 0]],
			'arm.rotation': [[0, 0], [430, -10], [920, 3], [1240, 0]],
			'hand.rotation': [[0, 0], [430, -70], [920, 12], [1240, 0]],
			'jaw.y': [[0, 0], [430, 38], [1150, 28], [1450, 0]],
			'flare.alpha': [[0, 0], [430, 1], [1250, 0.9], [1540, 0]],
			'heat.alpha': [[0, 0], [430, 0.7], [1250, 0.5], [1540, 0]],
			fuse: [[0, 1], [430, 2.2], [1540, 1]],
		},
		// a reel is still turning with the bonus in reach: up on tiptoe, hat lifted, and hold
		near_miss: {
			'root.sy': [[0, 1], [150, 0.95], [520, 1.08]],
			'root.sx': [[0, 1], [150, 1.03], [520, 0.95]],
			'root.rotation': [[0, 0], [150, -1.5], [520, 5]],
			'root.x': [[0, 0], [520, 28]],
			'hat.y': [[0, 0], [150, 6], [520, -50]],
			'hat.rotation': [[0, 0], [520, -10]],
			'head.rotation': [[0, 0], [560, 8]],
			'jaw.y': [[0, 0], [560, 20]],
			'hand.rotation': [[0, 0], [520, -34]],
			'flare.alpha': [[0, 0], [560, 0.5]],
			fuse: [[0, 1], [520, 1.8]],
		},
		// it missed: he sags and the hat drops over his eyes
		sag: {
			'root.sy': [[0, 1], [220, 0.92], [780, 0.94], [1150, 1]],
			'root.sx': [[0, 1], [220, 1.05], [780, 1.04], [1150, 1]],
			'hat.y': [[0, 0], [120, -10], [300, 40], [800, 36], [1150, 0]],
			'hat.rotation': [[0, 0], [300, 6], [800, 5], [1150, 0]],
			'head.y': [[0, 0], [260, 22], [800, 20], [1150, 0]],
			'head.rotation': [[0, 0], [260, -6], [800, -5], [1150, 0]],
			'shoulders.y': [[0, 0], [260, 18], [800, 16], [1150, 0]],
			'hand.rotation': [[0, 0], [260, 10], [1150, 0]],
			fuse: [[0, 1], [260, 0.6], [1150, 1]],
		},
		// free spins are won: he leaps, the dynamite goes off, the hat is blown off and the poncho comes out
		trigger: {
			'root.sy': [[0, 1], [140, 0.84], [360, 1.14], [560, 1.02], [780, 0.88], [920, 1.05], [1120, 1]],
			'root.sx': [[0, 1], [140, 1.12], [360, 0.92], [560, 1], [780, 1.1], [920, 0.98], [1120, 1]],
			'root.y': [[0, 0], [140, 16], [410, -210], [560, -226], [770, 0], [1120, 0]],
			'arm.y': [[0, 0], [140, 20], [410, -250], [560, -276], [770, 12], [1120, 0]],
			'arm.rotation': [[0, 0], [410, -14], [560, 9], [770, 0]],
			'hat.y': [[0, 0], [560, -40], [700, -620], [1150, -780], [1950, -20], [2040, 18], [2200, 0]],
			'hat.x': [[0, 0], [700, -60], [1150, -90], [1950, 0]],
			'hat.rotation': [[0, 0], [560, 0], [1950, 1080], [2200, 1080]],
			'head.rotation': [[0, 0], [410, -6], [560, 6], [1950, 4], [2040, -3], [2200, 0]],
			'head.y': [[0, 0], [1950, 0], [2040, 18], [2200, 0]],
			'jaw.y': [[0, 0], [560, 42], [1750, 30], [2150, 0]],
			'hand.rotation': [[0, 0], [410, -76], [1750, -50], [2150, 0]],
			'wings.alpha': [[0, 0], [560, 0], [800, 1]],
			'wings.rotation': [[0, 28], [560, 28], [900, -13], [1250, 6], [1700, 0]],
			'flare.alpha': [[0, 0], [560, 1], [1800, 1], [2400, 0.35]],
			'heat.alpha': [[0, 0], [560, 1], [2400, 0.5]],
			fuse: [[0, 1], [560, 2.8], [2400, 1.4]],
		},
		// the big win banner goes up: a leap with the hat thrown; the jig that follows is in the tick
		win_big: {
			'root.sy': [[0, 1], [120, 0.86], [330, 1.12], [640, 1.04], [900, 0.88], [1030, 1.05], [1200, 1]],
			'root.sx': [[0, 1], [120, 1.1], [330, 0.93], [900, 1.1], [1030, 0.98], [1200, 1]],
			'root.y': [[0, 0], [120, 14], [430, -190], [640, -204], [890, 0], [1200, 0]],
			'hat.y': [[0, 0], [430, -210], [720, -580], [1330, -20], [1420, 16], [1580, 0]],
			'hat.rotation': [[0, 0], [430, 0], [1330, 720], [1580, 720]],
			'hand.rotation': [[0, 0], [430, -84], [1300, -40], [1580, 0]],
			'arm.y': [[0, 0], [430, -150], [890, 10], [1200, 0]],
			'jaw.y': [[0, 0], [430, 40], [1400, 20], [1580, 0]],
			'wings.rotation': [[0, 26], [430, -12], [800, 4], [1580, 0]],
			'flare.alpha': [[0, 0], [430, 1], [1580, 0]],
			fuse: [[0, 1], [430, 2.2], [1580, 1]],
		},
		// the Golden Eagle sweeps over: he ducks under his hat, then peeks out
		duck: {
			'root.sy': [[0, 1], [160, 0.82], [950, 0.84], [1180, 1.05], [1340, 1]],
			'root.sx': [[0, 1], [160, 1.12], [950, 1.1], [1180, 0.97], [1340, 1]],
			'hat.y': [[0, 0], [100, -16], [240, 40], [950, 36], [1180, -34], [1340, 0]],
			'hat.rotation': [[0, 0], [240, -6], [950, -5], [1180, 6], [1340, 0]],
			'head.y': [[0, 0], [160, 30], [950, 26], [1340, 0]],
			'shoulders.y': [[0, 0], [160, -20], [950, -18], [1340, 0]],
			'hand.rotation': [[0, 0], [160, -50], [950, -46], [1340, 0]],
			'arm.rotation': [[0, 0], [160, -8], [950, -7], [1340, 0]],
			'flare.alpha': [[0, 0], [300, 0.7], [950, 0.6], [1340, 0]],
			fuse: [[0, 1], [300, 2], [1340, 1]],
		},
	};
	const TIPS = ['tip_1', 'tip_2', 'tip_3'];
	const BIG = ['win_big', 'trigger'];
	const BOOM_AT = 560; // ms into the trigger at which the dynamite goes off
	// when his boots come back down in a move, ms in: dust kicks up
	const LANDS: Record<string, number> = { spin_hop: 340, tip_2: 470, tip_3: 920, trigger: 770, win_big: 890 };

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
	type Tongue = { item: PIXI.Sprite; core: PIXI.Sprite; height: number; phase: number; from: number };
	const tongue = (x: number, y: number, height: number, from = 0): Tongue => {
		const make = () => {
			const item = new PIXI.Sprite(texture('flame_0.png'));
			item.anchor.set(0.5, 0.96);
			item.blendMode = 'add';
			item.position.set(x, y);
			return item;
		};
		return { item: make(), core: make(), height, phase: Math.random() * 8, from };
	};

	// build the puppet in the rig's drawing order
	const home = new PIXI.Container();
	const ground = new PIXI.Container(); // the boardwalk; it does not move with him
	const floorGlow = glow(rig.floor.x, rig.floor.y + 10, 0xff8a3a);
	const dustLayer = new PIXI.Container();
	ground.addChild(sprite('king_dais.png'), floorGlow, dustLayer);
	const root = new PIXI.Container();
	const aura = glow(0, -330, 0xff5a2a);
	const wingLeft = sprite('king_wing.png');
	wingLeft.scale.x = -1;
	wingLeft.x = -rig.parts['king_wing.png'].position.x;
	const wingRight = sprite('king_wing.png');
	const tail = sprite('king_cape.png');
	const sleeveLeft = sprite('king_sleeve.png');
	const sleeveRight = sprite('king_sleeve.png');
	const torso = sprite('king_torso.png');
	const pouch = sprite('king_tabard.png');
	const hand = sprite('king_hand.png');
	const shoulderLeft = sprite('king_shoulder_l.png');
	const shoulderRight = sprite('king_shoulder_r.png');
	const bandana = sprite('king_chain.png');
	const heat = sprite('king_heat.png');
	heat.blendMode = 'add';

	const head = new PIXI.Container();
	head.pivot.set(rig.head_pivot.x, rig.head_pivot.y);
	const headSprite = sprite('king_head.png');
	const mouth = sprite('king_mouth.png');
	const jaw = sprite('king_jaw.png');
	const eyes = sprite('king_eyes.png');
	const eyeFlare = sprite('king_eye_flare.png');
	eyeFlare.blendMode = 'add';
	const hat = sprite('king_crown.png');
	head.addChild(headSprite, mouth, jaw, eyes, eyeFlare, hat);

	const armPivot = rig.parts['king_arm.png'].position;
	const arm = new PIXI.Container();
	arm.pivot.set(armPivot.x, armPivot.y);
	// the lit fuse on the dynamite; it burns straight up however the pole is tilted
	const FUSE = { x: rig.staff_flame.x, y: rig.staff_flame.y + 40 };
	const fuseFire = new PIXI.Container();
	fuseFire.position.set(FUSE.x, FUSE.y);
	const fuseGlow = glow(0, -40, 0xffa23a);
	const fuseTongues = [tongue(0, 0, 170), tongue(-20, 6, 120, 0.25), tongue(20, 6, 120, 0.25), tongue(0, 0, 330, 0.6)];
	fuseFire.addChild(fuseGlow, ...fuseTongues.flatMap(({ item, core }) => [item, core]));
	const armSprite = sprite('king_arm.png');
	arm.addChild(armSprite, fuseFire);

	const coinLayer = new PIXI.Container();
	const sparkLayer = new PIXI.Container();
	root.addChild(aura, wingLeft, wingRight, tail, sleeveLeft, sleeveRight, torso, pouch, coinLayer, hand, shoulderLeft, shoulderRight, bandana, heat, head, arm, sparkLayer);
	home.addChild(ground, root);
	// at sunset everything on him takes the colour of the light
	const tinted = [tail, sleeveLeft, sleeveRight, torso, pouch, hand, shoulderLeft, shoulderRight, bandana, headSprite, jaw, hat, armSprite];

	// small pools of sprites: sparks off the fuse, coins out of the pouch, dust under his boots
	type Mote = { item: PIXI.Sprite; x: number; y: number; vx: number; vy: number; life: number; span: number; size: number; grow: number; turn: number; pull: number };
	const pool = (layer: PIXI.Container, count: number, key: string, add: boolean, tint = 0xffffff): Mote[] =>
		Array.from({ length: count }, () => {
			const item = new PIXI.Sprite(texture(key));
			item.anchor.set(0.5);
			if (add) item.blendMode = 'add';
			item.tint = tint;
			item.visible = false;
			layer.addChild(item);
			return { item, x: 0, y: 0, vx: 0, vy: 0, life: 0, span: 1, size: 0, grow: 0, turn: 0, pull: 0 };
		});
	const sparks = pool(sparkLayer, 64, 'spark.png', true);
	const coins = pool(coinLayer, 28, 'coin_0.png', false);
	const dust = pool(dustLayer, 14, 'puff.png', false, 0xf3d9a8);
	const emit = (from: Mote[], values: Partial<Mote>) => {
		const free = from.find((entry) => entry.life <= 0);
		if (free) Object.assign(free, { grow: 0, turn: 0, pull: 0, ...values, span: values.life ?? 1 });
	};
	const fuseSpark = (power: number) =>
		emit(sparks, {
			x: FUSE.x + (Math.random() - 0.5) * 40,
			y: FUSE.y - 40,
			vx: (Math.random() - 0.5) * 220 * power,
			vy: -(100 + Math.random() * 260) * power,
			life: 0.5 + Math.random() * 0.7,
			size: 16 + Math.random() * 26,
			pull: 420,
		});
	const kickDust = (power: number) => {
		for (let index = 0; index < 4 + power * 2; index += 1) {
			const side = index % 2 ? 1 : -1;
			emit(dust, {
				x: rig.floor.x + side * (120 + Math.random() * 160),
				y: rig.floor.y - 10,
				vx: side * (120 + Math.random() * 200) * power,
				vy: -30 - Math.random() * 50,
				life: 0.45 + Math.random() * 0.3,
				size: 60,
				grow: 150 * power,
			});
		}
	};

	// The stars he throws: they leave the hat and land on cells of the board, drawn above the board
	// in the main layout's units.
	const starLayer = new PIXI.Container();
	const bits = pool(starLayer, 200, 'spark.png', true);
	const bit = (key: string, x: number, y: number, vx: number, vy: number, life: number, size: number, grow: number, pull = 0, tint = 0xffffff) => {
		const free = bits.find((entry) => entry.life <= 0);
		if (!free) return;
		free.item.texture = texture(key);
		free.item.tint = tint;
		Object.assign(free, { x, y, vx, vy, life, span: life, size, grow, pull, turn: 0 });
	};
	type Star = { fromX: number; fromY: number; viaX: number; viaY: number; toX: number; toY: number; wait: number; at: number; span: number; size: number; spin: number; item: PIXI.Sprite; halo: PIXI.Sprite };
	const starSprites = Array.from({ length: 16 }, () => {
		const halo = glow(0, 0, 0xffb030);
		const item = new PIXI.Sprite(texture('shard.png'));
		item.anchor.set(0.5);
		item.tint = 0xffd23a;
		halo.visible = item.visible = false;
		starLayer.addChild(halo, item);
		return { item, halo };
	});
	let stars: Star[] = [];

	let sparkDebt = 0;
	let coinDebt = 0;
	let castAt = -1; // ms into a move at which the stars leave the hat
	let boomAt = -1;
	let landAt = -1;
	let aimed: { cells: Position[]; power: number } | null = null;
	let wins = 0;
	let scatters = 0;
	let fire = 0; // how hard the fuse burns: 0 at rest, about 1.5 at its hottest
	let surge = 0;
	let blinkIn = 3000;
	let blink = 0;
	let watching = false;
	let watchMix = 0;
	let gloating = false;
	let gloatMix = 0;
	let gust = 0; // wind in the poncho

	let baseScale = 0.4;
	let mirror = 1;
	const placement = $derived.by(() => {
		const type = context.stateLayoutDerived.layoutType();
		if (type === 'portrait') return { x: 400, y: 459, scale: 0.39, mirror: false, over: false };
		if (type === 'tablet') return { x: 500, y: 318, scale: 0.3, mirror: false, over: false };
		if (type === 'landscape') return { x: 190, y: 590, scale: 0.4, mirror: false, over: true };
		return { x: 184, y: 518, scale: 0.385, mirror: false, over: true };
	});
	$effect(() => {
		baseScale = placement.scale;
		mirror = placement.mirror ? -1 : 1;
		ground.position.set(placement.x, placement.y);
		ground.scale.set(baseScale * mirror, baseScale);
	});

	let time = 0;
	let featureMix = 0;
	let pose: { name: string; keys: Keys; elapsed: number; length: number; hold: boolean; fade: number; big: boolean; rate: number } | null = null;

	// What the last pose added on top of the standing loop. When a pose is replaced or ends away
	// from rest, this is carried over and eased out, so the puppet never jumps between frames.
	let offsets: Record<string, number> = {};
	let carry: { offsets: Record<string, number>; left: number } | null = null;
	const CARRY_MS = 260;
	const RELEASE_MS = 420;
	const smooth = (amount: number) => amount * amount * (3 - 2 * amount);
	const clamp = (amount: number) => Math.max(0, Math.min(1, amount));
	const wholeTurns = (degrees: number) => ((((degrees + 180) % 360) + 360) % 360) - 180;
	const handOver = () => {
		const next: Record<string, number> = { ...offsets };
		if (carry) {
			const weight = smooth(carry.left);
			Object.entries(carry.offsets).forEach(([channel, offset]) => {
				next[channel] = (next[channel] ?? 0) + offset * weight;
			});
		}
		if (next['hat.rotation']) next['hat.rotation'] = wholeTurns(next['hat.rotation']);
		carry = Object.values(next).some((offset) => Math.abs(offset) > 0.001) ? { offsets: next, left: 1 } : null;
		offsets = {};
	};

	const spring = (stiffness: number, damping: number) => {
		let at = 0;
		let speed = 0;
		return (target: number, seconds: number) => {
			speed += (stiffness * (target - at) - damping * speed) * seconds;
			at += speed * seconds;
			return at;
		};
	};
	const tailSpring = spring(60, 5);
	const pouchSpring = spring(50, 4);
	const hatSpring = spring(240, 12);
	const wingSpring = spring(60, 6);
	const handSpring = spring(48, 6);
	let lastRootX = 0;
	let lastRootY = 0;

	// the mouth of the hat in the puppet's units, wherever the move has carried it
	const hatPoint = () => head.toGlobal(new PIXI.Point(hat.x, hat.y + 30));
	const cellPoint = (cell: Position) => {
		const layout = context.stateGameDerived.boardLayout();
		return {
			x: layout.x + ((cell.reel + 0.5) * SYMBOL_SIZE - layout.pivot.x) * layout.scale,
			y: layout.y + ((cell.row - 0.5) * SYMBOL_SIZE - layout.pivot.y) * layout.scale,
		};
	};
	const MAX_STARS = 14;
	const launch = (cells: Position[], power: number) => {
		if (cells.length === 0 || !starLayer.parent) return;
		const from = starLayer.toLocal(hatPoint());
		// more cells than stars: thin them evenly, so they still cover the whole win
		const step = Math.max(1, cells.length / MAX_STARS);
		const picked = Array.from({ length: Math.min(cells.length, MAX_STARS) }, (unused, index) => cells[Math.floor(index * step)]);
		const speed = stateBetDerived.timeScale();
		const flight = KING_CAST_FLIGHT[power as 1 | 2 | 3] / speed;
		picked.forEach((cell, index) => {
			const to = cellPoint(cell);
			const reach = Math.hypot(to.x - from.x, to.y - from.y);
			const late = (index / picked.length) * 110;
			const free = starSprites[(stars.length + index) % starSprites.length];
			stars.push({
				fromX: from.x,
				fromY: from.y,
				viaX: (from.x + to.x) / 2 + (Math.random() - 0.5) * reach * 0.2,
				viaY: Math.min(from.y, to.y) - reach * (0.25 + Math.random() * 0.2),
				toX: to.x,
				toY: to.y,
				wait: late / speed,
				at: 0,
				span: flight - late / speed,
				size: 34 + power * 7,
				spin: (Math.random() < 0.5 ? -1 : 1) * (9 + Math.random() * 6),
				...free,
			});
		});
		bit('glow.png', from.x, from.y, 0, 0, 0.22, 90 + power * 40, -60, 0, 0xffc040);
		for (let index = 0; index < 5 + power * 3; index += 1) {
			const angle = Math.random() * Math.PI * 2;
			const pace = 80 + Math.random() * 200;
			bit('shard.png', from.x, from.y, Math.cos(angle) * pace, Math.sin(angle) * pace - 80, 0.3 + Math.random() * 0.3, 12, -8, 300, 0xffe98f);
		}
		surge = Math.max(surge, 0.5 + power * 0.2);
	};

	const start = (name: string, hold = false, rate = 1) => {
		const keys = MOVES[name];
		if (!keys) return;
		// stars he was about to throw are not lost when another move takes over
		if (aimed && castAt >= 0) launch(aimed.cells, aimed.power);
		aimed = null;
		castAt = TIPS.includes(name) ? KING_CAST_AT[(TIPS.indexOf(name) + 1) as 1 | 2 | 3] : -1;
		boomAt = name === 'trigger' ? BOOM_AT : -1;
		landAt = LANDS[name] ?? -1;
		const length = Math.max(...Object.values(keys).map((track) => track[track.length - 1][0]));
		handOver();
		pose = { name, keys, elapsed: 0, length, hold, fade: 1, big: BIG.includes(name), rate };
	};
	const busy = () => !!pose && pose.big && pose.elapsed < pose.length;
	const tipping = () => !!pose && TIPS.includes(pose.name) && castAt >= 0;

	const cast = ({ cells, power, win }: { cells: Position[]; power: 1 | 2 | 3; win?: boolean }) => {
		if (win) wins += 1;
		// in the middle of a big move he does not break off: the stars simply leave the hat
		if (busy()) {
			launch(cells, power);
			return;
		}
		start(TIPS[power - 1], false, stateBetDerived.timeScale());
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
			if (busy() || tipping()) return;
			start('spin_hop', false, stateBetDerived.timeScale());
			return;
		}
		if (asked === 'phoenix') {
			surge = 1.4;
			if (!busy()) start('duck');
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
				return value0 + (value1 - value0) * smooth(progress);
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

	getContextParent().addToParent(home);

	const burn = (entry: Tongue, level: number, lift: number) => {
		const shown = entry.from > 0 ? clamp((level - entry.from) / 0.3) : 1;
		entry.item.visible = entry.core.visible = shown > 0.01;
		if (shown <= 0.01) return;
		const frame = Math.floor(time / 62 + entry.phase) % 8;
		const flicker = 1 + 0.13 * Math.sin(time / 97 + entry.phase * 2.3) + 0.07 * Math.sin(time / 41 + entry.phase);
		const height = entry.height * lift * flicker;
		entry.item.texture = texture(`flame_${frame}.png`);
		entry.item.height = height;
		entry.item.width = entry.height * 0.6 * (1 + (lift - 1) * 0.35);
		entry.item.alpha = shown;
		entry.core.texture = texture(`flame_${(frame + 3) % 8}.png`);
		entry.core.height = height * 0.62;
		entry.core.width = entry.item.width * 0.6;
		entry.core.alpha = shown * clamp(0.35 + level * 0.5);
	};
	const move = (entry: Mote, seconds: number) => {
		if (entry.life <= 0) {
			entry.item.visible = false;
			return 0;
		}
		entry.life -= seconds;
		entry.vy += entry.pull * seconds;
		entry.x += entry.vx * seconds;
		entry.y += entry.vy * seconds;
		const left = Math.max(0, entry.life / entry.span);
		entry.item.visible = true;
		entry.item.position.set(entry.x, entry.y);
		entry.item.width = entry.item.height = Math.max(1, entry.size + entry.grow * (1 - left));
		entry.item.rotation += entry.turn * seconds;
		return left;
	};

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			// in front of the dark overlay while the big win banner is up, over the board on wide
			// screens, behind it otherwise; the stars he throws are always above the board
			const stage = kingStage.front ?? (placement.over ? kingStage.over : null) ?? home;
			const top = kingStage.over ?? home;
			if (root.parent !== stage) stage.addChild(ground, root);
			if (starLayer.parent !== top) top.addChild(starLayer);
			const delta = Math.min(ticker.deltaMS, 50);
			const seconds = delta / 1000;
			// moves keep to the clock even when frames are slow, so his stars land when the game expects them
			const clock = Math.min(ticker.deltaMS, 250);
			time += delta;

			const feature = context.stateGame.gameType === 'freegame';
			featureMix = clamp(featureMix + ((feature ? 1 : -1) * delta) / 600);
			gloatMix = clamp(gloatMix + ((gloating ? 1 : -1) * delta) / 400);
			watchMix = clamp(watchMix + ((watching ? 1 : -1) * delta) / 300);
			const mix = smooth(featureMix);
			const gloat = smooth(gloatMix);
			const watch = smooth(watchMix);
			const easy = 1 - mix; // how much of the easy-going base game stance is left
			const value: Channels = { ...REST };

			// Standing in the base game: a bob on his heels that squashes and stretches him a little,
			// a lazy tail, a slow look around.
			const bob = Math.sin(time / 330);
			value['root.sy'] += 0.014 * bob * (0.4 + 0.6 * easy);
			value['root.sx'] -= 0.01 * bob * (0.4 + 0.6 * easy);
			value['shoulders.y'] += -5 * bob;
			value['head.y'] += -5 * Math.sin(time / 330 - 0.6);
			value['head.rotation'] += (2.2 * Math.sin(time / 2500) + 1 * Math.sin(time / 1630)) * (1 - 0.6 * watch) * easy;
			value['arm.rotation'] += 1.2 * Math.sin(time / 2100);
			value['hand.rotation'] += 3 * Math.sin(time / 1700 + 2);
			value.tail += 5 * Math.sin(time / 760) * easy;
			// a round is in play: he turns to the board, up on his toes, tail going
			const toes = Math.abs(Math.sin(time / 240));
			value['head.rotation'] += 8 * watch;
			value['head.x'] += 14 * watch;
			value['root.rotation'] += 2 * watch;
			value['root.x'] += 12 * watch;
			value['root.y'] += -9 * toes * watch * easy;
			value['hand.rotation'] += -8 * watch;
			value.tail += 9 * Math.sin(time / 110) * watch * easy;
			// the showdown: hat low, chin down, eyes lit, poncho out and blowing, tail still
			value['hat.y'] += 16 * mix;
			value['head.y'] += 6 * mix;
			value['head.rotation'] += -3 * mix + 1.2 * Math.sin(time / 3100) * mix;
			value['flare.alpha'] += 0.4 * mix;
			value['heat.alpha'] += 0.35 * mix;
			value['wings.alpha'] += Math.max(mix, gloat);
			gust += (Math.random() < seconds * 0.5 ? 1 : 0) * 6;
			gust = Math.max(0, gust - seconds * 9);
			value['wings.rotation'] += (4 * Math.sin(time / 900) + 2 * Math.sin(time / 370) - gust) * Math.max(mix, gloat);
			// the banner is up: a jig for as long as it stays, hopping from boot to boot
			if (gloat > 0) {
				const beat = time / 230;
				const hop = Math.abs(Math.sin(beat));
				const side = Math.sin(beat / 2);
				value['root.y'] += -54 * hop * gloat;
				value['root.x'] += 22 * side * gloat;
				value['root.rotation'] += 5 * side * gloat;
				value['root.sy'] += (0.05 * hop - 0.04 * (1 - hop)) * gloat;
				value['root.sx'] += (0.04 * (1 - hop) - 0.03 * hop) * gloat;
				value['head.rotation'] += -6 * side * gloat;
				value['jaw.y'] += (14 + 14 * hop) * gloat;
				value['hat.y'] += -30 * hop * gloat;
				value['hat.rotation'] += 8 * side * gloat;
				value['hand.rotation'] += (-50 + 26 * side) * gloat;
				value['arm.y'] += -60 * hop * gloat;
				value['flare.alpha'] += 0.4 * gloat;
			}
			blinkIn -= delta;
			if (blinkIn <= 0) {
				blinkIn = 2400 + Math.random() * 3600;
				blink = 1;
			}
			blink = Math.max(0, blink - delta / 160);
			value['eyes.alpha'] -= 0.9 * Math.sin(Math.min(1, blink) * Math.PI);

			// How hard the fuse burns: Dynamite landed, stars alight and how big the biggest is, wins in
			// a row, free spins, and Star Spins switched on. It climbs fast and sinks slowly.
			let lit = 0;
			let hottest = 0;
			context.stateGame.embers.forEach((reel) =>
				reel.forEach((ember) => {
					if (ember > 0) lit += 1;
					if (ember > hottest) hottest = ember;
				}),
			);
			const starLevel = lit > 0 ? Math.min(1, 0.2 + (Math.log2(hottest) / 8) * 0.5 + (lit / 30) * 0.3) : 0;
			const ante = stateBet.activeBetModeKey.toUpperCase() === 'EMBER' ? 0.18 : 0;
			const wanted = Math.min(1.5, ante + 0.4 * mix + 0.65 * starLevel + 0.24 * Math.min(scatters, 4) + 0.08 * Math.min(wins, 5) + 0.4 * gloat);
			fire += (wanted - fire) * Math.min(1, delta / (wanted > fire ? 240 : 1100));
			surge = Math.max(0, surge - delta / 520);
			const level = fire + surge * 0.45;
			value['flare.alpha'] += Math.min(0.4, fire * 0.3) + surge * 0.25;

			// a reel still turning with a bonus in reach: tiptoe and hold until it stops
			const anticipating = context.stateGame.board.some((reel) => reel.reelState.anticipating);
			if (anticipating && !pose?.hold && !pose?.big) start('near_miss', true);

			if (carry) {
				carry.left = Math.max(0, carry.left - delta / CARRY_MS);
				const weight = smooth(carry.left);
				Object.entries(carry.offsets).forEach(([channel, offset]) => {
					value[channel] += offset * weight;
				});
				if (carry.left <= 0) carry = null;
			}

			if (pose) {
				if (pose.hold && !anticipating) pose.fade = Math.max(0, pose.fade - delta / RELEASE_MS);
				else pose.elapsed += clock * pose.rate;
				const current = pose;
				const weight = smooth(current.fade);
				offsets = {};
				Object.entries(current.keys).forEach(([channel, track]) => {
					offsets[channel] = (sample(track, current.elapsed) - REST[channel]) * weight;
					value[channel] += offsets[channel];
				});
				if (current.hold) {
					// he cannot keep still while he waits on the last reel
					value['root.x'] += 3 * Math.sin(time / 26) * weight;
					value['hat.rotation'] += 3 * Math.sin(time / 31) * weight;
					value.tail += 4 * Math.sin(time / 40) * weight;
				}
				if (boomAt >= 0 && current.elapsed >= boomAt) {
					// the dynamite goes off: a flash, a ring, sparks and stars thrown wide
					boomAt = -1;
					surge = 2;
					const at = starLayer.parent ? starLayer.toLocal(arm.toGlobal(new PIXI.Point(FUSE.x, FUSE.y + 60))) : null;
					if (at) {
						bit('glow.png', at.x, at.y, 0, 0, 0.4, 420, -200, 0, 0xffd27a);
						bit('ring.png', at.x, at.y, 0, 0, 0.45, 40, 520, 0, 0xfff2c8);
						bit('ring.png', at.x, at.y, 0, 0, 0.6, 20, 340, 0, 0xffa040);
						for (let index = 0; index < 34; index += 1) {
							const angle = Math.random() * Math.PI * 2;
							const pace = 160 + Math.random() * 420;
							bit(index % 3 ? 'spark.png' : 'shard.png', at.x, at.y, Math.cos(angle) * pace, Math.sin(angle) * pace - 60, 0.5 + Math.random() * 0.5, index % 3 ? 22 : 18, -12, 420, index % 3 ? 0xffffff : 0xffd23a);
						}
					}
					for (let index = 0; index < 16; index += 1) fuseSpark(2.6);
				}
				if (landAt >= 0 && current.elapsed >= landAt) {
					landAt = -1;
					kickDust(current.big || current.name === 'tip_3' ? 1.5 : 0.8);
				}
				const finished = current.hold ? current.fade <= 0 : current.elapsed >= current.length;
				if (finished) {
					const missed = current.hold && !feature && scatters < 3;
					handOver();
					pose = null;
					if (missed) start('sag');
				}
			}

			// what trails: the tail and the pouch swing against his lean and his speed, the hat sits a
			// beat behind the head, the free paw keeps swinging after it is turned
			const sideSpeed = (value['root.x'] - lastRootX) / Math.max(seconds, 0.001);
			const riseSpeed = (value['root.y'] - lastRootY) / Math.max(seconds, 0.001);
			lastRootX = value['root.x'];
			lastRootY = value['root.y'];
			const lean = value['root.rotation'] + value['head.rotation'] * 0.15;
			const tailSkew = tailSpring(-lean * 1.6 - sideSpeed * 0.02 + riseSpeed * 0.012 + value.tail, seconds);
			const pouchTurn = pouchSpring(-lean * 2.4 - sideSpeed * 0.04 + value.pouch + 1.5 * Math.sin(time / 1500 + 1), seconds);
			const hatLag = hatSpring(value['head.y'], seconds) - value['head.y'];
			const handTurn = value['hand.rotation'];
			const handSwing = handSpring(handTurn, seconds) - handTurn;
			const wingTurn = wingSpring(value['wings.rotation'], seconds);

			// he turns, squashes and stretches about his boots, so they stay planted on the boards
			root.pivot.set(rig.floor.x, rig.floor.y);
			root.x = placement.x + (rig.floor.x + value['root.x']) * baseScale * mirror;
			root.y = placement.y + (rig.floor.y + value['root.y']) * baseScale;
			root.rotation = radians(value['root.rotation']) * mirror;
			root.scale.set(baseScale * value['root.sx'] * mirror, baseScale * value['root.sy']);

			tail.skew.x = radians(tailSkew);
			pouch.rotation = radians(pouchTurn);
			head.position.set(rig.head_pivot.x + value['head.x'], rig.head_pivot.y + value['head.y']);
			head.rotation = radians(value['head.rotation']);
			jaw.y = rig.parts['king_jaw.png'].position.y + value['jaw.y'];
			mouth.y = rig.parts['king_mouth.png'].position.y + value['jaw.y'] / 2;
			hat.position.set(rig.parts['king_crown.png'].position.x + value['hat.x'], rig.parts['king_crown.png'].position.y + value['hat.y'] - hatLag * 0.6);
			hat.rotation = radians(value['hat.rotation']);
			shoulderLeft.y = rig.parts['king_shoulder_l.png'].position.y + value['shoulders.y'];
			shoulderRight.y = rig.parts['king_shoulder_r.png'].position.y + value['shoulders.y'];
			bandana.y = rig.parts['king_chain.png'].position.y + value['shoulders.y'] / 2;
			arm.position.set(armPivot.x + value['arm.x'], armPivot.y + value['arm.y']);
			arm.rotation = radians(value['arm.rotation']);
			// the stars leave the hat at the moment the move has it tipped at the board
			if (pose && castAt >= 0 && pose.elapsed >= castAt) {
				castAt = -1;
				if (aimed) launch(aimed.cells, aimed.power);
				aimed = null;
			}
			const elbow = rig.sleeve.elbow_l;
			hand.position.set(elbow.x, elbow.y);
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

			// the fuse: always lit, taller with the fire level and with the move
			const lift = (1 + 0.45 * level) * (1 + (Math.max(0.4, value.fuse) - 1) * 0.3);
			const pulse = 1 + 0.06 * Math.sin(time / 170);
			fuseFire.rotation = -(arm.rotation + root.rotation * mirror);
			fuseTongues.forEach((entry) => burn(entry, level, lift));
			fuseGlow.width = fuseGlow.height = (300 + 280 * level) * pulse;
			fuseGlow.alpha = Math.min(0.8, 0.4 + 0.3 * level);

			// the showdown light: a low red sun behind him and on the boards, and on him
			const showdown = Math.max(mix, gloat * 0.7);
			aura.visible = showdown > 0.01;
			aura.width = 1700 * pulse;
			aura.height = 2000 * pulse;
			aura.alpha = showdown * 0.4;
			floorGlow.width = 1000 + 500 * level;
			floorGlow.height = 150 + 70 * level;
			floorGlow.alpha = Math.min(0.8, 0.1 + 0.25 * level + 0.35 * showdown);
			const tint = (0xff << 16) | (Math.round(255 - 40 * mix) << 8) | Math.round(255 - 70 * mix);
			tinted.forEach((item) => (item.tint = tint));

			// sparks off the fuse, coins out of the pouch while he dances, dust
			sparkDebt += seconds * (4 + level * 16 + gloatMix * 8);
			while (sparkDebt >= 1) {
				sparkDebt -= 1;
				fuseSpark(1);
			}
			coinDebt += seconds * 16 * gloatMix;
			while (coinDebt >= 1) {
				coinDebt -= 1;
				emit(coins, {
					x: pouch.x + (Math.random() - 0.5) * 80,
					y: pouch.y + 160,
					vx: (Math.random() - 0.5) * 700,
					vy: -700 - Math.random() * 600,
					life: 1.1 + Math.random() * 0.5,
					size: 70 + Math.random() * 30,
					pull: 2200,
					turn: Math.random() * 8,
				});
			}
			sparks.forEach((entry) => {
				const left = move(entry, seconds);
				entry.item.alpha = Math.min(1, left * 2);
				entry.item.scale.set(entry.item.scale.x * (0.4 + 0.6 * left));
			});
			coins.forEach((entry) => {
				const left = move(entry, seconds);
				if (left > 0) entry.item.texture = texture(`coin_${Math.floor(time / 55 + entry.size) % 8}.png`);
				entry.item.alpha = Math.min(1, left * 4);
			});
			dust.forEach((entry) => {
				entry.vx *= 1 - seconds * 3;
				const left = move(entry, seconds);
				entry.item.alpha = 0.55 * left;
			});

			// the stars in flight: each runs its arc, spinning, shedding sparkles, and lands with a pop
			stars = stars.filter((star) => {
				if (star.wait > 0) {
					star.wait -= clock;
					return true;
				}
				star.at = Math.min(1, star.at + clock / Math.max(60, star.span));
				const along = star.at * star.at * 0.5 + star.at * 0.5;
				const back = 1 - along;
				const x = back * back * star.fromX + 2 * back * along * star.viaX + along * along * star.toX;
				const y = back * back * star.fromY + 2 * back * along * star.viaY + along * along * star.toY;
				if (star.at >= 1) {
					star.item.visible = star.halo.visible = false;
					bit('ring.png', x, y, 0, 0, 0.3, 30, star.size * 2.4, 0, 0xffe98f);
					bit('glow.png', x, y, 0, 0, 0.26, star.size * 2.6, -star.size, 0, 0xffb030);
					for (let index = 0; index < 6; index += 1) {
						const angle = (index / 6) * Math.PI * 2 + Math.random();
						const pace = 110 + Math.random() * 160;
						bit('shard.png', x, y, Math.cos(angle) * pace, Math.sin(angle) * pace - 40, 0.32 + Math.random() * 0.25, 13, -9, 380, 0xffd23a);
					}
					return false;
				}
				star.item.visible = star.halo.visible = true;
				star.item.position.set(x, y);
				star.halo.position.set(x, y);
				star.item.rotation += star.spin * seconds;
				star.item.width = star.item.height = star.size * (0.7 + 0.5 * Math.sin(star.at * Math.PI));
				star.halo.width = star.halo.height = star.size * 2.2;
				star.halo.alpha = 0.7;
				bit('spark.png', x + (Math.random() - 0.5) * 10, y + (Math.random() - 0.5) * 10, (Math.random() - 0.5) * 40, (Math.random() - 0.5) * 40, 0.2 + Math.random() * 0.2, star.size * 0.5, -star.size * 0.4, 0);
				return true;
			});
			bits.forEach((entry) => {
				const left = move(entry, seconds);
				entry.item.alpha = Math.min(1, left * 1.6);
			});
		};
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
			starLayer.removeFromParent();
			starLayer.destroy({ children: true });
		};
	});
</script>
