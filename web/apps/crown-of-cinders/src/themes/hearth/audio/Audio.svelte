<script lang="ts">
	// The sound of the hearth theme (audio worker owns audio/). Loads the two sprites into the mixer
	// and plays what ./map.ts says for every emitter event. No sound decisions are made here: change
	// map.ts. Mounted once by the Scene after the loading page (the press that leaves the loading
	// page is the gesture browsers need before audio may start).
	import { onMount } from 'svelte';

	import type { LoadedAudio } from 'pixi-svelte';
	import { stateSoundDerived } from 'state-shared';
	import { createMixer } from 'utils-sound';

	import { getContext } from '../../../game/context';
	import type { EmitterEvent } from '../../../game/eventEmitter';
	import type { MusicCue, SfxCue } from './names';
	import { MUSIC, LOGICAL, LOOPS, EVENTS } from './map';

	const context = getContext();
	const mixer = createMixer<MusicCue, SfxCue>();
	// for the debug panel and quick tests in the console
	(globalThis as { __MIXER__?: typeof mixer }).__MIXER__ = mixer;
	const unduck = new Map<string, () => void>();

	type Handlers = { [T in EmitterEvent['type']]?: (event: Extract<EmitterEvent, { type: T }>) => void };
	const handlers: Handlers = {};
	// every moment of map.ts ...
	(Object.keys(EVENTS) as (keyof typeof EVENTS)[]).forEach((type) => {
		(handlers as Record<string, (event: never) => void>)[type] = (event) => (EVENTS[type] as (event: never, mixer: unknown) => void)(event, mixer);
	});
	// ... and the game's own sound events
	const also = <T extends EmitterEvent['type']>(type: T, handler: (event: Extract<EmitterEvent, { type: T }>) => void) => {
		const before = handlers[type] as ((event: Extract<EmitterEvent, { type: T }>) => void) | undefined;
		(handlers as Record<string, unknown>)[type] = (event: Extract<EmitterEvent, { type: T }>) => {
			before?.(event);
			handler(event);
		};
	};
	also('soundMusic', ({ name }) => mixer.music.play(MUSIC[name].cue, { fade: MUSIC[name].fade }));
	also('soundOnce', ({ name }) => LOGICAL[name]?.(mixer));
	also('soundLoop', ({ name }) => {
		const loop = LOOPS[name];
		if (!loop) return;
		mixer.sfx.loop(loop.cue, { fade: 120 });
		if (loop.duck !== undefined && !unduck.has(name)) unduck.set(name, mixer.music.duck({ to: loop.duck, attack: 150, release: 400 }));
	});
	also('soundStop', ({ name }) => {
		const loop = LOOPS[name];
		if (loop) mixer.sfx.stop(loop.cue, { fade: loop.fadeOut ?? 60 });
		unduck.get(name)?.();
		unduck.delete(name);
	});
	context.eventEmitter.subscribeOnMount(handlers as never);

	// volume sliders and the sound switch of the bar
	$effect(() => mixer.setVolume('music', stateSoundDerived.volumeMusic()));
	$effect(() => mixer.setVolume('sfx', stateSoundDerived.volumeSoundEffect()));

	onMount(() => {
		const assets = context.stateApp.loadedAssets;
		const { destroy } = mixer.load({
			music: $state.snapshot(assets.music) as LoadedAudio<string>,
			sfx: $state.snapshot(assets.sfx) as LoadedAudio<string>,
		});
		mixer.setVolume('music', stateSoundDerived.volumeMusic());
		mixer.setVolume('sfx', stateSoundDerived.volumeSoundEffect());
		// silent while the tab is hidden
		const visibility = () => mixer.setEnabled(document.visibilityState === 'visible');
		document.addEventListener('visibilitychange', visibility);
		mixer.music.play(MUSIC[context.stateGame.gameType === 'freegame' ? 'bgm_feature' : 'bgm_main'].cue, { fade: 1500 });
		return () => {
			document.removeEventListener('visibilitychange', visibility);
			destroy();
		};
	});
</script>
