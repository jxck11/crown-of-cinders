#!/usr/bin/env node
// Hot-reload dev server in play-money mode (no game server needed), for any theme.
//   node scripts/dev-demo.mjs                      theme hearth on http://localhost:3101/
//   node scripts/dev-demo.mjs --theme garden --port 3102
//   open http://localhost:3101/?debug=1            with the debug panel open (or press `)
// Source changes hot-reload. The theme's static files (themes/<theme>/static: art, sound) are
// copied into the served folder once at start by svelte.config.js; this script then watches them and
// copies every change across, so new art shows after a page reload without restarting.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const app = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const argv = process.argv.slice(2);
const arg = (name, fallback) => (argv.includes(`--${name}`) ? argv[argv.indexOf(`--${name}`) + 1] : fallback);
const theme = arg('theme', process.env.THEME || 'hearth');
const port = arg('port', '3101');

const env = { ...process.env, THEME: theme };
delete env.VITE_DEMO;
const vite = spawn('pnpm', ['exec', 'vite', 'dev', '--host', '--port', port, '--config', 'scripts/vite.demo-dev.config.mjs'], { cwd: app, env, stdio: 'inherit' });
vite.on('exit', (code) => process.exit(code ?? 0));
process.on('SIGINT', () => vite.kill('SIGINT'));
process.on('SIGTERM', () => vite.kill('SIGTERM'));

if (theme !== 'cinders') {
	const from = path.join(app, 'themes', theme, 'static');
	const to = path.join(app, `.static-${theme}`);
	const pending = new Set();
	const flush = () => {
		pending.forEach((file) => {
			const source = path.join(from, file);
			try {
				if (fs.statSync(source).isFile()) {
					fs.mkdirSync(path.dirname(path.join(to, file)), { recursive: true });
					fs.copyFileSync(source, path.join(to, file));
					console.log(`[dev-demo] ${theme}: ${file} updated (reload the page)`);
				}
			} catch {
				// removed or half written: the next change event copies it
			}
		});
		pending.clear();
	};
	let timer = null;
	fs.watch(from, { recursive: true }, (_, file) => {
		if (!file) return;
		pending.add(file);
		clearTimeout(timer);
		timer = setTimeout(flush, 300);
	});
}
