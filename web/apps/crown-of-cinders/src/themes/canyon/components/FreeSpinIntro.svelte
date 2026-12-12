<script lang="ts" module>
	import type { FeatureName } from '../../../game/types';

	export type EmitterEventFreeSpinIntro =
		| { type: 'freeSpinIntroShow' }
		| { type: 'freeSpinIntroHide' }
		| { type: 'freeSpinIntroUpdate'; totalFreeSpins: number; feature: FeatureName };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicOut, quadIn } from 'svelte/easing';

	import { Container, Sprite } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { FadeContainer } from 'components-pixi';
	import { waitForResolve } from 'utils-shared/wait';

	import { getContext } from '../../../game/context';
	import { THEME } from '$theme';
	import { FEATURE_NAMES } from '../../../game/constants';
	import PressToContinue from '../../../components/PressToContinue.svelte';
	import GameText from '../../../components/GameText.svelte';
	import WinRays from './WinRays.svelte';

	const FEATURE_LINES: Record<FeatureName, string> = THEME.featureLines;
	const FEATURE_SYMBOL: Record<FeatureName, string> = { rebirth: 'S.png', inferno: 'S.png', phoenix: 'P.png' };

	// Coyote Canyon's free spins panel. The board drops in from above, hits its stop and rocks to rest.
	// Then the pieces arrive one at a time: the symbol rolls in from the left, the number of spins is
	// stamped on from large, and the lines below slide up.
	const context = getContext();
	const fall = new Tween(1); // 1 above the screen, 0 in place
	const rock = new Tween(0);
	const icon = new Tween(0);
	const stamp = new Tween(0);
	const lines = new Tween(0);
	const drop = (t: number) => {
		if (t < 0.62) return (t / 0.62) ** 2;
		const u = (t - 0.62) / 0.38;
		return 1 - 0.1 * Math.sin(u * Math.PI) * (1 - u);
	};
	const layout = $derived(context.stateLayoutDerived.mainLayout());
	const fit = $derived(Math.min((layout.width * 0.92) / 1200, (layout.height * 0.7) / 900, 0.72));

	let show = $state(false);
	let totalFreeSpins = $state(0);
	let feature = $state<FeatureName>('rebirth');
	let oncomplete = $state(() => {});

	context.eventEmitter.subscribeOnMount({
		freeSpinIntroShow: () => (show = true),
		freeSpinIntroHide: () => (show = false),
		freeSpinIntroUpdate: async (emitterEvent) => {
			totalFreeSpins = emitterEvent.totalFreeSpins;
			feature = emitterEvent.feature;
			icon.set(0, { duration: 0 });
			stamp.set(0, { duration: 0 });
			lines.set(0, { duration: 0 });
			rock.set(0, { duration: 0 });
			await fall.set(1, { duration: 0 });
			fall.set(0, { duration: 560, easing: drop }).then(() => {
				rock.set(0.035, { duration: 90, easing: cubicOut })
					.then(() => rock.set(-0.02, { duration: 170 }))
					.then(() => rock.set(0, { duration: 170 }));
			});
			icon.set(1, { delay: 380, duration: 420, easing: cubicOut });
			stamp.set(1, { delay: 620, duration: 260, easing: quadIn });
			lines.set(1, { delay: 800, duration: 320, easing: backOut });
			await waitForResolve((resolve) => (oncomplete = resolve));
		},
	});
</script>

<FadeContainer {show} duration={250}>
	<CanvasSizeRectangle backgroundColor={0x07040a} backgroundAlpha={0.7} />
	<MainContainer>
		<Container
			x={layout.width * 0.5}
			y={layout.height * 0.46 - fall.current * layout.height * 1.1}
			rotation={rock.current}
			scale={fit}
		>
			<!-- positions are in the panel's own pixels, 1200 x 900 with the origin at its centre -->
			{#if show}
				<WinRays size={1500} pulse={totalFreeSpins} />
			{/if}
			<Sprite key="featurePanel" anchor={0.5} width={1200} height={900} />
			<GameText anchor={0.5} y={-218} size={70} text={FEATURE_NAMES[feature]} letterSpacing={4} />
			<Sprite
				key={FEATURE_SYMBOL[feature]}
				anchor={0.5}
				x={-250 - (1 - icon.current) * 420}
				y={-30}
				rotation={-(1 - icon.current) * Math.PI * 2}
				alpha={Math.min(1, icon.current * 3)}
				width={210}
				height={210}
			/>
			<GameText
				anchor={0.5}
				x={30}
				y={-50}
				size={170}
				fill={0xffffff}
				alpha={Math.min(1, stamp.current * 2.5)}
				scale={3 - 2 * stamp.current}
				rotation={(1 - stamp.current) * -0.3}
				text={`${totalFreeSpins}`}
			/>
			<GameText anchor={0.5} y={70 + (1 - lines.current) * 60} alpha={Math.min(1, lines.current)} size={50} text="FREE SPINS" letterSpacing={4} />
			<GameText
				anchor={0.5}
				y={186 + (1 - lines.current) * 90}
				alpha={Math.min(1, lines.current)}
				size={28}
				letterSpacing={1}
				fill={0xfff3be}
				text={FEATURE_LINES[feature]}
				wordWrapWidth={900}
			/>
		</Container>
	</MainContainer>
	{#if show}
		<PressToContinue onpress={() => oncomplete()} autoContinueAfter={6000} />
	{/if}
</FadeContainer>
