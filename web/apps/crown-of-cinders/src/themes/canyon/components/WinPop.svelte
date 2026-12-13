<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, quadIn } from 'svelte/easing';

	import { waitForTimeout } from 'utils-shared/wait';

	import { stateBetDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE } from '../../../game/constants';
	import type { Position } from '../../../game/types';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import GameText from '../../../components/GameText.svelte';

	// Coyote Canyon's win amounts. Each winning group gets its own amount, stamped onto the group
	// from large and tilted. After a beat the amounts are collected: they fly to the tumble win
	// plaque, shrinking as they go.
	const context = getContext();
	const slam = new Tween(0); // 0 not there, 1 sitting on the group
	const fly = new Tween(0); // 0 on the group, 1 at the plaque
	let showing = $state(false);

	type Label = { amount: number; x: number; y: number; size: number; lean: number };
	let labels = $state<Label[]>([]);

	const place = (wins: { amount: number; positions: Position[] }[], total: number): Label[] => {
		const placed: Label[] = [];
		[...wins]
			.sort((first, second) => second.amount - first.amount)
			.forEach((win, index) => {
				const points = win.positions.map((position) => ({
					x: (position.reel + 0.5) * SYMBOL_SIZE,
					y: (position.row - 0.5) * SYMBOL_SIZE,
				}));
				if (points.length === 0) return;
				const middle = {
					x: points.reduce((sum, point) => sum + point.x, 0) / points.length,
					y: points.reduce((sum, point) => sum + point.y, 0) / points.length,
				};
				const clear = (point: { x: number; y: number }) =>
					placed.every((label) => Math.abs(label.x - point.x) > 150 || Math.abs(label.y - point.y) > 60);
				const distance = (point: { x: number; y: number }) => Math.hypot(point.x - middle.x, point.y - middle.y);
				const byNearest = [...points].sort((first, second) => distance(first) - distance(second));
				const spot = byNearest.find(clear) ?? byNearest[0];
				placed.push({
					amount: win.amount,
					x: Math.max(70, Math.min(BOARD_SIZES.width - 70, spot.x)),
					y: spot.y,
					size: wins.length === 1 ? 58 : 34 + 20 * Math.min(1, win.amount / Math.max(1, total)),
					lean: index % 2 ? 1 : -1,
				});
			});
		return placed;
	};

	let token = 0;
	context.eventEmitter.subscribeOnMount({
		winPopShow: async (emitterEvent) => {
			const current = ++token;
			const speed = stateBetDerived.timeScale();
			const wins = emitterEvent.wins?.filter((win) => win.amount > 0) ?? [];
			labels =
				wins.length > 0
					? place(wins, emitterEvent.amount)
					: [{ amount: emitterEvent.amount, x: BOARD_SIZES.width / 2, y: BOARD_SIZES.height / 2, size: 64, lean: -1 }];
			fly.set(0, { duration: 0 });
			await slam.set(0, { duration: 0 });
			showing = true;
			await slam.set(1, { duration: 300 / speed, easing: backOut });
			await waitForTimeout(300 / speed);
			if (current !== token) return;
			await fly.set(1, { duration: 500 / speed, easing: cubicIn });
			if (current === token) showing = false;
		},
	});

	const target = $derived(context.stateGameDerived.panelLayout().tumbleWin);
	const mix = (from: number, to: number, at: number) => from + (to - from) * at;
</script>

{#if showing}
	<BoardContainer>
		{#each labels as label, index (index)}
			{@const landed = Math.min(1, slam.current)}
			<GameText
				anchor={0.5}
				x={mix(label.x, target.x, fly.current)}
				y={mix(label.y, target.y, quadIn(fly.current)) - Math.sin(fly.current * Math.PI) * 40}
				alpha={Math.min(1, slam.current * 3) * (1 - Math.max(0, fly.current - 0.8) / 0.2)}
				rotation={label.lean * (1 - landed) * 0.5}
				scale={(2.4 - 1.4 * slam.current) * (1 - 0.6 * fly.current)}
				size={label.size}
				text={bookEventAmountToCurrencyString(label.amount)}
			/>
		{/each}
	</BoardContainer>
{/if}
