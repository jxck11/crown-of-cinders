// THE HEARTH LOOK OF THE HTML PAGES (bet menu, autoplay, buy page and its confirm, settings, pay table,
// rules, messages). Imported once by ui/Ui.svelte. The pages themselves are the shared ones of
// web/packages/components-ui-html: this only marks <html class="theme-hearth"> and hands the rendered
// kit pieces (themes/hearth/static/assets/ui) to ./skin.css as CSS variables, so every rule of the
// skin is scoped to this theme and other themes are untouched.
// No system font: the skin names 'Hearth Display' / 'Hearth Text' / 'Hearth Caps' explicitly on every
// page (the Cinzel / Inter aliases in ../index.ts are only a safety net for shared code).
import { assetUrl } from '../../../game/assetUrl';
import './skin.css';
import './page.css';

const PIECES = {
	panel: 'modal_panel',
	header: 'modal_header',
	divider: 'modal_divider',
	row: 'modal_row',
	'row-active': 'modal_row_active',
	btn: 'modal_btn_secondary_idle',
	'btn-hover': 'modal_btn_secondary_hover',
	'btn-primary': 'modal_btn_primary_idle',
	'btn-primary-hover': 'modal_btn_primary_hover',
	'btn-primary-pressed': 'modal_btn_primary_pressed',
	'btn-primary-disabled': 'modal_btn_primary_disabled',
	chip: 'modal_chip_idle',
	'chip-hover': 'modal_chip_hover',
	'chip-selected': 'modal_chip_selected',
	close: 'modal_close_idle',
	'close-hover': 'modal_close_hover',
	'close-pressed': 'modal_close_pressed',
	'slider-track': 'modal_slider_track',
	'slider-fill': 'modal_slider_fill',
	'slider-thumb': 'modal_slider_thumb',
	'toggle-on': 'modal_toggle_on',
	'toggle-off': 'modal_toggle_off',
	readout: 'readout',
	step: 'step_idle',
	'step-hover': 'step_hover',
	'step-pressed': 'step_pressed',
	'step-disabled': 'step_disabled',
	'icon-minus': 'icon_minus',
	'icon-plus': 'icon_plus',
	'icon-down': 'icon_arrow_down',
	'icon-up': 'icon_arrow_up',
	flame: 'icon_flame',
	'flame-lit': 'icon_flame_lit',
} as const;

if (typeof document !== 'undefined') {
	const root = document.documentElement;
	root.classList.add('theme-hearth');
	root.dataset.betMenu = 'instant'; // a press on an amount chooses it: no second confirm press
	Object.entries(PIECES).forEach(([name, file]) => root.style.setProperty(`--h-${name}`, `url("${assetUrl(`ui/${file}.webp`)}")`));
}
