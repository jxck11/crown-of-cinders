<script lang="ts" module>
	export type KingPose = 'win_small' | 'win_big' | 'trigger';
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
	const POSES = rig.poses as unknown as Record<string, { keys?: Keys; loop?: Loop; rest?: Channels }>;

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
	let pose: { keys: Keys; elapsed: number; length: number; hold: boolean; fade: number } | null = null;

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

	const play = (name: string, hold = false) => {
		const keys = POSES[name]?.keys;
		if (!keys) return;
		const length = Math.max(...Object.values(keys).map((track) => track[track.length - 1][0]));
		handOver();
		pose = { keys, elapsed: 0, length, hold, fade: 1 };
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
		PIXI.Ticker.shared.add(tick);
		return () => {
			PIXI.Ticker.shared.remove(tick);
		};
	});
</script>
