<script lang="ts">
	import { stateUrlDerived } from 'state-shared';

	import { THEME } from '$theme';
	import config from '../game/config';

	const social = $derived(stateUrlDerived.social());
	const bet = $derived(social ? 'play amount' : 'bet');
	const costs = $derived(social ? 'is played for' : 'costs');
	const buyBonus = $derived(social ? 'Get Bonus' : 'Buy Bonus');
	const symbolWins = $derived(social ? 'Symbol wins' : 'Paytable');
	const rtp = (config.rtp * 100).toFixed(1);
	const text = $derived(THEME.rules({ costs, bet }));
</script>

<div class="rules">
	<h2>HOW TO PLAY</h2>
	<p>{text.intro}</p>

	<h3>Tumbles</h3>
	<p>{text.tumbles}</p>

	<h3>{text.cellsTitle}</h3>
	<p>{text.cells}</p>

	<h3>Free spins</h3>
	<p>{text.freeSpins}</p>
	<p>
		{#each text.features as [name, line]}
			<b>{name}</b> {line}<br />
		{/each}
	</p>

	<h3>{text.bonusTitle}</h3>
	<p>{text.bonus}</p>

	<h3>Ways to play</h3>
	<p>
		{#each text.ways as [name, line]}
			<b>{name}</b> {line}<br />
		{/each}
	</p>

	<h3>General</h3>
	<p>
		The most that one round can award is 50,000x your {bet}. The round ends when this is reached.
		The theoretical return to player is {rtp}% in every mode.
	</p>
	<h3>Controls</h3>
	<p>
		<b>Spin</b> (round button, or the space bar): plays one round at the shown {bet}. While the
		reels are moving it becomes <b>Stop</b> and finishes the spin at once.<br />
		<b>− and +</b>: lower or raise your {bet}.<br />
		<b>Auto spin</b> (circular arrows): opens the auto play menu, where you choose the number of
		rounds and optional limits. Press it again to stop.<br />
		<b>Turbo</b> (lightning bolt): turns faster spins on or off.<br />
		<b>{buyBonus}</b>: {text.buyHelp}<br />
		<b>{text.switchName}</b> (beside the board): {text.switchHelp}<br />
		<b>Menu</b> (three lines): shows the buttons below. <b>×</b> closes the menu or any open page.<br />
		<b>Sound</b> (speaker): turns all sound on or off.<br />
		<b>Settings</b> (sliders): sets the music and sound effect volume.<br />
		<b>Info</b> (i): opens these rules.<br />
		<b>{symbolWins}</b> ({text.symbolWinsIcon}): shows what each symbol awards.
	</p>

	<h3>Disclaimer</h3>
	<p>
		Malfunction voids all wins and plays. A consistent internet connection is required. In the
		event of a disconnection, reload the game to finish any uncompleted rounds. The expected return
		is calculated over many plays. The game display is not representative of any physical device
		and is for illustrative purposes only. Winnings are settled according to the amount received
		from the Remote Game Server and not from events within the web browser.
	</p>
	<p>TM and © 2026 Engine.</p>
</div>

<style lang="scss">
	.rules {
		max-height: 82vh;
		overflow-y: auto;
		padding: 0 0.75rem;
		box-sizing: border-box;
		max-width: 720px;
		text-align: left;
		font-size: 0.95rem;
		line-height: 1.45;
	}
	h2 {
		text-align: center;
		margin: 1rem 0 0.5rem;
		color: #ffd34a;
		letter-spacing: 0.12em;
		font-family: 'Cinzel', serif;
	}
	h3 {
		margin: 0.9rem 0 0.2rem;
		color: #ffb020;
		font-family: 'Cinzel', serif;
	}
	p {
		margin: 0.3rem 0;
	}
</style>
