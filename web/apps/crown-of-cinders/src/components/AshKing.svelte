<script lang="ts" module>
	export type KingPose = 'win_small' | 'win_big' | 'trigger' | 'spin' | 'tumble';
	export type EmitterEventAshKing = { type: 'kingPose'; name: KingPose };
</script>

<script lang="ts">
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import rig from '../../static/assets/sprites/king_rig.json';

	// The Ash King stands beside the board (behind it on upright phones) as a jointed puppet.
	// king_rig.json holds the parts, the rest pose and the reactions; this file only plays them:
	// idle always, a nod on a win, a roar with the big win banner, a lean toward the board while a
	// bonus column is still spinning, a sceptre strike when free spins are won, and wings out for
	// the whole feature.
	type Channels = Record<string, number>;
	type Keys = Record<string, number[][]>;
	type Loop = Record<string, number[]>;

	const context = getContext();
	const texture = (key: string) => context.stateApp.loadedAssets[key] as PIXI.Texture;
	const radians = (degrees: number) => (degrees * Math.PI) / 180;
	const REST = rig.rest as Channels;
	// Smaller moves written here, on top of the ones in the rig file. Times in ms, values as in the rig.
	const EXTRA_POSES: Record<string, { keys: Keys }> = {
		// a spin starts: he glances at the board and lifts the sceptre a touch
		spin: {
			keys: {
				'head.rotation': [[0, 0], [150, -5], [450, -3], [850, 0]],
				'head.y': [[0, 0], [150, 4], [600, 0]],
				'arm.y': [[0, 0], [170, -16], [520, 0]],
				'flames.scale': [[0, 1], [200, 1.2], [700, 1]],
			},
		},
		// symbols burn away: he pumps the sceptre and the fire jumps
		tumble: {
			keys: {
				'root.y': [[0, 0], [90, 7], [260, -10], [560, 0]],
				'shoulders.y': [[0, 0], [110, 5], [280, -8], [600, 0]],
				'head.rotation': [[0, 0], [200, -4], [600, 0]],
				'arm.y': [[0, 0], [110, 8], [270, -40], [420, 4], [650, 0]],
				'arm.rotation': [[0, 0], [270, -4], [650, 0]],
				'jaw.y': [[0, 0], [200, 9], [520, 0]],
				'flare.alpha': [[0, 0], [200, 0.75], [800, 0]],
				'flames.scale': [[0, 1], [240, 1.55], [900, 1]],
			},
		},
		// Reactions to a win. One is picked each time, never the same twice running, so he does not
		// repeat one nod on every hit.
		// eyes flare and the fire lifts, the head stays still
		win_glare: {
			keys: {
				'flare.alpha': [[0, 0], [140, 0.85], [800, 0]],
				'flames.scale': [[0, 1], [220, 1.4], [900, 1]],
				'heat.alpha': [[0, 0], [200, 0.35], [900, 0]],
			},
		},
		// turns his head toward the board and back
		win_turn: {
			keys: {
				'head.rotation': [[0, 0], [200, -8], [650, -6], [1000, 0]],
				'root.rotation': [[0, 0], [260, -1.4], [700, -1.2], [1050, 0]],
				'flare.alpha': [[0, 0], [220, 0.5], [900, 0]],
			},
		},
		// lifts the sceptre in salute
		win_salute: {
			keys: {
				'arm.y': [[0, 0], [220, -34], [560, -30], [900, 0]],
				'arm.rotation': [[0, 0], [220, -5], [560, -4], [900, 0]],
				'shoulders.y': [[0, 0], [240, -5], [900, 0]],
				'flames.scale': [[0, 1], [260, 1.3], [900, 1]],
			},
		},
		// draws back with a low laugh, jaw open
		win_laugh: {
			keys: {
				'head.rotation': [[0, 0], [220, 5], [420, 3], [620, 5], [1000, 0]],
				'head.y': [[0, 0], [220, -6], [1000, 0]],
				'jaw.y': [[0, 0], [200, 10], [330, 4], [460, 10], [590, 4], [900, 0]],
				'shoulders.y': [[0, 0], [220, -6], [420, -2], [620, -6], [1000, 0]],
				'flare.alpha': [[0, 0], [220, 0.6], [1000, 0]],
			},
		},
		// leans in, weight forward
		win_lean: {
			keys: {
				'root.y': [[0, 0], [240, 6], [700, 5], [1050, 0]],
				'root.scale': [[0, 1], [240, 1.03], [700, 1.03], [1050, 1]],
				'head.y': [[0, 0], [260, 5], [1050, 0]],
				'heat.alpha': [[0, 0], [300, 0.4], [1050, 0]],
				'flames.scale': [[0, 1], [300, 1.35], [1050, 1]],
			},
		},
		// other ways to answer a tumble
		tumble_sweep: {
			keys: {
				'arm.rotation': [[0, 0], [160, 7], [380, -9], [700, 0]],
				'arm.y': [[0, 0], [380, -14], [700, 0]],
				'root.rotation': [[0, 0], [380, -1.5], [750, 0]],
				'flare.alpha': [[0, 0], [300, 0.6], [850, 0]],
				'flames.scale': [[0, 1], [320, 1.5], [900, 1]],
			},
		},
		tumble_roar: {
			keys: {
				'head.rotation': [[0, 0], [180, 6], [650, 0]],
				'head.y': [[0, 0], [180, -8], [650, 0]],
				'jaw.y': [[0, 0], [160, 13], [520, 11], [750, 0]],
				'shoulders.y': [[0, 0], [200, -7], [700, 0]],
				'heat.alpha': [[0, 0], [200, 0.55], [900, 0]],
				'flames.scale': [[0, 1], [220, 1.7], [950, 1]],
			},
		},
		// idle: taps the sceptre on the ground
		fidget_tap: {
			keys: {
				'arm.y': [[0, 0], [300, -38], [400, 7], [520, -5], [700, 0]],
				'root.y': [[0, 0], [400, 0], [450, 3], [700, 0]],
				'flames.scale': [[0, 1], [400, 1], [460, 1.45], [1000, 1]],
				'flare.alpha': [[0, 0], [400, 0], [460, 0.5], [1000, 0]],
			},
		},
		// idle: turns to look across the hall, then back
		fidget_look: {
			keys: {
				'head.rotation': [[0, 0], [450, 7], [1500, 6], [2000, 0]],
				'root.rotation': [[0, 0], [500, 1.5], [1500, 1.5], [2100, 0]],
				'flare.alpha': [[0, 0], [600, 0.3], [1400, 0.3], [2000, 0]],
			},
		},
		// idle: draws himself up and lets the fire swell
		fidget_swell: {
			keys: {
				'root.scale': [[0, 1], [600, 1.025], [1300, 1.025], [1900, 1]],
				'shoulders.y': [[0, 0], [600, -9], [1300, -9], [1900, 0]],
				'head.y': [[0, 0], [600, -6], [1300, -6], [1900, 0]],
				'heat.alpha': [[0, 0], [700, 0.5], [1300, 0.5], [2100, 0]],
				'flames.scale': [[0, 1], [700, 1.5], [1300, 1.4], [2100, 1]],
			},
		},
	};
	const WIN_MOVES = ['win_glare', 'win_turn', 'win_salute', 'win_laugh', 'win_lean', 'win_small'];
	const TUMBLE_MOVES = ['tumble', 'tumble_sweep', 'tumble_roar'];
	let lastMove = '';
	const vary = (moves: string[]) => {
		const open = moves.filter((move) => move !== lastMove);
		lastMove = open[Math.floor(Math.random() * open.length)];
		return lastMove;
	};
	const FIDGETS = ['fidget_tap', 'fidget_look', 'fidget_swell'];
	const POSES = { ...(rig.poses as object), ...EXTRA_POSES } as unknown as Record<
		string,
		{ keys?: Keys; loop?: Loop; rest?: Channels }
	>;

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
	const root = new PIXI.Container();
	const wingLeft = sprite('king_wing.png');
	wingLeft.scale.x = -1;
	wingLeft.x = -rig.parts['king_wing.png'].position.x;
	const wingRight = sprite('king_wing.png');
	const body = sprite('king_body.png');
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

	root.addChild(wingLeft, wingRight, body, shoulderLeft, shoulderRight, chain, heat, head, arm);

	// sparks that lift off the crown and the sceptre, in the puppet's own units
	const sparkLayer = new PIXI.Container();
	root.addChild(sparkLayer);
	const sparks = Array.from({ length: 36 }, () => {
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
	let sparkDebt = 0;
	let burstAt = -1; // ms into a pose at which the sceptre throws a burst
	let tumbles = 0; // tumbles so far in this spin; the fire builds with each one
	let chainHeat = 0;
	let blinkIn = 3000;
	let blink = 0;
	let fidgetIn = 6000;

	let baseScale = 0.44;
	let mirror = -1;

	// where he stands, in the main layout's units
	const placement = $derived.by(() => {
		const type = context.stateLayoutDerived.layoutType();
		const canvas = context.stateLayoutDerived.canvasSizes();
		if (type === 'portrait') return { x: 400, y: 459, scale: 0.39, mirror: false };
		if (type === 'tablet') return { x: 500, y: 318, scale: 0.3, mirror: false };
		if (type === 'landscape') return { x: 215, y: 880, scale: 0.46, mirror: true };
		return { x: 226, y: 804, scale: 0.44, mirror: true };
	});

	$effect(() => {
		root.visible = !!placement;
		if (!placement) return;
		root.position.set(placement.x, placement.y);
		baseScale = placement.scale;
		mirror = placement.mirror ? -1 : 1;
	});

	let time = 0;
	let featureMix = 0;
	let pose: { keys: Keys; elapsed: number; length: number; hold: boolean; fade: number; big: boolean } | null = null;

	// What the last pose added on top of the standing loop. When a pose is replaced or ends away from
	// rest, this is carried over and eased out, so the puppet never jumps from one frame to the next.
	let offsets: Record<string, number> = {};
	let carry: { offsets: Record<string, number>; left: number } | null = null;
	const CARRY_MS = 260;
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

	const play = (asked: string, hold = false) => {
		const small = asked === 'spin' || asked === 'tumble' || asked === 'win_small';
		// a big move is not cut short by a small one
		if (pose && !pose.hold && pose.big && pose.elapsed < pose.length && small) return;
		const name = asked === 'win_small' ? vary(WIN_MOVES) : asked === 'tumble' ? vary(TUMBLE_MOVES) : asked;
		const keys = POSES[name]?.keys;
		if (!keys) return;
		if (name === 'spin') tumbles = 0;
		if (asked === 'tumble') tumbles += 1;
		burstAt = name === 'trigger' ? 420 : name === 'fidget_tap' ? 400 : asked === 'tumble' ? 270 : -1;
		fidgetIn = 7000 + Math.random() * 6000;
		const length = Math.max(...Object.values(keys).map((track) => track[track.length - 1][0]));
		handOver();
		pose = { keys, elapsed: 0, length, hold, fade: 1, big: name === 'win_big' || name === 'trigger' };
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
	});

	const parentContext = getContextParent();
	parentContext.addToParent(root);

	onMount(() => {
		const tick = (ticker: PIXI.Ticker) => {
			if (!root.visible) return;
			const delta = Math.min(ticker.deltaMS, 50);
			time += delta;

			// the free spins stance (wings out, eyes lit) eases in and out instead of switching
			const feature = context.stateGame.gameType === 'freegame';
			featureMix = Math.max(0, Math.min(1, featureMix + ((feature ? 1 : -1) * delta) / 600));
			const mix = smooth(featureMix);
			const value: Channels = { ...REST };
			Object.entries(POSES.free_spins.rest ?? {}).forEach(([channel, rest]) => {
				value[channel] += ((rest as number) - REST[channel]) * mix;
			});
			(
				[
					[POSES.idle, 1 - mix],
					[POSES.free_spins, mix],
				] as const
			).forEach(([standing, weight]) => {
				if (weight <= 0) return;
				Object.entries(standing.loop ?? {}).forEach(([channel, [amount, period]]) => {
					value[channel] += amount * Math.sin((time / period) * Math.PI * 2) * weight;
				});
			});

			// More life while standing: a slower second sway under the rig's breathing, a blink now and
			// then, and a small move of his own when nothing has happened for a while.
			value['head.rotation'] += 1.3 * Math.sin(time / 2900) + 0.7 * Math.sin(time / 1730);
			value['root.rotation'] += 0.45 * Math.sin(time / 4700);
			value['root.scale'] += 0.006 * Math.sin(time / 1900);
			value['arm.rotation'] += 0.6 * Math.sin(time / 2300);
			value['crown.y'] += 1.6 * Math.sin(time / 1900 + 1);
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
			fidgetIn -= delta;
			if (fidgetIn <= 0 && !pose && !feature) play(FIDGETS[Math.floor(Math.random() * FIDGETS.length)]);

			// a reel still turning with a bonus in reach: lean in and hold until it stops
			const anticipating = context.stateGame.board.some((reel) => reel.reelState.anticipating);
			if (anticipating && !pose?.hold) play('near_miss', true);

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
				else pose.elapsed += delta;
				const current = pose;
				const weight = smooth(current.fade);
				offsets = {};
				Object.entries(current.keys).forEach(([channel, track]) => {
					offsets[channel] = (sample(track, current.elapsed) - REST[channel]) * weight;
					value[channel] += offsets[channel];
				});
				if (burstAt >= 0 && current.elapsed >= burstAt) {
					burstAt = -1;
					for (let index = 0; index < 16; index += 1) throwSpark(rig.staff_flame.x, rig.staff_flame.y + value['arm.y'], 2.2);
				}
				const finished = current.hold ? current.fade <= 0 : current.elapsed >= current.length;
				if (finished) {
					handOver();
					pose = null;
				}
			}

			const clamp = (alpha: number) => Math.max(0, Math.min(1, alpha));
			root.pivot.set(0, 0);
			root.x = (placement?.x ?? 0) + value['root.x'] * baseScale * mirror;
			root.y = (placement?.y ?? 0) + value['root.y'] * baseScale;
			root.rotation = radians(value['root.rotation']) * mirror;
			root.scale.set(baseScale * value['root.scale'] * mirror, baseScale * value['root.scale']);

			head.position.set(rig.head_pivot.x, rig.head_pivot.y + value['head.y']);
			head.rotation = radians(value['head.rotation']);
			jaw.y = rig.parts['king_jaw.png'].position.y + value['jaw.y'];
			mouth.y = rig.parts['king_mouth.png'].position.y + value['jaw.y'] / 2;
			crown.y = rig.parts['king_crown.png'].position.y + value['crown.y'];
			shoulderLeft.y = rig.parts['king_shoulder_l.png'].position.y + value['shoulders.y'];
			shoulderRight.y = rig.parts['king_shoulder_r.png'].position.y + value['shoulders.y'];
			chain.y = rig.parts['king_chain.png'].position.y + value['shoulders.y'] / 2;
			arm.position.set(armPivot.x, armPivot.y + value['arm.y']);
			arm.rotation = radians(value['arm.rotation']);
			wingLeft.alpha = wingRight.alpha = clamp(value['wings.alpha']);
			wingLeft.visible = wingRight.visible = wingRight.alpha > 0.01;
			wingRight.rotation = radians(value['wings.rotation']);
			wingLeft.rotation = -radians(value['wings.rotation']);
			eyes.alpha = clamp(value['eyes.alpha']);
			eyeFlare.alpha = clamp(value['flare.alpha']);
			heat.alpha = clamp(value['heat.alpha']);

			const flames = value['flames.scale'];
			const frame = Math.floor(time / 70);
			[...crownFlames, staffFlame].forEach((entry, index) => {
				entry.item.texture = texture(`flame_${(frame + entry.phase) % 8}.png`);
				entry.item.height = entry.height * flames;
				entry.item.width = entry.height * (128 / 192) * (1 + (flames - 1) * 0.4);
				if (index < crownFlames.length) entry.item.y = entry.y + value['crown.y'];
			});
		};
		const sparkTick = (ticker: PIXI.Ticker) => {
			if (!root.visible) return;
			const seconds = Math.min(ticker.deltaMS, 50) / 1000;
			sparkDebt += seconds * (5 + chainHeat * 14 + featureMix * 6);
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
				spark.vy += 60 * seconds;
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
