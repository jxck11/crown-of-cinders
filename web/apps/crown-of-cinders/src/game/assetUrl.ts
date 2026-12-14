// The address of a file in the served assets folder (./static/assets, with the theme's own files
// laid over it). Works from any folder of the source: in the dev server this module is at
// /src/game/, in a build the bundle is two folders below the page, so '../../assets' is right for both.
const here = import.meta.url;
export const assetUrl = (file: string) => new URL('../../assets/' + file, here).href;
