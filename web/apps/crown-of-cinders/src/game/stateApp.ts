import { createApp } from 'pixi-svelte';

// each theme names the files it loads
import assets from '$theme/assets';

export const { stateApp } = createApp({ assets });
