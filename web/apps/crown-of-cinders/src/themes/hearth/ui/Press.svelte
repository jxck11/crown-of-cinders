<script lang="ts">
	// Press anywhere / Space to continue, for the pages the round waits on. The prompt is forged word
	// art (PRESS TO CONTINUE on a desktop, TAP TO CONTINUE on touch layouts) that fades up after
	// `promptAfter` and breathes with a slow glow. A press in the first `armAfter` ms is ignored so
	// the click or key that started the round cannot skip the page it leads to. With
	// `autoContinueAfter` the page goes on by itself (autoplay must never hang).
	import { onMount } from 'svelte';
	import * as PIXI from 'pixi.js';

	import { MainContainer, OnPressFullScreen } from 'components-layout';
	import { OnHotkey } from 'components-shared';

	import { getContext } from '../../../game/context';
	import { createAnim, EASE } from '../anim';
	import { PAL } from '../palette';
	import Mount from '../win/Mount.svelte';
	import { spr, tex } from '../win/kit';

	type Props = {
		onpress: () => void;
		autoContinueAfter?: number; // milliseconds
		hideText?: boolean;
		promptAfter?: number; // seconds until the words show
		armAfter?: number; // milliseconds during which presses are ignored
		y?: number; // centre of the words as a share of the main area's height
	};
	const props: Props = $props();
	const context = getContext();
	const anim = createAnim();

	const root = new PIXI.Container();
	const glow = spr('fx_glow.png', { add: true, tint: PAL.ember1, alpha: 0.5, width: 900, height: 150 });
	const word = new PIXI.Sprite();
	word.anchor.set(0.5);
	root.addChild(glow, word);
	root.alpha = 0;
	const state = { shown: 0 };

	$effect(() => {
		const main = context.stateLayoutDerived.mainLayout();
		const type = context.stateLayoutDerived.layoutType();
		const touch = type !== 'desktop';
		word.texture = tex(touch ? 'type_word_tap.png' : 'type_word_press.png');
		const scale = Math.min(0.62, (main.width * 0.7) / 760) * (type === 'portrait' ? 1.25 : 1);
		root.scale.set(scale);
		root.position.set(main.width / 2, main.height * (props.y ?? (type === 'portrait' ? 0.86 : 0.9)));
	});

	anim.tick((_dt, _time, real) => {
		root.visible = state.shown > 0.001;
		if (!root.visible) return;
		beat += real;
		const pulse = 0.5 + 0.5 * Math.sin(beat * 3.2);
		root.alpha = state.shown * (0.72 + 0.28 * pulse);
		glow.alpha = 0.25 + 0.45 * pulse;
		word.scale.set(1 + 0.025 * pulse);
	});
	let beat = 0;
	let armed = false;
	const press = () => armed && props.onpress();

	// the words come up after a beat, and again whenever the page asks for them
	let fade: ReturnType<typeof anim.timeline> | null = null;
	$effect(() => {
		const want = props.hideText ? 0 : 1;
		if (fade) anim.kill(fade);
		fade = anim.timeline({ skippable: false }).to(state, { shown: want, duration: want ? 0.5 : 0.15, ease: EASE.outSoft }, want ? (props.promptAfter ?? 0.6) : 0);
	});

	onMount(() => {
		const arm = setTimeout(() => (armed = true), props.armAfter ?? 350);
		const timeout = props.autoContinueAfter ? setTimeout(() => props.onpress(), props.autoContinueAfter) : null;
		return () => {
			clearTimeout(arm);
			if (timeout) clearTimeout(timeout);
		};
	});
</script>

<MainContainer>
	<Mount object={root} />
</MainContainer>
<OnHotkey hotkey="Space" onpress={press} />
<OnPressFullScreen onpress={press} />
