<script lang="ts">
	// STUB (win worker owns this file). The free-spins intro page. It appears while the transition
	// still covers the screen; the world behind is already relit.
	//   freeSpinIntroShow / Hide
	//   freeSpinIntroUpdate (AWAITED) { totalFreeSpins, feature }: resolve on press / Space, or by
	//   itself after 6 s (autoplay must not hang).
	import { Container, Sprite, Text } from 'pixi-svelte';
	import { CanvasSizeRectangle, MainContainer } from 'components-layout';
	import { THEME } from '$theme';

	import { getContext } from '../../../game/context';
	import type { FeatureName } from '../../../game/types';
	import Press from '../ui/Press.svelte';
	import { createAnim, SPRING } from '../anim';
	import { PAL, display, small } from '../palette';

	const context = getContext();
	const anim = createAnim();
	const main = $derived(context.stateLayoutDerived.mainLayout());
	const fit = $derived(Math.min((main.width * 0.94) / 1024, (main.height * 0.7) / 760));

	let show = $state(false);
	let feature = $state<FeatureName>('rebirth');
	let spins = $state(0);
	let drop = $state(0);
	let done = () => {};

	context.eventEmitter.subscribeOnMount({
		freeSpinIntroShow: () => (show = true),
		freeSpinIntroHide: () => (show = false),
		freeSpinIntroUpdate: async (emitterEvent) => {
			feature = emitterEvent.feature;
			spins = 0;
			const proxy = { drop: 0 };
			anim.to(proxy, { drop: 1, ...SPRING.gentle, onUpdate: () => (drop = proxy.drop) });
			anim.countUp({ to: emitterEvent.totalFreeSpins, duration: 0.7, onUpdate: (value) => (spins = Math.round(value)) });
			await new Promise<void>((resolve) => (done = resolve));
		},
	});
</script>

{#if show}
	<CanvasSizeRectangle backgroundColor={PAL.night} backgroundAlpha={0.6} />
	<MainContainer>
		<Container x={main.width / 2} y={main.height * 0.46 - (1 - drop) * 80} scale={fit * (0.7 + 0.3 * drop)}>
			<Sprite key="ui_panel_wide.png" anchor={0.5} width={1024} height={640} />
			<Sprite key="type_feature_{feature}.png" anchor={0.5} y={-210} width={800} height={200} />
			<Text anchor={0.5} y={-30} text={`${spins}`} style={display(190, PAL.ember3)} />
			<Sprite key="type_free_spins.png" anchor={0.5} y={110} width={560} height={140} />
			<Text anchor={0.5} y={235} text={THEME.featureLines[feature]} style={{ ...small(27), align: 'center', lineHeight: 38, wordWrap: true, wordWrapWidth: 880 }} />
		</Container>
	</MainContainer>
	<Press onpress={() => done()} autoContinueAfter={6000} />
{/if}
