<script lang="ts">
	import { onMount } from 'svelte';

	import { EnablePixiExtension } from 'components-pixi';
	import { EnableHotkey } from 'components-shared';
	import { App } from 'pixi-svelte';
	import { stateModal } from 'state-shared';

	import { GameVersion, Modals } from 'components-ui-html';

	import { getContext } from '../game/context';
	import { GAME_VERSION } from '../game/constants';
	import EnableSound from './EnableSound.svelte';
	import EnableGameActor from './EnableGameActor.svelte';
	import PayTable from './PayTable.svelte';
	import GameRules from './GameRules.svelte';
	// everything that is drawn comes from the theme: see src/themes/<theme>/parts.ts
	import { Scene } from '$theme/parts';
	import { THEME } from '$theme';

	const context = getContext();

	onMount(() => (context.stateLayout.showLoadingScreen = true));

	context.eventEmitter.subscribeOnMount({
		buyBonusConfirm: () => {
			stateModal.modal = { name: 'buyBonusConfirm' };
		},
	});
</script>

<App>
	{#if !THEME.ownAudio}
		<EnableSound />
	{/if}
	<EnableHotkey />
	<EnableGameActor />
	<EnablePixiExtension />

	<Scene />
</App>

<Modals>
	{#snippet version()}
		<GameVersion version={GAME_VERSION} />
	{/snippet}
	{#snippet payTable()}
		<PayTable />
	{/snippet}
	{#snippet gameRules()}
		<GameRules />
	{/snippet}
</Modals>

<!-- play-money builds only: triggers for every key moment (press the ` key, or open with ?debug=1) -->
{#if import.meta.env.VITE_DEMO}
	{#await import('./DebugPanel.svelte') then panel}
		<panel.default />
	{/await}
{/if}
