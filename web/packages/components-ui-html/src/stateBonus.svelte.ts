import { stateMeta } from 'state-shared';

export const stateBonus = $state({
	selectedBetModeKey: 'BASE',
	// where closing the confirm page leads: back to the page of features, or (null) to the game when
	// the mode was chosen on the bet bar itself
	returnTo: 'buyBonus' as 'buyBonus' | null,
});

export const stateBonusDerived = {
	selectedBetModeData: () => stateMeta.betModeMeta[stateBonus.selectedBetModeKey],
};
