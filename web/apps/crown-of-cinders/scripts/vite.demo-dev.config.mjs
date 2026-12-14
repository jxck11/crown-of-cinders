// Vite config of the hot-reload play-money dev server (run it through scripts/dev-demo.mjs).
// VITE_DEMO must NOT be set in the shell here: that switches SvelteKit to hash routing, which
// rejects the page options in src/routes/+layout.ts. The flag is defined for the client code only.
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import base from '../vite.config.js';

const web = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');

export default {
	...base,
	define: { ...(base.define ?? {}), 'import.meta.env.VITE_DEMO': JSON.stringify('1') },
	// workspace packages are served from web/packages
	server: { ...(base.server ?? {}), fs: { allow: [web] } },
};
