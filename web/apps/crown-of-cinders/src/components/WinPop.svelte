<script lang="ts" module>
	import type { Position } from '../game/types';

	export type EmitterEventWinPop = {
		type: 'winPopShow';
		amount: number;
		wins?: { amount: number; positions: Position[]; mult?: number }[]; // mult: ember multiplier of the win (average over its ways), 1 = none
	};
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, cubicOut } from 'svelte/easing';

	import { waitForTimeout } from 'utils-shared/wait';

	import { stateBetDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE } from '../game/constants';
	import BoardContainer from './BoardContainer.svelte';
	import GameText from './GameText.svelte';

	const context = getContext();
	const scale = new Tween(0);
	const alpha = new Tween(0);
	const rise = new Tween(0);

	type Label = { amount: number; x: number; y: number; size: number };
	let labels = $state<Label[]>([]);

	// Every winning group shows its own amount, on the group. A label sits on the winning symbol
	// nearest the middle of its group, and labels that would collide are moved apart.
	const place = (wins: { amount: number; positions: Position[] }[], total: number): Label[] => {
		const placed: Label[] = [];
		[...wins]
			.sort((first, second) => second.amount - first.amount)
			.forEach((win) => {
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
					// the bigger share of this step's win gets the bigger lettering
					size: wins.length === 1 ? 58 : 34 + 20 * Math.min(1, win.amount / Math.max(1, total)),
				});
			});
		return placed;
	};

	context.eventEmitter.subscribeOnMount({
		winPopShow: async (emitterEvent) => {
			const speed = stateBetDerived.timeScale();
			const wins = emitterEvent.wins?.filter((win) => win.amount > 0) ?? [];
			labels =
				wins.length > 0
					? place(wins, emitterEvent.amount)
					: [{ amount: emitterEvent.amount, x: BOARD_SIZES.width / 2, y: BOARD_SIZES.height / 2, size: 64 }];
			rise.set(0, { duration: 0 });
			alpha.set(1, { duration: 0 });
			await scale.set(0.3, { duration: 0 });
			await scale.set(1.25, { duration: 170 / speed, easing: cubicOut });
			await scale.set(1, { duration: 150 / speed, easing: backOut });
			await waitForTimeout(260 / speed);
			rise.set(-34, { duration: 520 / speed });
			await alpha.set(0, { duration: 520 / speed, easing: cubicIn });
		},
	});
</script>

{#if alpha.current > 0}
	<BoardContainer>
		{#each labels as label, index (index)}
			<GameText
				anchor={0.5}
				x={label.x}
				y={label.y + rise.current}
				alpha={alpha.current}
				scale={scale.current}
				size={label.size}
				text={bookEventAmountToCurrencyString(label.amount)}
			/>
		{/each}
	</BoardContainer>
{/if}
