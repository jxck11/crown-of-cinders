<script lang="ts">
	// STUB (win worker owns this file). 'winPopShow': the amount of each winning way pops over the
	// middle of its cells, holds while the symbols celebrate, then lifts away. Not awaited.
	// In board units, inside <BoardContainer>. Book rows count the hidden top row: board row = row - 1.
	import { Container, Text } from 'pixi-svelte';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { getContext } from '../../../game/context';
	import BoardContainer from '../../../components/BoardContainer.svelte';
	import { createAnim, EASE, SPRING } from '../anim';
	import { cellCentre } from '../layout';
	import { PAL, display } from '../palette';

	const context = getContext();
	const anim = createAnim();
	type Pop = { id: number; text: string; x: number; y: number; scale: number; alpha: number; lift: number };
	let pops = $state<Pop[]>([]);
	let serial = 0;

	context.eventEmitter.subscribeOnMount({
		winPopShow: ({ amount, wins }) => {
			const list = wins?.length ? wins : [{ amount, positions: [] }];
			list.forEach((win, order) => {
				const centres = win.positions.map((position) => cellCentre(position.reel, position.row - 1));
				const x = centres.length ? centres.reduce((sum, centre) => sum + centre.x, 0) / centres.length : 300;
				const y = centres.length ? centres.reduce((sum, centre) => sum + centre.y, 0) / centres.length : 250;
				const id = (serial += 1);
				const state = { scale: 0, alpha: 1, lift: 0 };
				pops.push({ id, text: bookEventAmountToCurrencyString(win.amount), x, y, ...state });
				const write = () => {
					const pop = pops.find((item) => item.id === id);
					if (pop) Object.assign(pop, state);
				};
				anim
					.timeline({ delay: order * 0.08, onUpdate: write })
					.to(state, { scale: 1, ...SPRING.pop })
					.to(state, { lift: -46, alpha: 0, duration: 0.5, ease: EASE.in }, '+=0.7')
					.call(() => (pops = pops.filter((item) => item.id !== id)));
			});
		},
	});
</script>

<BoardContainer>
	{#each pops as pop (pop.id)}
		<Container x={pop.x} y={pop.y + pop.lift} scale={pop.scale} alpha={pop.alpha}>
			<Text anchor={0.5} text={pop.text} style={display(34, PAL.ember3)} />
		</Container>
	{/each}
</BoardContainer>
