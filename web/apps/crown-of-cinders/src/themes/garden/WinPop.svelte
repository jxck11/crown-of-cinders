<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, cubicOut } from 'svelte/easing';

	import { waitForTimeout } from 'utils-shared/wait';
	import { stateBetDerived } from 'state-shared';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../game/context';
	import { BOARD_SIZES, SYMBOL_SIZE } from '../../game/constants';
	import type { Position } from '../../game/types';
	import BoardContainer from '../../components/BoardContainer.svelte';
	import Chunky from './Chunky.svelte';

	// Every winning group shows what it paid, in fat letters on the group itself. A label sits on the
	// winning symbol nearest the middle of its group, and labels that would collide are moved apart.
	const context = getContext();
	const scale = new Tween(0);
	const alpha = new Tween(0);
	const rise = new Tween(0);

	type Label = { amount: number; x: number; y: number; size: number; tilt: number };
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
					x: Math.max(80, Math.min(BOARD_SIZES.width - 80, spot.x)),
					y: spot.y,
					// the bigger share of this step's win gets the bigger lettering
					size: wins.length === 1 ? 60 : 36 + 20 * Math.min(1, win.amount / Math.max(1, total)),
					tilt: index % 2 ? 0.05 : -0.05,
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
					: [{ amount: emitterEvent.amount, x: BOARD_SIZES.width / 2, y: BOARD_SIZES.height / 2, size: 66, tilt: -0.04 }];
			rise.set(0, { duration: 0 });
			alpha.set(1, { duration: 0 });
			await scale.set(0.2, { duration: 0 });
			await scale.set(1.3, { duration: 160 / speed, easing: cubicOut });
			await scale.set(1, { duration: 170 / speed, easing: backOut });
			await waitForTimeout(280 / speed);
			rise.set(-30, { duration: 480 / speed });
			await alpha.set(0, { duration: 480 / speed, easing: cubicIn });
		},
	});
</script>

{#if alpha.current > 0}
	<BoardContainer>
		{#each labels as label, index (index)}
			<Chunky
				x={label.x}
				y={label.y + rise.current}
				alpha={alpha.current}
				scale={scale.current}
				rotation={label.tilt * (2 - scale.current)}
				size={label.size}
				ink="gold"
				text={bookEventAmountToCurrencyString(label.amount)}
			/>
		{/each}
	</BoardContainer>
{/if}
