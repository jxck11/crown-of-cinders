// @ts-ignore
import config from 'config-vite';
import fs from 'node:fs';
import { themePalette } from './themes/palette-plugin.js';
import { themeOverrides } from './themes/override-plugin.js';

// see svelte.config.js for what THEME does
const theme = process.env.THEME || 'cinders';
const paletteFile = new URL(`./themes/${theme}/palette.js`, import.meta.url);
const palette = fs.existsSync(paletteFile) ? (await import(paletteFile.href)).default : null;

const base = config();
export default { ...base, plugins: [themeOverrides(theme), themePalette(theme, palette), ...base.plugins] };
