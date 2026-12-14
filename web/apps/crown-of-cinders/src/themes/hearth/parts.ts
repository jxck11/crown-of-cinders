// The components this theme draws the game with: the hearth owns its whole scene and its symbols.
export { default as Scene } from './Scene.svelte';
export { default as Symbol } from './symbols/Symbol.svelte';
// its own pay table and rules pages (the bar worker's modals/): Game.svelte uses them when a theme has them
export { default as PayTable } from './modals/PayTable.svelte';
export { default as GameRules } from './modals/GameRules.svelte';
