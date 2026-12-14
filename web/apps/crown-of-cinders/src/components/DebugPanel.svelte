<script lang="ts">
	// Debug panel, play-money builds only (mounted by Game.svelte under VITE_DEMO). Press ` (the key
	// left of 1) or add ?debug=1 to the address to open it. Every button runs one key moment in
	// isolation (src/game/debug.ts); the same moments are on globalThis.__DEBUG__ for scripts.
	import { onMount } from 'svelte';

	import { installDebug } from '../game/debug';
	import { stateXstateDerived } from '../game/stateXstate';

	const debug = installDebug();
	let open = $state(new URLSearchParams(location.search).get('debug') === '1');
	let cells = $state(debug.cells.map((cell) => cell.join(',')).join(' '));
	let last = $state('');
	let running = $state(false);

	const GROUPS: [string, [string, string][]][] = [
		['Symbols (chosen cells)', [['land', 'land'], ['win', 'win'], ['explosion', 'explode + tumble']]],
		['Embers (chosen cells)', [['ember:2', 'light x2'], ['emberUp', 'level up'], ['ember:256', 'x256'], ['emberClear', 'clear'], ['phoenix', 'phoenix']]],
		['Board', [['anticipation', 'anticipation 3 s'], ['scatterLand', 'brazier lands'], ['tumbleWin', 'tumble win readout']]],
		['Wins', [['smallWin', 'small win'], ['tier:smoulder', 'smoulder'], ['tier:blaze', 'blaze'], ['tier:inferno', 'inferno'], ['tier:rebirth', 'rebirth'], ['maxWin', 'MAX WIN']]],
		['Free spins', [['trigger', 'trigger'], ['intro:rebirth', 'intro'], ['intro:inferno', 'intro inferno'], ['intro:phoenix', 'intro phoenix'], ['retrigger', 'retrigger'], ['outro', 'outro'], ['transition', 'wipe'], ['world', 'relight world']]],
		['Other', [['uiHide', 'bar off'], ['uiShow', 'bar on'], ['turbo', 'turbo']]],
	];
	const ROUNDS = ['dead', 'tumble', 'win30', 'anticipation', 'trigger', 'maxwin'] as const;
	const BUYS = ['BONUS', 'INFERNO', 'PHOENIX'] as const;

	const parse = () => {
		debug.cells = cells
			.split(/[\s;]+/)
			.map((pair) => pair.split(',').map(Number))
			.filter((pair) => pair.length === 2 && pair.every((value) => Number.isInteger(value))) as [number, number][];
	};
	const run = async (name: string) => {
		parse();
		last = name;
		running = true;
		try {
			await debug.run(name);
		} catch (error) {
			last = `${name}: ${error}`;
		}
		running = false;
	};

	onMount(() => {
		const key = (event: KeyboardEvent) => {
			if (event.code === 'Backquote') open = !open;
		};
		window.addEventListener('keydown', key);
		return () => window.removeEventListener('keydown', key);
	});
</script>

{#if open}
	<div class="panel">
		<header>
			<b>DEBUG</b> <span>{running ? `running ${last}` : last ? `done ${last}` : 'play money build'}</span>
			<button onclick={() => (open = false)}>close (`)</button>
		</header>
		<label>cells reel,row (0,0 = top left) <input bind:value={cells} onchange={parse} /></label>
		{#each GROUPS as [title, buttons]}
			<section>
				<h4>{title}</h4>
				{#each buttons as [name, label]}
					<button onclick={() => run(name)}>{label}</button>
				{/each}
			</section>
		{/each}
		<section>
			<h4>Real rounds {stateXstateDerived.isIdle() ? '' : '(a round is playing)'}</h4>
			{#each ROUNDS as kind}
				<button disabled={!stateXstateDerived.isIdle()} onclick={() => debug.round(kind)}>{kind}</button>
			{/each}
			{#each BUYS as mode}
				<button disabled={!stateXstateDerived.isIdle()} onclick={() => debug.buy(mode)}>buy {mode.toLowerCase()}</button>
			{/each}
			<button disabled={!stateXstateDerived.isIdle()} onclick={() => debug.buy('BONUS', 'retrigger')}>retrigger round</button>
		</section>
	</div>
{/if}

<style>
	.panel { position: fixed; top: 8px; right: 8px; z-index: 9999; width: 300px; max-height: calc(100vh - 16px); overflow: auto; padding: 8px; background: rgba(12, 14, 18, 0.92); color: #d8dce4; font: 12px/1.4 monospace; border: 1px solid #556; border-radius: 6px; -webkit-user-select: text; user-select: text; }
	header { display: flex; gap: 8px; align-items: center; justify-content: space-between; margin-bottom: 6px; }
	header span { flex: 1; color: #f0b43c; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
	h4 { margin: 8px 0 4px; font-weight: normal; color: #93a0b0; }
	label { display: block; }
	input { width: 100%; box-sizing: border-box; background: #1c2028; color: inherit; border: 1px solid #556; font: inherit; padding: 3px; }
	button { margin: 0 4px 4px 0; padding: 3px 7px; background: #2a323e; color: inherit; border: 1px solid #556; border-radius: 4px; font: inherit; cursor: pointer; }
	button:disabled { opacity: 0.4; }
</style>
