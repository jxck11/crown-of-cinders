<script lang="ts">
	// THE LOADING PAGE, over the living hall (Background.svelte shows loading_bg while this is up).
	//   1 splash   the publisher's banner on black: fades in, holds, fades to the hall             ~2 s
	//   2 loading  the logo rises out of the dark with its glow breathing; the forged bar fills with
	//              the REAL progress (eased, never backwards), a hot head runs along it, the figure counts
	//   3 ready    the bar sinks away, the logo lifts, three feature cards land one after another
	//              (rendered art + the theme's loadingCards wording, social-mode safe), then
	//              PRESS TO START (TAP on touch screens; Space works) pulses under them
	//   4 leave    on the press (which also unlocks the browser's audio): a flare of the logo, the
	//              page lifts and fades, the hall's centre darkens into the game (Background)
	// While the cards are up every texture is sent to the graphics card, so the first spin and the
	// first big win do not stall on an upload.
	// Tests: globalThis.__HOLD_LOADING__ = 0..1 holds the bar at that progress; __SKIP_SPLASH__ skips 1.
	import * as PIXI from 'pixi.js';

	import { getContextParent } from 'pixi-svelte';
	import { stateUrlDerived } from 'state-shared';

	import { getContext } from '../../../game/context';
	import { assetUrl } from '../../../game/assetUrl';
	import { createAnim, EASE } from '../anim';
	import { THEME } from '../index';
	import { PAL, display, small } from '../palette';
	import Press from '../ui/Press.svelte';
	import Ambient from './Ambient.svelte';
	import { pulse, flicker } from './hall';

	type Props = { onloaded: () => void };
	const props: Props = $props();
	const context = getContext();
	const anim = createAnim();
	const has = (key: string) => !!context.stateApp.loadedAssets?.[key];
	const texture = (key: string) => (context.stateApp.loadedAssets?.[key] ?? PIXI.Texture.EMPTY) as PIXI.Texture;

	const hooks = globalThis as { __HOLD_LOADING__?: number; __SKIP_SPLASH__?: boolean };
	const hold = hooks.__HOLD_LOADING__;
	const noSplash = !!hooks.__SKIP_SPLASH__ || hold !== undefined;
	const SPLASH = noSplash ? 0 : 2.0; // seconds
	const MIN_FILL = hooks.__SKIP_SPLASH__ ? 0.2 : 1.3;
	const touch = typeof window !== 'undefined' && (window.matchMedia?.('(pointer: coarse)').matches || 'ontouchstart' in window);
	const CARDS = THEME.loadingCards(stateUrlDerived.social() ? 'play' : 'bet');
	const CARD_ART = ['ui/buy_ember.webp', 'ui/buy_freespins.webp', 'ui/buy_phoenix.webp'];

	// ---- the display tree ----
	const root = new PIXI.Container();
	const white = () => new PIXI.Sprite(PIXI.Texture.WHITE);
	const scrim = white();
	scrim.tint = PAL.night;
	const page = new PIXI.Container();
	const splash = new PIXI.Container();
	root.addChild(scrim, page, splash);

	const centred = (parent: PIXI.Container, add = false) => {
		const item = new PIXI.Sprite();
		item.anchor.set(0.5);
		if (add) item.blendMode = 'add';
		parent.addChild(item);
		return item;
	};
	// keys of sprites still waiting for their texture
	const waiting: [PIXI.Sprite, string][] = [];
	const bind = (item: PIXI.Sprite, key: string) => {
		if (has(key)) item.texture = texture(key);
		else waiting.push([item, key]);
		return item;
	};

	// the logo
	const logoBox = new PIXI.Container();
	page.addChild(logoBox);
	const logoHalo = bind(centred(logoBox, true), 'fx_glow.png');
	const logo = bind(centred(logoBox), 'logo');
	const logoGlow = bind(centred(logoBox, true), 'logoGlow');
	logoHalo.tint = PAL.ember1;

	// the bar
	const BAR = { width: 900, height: 64, from: 26, travel: 848 };
	const barBox = new PIXI.Container();
	page.addChild(barBox);
	const track = bind(centred(barBox), 'ui_load_track.png');
	const fillBox = new PIXI.Container();
	const fill = bind(centred(fillBox), 'ui_load_fill.png');
	const fillMask = new PIXI.Graphics();
	fillBox.addChild(fillMask);
	fillBox.mask = fillMask;
	barBox.addChild(fillBox);
	const headRound = bind(centred(barBox, true), 'fx_glow.png');
	headRound.tint = PAL.ember3;
	const percent = new PIXI.Text({ text: '0%', style: display(44, PAL.gold) });
	percent.anchor.set(0.5);
	barBox.addChild(percent);

	// the feature cards
	type Card = { box: PIXI.Container; halo: PIXI.Sprite; art: PIXI.Sprite; title: PIXI.Text; text: PIXI.Text; rule: PIXI.Sprite };
	const cardLayer = new PIXI.Container();
	page.addChild(cardLayer);
	const cards: Card[] = CARDS.map((words) => {
		const box = new PIXI.Container();
		cardLayer.addChild(box);
		const halo = bind(centred(box, true), 'fx_glow.png');
		halo.tint = PAL.ember1;
		const art = centred(box);
		const title = new PIXI.Text({ text: words.title, style: { ...display(38, PAL.gold), align: 'center' } });
		const rule = bind(centred(box, true), 'fx_ray.png');
		rule.tint = PAL.ember2;
		const text = new PIXI.Text({ text: words.text, style: { ...small(27), wordWrap: true, wordWrapWidth: 400, align: 'center', lineHeight: 36 } });
		box.addChild(title, text);
		box.alpha = 0;
		return { box, halo, art, title, text, rule };
	});
	let artReady = false;
	Promise.all(CARD_ART.map((file) => PIXI.Assets.load<PIXI.Texture>(assetUrl(file))))
		.then((textures) => textures.forEach((item, index) => cards[index] && (cards[index].art.texture = item)))
		.catch(() => undefined) // a card without its picture still tells its feature
		.finally(() => (artReady = true));

	// press to start
	const startBox = new PIXI.Container();
	page.addChild(startBox);
	const startGlow = bind(centred(startBox, true), 'fx_glow.png');
	startGlow.tint = PAL.ember1;
	const startWord = bind(centred(startBox), touch ? 'type_word_tap.png' : 'type_word_start.png');
	const startShine = bind(centred(startBox, true), touch ? 'type_word_tap.png' : 'type_word_start.png');
	startBox.alpha = 0;

	// the studio's mark stays in the corner of the page
	const lockup = bind(centred(page), 'studioLockup');

	// the publisher splash
	const splashDark = white();
	splashDark.tint = 0x07080c;
	const banner = bind(centred(splash), 'studioBanner');
	splash.addChildAt(splashDark, 0);
	banner.alpha = 0;
	splash.visible = !noSplash;

	// ---- state, tweened ----
	const view = {
		splash: noSplash ? 0 : 1, // the black of the splash
		banner: 0,
		logo: 0, // the logo's arrival
		bar: 0, // the bar's arrival
		ready: 0, // 0 loading layout .. 1 feature page layout
		barOut: 0,
		card: CARDS.map(() => 0),
		start: 0,
		flare: 0,
		out: 0,
	};
	let phase: 'boot' | 'splash' | 'loading' | 'ready' | 'leaving' = 'boot';
	let since = 0; // seconds in the loading phase
	let shown = 0; // progress on the bar
	let canPress = $state(false);
	let air = $state(noSplash);
	let styled: boolean | null = null; // which layout the card texts are styled for
	let lastPercent = -1;

	const enter = () => {
		phase = 'loading';
		air = true;
		const tl = anim.timeline({ skippable: false });
		if (!noSplash) tl.to(view, { banner: 0, duration: 0.35, ease: EASE.in }, 0).to(view, { splash: 0, duration: 0.7, ease: EASE.inOut }, 0.15);
		const at = noSplash ? 0 : 0.35;
		tl.to(view, { logo: 1, duration: 1.1, ease: EASE.out }, at).to(view, { bar: 1, duration: 0.6, ease: EASE.popSoft }, at + 0.35);
	};
	const warm = () => {
		// send every texture to the graphics card now, a few per frame, while the cards are read
		const renderer = context.stateApp.pixiApplication?.renderer as { texture?: { initSource?: (source: unknown) => void } } | undefined;
		const sources = new Set<unknown>();
		Object.values(context.stateApp.loadedAssets ?? {}).forEach((asset) => {
			const source = (asset as { source?: unknown })?.source;
			if (source) sources.add(source);
		});
		const list = [...sources];
		const stop = anim.tick(() => {
			const source = list.pop();
			if (!source) return stop();
			try {
				renderer?.texture?.initSource?.(source);
			} catch {
				// warming up is only an optimisation
			}
		});
	};
	const ready = () => {
		phase = 'ready';
		warm();
		const tl = anim.timeline({ skippable: false, onComplete: () => (canPress = true) });
		tl.to(view, { barOut: 1, duration: 0.4, ease: EASE.anticipate }, 0.15).to(view, { ready: 1, duration: 0.8, ease: EASE.inOut }, 0.3);
		view.card.forEach((_, index) => tl.to(view.card, { [index]: 1, duration: 0.6, ease: EASE.pop }, 0.75 + index * 0.16));
		tl.to(view, { start: 1, duration: 0.5, ease: EASE.out }, 1.35);
	};
	const leave = () => {
		if (phase !== 'ready' || !canPress) return;
		phase = 'leaving';
		canPress = false;
		pulse(1.1);
		const tl = anim.timeline({ skippable: false, onComplete: () => props.onloaded() });
		tl.to(view, { flare: 1, duration: 0.14, ease: EASE.out }, 0).to(view, { flare: 0, duration: 0.4, ease: EASE.outSoft }, 0.14).to(view, { out: 1, duration: 0.5, ease: EASE.in }, 0.08);
	};

	getContextParent().addToParent(root);

	let clock = 0;
	anim.tick((_, __, real) => {
		clock += real;
		for (let index = waiting.length - 1; index >= 0; index -= 1) {
			const [item, key] = waiting[index];
			if (has(key)) {
				item.texture = texture(key);
				waiting.splice(index, 1);
			}
		}

		// ---- the phases ----
		if (phase === 'boot') {
			if (noSplash) enter();
			else if (has('studioBanner')) {
				phase = 'splash';
				const tl = anim.timeline({ skippable: false, onComplete: enter });
				tl.to(view, { banner: 1, duration: 0.45, ease: EASE.out }, 0.1).to({}, { duration: 0.01 }, SPLASH);
			}
		}
		const assetsReady = context.stateApp.loaded && has('sym_H1.png') && has('sceneBed') && has('fx_glow.png') && has('type_word_start.png');
		if (phase === 'loading') {
			since += real;
			const real01 = assetsReady ? 1 : Math.min(0.96, context.stateApp.loadingProgress / 100);
			const target = hold ?? Math.min(real01, since / MIN_FILL);
			// eased towards the real figure, never backwards
			shown = hold !== undefined ? hold : Math.max(shown, shown + (target - shown) * Math.min(1, real * 7));
			if (target >= 1 && shown > 0.995) shown = 1;
			if (shown >= 1 && hold === undefined && assetsReady && artReady && view.bar >= 1) ready();
		}

		// ---- layout: a 1920 x 1080 page (1080 x 1920 upright) fitted into the window ----
		const { width, height } = context.stateLayoutDerived.canvasSizes();
		const upright = height > width * 1.1;
		const sheet = upright ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 };
		const fit = Math.min(width / sheet.width, height / sheet.height);
		const lift = 1 + 0.05 * view.out;
		page.scale.set(fit * lift);
		page.position.set(width / 2 - (sheet.width / 2) * fit * lift, height / 2 - (sheet.height / 2) * fit * lift - view.out * 30 * fit);
		root.alpha = 1 - view.out;
		const cx = sheet.width / 2;
		const mixTo = (from: number, to: number) => from + (to - from) * view.ready;
		// the hall is dimmed a little behind the logo, more behind the cards
		scrim.width = width;
		scrim.height = height;
		scrim.alpha = 0.3 + 0.28 * view.ready;

		// the logo: out of the dark, then up to make room
		const breath = 0.5 + 0.5 * Math.sin(clock * 1.5);
		const logoWidth = upright ? mixTo(960, 620) : mixTo(880, 500);
		const logoY = upright ? mixTo(760, 225) : mixTo(420, 170);
		logoBox.position.set(cx, logoY + (1 - view.logo) * 46 + 5 * Math.sin(clock * 0.8));
		logoBox.scale.set((logoWidth / 1024) * (0.94 + 0.06 * view.logo) * (1 + 0.05 * view.flare));
		logoBox.alpha = Math.min(1, view.logo * 1.4);
		logoGlow.alpha = Math.min(1, view.logo * (0.3 + 0.45 * breath + 0.1 * flicker(clock, 3)) + view.flare);
		logoHalo.width = 1500;
		logoHalo.height = 900;
		logoHalo.alpha = view.logo * (0.2 + 0.1 * breath) + 0.5 * view.flare;

		// the bar
		const barY = upright ? 1250 : 810;
		barBox.visible = view.barOut < 1;
		barBox.position.set(cx, barY + (1 - view.bar) * 30 + view.barOut * 50);
		barBox.alpha = Math.min(1, view.bar * 1.5) * (1 - view.barOut);
		barBox.scale.set(upright ? 1 : 1.05);
		fillMask.clear();
		fillMask.rect(-BAR.width / 2, -BAR.height / 2, BAR.from + BAR.travel * shown, BAR.height).fill(0xffffff);
		const glowing = headRound.texture !== PIXI.Texture.EMPTY;
		headRound.visible = glowing;
		headRound.position.set(-BAR.width / 2 + BAR.from + BAR.travel * shown, 0);
		headRound.width = 150 + 30 * flicker(clock, 1);
		headRound.height = 100 + 20 * flicker(clock, 2);
		headRound.alpha = shown > 0.005 ? 0.75 + 0.25 * flicker(clock, 5) : 0;
		fill.alpha = 0.9 + 0.1 * flicker(clock, 7);
		const figure = Math.round(shown * 100);
		if (figure !== lastPercent) {
			lastPercent = figure;
			percent.text = `${figure}%`;
		}
		percent.position.set(0, 78);

		// the cards
		const restyle = styled !== upright;
		styled = upright;
		cards.forEach((card, index) => {
			const land = view.card[index];
			const float = 5 * Math.sin(clock * 1.1 + index * 1.9);
			card.box.alpha = Math.min(1, land * 1.6);
			if (upright) {
				// rows: the picture on the left, the words beside it
				card.box.position.set(cx, 650 + index * 390 + (1 - land) * 80);
				card.box.scale.set(0.9 + 0.1 * land);
				card.art.position.set(-350, float);
				card.art.width = 285;
				card.art.height = 380;
				card.halo.position.set(-350, 0);
				card.title.anchor.set(0, 0.5);
				card.title.position.set(-180, -120);
				if (restyle) card.title.style = { ...display(46, PAL.gold), align: 'left' };
				card.rule.anchor.set(0, 0.5);
				card.rule.position.set(-180, -78);
				card.text.anchor.set(0, 0);
				card.text.position.set(-180, -56);
				if (restyle) card.text.style.align = 'left';
				if (restyle) card.text.style.fontSize = 40;
				if (restyle) card.text.style.lineHeight = 50;
				if (restyle) card.text.style.wordWrapWidth = 660;
			} else {
				// the picture card with its title forged into the card's lower plate, the words under it
				card.box.position.set(cx + (index - 1) * 540, 520 + (1 - land) * 80);
				card.box.scale.set(0.9 + 0.1 * land);
				card.art.position.set(0, float);
				card.art.width = 330;
				card.art.height = 440;
				card.halo.position.set(0, 0);
				card.title.anchor.set(0.5);
				card.title.position.set(0, 150 + float);
				if (restyle) card.title.style = { ...display(27, PAL.gold), align: 'center', wordWrap: true, wordWrapWidth: 250, lineHeight: 30 };
				card.rule.anchor.set(0.5);
				card.rule.position.set(0, 236);
				card.text.anchor.set(0.5, 0);
				card.text.position.set(0, 250);
				if (restyle) card.text.style.align = 'center';
				if (restyle) card.text.style.fontSize = 29;
				if (restyle) card.text.style.lineHeight = 38;
				if (restyle) card.text.style.wordWrapWidth = 470;
			}
			card.rule.width = upright ? 420 : 300;
			card.rule.height = 10;
			card.rule.alpha = 0.7 * land;
			card.halo.width = upright ? 480 : 620;
			card.halo.height = upright ? 520 : 680;
			card.halo.alpha = land * (0.26 + 0.12 * flicker(clock, index * 4 + 11));
		});

		// press to start: breathing, with a shine pulse
		const beat = 0.5 + 0.5 * Math.sin(clock * 3.2);
		startBox.position.set(cx, (upright ? 1725 : 1000) + (1 - view.start) * 24);
		startBox.alpha = view.start;
		startBox.scale.set((upright ? 1 : 0.8) * (1 + 0.025 * beat));
		startShine.alpha = 0.55 * beat;
		startGlow.width = 900;
		startGlow.height = 200;
		startGlow.alpha = 0.22 + 0.2 * beat;

		// the studio's mark
		const markWidth = upright ? 210 : 210;
		lockup.width = markWidth;
		lockup.height = (markWidth * 230) / 600;
		lockup.position.set(upright ? cx : 150, upright ? 1858 : 1024);
		lockup.alpha = 0.9 * Math.min(1, view.logo * 2);

		// the splash, cover-fitted on its wordmark (the middle of the banner)
		splash.visible = view.splash > 0.001;
		if (splash.visible) {
			splash.alpha = view.splash;
			splashDark.width = width;
			splashDark.height = height;
			const scale = Math.min((width / 1920) * (upright ? 1.5 : 1), height / 1080);
			banner.position.set(width / 2, height / 2);
			banner.scale.set(scale * (1 + 0.03 * view.banner));
			banner.alpha = view.banner;
		}
	});
</script>

{#if air}
	<Ambient layer="front" />
{/if}
{#if canPress}
	<Press hideText onpress={leave} />
{/if}
