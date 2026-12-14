<script lang="ts">
	// STUB (symbols worker owns this file). A symbol of the hearth: one sprite, sym_<name>.png.
	// THE CONTRACT (see ../contract.ts, rule 2): the engine sets `state`; after `land`, `win` and
	// `explosion` this component MUST call oncomplete() exactly once when its animation is over;
	// for every other state it calls it at once. Durations are for normal speed: createAnim applies turbo.
	//   static         at rest (idle life goes here: breathing, flicker for W / S / P)
	//   spin           falling with the reel; `stretch` (0..0.14) is how much to stretch along the fall
	//   land           has just come to rest: squash and settle           -> oncomplete
	//   win            part of a winning way: lift, flare                 -> oncomplete
	//   postWinStatic  after its win animation, until the tumble
	//   explosion      burns away                                          -> oncomplete
	// stateGame.winFocus: while a win is read out, symbols that are not part of it go dark.
	import { onMount, untrack } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';

	import { SYMBOL_SIZE } from '../../../game/constants';
	import type { SymbolState, RawSymbol } from '../../../game/types';
	import { getContext } from '../../../game/context';
	import { createAnim, EASE, SPRING, type Timeline } from '../anim';
	import { PAL } from '../palette';

	type Props = {
		x?: number;
		y?: number;
		state: SymbolState;
		rawSymbol: RawSymbol;
		oncomplete?: () => void;
		stretch?: number;
	};

	const props: Props = $props();
	const context = getContext();
	const anim = createAnim();
	const texture = (key: string) => (context.stateApp.loadedAssets[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;

	// every sym_ frame is 256 px = 1.28 cells, so the art itself sets how large a symbol is in its cell
	const SIZE = SYMBOL_SIZE * 1.28;

	const root = new PIXI.Container();
	const glow = new PIXI.Sprite(texture('fx_glow.png'));
	const body = new PIXI.Sprite();
	glow.anchor.set(0.5);
	glow.blendMode = 'add';
	glow.tint = PAL.ember2;
	glow.width = glow.height = SYMBOL_SIZE * 1.5;
	glow.alpha = 0;
	body.anchor.set(0.5);
	root.addChild(glow, body);

	// what the timelines animate; applied to the sprites every frame together with stretch and dimming
	const pose = { scaleX: 1, scaleY: 1, y: 0, alpha: 1, glow: 0, dim: 0 };
	let name = '';
	let current: Timeline | null = null;

	const apply = () => {
		if (props.rawSymbol.name !== name) {
			name = props.rawSymbol.name;
			body.texture = texture(`sym_${name}.png`);
		}
		const fall = props.stretch ?? 0;
		body.width = SIZE * pose.scaleX * (1 - fall);
		body.height = SIZE * pose.scaleY * (1 + fall);
		body.y = pose.y;
		body.alpha = pose.alpha;
		glow.alpha = pose.glow;
		const shade = Math.round(255 - pose.dim * 150);
		body.tint = (shade << 16) | (shade << 8) | Math.min(255, shade + 16);
	};

	const begin = (state: SymbolState) => {
		if (current) anim.kill(current);
		Object.assign(pose, { scaleX: 1, scaleY: 1, y: 0, alpha: 1, glow: 0 });
		const tl = anim.timeline();
		current = tl;
		if (state === 'land') {
			tl.to(pose, { scaleX: 1.16, scaleY: 0.84, y: 6, duration: 0.07, ease: EASE.out }).to(pose, { scaleX: 1, scaleY: 1, y: 0, ...SPRING.land, duration: 0.3 });
		} else if (state === 'win') {
			tl.to(pose, { scaleX: 1.2, scaleY: 1.2, glow: 0.9, ...SPRING.pop })
				.to(pose, { scaleX: 1.12, scaleY: 1.12, duration: 0.3, ease: EASE.breathe, yoyo: true, repeat: 1 })
				.to(pose, { scaleX: 1, scaleY: 1, glow: 0.35, duration: 0.2, ease: EASE.inOut });
		} else if (state === 'explosion') {
			tl.to(pose, { scaleX: 1.18, scaleY: 1.18, glow: 1, duration: 0.1, ease: EASE.out }).to(pose, { scaleX: 0.3, scaleY: 0.3, alpha: 0, glow: 0, duration: 0.22, ease: EASE.in });
		} else {
			if (state === 'postWinStatic') pose.glow = 0.35;
			props.oncomplete?.();
			return;
		}
		// oncomplete ALWAYS fires: at the end, on skip, and if the timeline is cut short by a new state
		anim.play(tl).then(() => current === tl && props.oncomplete?.());
	};

	// goes dark while a win it is not part of is read out
	const focus = () => {
		const out = context.stateGame.winFocus && !['win', 'postWinStatic', 'explosion', 'spin'].includes(props.state);
		pose.dim += ((out ? 1 : 0) - pose.dim) * 0.2;
	};

	$effect(() => {
		const next = props.state;
		untrack(() => begin(next));
	});
	$effect(() => {
		root.position.set(props.x ?? 0, props.y ?? 0);
	});
	context.eventEmitter.subscribeOnMount({ stopButtonClick: () => anim.skip() });

	getContextParent().addToParent(root);
	anim.tick(() => {
		focus();
		apply();
	});
	// sized before the first frame is drawn: a sprite is its picture's full size until told otherwise
	onMount(apply);
</script>
