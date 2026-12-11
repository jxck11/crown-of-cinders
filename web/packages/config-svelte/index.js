import adapter from '@sveltejs/adapter-static';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

/** @type {import('@sveltejs/kit').Config} */
export default () => ({
	// Consult https://kit.svelte.dev/docs/integrations#preprocessors
	// for more information about preprocessors
	preprocess: vitePreprocess(),
	kit: {
		// See https://kit.svelte.dev/docs/adapters for more information about adapters.
		// VITE_DEMO builds are play-money previews opened from any folder or host: single-page app, hash routing
		adapter: process.env.VITE_DEMO ? adapter({ fallback: 'index.html' }) : adapter(),
		...(process.env.VITE_DEMO ? { router: { type: 'hash' }, appDir: 'app' } : {}),
		output: {
			bundleStrategy: 'inline',
		},
	},
});
