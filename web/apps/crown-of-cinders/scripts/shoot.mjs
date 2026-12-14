#!/usr/bin/env node
// Screenshots and frame sequences of the play-money (VITE_DEMO) build, for review of any theme.
// The whole game is one WebGL canvas, so there are no DOM selectors: the script drives the game
// through the debug hooks of the demo build (globalThis.__DEBUG__, src/game/debug.ts).
//
//   node scripts/shoot.mjs                                   serves ./build, desktop + mobile-l, one tumble round
//   node scripts/shoot.mjs --theme hearth                    builds that theme first if ./build is another theme's
//   node scripts/shoot.mjs --url http://localhost:3101/      use a running server (e.g. scripts/dev-demo.mjs) instead
//   node scripts/shoot.mjs --viewports all                   `all` = the seven Stake review sizes (list below); or names: desktop,mobile-s,tablet
//   node scripts/shoot.mjs --round trigger                   which round to play: dead | tumble | win30 | anticipation |
//                                                            trigger | retrigger | phoenix | maxwin | <number in the pool>
//   node scripts/shoot.mjs --buy BONUS                       buy a feature (BONUS | INFERNO | PHOENIX); with --round to pick its round
//   node scripts/shoot.mjs --moment tier:blaze               one debug moment instead of a round (see __DEBUG__.list()):
//                                                            land win explosion ember emberUp phoenix anticipation smallWin tier:<alias>
//                                                            maxWin trigger intro retrigger outro transition world ...
//   node scripts/shoot.mjs --cells "0,0 1,1 2,2"             cells for cell moments (reel,row; 0,0 = top left)
//   node scripts/shoot.mjs --frames 60 --every 50            ANIMATION REVIEW: N frames, one every ms, from the moment the
//                                                            round / moment starts -> <out>/<viewport>/f000.png ... + sheet.html
//   node scripts/shoot.mjs --every 800 --max 40              story mode (default): a shot every ms until the round is over (or max s)
//   node scripts/shoot.mjs --turbo                           play in turbo
//   node scripts/shoot.mjs --press                           press Space on pages that wait (intro, big win, outro) instead of waiting
//   node scripts/shoot.mjs --loading                         also shoot the loading page (splash, bar, press to continue)
//   node scripts/shoot.mjs --out /path                       default ./shots/<theme>/<run name>
//   node scripts/shoot.mjs --dpr 2                           device pixel ratio for every viewport (default 1 wide, 2 phones)
//
// Needs playwright (resolved from this repo or from /opt/node-tools).
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const playwright = (() => {
	for (const from of [import.meta.url, 'file:///opt/node-tools/']) {
		try {
			return createRequire(from)('playwright');
		} catch {
			// try the next place
		}
	}
	throw new Error('playwright not found: npm i -g playwright, or run where it is installed');
})();
void require;

const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const argv = process.argv.slice(2);
const arg = (name, fallback) => {
	const index = argv.indexOf(`--${name}`);
	if (index < 0) return fallback;
	const next = argv[index + 1];
	return next === undefined || next.startsWith('--') ? true : next;
};

// "Games must support the following standard viewport sizes" (Stake Engine docs, reference/dimensions).
// Layout type each gets from utils-layout is in brackets.
const VIEWPORTS = [
	{ name: 'desktop', width: 1200, height: 675, dpr: 1, mobile: false }, // [desktop]
	{ name: 'laptop', width: 1024, height: 576, dpr: 1, mobile: false }, // [desktop]
	{ name: 'popout-l', width: 800, height: 450, dpr: 1, mobile: false }, // [landscape]
	{ name: 'popout-s', width: 400, height: 225, dpr: 1, mobile: false }, // [landscape]
	{ name: 'mobile-l', width: 425, height: 812, dpr: 2, mobile: true }, // [portrait]
	{ name: 'mobile-m', width: 375, height: 667, dpr: 2, mobile: true }, // [portrait]
	{ name: 'mobile-s', width: 320, height: 568, dpr: 2, mobile: true }, // [portrait]
	// extras, not in the Stake list: --viewports tablet,phone-landscape,hd
	{ name: 'tablet', width: 1024, height: 820, dpr: 1, mobile: true, extra: true }, // [tablet]
	{ name: 'phone-landscape', width: 844, height: 390, dpr: 2, mobile: true, extra: true }, // [landscape]
	{ name: 'hd', width: 1920, height: 1080, dpr: 1, mobile: false, extra: true }, // [desktop]
];

const THEME = arg('theme', null);
const wanted = String(arg('viewports', 'desktop,mobile-l'));
const viewports = wanted.split(',').flatMap((name) => {
	if (name === 'all') return VIEWPORTS.filter((viewport) => !viewport.extra);
	const viewport = VIEWPORTS.find((item) => item.name === name);
	if (!viewport) throw new Error(`Unknown viewport "${name}". Known: all, ${VIEWPORTS.map((item) => item.name).join(', ')}`);
	return [viewport];
});
const ROUND = arg('round', null);
const BUY = arg('buy', null);
const MOMENT = arg('moment', null);
const CELLS = arg('cells', null);
const FRAMES = Number(arg('frames', 0));
const EVERY = Number(arg('every', FRAMES ? 50 : 800));
const MAX = Number(arg('max', 40));
const TURBO = !!arg('turbo', false);
const PRESS = !!arg('press', false);
const LOADING = !!arg('loading', false);
const DPR = arg('dpr', null);

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// what is in ./build, and a build of the wanted theme if it is another one
const builtTheme = () => {
	try {
		return fs.readFileSync(path.join(APP, 'build', 'theme.txt'), 'utf8').trim();
	} catch {
		return null;
	}
};
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.css': 'text/css' };
const serve = () =>
	new Promise((resolve) => {
		const root = path.join(APP, 'build');
		const server = http.createServer((request, response) => {
			const file = path.join(root, decodeURIComponent(new URL(request.url, 'http://x').pathname));
			const target = file.startsWith(root) && fs.existsSync(file) && fs.statSync(file).isFile() ? file : path.join(root, 'index.html');
			response.writeHead(200, { 'content-type': MIME[path.extname(target)] ?? 'application/octet-stream' });
			fs.createReadStream(target).pipe(response);
		});
		server.listen(0, '127.0.0.1', () => resolve({ server, url: `http://127.0.0.1:${server.address().port}/` }));
	});

let url = arg('url', null);
let server = null;
if (!url) {
	if (THEME && builtTheme() !== THEME) {
		console.log(`building theme ${THEME} (./build holds ${builtTheme() ?? 'nothing'})...`);
		execFileSync('bash', ['scripts/build-demo.sh'], { cwd: APP, env: { ...process.env, THEME }, stdio: 'inherit' });
	}
	if (!builtTheme()) throw new Error('No demo build in ./build: run THEME=<theme> pnpm build:demo, or pass --theme / --url');
	({ server, url } = await serve());
}
const theme = THEME ?? (server ? builtTheme() : 'dev');
const runName = [MOMENT ? `moment-${MOMENT}` : BUY ? `buy-${BUY}${ROUND ? `-${ROUND}` : ''}` : `round-${ROUND ?? 'tumble'}`, TURBO ? 'turbo' : '', FRAMES ? 'frames' : ''].filter(Boolean).join('_').replace(/[:/]/g, '-');
const OUT = path.resolve(String(arg('out', path.join(APP, 'shots', theme, runName))));

const number = (value) => (/^\d+$/.test(String(value)) ? Number(value) : value);

const run = async (browser, viewport) => {
	const context = await browser.newContext({
		viewport: { width: viewport.width, height: viewport.height },
		deviceScaleFactor: DPR ? Number(DPR) : viewport.dpr,
		isMobile: viewport.mobile,
		hasTouch: viewport.mobile,
	});
	const page = await context.newPage();
	const errors = [];
	page.on('pageerror', (error) => errors.push(String(error).slice(0, 300)));
	page.on('console', (message) => message.type() === 'error' && errors.push(message.text().slice(0, 300)));
	await page.addInitScript((skip) => {
		if (skip) globalThis.__SKIP_SPLASH__ = true;
	}, !LOADING);

	const dir = FRAMES ? path.join(OUT, viewport.name) : OUT;
	fs.mkdirSync(dir, { recursive: true });
	let serial = 0;
	const shot = (label) => page.screenshot({ path: path.join(dir, FRAMES ? `${label}.png` : `${viewport.name}_${String((serial += 1)).padStart(2, '0')}_${label}.png`) });
	const debug = (code, value) => page.evaluate(`(async (value) => { ${code} })(${JSON.stringify(value ?? null)})`);

	const t0 = Date.now();
	await page.goto(url, { waitUntil: 'load' });
	await page.waitForSelector('canvas', { timeout: 60000 });
	if (LOADING) {
		await sleep(1200);
		await shot('splash');
		await sleep(1900);
		await shot('loading');
	}
	// the page waits for a press once everything is loaded; __DEBUG__ arrives with the game
	await page.waitForFunction(() => !!globalThis.__DEBUG__, null, { timeout: 60000 });
	await sleep(LOADING ? 2000 : 900);
	if (LOADING) await shot('press_to_continue');
	for (let tries = 0; tries < 40 && (await debug('return globalThis.__DEBUG__.loading()')); tries += 1) {
		await page.keyboard.press('Space');
		await sleep(600);
	}
	await sleep(900);
	const loadMs = Date.now() - t0;
	if (CELLS) await debug('globalThis.__DEBUG__.cells = value', String(CELLS).split(/[\s;]+/).map((pair) => pair.split(',').map(Number)));
	if (TURBO) await debug("await globalThis.__DEBUG__.run('turbo')");
	if (!FRAMES) await shot('idle');

	// start the round or the moment; `finished` turns true when it is over
	await debug('globalThis.__SHOOT_DONE__ = false');
	const start = () => {
		if (MOMENT) return debug("globalThis.__DEBUG__.run(value).catch((error) => console.error(String(error))).finally(() => (globalThis.__SHOOT_DONE__ = true)); return true", MOMENT);
		if (BUY) return debug('globalThis.__DEBUG__.buy(value.mode, value.kind ?? undefined)', { mode: BUY, kind: ROUND === null ? null : number(ROUND) });
		return debug('globalThis.__DEBUG__.round(value)', number(ROUND ?? 'tumble'));
	};
	const finished = () => (MOMENT ? debug('return globalThis.__SHOOT_DONE__') : debug('return globalThis.__DEBUG__.idle()'));

	// Frame mode steps the page's own clock (timers, requestAnimationFrame, performance.now), so the
	// frames are exactly EVERY ms of game time apart however slow this machine takes its screenshots.
	// (install alone lets time keep flowing; pauseAt stops it, runFor then moves it.)
	const stepped =
		FRAMES && page.clock
			? await page.clock
					.install()
					.then(() => page.clock.pauseAt(Date.now() + 200))
					.then(() => true, () => false)
			: false;
	await start();
	const from = Date.now();
	if (FRAMES) {
		for (let index = 0; index < FRAMES; index += 1) {
			await shot(`f${String(index).padStart(3, '0')}`);
			if (stepped) {
				// in steps of one display frame, so that every animation frame callback runs
				for (let left = EVERY; left > 0; left -= 16) await page.clock.runFor(Math.min(16, left));
			} else {
				const wait = from + (index + 1) * EVERY - Date.now();
				if (wait > 0) await sleep(wait);
			}
		}
		const took = stepped ? FRAMES * EVERY : Date.now() - from;
		// a page to flip through the frames
		const names = Array.from({ length: FRAMES }, (_, index) => `f${String(index).padStart(3, '0')}.png`);
		fs.writeFileSync(
			path.join(dir, 'sheet.html'),
			`<!doctype html><title>${runName} ${viewport.name}</title><body style="background:#111;color:#ccc;font:12px monospace"><p>${runName}, ${viewport.name}, asked for one frame every ${EVERY} ms, got one every ${Math.round(took / FRAMES)} ms</p>${names.map((name, index) => `<figure style="display:inline-block;margin:4px"><img src="${name}" width="${Math.min(400, viewport.width)}"><figcaption>${index} (${index * Math.round(took / FRAMES)} ms)</figcaption></figure>`).join('')}</body>`,
		);
		console.log(`${viewport.name}: ${FRAMES} frames, ${Math.round(took / FRAMES)} ms of game time apart${stepped ? ' (stepped clock: exact)' : ' (real time: this machine could not keep up if that is more than asked)'} -> ${dir}`);
	} else {
		await sleep(250); // the round has to leave idle first
		let done = false;
		while (!done && Date.now() - from < MAX * 1000) {
			await shot(`t${String(Math.round((Date.now() - from) / 100) / 10).padStart(4, '0')}s`);
			if (PRESS && !(await finished())) await page.keyboard.press('Space');
			await sleep(EVERY);
			done = await finished();
		}
		await sleep(400);
		await shot(done ? 'end' : 'cut_at_max');
		console.log(`${viewport.name}: ${done ? 'round over' : `still playing at --max ${MAX} s`} after ${Math.round((Date.now() - from) / 100) / 10} s, ${serial} shots`);
	}
	const state = await debug('return globalThis.__DEBUG__.state()');
	console.log(`${viewport.name} ${viewport.width}x${viewport.height}: ready in ${loadMs} ms, state ${JSON.stringify(state)}, errors: ${errors.length}`, errors.slice(0, 5));
	await context.close();
	return errors.length;
};

fs.mkdirSync(OUT, { recursive: true });
const browser = await playwright.chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
let failures = 0;
for (const viewport of viewports) failures += await run(browser, viewport);
await browser.close();
server?.close();
console.log(`shots in ${OUT}`);
process.exit(failures ? 1 : 0);
