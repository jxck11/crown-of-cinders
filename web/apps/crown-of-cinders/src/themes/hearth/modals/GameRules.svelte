<script lang="ts">
	// GAME RULES of the hearth theme: the shared wording (THEME.rules), a table of every way to play
	// with its cost, return and top win, every ember value, a guide to the controls of THIS bar with
	// their icons, and the disclaimer. Shown inside the shared rules page (ModalGameRules).
	import { stateBet, stateUrlDerived } from 'state-shared';
	import { numberToCurrencyString } from 'utils-shared/amount';

	import config from '../../../game/config';
	import { assetUrl } from '../../../game/assetUrl';
	import { THEME } from '../index';

	const social = $derived(stateUrlDerived.social());
	const bet = $derived(social ? 'play amount' : 'bet');
	const costs = $derived(social ? 'is played for' : 'costs');
	const buyBonus = $derived(social ? 'Get Bonus' : 'Buy Bonus');
	const symbolWins = $derived(social ? 'Symbol wins' : 'Pay table');
	const text = $derived(THEME.rules({ costs, bet }));
	const percent = (value: number) => `${(value * 100).toFixed(1)}%`;
	const modes = $derived(
		(
			[
				['base', social ? 'Base play' : 'Base game'],
				['ember', 'Ember Spins'],
				['bonus', 'Rebirth Spins'],
				['inferno', 'Inferno Spins'],
				['phoenix', 'Phoenix Rising'],
			] as const
		)
			.map(([key, name]) => ({ name, mode: (config.betModes as Record<string, { cost: number; rtp: number; max_win: number }>)[key] }))
			.filter((item) => item.mode),
	);
	const icon = (name: string) => assetUrl(`ui/icon_${name}.webp`);
	const EMBERS = [2, 3, 4, 5, 8, 16, 32, 64, 128, 256];
</script>

<div class="hearth-page rules">
	<h2>HOW TO PLAY</h2>
	<p>{text.intro}</p>

	<h3>Tumbles</h3>
	<p>{text.tumbles}</p>

	<h3>{text.cellsTitle}</h3>
	<p>{text.cells}</p>
	<p class="embers" aria-label="Ember values">
		{#each EMBERS as value, index}
			<span class="ember" style="--heat: {index / (EMBERS.length - 1)}">x{value}</span>
		{/each}
	</p>
	<p class="fine">An ember starts at x2 and grows by +1 with each win on it (x2, x3, x4 ... up to x20 in the base game, up to x256 in free spins); the Phoenix doubles it (x2, x4, x8 ... x256).</p>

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
	<div class="modes" role="table">
		<div class="mode head" role="row"><span>Mode</span><span>{social ? 'Played for' : 'Cost'}</span><span>RTP</span><span>Max win</span></div>
		{#each modes as { name, mode }}
			<div class="mode" role="row">
				<span class="name">{name}</span>
				<span>{mode.cost}x <small>{numberToCurrencyString(stateBet.betAmount * mode.cost)}</small></span>
				<span>{percent(mode.rtp)}</span>
				<span>{mode.max_win.toLocaleString('en-US')}x</span>
			</div>
		{/each}
	</div>

	<h3>General</h3>
	<p>
		The most that one round can award is 50,000x your {bet}. The round ends when this is reached.
		The theoretical return to player is {percent(config.rtp)} in every mode.
	</p>

	<h3>Controls</h3>
	<div class="controls">
		<div><img src={icon('spin')} alt="" /><p><b>Spin</b> (the large round button, or the space bar): plays one round at the shown {bet}. While the reels are moving it becomes <b>Stop</b> and finishes the spin at once. Holding the space bar plays in turbo for as long as it is held.</p></div>
		<div><img src={icon('minus')} alt="" /><p><b>− and +</b>: lower or raise your {bet}; hold to step quickly. Press the <b>Total {bet}</b> readout between them to pick any amount from a list.</p></div>
		<div><img src={icon('autoplay')} alt="" /><p><b>Auto</b>: opens the auto play page, where you choose the number of rounds and optional limits, then start. While it runs the button shows the rounds left; press it, or Stop, to end it.</p></div>
		<div><img src={icon('turbo')} alt="" /><p><b>Turbo</b>: turns faster spins on or off. It is lit while on.</p></div>
		<div><img src={icon('flame')} alt="" /><p><b>{buyBonus}</b>: {text.buyHelp} Every choice asks you to confirm and shows what it is played for.</p></div>
		<div><img src={icon('ember')} alt="" /><p><b>{text.switchName}</b> (on the bar): {text.switchHelp} Turning it on asks you to confirm.</p></div>
		<div><img src={icon('menu')} alt="" /><p><b>Menu</b>: opens {symbolWins}, these rules, Settings and the sound switch.</p></div>
		<div><img src={icon('sound_on')} alt="" /><p><b>Sound</b>: turns all sound on or off with one press. <b>Settings</b> sets the music and sound effect volume.</p></div>
		<div><img src={icon('close')} alt="" /><p><b>Close</b>: the cross, a press outside a page, or the Escape key closes any open page.</p></div>
	</div>
	<p><b>Balance</b> shows what you have, <b>Win</b> the win of the current round (it counts up with every tumble), <b>Total {bet}</b> what one spin is played for.</p>

	<h3>Disclaimer</h3>
	<p class="fine">
		Malfunction voids all wins and plays. A consistent internet connection is required. In the
		event of a disconnection, reload the game to finish any uncompleted rounds. The expected return
		is calculated over many plays. The game display is not representative of any physical device
		and is for illustrative purposes only. Winnings are settled according to the amount received
		from the Remote Game Server and not from events within the web browser.
	</p>
	<p class="fine">TM and © 2026 Engine.</p>
</div>

<style lang="scss">
	.embers {
		display: flex;
		flex-wrap: wrap;
		gap: 0.3rem;
	}
	.ember {
		min-width: 2.6rem;
		text-align: center;
		font-family: var(--h-display);
		font-weight: 800;
		font-size: 1.05rem;
		padding: 0 0.2rem;
		border: 0.55rem solid transparent;
		border-image: var(--h-row) 28 fill / 0.55rem stretch;
		color: color-mix(in srgb, #ffd98a calc(var(--heat) * 100%), #ff6a1a);
	}
	.modes {
		margin: 0.5rem 0;
		padding: 0.1rem 0.4rem;
		border: 0.9rem solid transparent;
		border-image: var(--h-row) 28 fill / 0.9rem stretch;
	}
	.mode {
		display: grid;
		grid-template-columns: 1.5fr 1.4fr 0.8fr 1fr;
		gap: 0.4rem;
		align-items: baseline;
		padding: 0.22rem 0;
		font-family: var(--h-display);
		font-weight: 800;
		font-size: 1.02rem;
	}
	.mode + .mode {
		border-top: 1px solid rgba(184, 174, 156, 0.2);
	}
	.mode.head {
		font-family: var(--h-caps);
		font-size: 0.8rem;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--h-dim);
	}
	.mode .name {
		color: var(--h-gold);
	}
	.mode small {
		font-family: var(--h-text);
		font-weight: 700;
		font-size: 0.8em;
		color: var(--h-dim);
		white-space: nowrap;
	}
	.controls div {
		display: flex;
		align-items: flex-start;
		gap: 0.7rem;
		margin: 0.45rem 0;
	}
	.controls img {
		width: 1.9rem;
		height: 1.9rem;
		flex: none;
		margin-top: 0.1rem;
	}
	.controls p {
		margin: 0;
	}
</style>
