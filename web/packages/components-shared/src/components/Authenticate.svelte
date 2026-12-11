<script lang="ts">
	import { onMount, type Snippet } from 'svelte';

	import { requestAuthenticate, requestReplay } from 'rgs-requests';
	import { stateUrlDerived, stateBet, stateConfig, stateMeta, stateUi } from 'state-shared';
	import { API_AMOUNT_MULTIPLIER, MOST_USED_BET_INDEXES } from 'constants-shared/bet';

	type Props = { children: Snippet };

	const props: Props = $props();

	let authenticated = $state(false);
	// set when the game server could not be reached or refused the session: the game does not start
	let failure = $state('');

	const describe = (error: unknown) => {
		const data = error as { error?: unknown; message?: unknown };
		const code = typeof data?.error === 'string' ? data.error : '';
		const message = typeof data?.message === 'string' ? data.message : '';
		return [code, message].filter(Boolean).join(': ');
	};

	const authenticate = async () => {
		try {
			// preview builds answer from a local stand-in and have no server address
			if (!stateUrlDerived.rgsUrl() && !import.meta.env.VITE_DEMO) throw { error: 'ERR_CONNECTION', message: 'No game server address.' };
			const authenticateData = await requestAuthenticate({
				rgsUrl: stateUrlDerived.rgsUrl(),
				sessionID: stateUrlDerived.sessionID(),
				language: stateUrlDerived.lang(),
			});

			// error
			if (authenticateData?.error) throw authenticateData;

			// balance
			if (authenticateData?.balance) {
				// Example of authenticateData.balance
				// {
				// 		"amount": 10000000000000000,
				// 		"currency": "USD"
				// },
				stateBet.currency = authenticateData.balance.currency;
				stateBet.balanceAmount = authenticateData.balance.amount / API_AMOUNT_MULTIPLIER;
			}

			if (!authenticateData?.balance || !authenticateData?.config) {
				throw { error: 'ERR_CONNECTION', message: 'The game server did not answer as expected.' };
			}

			// config
			if (authenticateData?.config) {
				// Example of authenticateData.config
				// {
				// 	"gameID": "37_test-lines",
				// 	"minBet": 100000,
				// 	"maxBet": 1000000000,
				// 	"stepBet": 10000,
				// 	"defaultBetLevel": 1000000,
				// 	"betLevels": [100000, 200000, ..., 1000000000],
				// 	"betModes": {},
				// 	"jurisdiction": {
				// 			"socialCasino": false,
				// 			"disabledFullscreen": false,
				// 			"disabledTurbo": false,
				// 			"disabledSuperTurbo": false,
				// 			"disabledAutoplay": false,
				// 			"disabledSlamstop": false,
				// 			"disabledSpacebar": false,
				// 			"disabledBuyFeature": false,
				// 			"displayNetPosition": false,
				// 			"displayRTP": false,
				// 			"displaySessionTimer": false,
				// 			"minimumRoundDuration": 0
				// 	}
				// }
				stateConfig.jurisdiction = authenticateData?.config?.jurisdiction;
				stateConfig.betAmountOptions = (authenticateData.config?.betLevels || []).map(
					(level) => level / API_AMOUNT_MULTIPLIER,
				);
				stateConfig.betMenuOptions = stateConfig.betAmountOptions.filter((_, index) =>
					MOST_USED_BET_INDEXES.includes(index),
				);

				// open on the default level the server gives for this currency
				const levels = stateConfig.betAmountOptions;
				const defaultLevel = (authenticateData.config?.defaultBetLevel || 0) / API_AMOUNT_MULTIPLIER;
				const openingLevel = levels.includes(defaultLevel) ? defaultLevel : (levels[0] ?? defaultLevel);
				if (openingLevel > 0) {
					stateBet.betAmount = openingLevel;
					stateBet.wageredBetAmount = openingLevel;
				}
			}

			// round
			if (authenticateData?.round) {
				// Example of authenticateData.round 
				// {
				// 	"betID": 62277967,
				// 	"amount": 1000000,
				// 	"payout": 33400000,
				// 	"payoutMultiplier": 33.4,
				// 	"active": true,
				// 	"state": [...],
				// 	"mode": "BONUS",
				// 	"event": null
				// }

				if(authenticateData.round?.state) {
					// @ts-ignore
					stateBet.betToResume =  authenticateData.round;
				}

				// an unfinished round keeps the amount it was played with
				if(authenticateData.round?.active && authenticateData.round?.amount) {
					const betAmountValue =
						authenticateData.round.amount > 0
							? authenticateData.round.amount / API_AMOUNT_MULTIPLIER
							: 0;
					stateBet.betAmount = betAmountValue;
					stateBet.wageredBetAmount = betAmountValue;
				}

				if (authenticateData.round?.active && authenticateData.round?.mode) {
					stateBet.activeBetModeKey = authenticateData.round.mode;
				};
			}
		} catch (error) {
			failure = describe(error) || 'The game server could not be reached.';
		}
	};

	const handleReplay = async () => {
		stateBet.betAmount = (stateUrlDerived.amount() / API_AMOUNT_MULTIPLIER) || 0;
		stateBet.wageredBetAmount = (stateUrlDerived.amount() / API_AMOUNT_MULTIPLIER) || 0;
		// mode names in the address can be lower case; the game's own keys are upper case
		const modeKey =
			Object.keys(stateMeta.betModeMeta).find(
				(key) => key.toLowerCase() === stateUrlDerived.mode().toLowerCase(),
			) ?? stateUrlDerived.mode();
		stateBet.activeBetModeKey = modeKey;

		let data;
		try {
			data = await requestReplay({
				rgsUrl: stateUrlDerived.rgsUrl(),
				game: stateUrlDerived.game(),
				mode: stateUrlDerived.mode(),
				version: stateUrlDerived.version(),
				event: stateUrlDerived.event(),
			});
			// @ts-ignore
			if (data?.error) throw data;
			// @ts-ignore
			if (!data?.state) throw { error: 'ERR_REPLAY', message: 'This round could not be loaded.' };
		} catch (error) {
			failure = describe(error) || 'This round could not be loaded.';
			return;
		}

		// the round waits for the Play button (see UIReplay)
		// @ts-ignore
		stateBet.replayBet = {
			...data,
			event: '0',
			active: true,
			mode: modeKey,
		};
	};

	onMount(async () => {
		if (stateUrlDerived.currency()) stateBet.currency = stateUrlDerived.currency();

		if(stateUrlDerived.replay()) {
			stateUi.config.mode = 'replay';
			await handleReplay();
		} else {
			stateUi.config.mode = 'default';
			await authenticate();
		};

		authenticated = !failure;
	});
</script>

{#if authenticated}
	{@render props.children()}
{:else if failure}
	<div class="failure" role="alert">
		<div class="box">
			<strong>Connection problem</strong>
			<p>The game could not connect to the game server. Check your internet connection and reload the page.</p>
			<small>{failure}</small>
		</div>
	</div>
{/if}

<style lang="scss">
	.failure {
		position: fixed;
		inset: 0;
		display: flex;
		align-items: center;
		justify-content: center;
		padding: 16px;
		box-sizing: border-box;
		background: #07040a;
		color: #f3e9dd;
		font-family: 'Inter', system-ui, sans-serif;
		text-align: center;
	}

	.box {
		max-width: 420px;
		padding: 20px 24px;
		border: 2px solid #ffc65a;
		border-radius: 14px;
		background: #160a14;
	}

	strong {
		display: block;
		font-size: 20px;
		color: #ffd56b;
	}

	p {
		margin: 10px 0;
		font-size: 14px;
		line-height: 1.4;
	}

	small {
		font-size: 11px;
		opacity: 0.7;
		word-break: break-word;
	}
</style>
