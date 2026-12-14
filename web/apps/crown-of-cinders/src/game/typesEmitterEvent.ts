import type { EmitterEventBoard } from '../components/Board.svelte';
import type { EmitterEventTumbleBoard } from '../components/TumbleBoard.svelte';
import type { EmitterEventTumbleWinAmount } from '../components/TumbleWinAmount.svelte';
import type { EmitterEventWinPop } from '../components/WinPop.svelte';
import type { EmitterEventAshKing } from '../components/AshKing.svelte';
import type { EmitterEventPhoenixFlash } from '../components/PhoenixFlash.svelte';
import type { EmitterEventFreeSpinIntro } from '../components/FreeSpinIntro.svelte';
import type { EmitterEventFreeSpinCounter } from '../components/FreeSpinCounter.svelte';
import type { EmitterEventFreeSpinOutro } from '../components/FreeSpinOutro.svelte';
import type { EmitterEventFreeSpinRetrigger } from '../components/FreeSpinRetrigger.svelte';
import type { EmitterEventWin } from '../components/Win.svelte';
import type { EmitterEventSound } from '../components/Sound.svelte';
import type { EmitterEventBoardFx } from '../components/BoardFx.svelte';
import type { EmitterEventTransition } from '../components/Transition.svelte';

// Neutral moments any theme may listen to (sound variants, scene reactions). Nothing waits for them.
export type EmitterEventMoment =
	// a column has stopped (0 is the left one)
	| { type: 'reelStop'; reel: number }
	// a special symbol has landed; count = how many of that symbol have landed in this spin so far
	| { type: 'specialLand'; name: 'S' | 'P' | 'W'; count: number }
	// the big win page has counted past a tier (level 0 = the first banner tier, rising)
	| { type: 'winTierReached'; alias: string; level: number }
	// the big win / feature total count-up has reached its amount
	| { type: 'winCountComplete' };

export type EmitterEventGame =
	| EmitterEventMoment
	| EmitterEventBoard
	| EmitterEventTumbleBoard
	| EmitterEventTumbleWinAmount
	| EmitterEventWinPop
	| EmitterEventAshKing
	| EmitterEventPhoenixFlash
	| EmitterEventWin
	| EmitterEventFreeSpinIntro
	| EmitterEventFreeSpinCounter
	| EmitterEventFreeSpinOutro
	| EmitterEventFreeSpinRetrigger
	| EmitterEventSound
	| EmitterEventBoardFx
	| EmitterEventTransition;
