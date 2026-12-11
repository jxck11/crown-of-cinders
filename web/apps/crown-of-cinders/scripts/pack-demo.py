#!/usr/bin/env python3
"""Packs the play-money preview (pnpm build:demo) into ONE html file.

Usage: pack-demo.py <build dir> <out.html>
Every runtime asset (images, fonts, audio, sampled rounds) is embedded as a data: URI and the
page's own requests for them are answered from memory, so the file runs from anywhere, including
sandboxed viewers that block a page from fetching its own files."""
import base64, json, mimetypes, os, re, sys

src, out = sys.argv[1], sys.argv[2]
MIME = {'.webp': 'image/webp', '.png': 'image/png', '.json': 'application/json', '.woff2': 'font/woff2',
        '.mp3': 'audio/mpeg', '.gif': 'image/gif'}
SKIP = ('.txt', '.ogg', '.m4a', '.mp3')  # licences stay in the repo; one audio format is enough
table = {}
for root in ('assets', 'demo'):
    for d, _, fs in os.walk(os.path.join(src, root)):
        for f in fs:
            p = os.path.join(d, f)
            rel = os.path.relpath(p, src).replace(os.sep, '/')
            ext = os.path.splitext(f)[1]
            if ext in SKIP:
                continue
            data = open(p, 'rb').read()
            if rel == 'assets/audio/sounds.json':
                j = json.loads(data)
                mp3 = open(os.path.join(src, 'assets/audio/sounds.mp3'), 'rb').read()
                j['src'] = ['data:audio/mpeg;base64,' + base64.b64encode(mp3).decode()]
                data = json.dumps(j).encode()
            table[rel] = 'data:%s;base64,%s' % (MIME.get(ext, 'application/octet-stream'), base64.b64encode(data).decode())
for f in os.listdir(src):
    if f.endswith('.gif'):
        table[f] = 'data:image/gif;base64,' + base64.b64encode(open(os.path.join(src, f), 'rb').read()).decode()
fav = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(src, 'favicon.png'), 'rb').read()).decode()

shim = r'''<script>
(() => {
  const T = __TABLE__;
  const find = (u) => {
    if (typeof u !== 'string') u = u && (u.url || u.href || String(u));
    if (!u || u.startsWith('data:') || u.startsWith('blob:')) return null;
    const m = u.split('#')[0].split('?')[0].match(/(?:^|\/)((?:assets|demo)\/.+)$/);
    if (m && T[m[1]]) return T[m[1]];
    const base = u.split('#')[0].split('?')[0].split('/').pop();
    return T[base] || null;
  };
  window.__packed = find;
  const realFetch = window.fetch.bind(window);
  // answered from memory, never through the network stack: strict hosts refuse even data: fetches
  window.fetch = (input, init) => {
    const d = find(input);
    if (!d) return realFetch(input, init);
    const comma = d.indexOf(','), mime = d.slice(5, d.indexOf(';')), raw = atob(d.slice(comma + 1));
    const bytes = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
    return Promise.resolve(new Response(new Blob([bytes], { type: mime }), { status: 200, headers: { 'Content-Type': mime } }));
  };
  const open = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function (method, url, ...rest) { return open.call(this, method, find(url) || url, ...rest); };
  const RealFontFace = window.FontFace;
  window.FontFace = function (family, source, descriptors) {
    if (typeof source === 'string') source = source.replace(/url\((['"]?)([^'")]+)\1\)/g, (all, q, u) => (find(u) ? 'url(' + find(u) + ')' : all));
    return new RealFontFace(family, source, descriptors);
  };
  window.FontFace.prototype = RealFontFace.prototype;
  for (const C of [HTMLImageElement, HTMLMediaElement, HTMLSourceElement]) {
    const d = Object.getOwnPropertyDescriptor(C.prototype, 'src');
    Object.defineProperty(C.prototype, 'src', { ...d, set(v) { d.set.call(this, find(v) || v); } });
  }
  const setAttribute = Element.prototype.setAttribute;
  Element.prototype.setAttribute = function (name, value) {
    return setAttribute.call(this, name, name === 'src' ? find(value) || value : value);
  };
})();
</script>'''.replace('__TABLE__', json.dumps(table))

html = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
html = re.sub(r'<link rel="icon" href="[^"]*" />', lambda m: '<link rel="icon" href="%s" />' % fav, html, count=1)
html = re.sub(r'<title>.*?</title>', '<title>Crown of Cinders preview</title>\n<meta name="claude:search" content="Playable preview of Crown of Cinders, a 6x5 tumbling ways slot game with ember multipliers and free spins. Press the round spin button to play rounds with play money; bonus rounds can be bought from the Buy Bonus button. Dark castle and fire artwork with a gold frame.">', html, count=1, flags=re.S)
html = html.replace('<head>', '<head>\n' + shim, 1)
open(out, 'w', encoding='utf-8').write(html)
print(out, round(len(html) / 1e6, 1), 'MB', len(table), 'files embedded')
