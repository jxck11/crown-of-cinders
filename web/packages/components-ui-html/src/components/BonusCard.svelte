<script lang="ts">
	import type { Snippet } from 'svelte';

	type Props = {
		image?: string;
		title: Snippet;
		description: Snippet;
		price: Snippet;
		button: Snippet;
	};

	const props: Props = $props();
</script>

<!-- Art card (3:4, picture in the top two thirds, text in the lower third) with the action under it -->
<div class="bonus-card-wrap">
	<div class="card" class:plain={!props.image}>
		{#if props.image}
			<img class="art" src={props.image} alt="" draggable="false" />
		{/if}
		<div class="text">
			{@render props.title()}
			{@render props.description()}
		</div>
	</div>
	<div class="action">
		{@render props.price()}
		{@render props.button()}
	</div>
</div>

<style lang="scss">
	.bonus-card-wrap {
		display: flex;
		flex-direction: column;
		align-items: stretch;
		gap: 9.6px;
		width: 210px;
	}

	.card {
		position: relative;
		width: 100%;
		aspect-ratio: 420 / 560;
		filter: drop-shadow(0 6px 14px rgba(0, 0, 0, 0.55));
		transition: transform 0.15s ease;
	}

	.bonus-card-wrap:hover .card {
		transform: translateY(-4px);
	}

	.card.plain {
		border-radius: 12px;
		border: 2px solid #ffc65a;
		background: linear-gradient(#1b0d1c, #0a0408);
	}

	.art {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		user-select: none;
	}

	.text {
		position: absolute;
		left: 13%;
		right: 13%;
		top: 65%;
		bottom: 7%;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		gap: 4.8px;
	}

	.action {
		padding: 0 7%;
		display: flex;
		flex-direction: column;
		align-items: stretch;
		gap: 5.6px;
	}
</style>
