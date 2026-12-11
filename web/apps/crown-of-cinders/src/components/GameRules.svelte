<script lang="ts">
	import { stateUrlDerived } from 'state-shared';

	import config from '../game/config';

	const social = $derived(stateUrlDerived.social());
	const bet = $derived(social ? 'play amount' : 'bet');
	const costs = $derived(social ? 'is played for' : 'costs');
	const buyBonus = $derived(social ? 'Get Bonus' : 'Buy Bonus');
	const symbolWins = $derived(social ? 'Symbol wins' : 'Paytable');
	const rtp = (config.rtp * 100).toFixed(1);
</script>

<div class="rules">
	<h2>HOW TO PLAY</h2>
	<p>
		Crown of Cinders is played on 6 reels and 5 rows with 15,625 ways. Matching symbols win on
		neighbouring reels from the left reel, in any row.
	</p>

	<h3>Tumbles</h3>
	<p>
		Winning symbols burn away and new symbols fall into the gaps. Tumbles continue until no new win
		lands.
	</p>

	<h3>Embers</h3>
	<p>
		A cell that takes part in a win becomes a lit ember at x2. Each further win on a lit ember adds
		+1 to it. A way that passes through lit embers is multiplied by the sum of those embers. In the
		base game embers go up to x20 and cool at the end of the spin.
	</p>

	<h3>Free spins</h3>
	<p>
		3, 4, 5 or 6 Crowns award 8, 10, 12 or 15 free spins. In free spins embers stay lit until the
		feature ends and can grow up to x256. 2 Crowns during free spins add 3 spins and 3 or more add 5
		spins.
	</p>
	<p>
		<b>Rebirth Spins:</b> the standard free spins.<br />
		<b>Inferno Spins:</b> started by 5 or more Crowns. 6 cells start lit at x2 to x5 and a Phoenix is
		guaranteed on one of the first 4 spins.<br />
		<b>Phoenix Rising:</b> 6 cells start lit and a Phoenix is guaranteed on every 3rd spin.
	</p>

	<h3>Phoenix</h3>
	<p>
		The Phoenix is a wild that appears in free spins. When it lands it doubles every lit ember, up
		to x256, and lights every unlit cell at x2.
	</p>

	<h3>Ways to play</h3>
	<p>
		<b>Ember Spins</b> {costs} 3x your {bet}. 3 random cells start each spin lit at x2 and free spins
		trigger about 4 times as often.<br />
		<b>Rebirth Spins</b> {costs} 100x your {bet} and starts the free spins.<br />
		<b>Inferno Spins</b> {costs} 300x your {bet} and starts Inferno Spins.<br />
		<b>Phoenix Rising</b> {costs} 1,000x your {bet} and starts Phoenix Rising.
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
		<b>{buyBonus}</b>: opens the page where you can turn on Ember Spins or start a feature
		directly.<br />
		<b>Ember Spins switch</b> (beside the board): turns Ember Spins on or off and shows what each
		spin is played for while it is on. It does not start a spin by itself.<br />
		<b>Menu</b> (three lines): shows the buttons below. <b>×</b> closes the menu or any open page.<br />
		<b>Sound</b> (speaker): turns all sound on or off.<br />
		<b>Settings</b> (sliders): sets the music and sound effect volume.<br />
		<b>Info</b> (i): opens these rules.<br />
		<b>{symbolWins}</b> (crown): shows what each symbol awards.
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
