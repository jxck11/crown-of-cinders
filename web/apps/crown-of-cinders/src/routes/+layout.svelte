<script lang="ts">
	import { onMount, type Snippet } from 'svelte';
	import { GlobalStyle } from 'components-ui-html';
	import { Authenticate, LoaderStakeEngine, LoadI18n } from 'components-shared';
	import { stateMeta, stateUrlDerived } from 'state-shared';

	import Game from '../components/Game.svelte';
	import { setContext } from '../game/context';
	import { getBetModeMeta } from '../game/betModeMeta';
	import { loadGameFont } from '../game/font';
	import messagesMap from '../i18n/messagesMap';

	type Props = { children: Snippet };

	const props: Props = $props();
	const loaderUrlStakeEngine = new URL('../../stake-engine-loader.gif', import.meta.url).href;

	let fontReady = $state(false);
	// preview builds load the play-money stand-in for the game server before anything asks for it
	let serverReady = $state(!import.meta.env.VITE_DEMO);

	setContext();
	stateMeta.betModeMeta = getBetModeMeta({ social: stateUrlDerived.social() });

	onMount(async () => {
		if (import.meta.env.VITE_DEMO) {
			const { installDemo } = await import('../game/demo');
			installDemo();
			serverReady = true;
		}
		await loadGameFont();
		fontReady = true;
	});
</script>

<GlobalStyle>
	{#if serverReady}
	<Authenticate>
		<LoadI18n {messagesMap}>
			{#if fontReady}
				<Game />
			{/if}
		</LoadI18n>
	</Authenticate>
	{/if}
</GlobalStyle>

<LoaderStakeEngine src={loaderUrlStakeEngine} />

{@render props.children()}
