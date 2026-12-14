<script lang="ts">
	// The sound of the hearth theme (audio worker owns audio/). Loads the two sprites into the mixer
	// and plays what ./map.ts says for every emitter event and state change. No sound decisions are
	// made here: change map.ts. Mounted once by the Scene after the loading page (the press that
	// leaves the loading page is the gesture browsers need before audio may start).
	import { onMount } from 'svelte';

	import type { LoadedAudio } from 'pixi-svelte';
	import { stateBet, stateConfig, stateModal, stateSoundDerived } from 'state-shared';
	import { createMixer } from 'utils-sound';

	import { getContext } from '../../../game/context';
	import type { EmitterEvent } from '../../../game/eventEmitter';
	import type { MusicCue, SfxCue } from './names';
	import { music, LOGICAL, LOOPS, EVENTS, WATCH, reset } from './map';

	const context = getContext();
	const mixer = createMixer<MusicCue, SfxCue>();
	// for the debug panel and quick tests in the console
	(globalThis as { __MIXER__?: typeof mixer }).__MIXER__ = mixer;
	const unduck = new Map<string, () => void>();
	let ready = false;

	type Handlers = { [T in EmitterEvent['type']]?: (event: Extract<EmitterEvent, { type: T }>) => void };
	const handlers: Handlers = {};
	// every moment of map.ts ...
	(Object.keys(EVENTS) as (keyof typeof EVENTS)[]).forEach((type) => {
		(handlers as Record<string, (event: never) => void>)[type] = (event) => {
			(EVENTS[type] as (event: never, mixer: unknown) => void)(event, mixer);
		};
	});
	// ... and the game's own sound events
	const also = <T extends EmitterEvent['type']>(type: T, handler: (event: Extract<EmitterEvent, { type: T }>) => void) => {
		const before = handlers[type] as ((event: Extract<EmitterEvent, { type: T }>) => void) | undefined;
		(handlers as Record<string, unknown>)[type] = (event: Extract<EmitterEvent, { type: T }>) => {
			before?.(event);
			handler(event);
		};
	};
	also('soundMusic', ({ name }) => music(name, mixer));
	also('soundOnce', ({ name }) => LOGICAL[name]?.(mixer));
	also('soundLoop', ({ name }) => {
		const loop = LOOPS[name];
		if (!loop) return;
		loop.start?.(mixer);
		mixer.sfx.loop(loop.cue, { fade: loop.fadeIn ?? 120 });
		if (loop.duck !== undefined && !unduck.has(name)) unduck.set(name, mixer.music.duck({ to: loop.duck, attack: 150, release: 400 }));
	});
	also('soundStop', ({ name }) => {
		const loop = LOOPS[name];
		if (loop) {
			mixer.sfx.stop(loop.cue, { fade: loop.fadeOut ?? 60 });
			loop.stop?.(mixer);
		}
		unduck.get(name)?.();
		unduck.delete(name);
	});
	context.eventEmitter.subscribeOnMount(handlers as never);

	// volume sliders and the sound switch of the bar
	$effect(() => {
		const volumeMusic = stateSoundDerived.volumeMusic();
		const volumeSfx = stateSoundDerived.volumeSoundEffect();
		mixer.setVolume('music', volumeMusic);
		mixer.setVolume('sfx', volumeSfx);
		WATCH.volume(mixer, volumeMusic, volumeSfx);
	});

	// state that has no event of its own: the bet, autoplay, the menus, the world
	let bet = stateBet.betAmount;
	$effect(() => {
		const next = stateBet.betAmount;
		if (next === bet) return;
		bet = next;
		const options = stateConfig.betAmountOptions;
		if (ready) WATCH.bet(mixer, options.indexOf(next), options.length);
	});
	let autoSpins = stateBet.autoSpinsCounter;
	$effect(() => {
		const next = stateBet.autoSpinsCounter;
		if (ready && autoSpins > 0 && next <= 0) WATCH.autoplayEnded(mixer);
		autoSpins = next;
	});
	let modal: string | null = stateModal.modal?.name ?? null;
	$effect(() => {
		const next = stateModal.modal?.name ?? null;
		if (ready) WATCH.modal(mixer, next, modal);
		modal = next;
	});
	let gameType = context.stateGame.gameType;
	$effect(() => {
		const next = context.stateGame.gameType;
		if (next === gameType) return;
		gameType = next;
		if (ready) WATCH.world(mixer, next);
	});

	onMount(() => {
		const assets = context.stateApp.loadedAssets;
		const { destroy } = mixer.load({
			music: $state.snapshot(assets.music) as LoadedAudio<string>,
			sfx: $state.snapshot(assets.sfx) as LoadedAudio<string>,
		});
		const volumeMusic = stateSoundDerived.volumeMusic();
		const volumeSfx = stateSoundDerived.volumeSoundEffect();
		mixer.setVolume('music', volumeMusic);
		mixer.setVolume('sfx', volumeSfx);
		WATCH.volume(mixer, volumeMusic, volumeSfx);
		// silent while the tab is hidden
		const visibility = () => mixer.setEnabled(document.visibilityState === 'visible');
		document.addEventListener('visibilitychange', visibility);
		ready = true;
		WATCH.start(mixer, context.stateGame.gameType);
		return () => {
			ready = false;
			document.removeEventListener('visibilitychange', visibility);
			reset();
			destroy();
		};
	});
</script>
