// THE CONTRACT between the game logic and the presentation. One place to read how a round flows and
// what every component of this theme must do. The logic lives in src/game/bookEventHandlerMap.ts:
// it turns each book event of a round into the emitter events below, in order.
//
// THE THREE RULES
// 1. AWAITED events block the round. The logic calls broadcastAsync and waits for every handler's
//    promise. A handler must ALWAYS resolve: at the end of its animation, when skipped, and when its
//    component unmounts (createAnim's play()/wait() do all three). Never resolve early to "save
//    time": resolve when the player has seen the moment.
// 2. A SYMBOL must call oncomplete() once after each `land`, `win` and `explosion` state (and at
//    once for static / spin / postWinStatic). No call = the round stalls for ever.
// 3. TIME: every duration is divided by stateBetDerived.timeScale() (2 in turbo). createAnim does
//    it for timelines; for anything else use speed() from ./anim. The stop button broadcasts
//    'stopButtonClick': the reels fast-forward by themselves, awaited one-off animations should
//    anim.skip(). Big win and feature pages also finish on a press anywhere / Space.
//
// ROUND FLOW (book event -> emitter events; [await] = the round waits)
//   bet pressed            soundPressBet; the board spins out (preSpin)
//   reveal                 tumbleWinAmountHide, stagePose 'spin', reels drop in column by column
//                          per column: soundOnce 'sfx_reel_stop'; per special symbol landing:
//                          soundOnce 'sfx_scatter_land' + stageScatter (S), 'sfx_wild_land' (P);
//                          each symbol: state 'land' then fxLand {x, y, name} once it is at rest;
//                          reels flagged in reveal.anticipation fall slowly: stateGame.board[i].reelState.anticipating
//   igniteEmbers           (Ember Spins) stageCast {cells, power 1}; cells light CAST_LANDS[1] ms later
//   winInfo                soundOnce 'sfx_win', winPopShow {amount, wins}, stageCast {cells, power, win: true},
//                          stateGame.winFocus = true, [await] boardWithAnimateSymbols (symbols -> 'win' -> oncomplete -> 'postWinStatic')
//   updateTumbleWin        tumbleWinAmountShow, tumbleWinAmountUpdate {amount}; stateBet.winBookEventAmount steps up (the bar's win meter)
//   updateEmbers           soundOnce 'sfx_ember'; stateGame.embers changes (EmberCells reacts); 260 ms
//   tumbleBoard            boardHide, tumbleBoardShow/Init, soundOnce 'sfx_explode',
//                          [await] tumbleBoardExplode (symbols -> 'explosion' -> oncomplete), tumbleBoardRemoveExploded,
//                          [await] tumbleBoardSlideDown (symbols fall, then 'land' -> oncomplete), boardSettle, tumbleBoardReset/Hide, boardShow
//   ...winInfo / updateEmbers / tumbleBoard repeat until no win
//   phoenixRise            (free spins) soundOnce 'sfx_phoenix', stagePose 'phoenix', phoenixFlash {positions},
//                          [await] boardWithAnimateSymbols; then every ember doubles (stateGame.embers)
//   setWin                 base game: winShow; if the total reaches a tier (WIN_TIERS, by multiple of the bet):
//                          stagePose 'win_big', [await] uiHide, soundOnce 'sfx_bigwin_start', soundMusic 'bgm_bigwin', soundLoop 'sfx_countup';
//                          [await] winUpdate {amount, tier | null, duration}; then soundStop 'sfx_countup', soundOnce 'sfx_win_end',
//                          music back, uiShow; winHide. In free spins: only a short pause (the total is shown by the outro).
//   setTotalWin / finalWin stateBet.winBookEventAmount = amount; tumbleWinAmountHide; stagePose 'round_end'
//   coolEmbers             stateGame.embers cleared (base game, end of spin)
//   freeSpinTrigger        soundOnce 'sfx_trigger', stagePose 'trigger', [await] boardWithAnimateSymbols (the scatters),
//                          [await] uiHide, soundOnce 'sfx_transition', [await] transition (resolve when the screen is COVERED),
//                          stateGame.gameType = 'freegame' (the world relights), embers cleared, soundMusic 'bgm_feature',
//                          freeSpinIntroShow, [await] freeSpinIntroUpdate {totalFreeSpins, feature} (resolve on press / timeout),
//                          freeSpinIntroHide, freeSpinCounterShow/Update, [await] uiShow, [await] drawerButtonShow, drawerFold
//   featureStart           stageCast {cells, power 2}: cells that start lit (Inferno / Phoenix Rising)
//   updateFreeSpin         freeSpinCounterShow, freeSpinCounterUpdate {current, total}
//   freeSpinRetrigger      soundOnce 'sfx_retrigger', [await] boardWithAnimateSymbols, [await] freeSpinRetriggerShow {total}, freeSpinCounterUpdate {total}
//   freeSpinEnd            tumbleWinAmountHide; a tier win first gets the big win page (as setWin); [await] uiHide,
//                          freeSpinOutroShow, soundOnce 'sfx_win_end', [await] freeSpinOutroCountUp {amount, skipCountUp},
//                          freeSpinOutroHide, freeSpinCounterHide, soundOnce 'sfx_transition', [await] transition,
//                          stateGame.gameType = 'basegame', embers cleared, soundMusic 'bgm_main', [await] uiShow, [await] drawerUnfold, drawerButtonHide
//   wincap                 nothing by itself: MAX WIN is the top tier of the big win page
//
// STATE the presentation reads (src/game/stateGame.svelte.ts, all reactive):
//   stateGame.gameType 'basegame' | 'freegame'   relight the world
//   stateGame.feature  'rebirth' | 'inferno' | 'phoenix' | null
//   stateGame.embers[reel][row]                  multiplier of each cell, 0 = cold (rows top to bottom)
//   stateGame.winFocus                           symbols outside the win go dark
//   stateGame.shake {x, y}                       offset of the whole board (anim.shake(stateGame.shake))
//   stateGame.board[reel].reelState.anticipating the reel is falling slowly, waiting for a scatter
//   stateBet.winBookEventAmount, stateBet.isTurbo, stateBet.activeBetModeKey ('EMBER' = Ember Spins on)
import type { EmitterEventGame } from '../../game/typesEmitterEvent';
import type { EmitterEvent } from '../../game/eventEmitter';

type Owner = 'symbols' | 'win' | 'scene' | 'ui' | 'audio' | 'engine';
type Entry = {
	awaited: boolean; // true: the round waits for this handler's promise
	owner: Owner; // which folder of the theme handles it ('engine' = shared src/components, already done)
	file: string;
	does: string;
};

// Every event of the game, exhaustively: adding an event to the game without listing it here is a type error.
export const CONTRACT = {
	// the board (shared engine: src/components/Board.svelte, TumbleBoard.svelte; they drive the theme's Symbol)
	boardSettle: { awaited: false, owner: 'engine', file: 'components/Board.svelte', does: 'sets the board to a result without animation' },
	boardShow: { awaited: false, owner: 'engine', file: 'components/Board.svelte', does: 'shows the reel board' },
	boardHide: { awaited: false, owner: 'engine', file: 'components/Board.svelte', does: 'hides it while the tumble board plays' },
	boardWithAnimateSymbols: { awaited: true, owner: 'engine', file: 'components/Board.svelte', does: "puts the cells in state 'win' and waits for each Symbol's oncomplete" },
	tumbleBoardShow: { awaited: false, owner: 'engine', file: 'components/TumbleBoard.svelte', does: 'shows the tumble board' },
	tumbleBoardHide: { awaited: false, owner: 'engine', file: 'components/TumbleBoard.svelte', does: 'hides it' },
	tumbleBoardInit: { awaited: false, owner: 'engine', file: 'components/TumbleBoard.svelte', does: 'copies the board and stacks the new symbols above it' },
	tumbleBoardReset: { awaited: false, owner: 'engine', file: 'components/TumbleBoard.svelte', does: 'empties it' },
	tumbleBoardExplode: { awaited: true, owner: 'engine', file: 'components/TumbleBoard.svelte', does: "state 'explosion' on the winning cells, in a ripple; waits for each oncomplete" },
	tumbleBoardRemoveExploded: { awaited: false, owner: 'engine', file: 'components/TumbleBoard.svelte', does: 'drops the burnt symbols' },
	tumbleBoardSlideDown: { awaited: true, owner: 'engine', file: 'components/TumbleBoard.svelte', does: "symbols fall into the gaps, then state 'land'; waits for each oncomplete" },
	// symbols/
	fxLand: { awaited: false, owner: 'symbols', file: 'symbols/EmberCells.svelte', does: 'a symbol has come to rest at x, y (board units): dust, sparks, slab reaction' },
	fxEmber: { awaited: false, owner: 'symbols', file: 'symbols/EmberCells.svelte', does: 'an ember cell changed value at x, y: broadcast by EmberCells for effects and sound' },
	stagePose: { awaited: false, owner: 'scene', file: 'scene/Ambient.svelte', does: "mood of the hall: 'spin' | 'win_big' | 'trigger' | 'phoenix' | 'round_end'" },
	stageCast: { awaited: false, owner: 'symbols', file: 'symbols/EmberCells.svelte', does: 'heat runs to these cells (book rows); they light CAST_LANDS[power] ms later' },
	stageScatter: { awaited: false, owner: 'scene', file: 'scene/Ambient.svelte', does: 'a Brazier landed: the hearth answers' },
	// win/
	winPopShow: { awaited: false, owner: 'win', file: 'win/WinPop.svelte', does: 'amount of each winning way pops over its cells' },
	tumbleWinAmountShow: { awaited: false, owner: 'win', file: 'win/TumbleWin.svelte', does: 'shows the running win of this spin' },
	tumbleWinAmountHide: { awaited: false, owner: 'win', file: 'win/TumbleWin.svelte', does: 'hides it' },
	tumbleWinAmountReset: { awaited: false, owner: 'win', file: 'win/TumbleWin.svelte', does: 'back to zero' },
	tumbleWinAmountUpdate: { awaited: false, owner: 'win', file: 'win/TumbleWin.svelte', does: 'counts to the new running total' },
	winShow: { awaited: false, owner: 'win', file: 'win/BigWin.svelte', does: 'end-of-round win presentation appears' },
	winHide: { awaited: false, owner: 'win', file: 'win/BigWin.svelte', does: 'and goes' },
	winUpdate: { awaited: true, owner: 'win', file: 'win/BigWin.svelte', does: 'counts up to amount over duration; with a tier: the big win page, tier by tier up to MAX WIN; resolve when done or pressed' },
	phoenixFlash: { awaited: false, owner: 'win', file: 'win/Phoenix.svelte', does: 'the Phoenix rises from these cells and doubles every ember' },
	freeSpinIntroShow: { awaited: false, owner: 'win', file: 'win/FreeSpinIntro.svelte', does: 'intro page appears (the screen is covered by the transition)' },
	freeSpinIntroHide: { awaited: false, owner: 'win', file: 'win/FreeSpinIntro.svelte', does: 'and goes' },
	freeSpinIntroUpdate: { awaited: true, owner: 'win', file: 'win/FreeSpinIntro.svelte', does: 'feature name and number of spins; resolve on press, Space or after 6 s' },
	freeSpinCounterShow: { awaited: false, owner: 'win', file: 'win/Counter.svelte', does: 'free-spin counter appears' },
	freeSpinCounterHide: { awaited: false, owner: 'win', file: 'win/Counter.svelte', does: 'and goes' },
	freeSpinCounterUpdate: { awaited: false, owner: 'win', file: 'win/Counter.svelte', does: 'current and/or total changed' },
	freeSpinRetriggerShow: { awaited: true, owner: 'win', file: 'win/Retrigger.svelte', does: 'extra spins awarded, new total; resolve when shown' },
	freeSpinOutroShow: { awaited: false, owner: 'win', file: 'win/Outro.svelte', does: 'feature total page appears' },
	freeSpinOutroHide: { awaited: false, owner: 'win', file: 'win/Outro.svelte', does: 'and goes' },
	freeSpinOutroCountUp: { awaited: true, owner: 'win', file: 'win/Outro.svelte', does: 'counts the feature total (at once if skipCountUp); resolve on press, Space or after 6 s' },
	// scene/
	transition: { awaited: true, owner: 'scene', file: 'scene/Transition.svelte', does: 'covers the screen and clears again; RESOLVE WHEN COVERED (the world is swapped behind it)' },
	// audio/
	soundMusic: { awaited: false, owner: 'audio', file: 'audio/map.ts', does: 'music for this part of the game (crossfade)' },
	soundOnce: { awaited: false, owner: 'audio', file: 'audio/map.ts', does: 'a logical cue of the game (src/game/sound.ts); the map picks the real cue and variant' },
	soundLoop: { awaited: false, owner: 'audio', file: 'audio/map.ts', does: 'starts a looping cue' },
	soundStop: { awaited: false, owner: 'audio', file: 'audio/map.ts', does: 'stops a cue' },
	soundFade: { awaited: false, owner: 'audio', file: 'audio/map.ts', does: 'legacy volume fade of a cue (unused by the game logic)' },
} as const satisfies Record<EmitterEventGame['type'], Entry>;

// Events of the bet bar (web/packages/components-ui-pixi today; ui/ when the bar worker replaces it).
// Whatever draws the bar must HANDLE the first group and may BROADCAST the second.
export const UI_CONTRACT = {
	handles: {
		uiHide: { awaited: true, does: 'the bar leaves (big win, feature pages); resolve when gone' },
		uiShow: { awaited: true, does: 'the bar returns' },
		stopButtonEnable: { awaited: false, does: 'the spin button may now act as stop / fast-forward' },
		drawerButtonShow: { awaited: true, does: 'free spins: the bar folds to a small handle' },
		drawerButtonHide: { awaited: false, does: 'back to the full bar' },
		drawerFold: { awaited: false, does: 'fold now' },
		drawerUnfold: { awaited: true, does: 'unfold now' },
	},
	broadcasts: {
		bet: 'spin pressed (Space is mapped to it by EnableHotkey); EnableGameActor starts the round',
		autoBet: 'autoplay confirmed',
		stopButtonClick: 'stop pressed: reels fast-forward; skippable animations should skip',
		buyBonusConfirm: 'a mode costing more than 2x was chosen: Game.svelte opens the confirm modal',
		soundPressGeneral: 'any button',
		soundPressBet: 'the spin button',
		soundBetMode: 'bet mode changed {betModeKey}',
	},
} as const satisfies { handles: Partial<Record<EmitterEvent['type'], { awaited: boolean; does: string }>>; broadcasts: Partial<Record<EmitterEvent['type'], string>> };

export type ContractEvent = keyof typeof CONTRACT;
export const AWAITED = (Object.keys(CONTRACT) as ContractEvent[]).filter((type) => CONTRACT[type].awaited);
