<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'BOOKS/playback',
	});
</script>

<script lang="ts">
	import { StoryGameTemplate, StoryLocale, type TemplateArgs, templateArgs } from 'components-storybook';
	import { stateMeta } from 'state-shared';

	import Game from '../components/Game.svelte';
	import { setContext } from '../game/context';
	import { getBetModeMeta } from '../game/betModeMeta';
	import { loadGameFont } from '../game/font';
	import { playBet } from '../game/utils';
	import books from './data/books';

	setContext();
	stateMeta.betModeMeta = getBetModeMeta({ social: false });

	const play = (key: keyof typeof books) => async () => {
		const data = books[key] as any;
		await playBet({ ...data, state: data.events });
	};
</script>

{#snippet template(args: TemplateArgs<any>)}
	{#await loadGameFont() then}
		<StoryGameTemplate
			skipLoadingScreen={args.skipLoadingScreen}
			action={async () => {
				await args.action?.(args.data);
			}}
		>
			<StoryLocale lang="en">
				<Game />
			</StoryLocale>
		</StoryGameTemplate>
	{/await}
{/snippet}

<Story name="loading" args={templateArgs({ skipLoadingScreen: false, data: {}, action: play('zero') })} {template} />
<Story name="zero" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('zero') })} {template} />
<Story name="tumble" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('tumble') })} {template} />
<Story name="ember spins" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('ember') })} {template} />
<Story name="free spins" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('fs') })} {template} />
<Story name="buy rebirth" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('bonus') })} {template} />
<Story name="buy inferno" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('inferno') })} {template} />
<Story name="buy phoenix" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('phoenix') })} {template} />
<Story name="max win" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('max') })} {template} />
