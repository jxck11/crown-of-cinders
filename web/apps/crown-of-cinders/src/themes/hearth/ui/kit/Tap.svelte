<script lang="ts">
	// One pressable thing of the bar. Hit area = width x height centred on x, y (at least 44 pt on
	// phones: the layouts size it). Gives its children hover / press state and `k`, a press scale that
	// squashes on the way down and springs back with an overshoot on release (createAnim, turbo-aware).
	// repeat: fires at once on press, then again every 90 ms after 400 ms (bet minus / plus).
	import * as PIXI from 'pixi.js';
	import { onDestroy, type Snippet } from 'svelte';
	import { Container } from 'pixi-svelte';

	import { createAnim, EASE } from '../../anim';

	type Props = {
		x?: number;
		y?: number;
		width: number;
		height: number;
		disabled?: boolean;
		repeat?: boolean;
		squash?: number;
		onpress: () => void;
		children: Snippet<[{ hovered: boolean; pressed: boolean; k: number }]>;
	};
	const props: Props = $props();
	const anim = createAnim();

	let hovered = $state(false);
	let pressed = $state(false);
	let k = $state(1);
	const proxy = { k: 1 };
	let tween: ReturnType<typeof anim.to> | null = null;
	const move = (to: number, vars: object) => {
		if (tween) anim.kill(tween);
		tween = anim.to(proxy, { k: to, ...vars, onUpdate: () => (k = proxy.k) });
	};

	let holdTimer: ReturnType<typeof setTimeout> | null = null;
	let repeatTimer: ReturnType<typeof setInterval> | null = null;
	const clearTimers = () => {
		if (holdTimer) clearTimeout(holdTimer);
		if (repeatTimer) clearInterval(repeatTimer);
		holdTimer = repeatTimer = null;
	};
	onDestroy(clearTimers);

	const down = () => {
		if (props.disabled) return;
		pressed = true;
		move(props.squash ?? 0.92, { duration: 0.07, ease: EASE.outSoft });
		if (props.repeat) {
			props.onpress();
			holdTimer = setTimeout(() => {
				repeatTimer = setInterval(() => (props.disabled ? clearTimers() : props.onpress()), 90);
			}, 400);
		}
	};
	const release = (fire: boolean) => {
		clearTimers();
		if (!pressed) return;
		pressed = false;
		move(1, { duration: 0.34, ease: 'back.out(3)' });
		if (fire && !props.repeat && !props.disabled) props.onpress();
	};

	$effect(() => {
		if (props.disabled) {
			hovered = false;
			release(false);
		}
	});
	const hitArea = $derived(new PIXI.Rectangle(-props.width / 2, -props.height / 2, props.width, props.height));
</script>

<Container
	x={props.x ?? 0}
	y={props.y ?? 0}
	eventMode="static"
	cursor={props.disabled ? 'not-allowed' : 'pointer'}
	{hitArea}
	onpointerover={(event: PIXI.FederatedPointerEvent) => {
		if (!props.disabled && event.pointerType === 'mouse') hovered = true;
	}}
	onpointerout={() => {
		hovered = false;
		release(false);
	}}
	onpointerdown={down}
	onpointerup={() => release(true)}
	onpointerupoutside={() => release(false)}
	onpointercancel={() => release(false)}
>
	<Container scale={k}>
		{@render props.children({ hovered, pressed, k })}
	</Container>
</Container>
