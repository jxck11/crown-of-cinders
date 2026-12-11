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

	setContext();
	stateMeta.betModeMeta = getBetModeMeta({ social: stateUrlDerived.social() });

	onMount(async () => {
		await loadGameFont();
		fontReady = true;
	});
</script>

<GlobalStyle>
	<Authenticate>
		<LoadI18n {messagesMap}>
			{#if fontReady}
				<Game />
			{/if}
		</LoadI18n>
	</Authenticate>
</GlobalStyle>

<LoaderStakeEngine src={loaderUrlStakeEngine} />

{@render props.children()}
