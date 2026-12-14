import { Howl, Howler } from 'howler';

// A small mixer on top of Howler, for themes that want more than createSound gives:
//   - music and effects may live in two sprites (two files), or share one
//   - changing the music is an equal-power crossfade, and a faded-out loop keeps its place
//   - the music bus can be ducked under an effect (attack, hold, release) and comes back by itself
//   - round-robin variants ("never the same one twice in a row") and ladders ("the nth of a run")
// Plain TypeScript (no runes), so it can be made anywhere. Sprite files use the same JSON as
// createSound: { src: string[], sprite: { name: [offsetMs, durationMs, loop?] }, config?: { name: { volume } } }.

export type MixerSprite = {
	src: string | string[];
	sprite: { [name: string]: [number, number] | [number, number, boolean] };
	config?: Record<string, { volume: number }>;
};
export type MixerPlayOptions = {
	volume?: number; // 0..1, on top of the sprite's own volume and the bus
	rate?: number; // playback speed, 1 = as recorded
	force?: boolean; // play even if the same cue is still sounding (default true)
};
export type MixerDuckOptions = {
	to: number; // gain of the music bus while ducked, 0..1 (0.5 is about -6 dB)
	attack?: number; // ms down
	hold?: number; // ms held; leave out to hold until the returned release() is called
	release?: number; // ms back up
};

const STEP = 16; // ms between volume updates of a fade

type Track = { name: string; id: number; level: number; target: number; from: number; t0: number; ms: number; stopAtZero: boolean };

export function createMixer<TMusic extends string, TSfx extends string>() {
	let musicHowl: Howl | null = null;
	let sfxHowl: Howl | null = null;
	let musicConfig: Record<string, { volume: number }> = {};
	let sfxConfig: Record<string, { volume: number }> = {};
	let known = new Set<string>();
	const bus = { music: 1, sfx: 1 };
	const tracks = new Map<string, Track>(); // music cues by name
	const loops = new Map<string, number>(); // looping effects by name
	const live = new Map<string, number>(); // last play id of each one-shot
	const lastVariant = new Map<string, number>();
	const ducks = new Set<{ to: number }>();
	const duck = { gain: 1, from: 1, target: 1, t0: 0, ms: 0 };
	let timer: ReturnType<typeof setInterval> | null = null;
	let current: string | null = null;

	const now = () => performance.now();
	const has = (name: string) => known.has(name);
	const configVolume = (config: Record<string, { volume: number }>, name: string) => config[name]?.volume ?? 1;

	const applyTrack = (track: Track) => {
		// equal power: the level runs 0..1 and is heard through a quarter sine
		const heard = Math.sin((track.level * Math.PI) / 2);
		musicHowl?.volume(heard * bus.music * duck.gain * configVolume(musicConfig, track.name), track.id);
	};

	const step = () => {
		const time = now();
		let busy = false;
		if (duck.gain !== duck.target) {
			const k = duck.ms <= 0 ? 1 : Math.min(1, (time - duck.t0) / duck.ms);
			duck.gain = duck.from + (duck.target - duck.from) * k;
			if (k < 1) busy = true;
		}
		tracks.forEach((track) => {
			if (track.level !== track.target) {
				const k = track.ms <= 0 ? 1 : Math.min(1, (time - track.t0) / track.ms);
				track.level = track.from + (track.target - track.from) * k;
				if (k < 1) busy = true;
				else if (track.target === 0) {
					// out: a loop is paused so that it carries on from the same bar next time
					if (track.stopAtZero) {
						musicHowl?.stop(track.id);
						tracks.delete(track.name);
						return;
					}
					musicHowl?.pause(track.id);
				}
			}
			applyTrack(track);
		});
		if (!busy && timer) {
			clearInterval(timer);
			timer = null;
		}
	};
	const run = () => {
		if (!timer) timer = setInterval(step, STEP);
		step();
	};
	const fadeTrack = (track: Track, target: number, ms: number, stopAtZero = false) => {
		Object.assign(track, { from: track.level, target, t0: now(), ms, stopAtZero });
	};

	// One sprite for everything, or one for music and one for effects.
	const load = (sprites: { music?: MixerSprite; sfx: MixerSprite }) => {
		const make = (sprite: MixerSprite) => new Howl({ src: sprite.src as string[], sprite: sprite.sprite as never, volume: 1 });
		sfxHowl = make(sprites.sfx);
		musicHowl = sprites.music ? make(sprites.music) : sfxHowl;
		sfxConfig = sprites.sfx.config ?? {};
		musicConfig = sprites.music ? (sprites.music.config ?? {}) : sfxConfig;
		known = new Set([...Object.keys(sprites.sfx.sprite), ...Object.keys(sprites.music?.sprite ?? {})]);
		return { destroy };
	};
	const destroy = () => {
		if (timer) clearInterval(timer);
		timer = null;
		musicHowl?.unload();
		if (sfxHowl !== musicHowl) sfxHowl?.unload();
		musicHowl = sfxHowl = null;
		tracks.clear();
		loops.clear();
		live.clear();
		current = null;
	};

	// MUSIC. play() crossfades from whatever is playing; the old loop is paused, not stopped, so
	// coming back to it carries on (pass restart to start it from the top instead).
	const music = {
		play: (name: TMusic, options: { fade?: number; restart?: boolean } = {}) => {
			if (!musicHowl || !has(name)) return;
			const fade = options.fade ?? 1200;
			if (current === name && !options.restart) return;
			tracks.forEach((track) => track.name !== name && fadeTrack(track, 0, fade));
			let track = tracks.get(name);
			if (track && options.restart) {
				musicHowl.stop(track.id);
				tracks.delete(name);
				track = undefined;
			}
			if (!track) {
				track = { name, id: musicHowl.play(name), level: 0, target: 0, from: 0, t0: 0, ms: 0, stopAtZero: false };
				tracks.set(name, track);
			} else if (!musicHowl.playing(track.id)) {
				musicHowl.play(track.id);
			}
			applyTrack(track);
			fadeTrack(track, 1, fade);
			current = name;
			run();
		},
		stop: (options: { fade?: number } = {}) => {
			tracks.forEach((track) => fadeTrack(track, 0, options.fade ?? 600, true));
			current = null;
			run();
		},
		current: () => current as TMusic | null,
		// Lowers the music under an effect. With `hold` it comes back by itself; without, call the
		// function that is returned. Several ducks at once: the lowest wins.
		duck: (options: MixerDuckOptions) => {
			const entry = { to: options.to };
			ducks.add(entry);
			const aim = (ms: number) => {
				const target = Math.min(1, ...[...ducks].map((item) => item.to));
				Object.assign(duck, { from: duck.gain, target, t0: now(), ms });
				run();
			};
			aim(options.attack ?? 80);
			let released = false;
			const release = () => {
				if (released) return;
				released = true;
				ducks.delete(entry);
				aim(options.release ?? 500);
			};
			if (options.hold !== undefined) setTimeout(release, (options.attack ?? 80) + options.hold);
			return release;
		},
	};

	// EFFECTS
	const sfx = {
		play: (name: TSfx, options: MixerPlayOptions = {}) => {
			if (!sfxHowl || !has(name)) return 0;
			const playing = live.get(name);
			if (options.force === false && playing !== undefined && sfxHowl.playing(playing)) return playing;
			const id = sfxHowl.play(name);
			sfxHowl.volume((options.volume ?? 1) * bus.sfx * configVolume(sfxConfig, name), id);
			if (options.rate) sfxHowl.rate(options.rate, id);
			live.set(name, id);
			return id;
		},
		loop: (name: TSfx, options: { volume?: number; fade?: number } = {}) => {
			if (!sfxHowl || !has(name) || loops.has(name)) return;
			const id = sfxHowl.play(name);
			const volume = (options.volume ?? 1) * bus.sfx * configVolume(sfxConfig, name);
			if (options.fade) sfxHowl.fade(0, volume, options.fade, id);
			else sfxHowl.volume(volume, id);
			loops.set(name, id);
		},
		stop: (name: TSfx, options: { fade?: number } = {}) => {
			const howl = sfxHowl;
			const id = loops.get(name) ?? live.get(name);
			if (!howl || id === undefined) return;
			loops.delete(name);
			live.delete(name);
			if (options.fade) {
				howl.fade(howl.volume(id) as number, 0, options.fade, id);
				setTimeout(() => howl.stop(id), options.fade + 20);
			} else howl.stop(id);
		},
		rate: (name: TSfx, rate: number) => {
			const id = loops.get(name) ?? live.get(name);
			if (id !== undefined) sfxHowl?.rate(rate, id);
		},
	};

	// `${base}_${n}` for n = 1..count: a different one from last time
	const variant = <T extends string>(base: string, count: number) => {
		let pick = 1 + Math.floor(Math.random() * count);
		if (count > 1 && pick === lastVariant.get(base)) pick = (pick % count) + 1;
		lastVariant.set(base, pick);
		return `${base}_${pick}` as T;
	};
	// `${base}_${n}` for the nth of a run, held at the last
	const ladder = <T extends string>(base: string, n: number, count: number) => `${base}_${Math.max(1, Math.min(count, n))}` as T;

	const setVolume = (which: 'music' | 'sfx', value: number) => {
		bus[which] = value;
		if (which === 'music') tracks.forEach(applyTrack);
		else loops.forEach((id, name) => sfxHowl?.volume(value * configVolume(sfxConfig, name), id));
	};
	// tab hidden or audio context not running: everything silent
	const setEnabled = (enabled: boolean) => {
		Howler.volume(enabled ? 1 : 0);
		Howler.mute(!enabled);
	};

	return { load, destroy, music, sfx, variant, ladder, has, setVolume, setEnabled, context: () => Howler.ctx };
}

export type Mixer<TMusic extends string, TSfx extends string> = ReturnType<typeof createMixer<TMusic, TSfx>>;
