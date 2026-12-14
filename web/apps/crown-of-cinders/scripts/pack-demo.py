#!/usr/bin/env python3
"""Packs the play-money preview (pnpm build:demo) into ONE html file.

Usage: pack-demo.py <build dir> <out.html>
Every runtime asset (images, fonts, audio, sampled rounds) is embedded as a data: URI and the
page's own requests for them are answered from memory, so the file runs from anywhere, including
sandboxed viewers that block a page from fetching its own files."""
import base64, json, mimetypes, os, re, sys

src, out = sys.argv[1], sys.argv[2]
# An out path ending in / makes a folder: index.html plus pack-N.js files holding the assets, for hosts
# with a size limit per file.
SPLIT = out.endswith('/')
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
            if rel.startswith('assets/audio/') and ext == '.json':
                j = json.loads(data)
                if isinstance(j, dict) and 'src' in j:
                    base = os.path.splitext(p)[0]
                    for aext, amime in (('.mp3', 'audio/mpeg'), ('.m4a', 'audio/mp4')):
                        if os.path.exists(base + aext):
                            snd = open(base + aext, 'rb').read()
                            j['src'] = ['data:%s;base64,%s' % (amime, base64.b64encode(snd).decode())]
                            break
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


  // Some hosts make the frame far larger than what is on screen. Lay the game out to the part of the
  // frame that is actually visible (and never larger than the screen), not to the frame's full size.
  const dw = Object.getOwnPropertyDescriptor(window, 'innerWidth'), dh = Object.getOwnPropertyDescriptor(window, 'innerHeight');
  const realW = () => (dw && dw.get ? dw.get.call(window) : document.documentElement.clientWidth);
  const realH = () => (dh && dh.get ? dh.get.call(window) : document.documentElement.clientHeight);
  const vis = { w: Infinity, h: Infinity };
  const capW = () => Math.max(1, Math.round(Math.min(realW(), vis.w, screen.width || Infinity)));
  const capH = () => Math.max(1, Math.round(Math.min(realH(), vis.h, screen.height || Infinity)));
  try {
    Object.defineProperty(window, 'innerWidth', { configurable: true, get: capW });
    Object.defineProperty(window, 'innerHeight', { configurable: true, get: capH });
  } catch (e) {}
  window.__stage = { realW, realH, vis };
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      const r = entries[entries.length - 1].intersectionRect;
      if (r.width > 50 && r.height > 50 && (Math.abs(r.width - vis.w) > 1 || Math.abs(r.height - vis.h) > 1)) {
        vis.w = r.width; vis.h = r.height;
        dispatchEvent(new Event('resize'));
      }
    });
    const watch = () => { io.disconnect(); io.observe(document.documentElement); };
    addEventListener('DOMContentLoaded', watch);
    setInterval(watch, 700);
  }
  // if something fails, print what the page sees and the error on screen (nothing is shown otherwise)
  const errs = [];
  const note = (e) => { errs.push(String(e && (e.stack || e.message || e.reason || e)).slice(0, 300)); paint(); };
  addEventListener('error', (e) => note(e.error || e.message));
  addEventListener('unhandledrejection', (e) => note(e.reason));
  const cerr = console.error.bind(console);
  console.error = (...a) => { note(a.map((x) => (x && (x.stack || x.message)) || String(x)).join(' ')); cerr(...a); };
  let gl = 'unknown';
  try { const c = document.createElement('canvas'); gl = c.getContext('webgl2') ? 'webgl2' : c.getContext('webgl') ? 'webgl1' : 'NO WEBGL'; } catch (e) { gl = 'webgl threw'; }
  let box;
  const paint = () => {
    if (!document.body || !errs.length) return;
    if (!box) {
      box = document.createElement('pre');
      box.style.cssText = 'position:fixed;left:6px;top:6px;z-index:99999;margin:0;padding:4px 6px;max-width:92vw;max-height:60vh;overflow:auto;white-space:pre-wrap;font:11px/1.35 monospace;color:#fff;background:rgba(0,0,0,.72);border-radius:4px;pointer-events:none';
      document.body.appendChild(box);
    }
    const cv = document.querySelector('canvas');
    box.textContent = 'preview __BUILD__ | frame ' + realW() + 'x' + realH() + ' | visible ' + Math.round(vis.w) + 'x' + Math.round(vis.h) + ' | stage ' + innerWidth + 'x' + innerHeight + ' @' + devicePixelRatio + ' | screen ' + screen.width + 'x' + screen.height +
      ' | doc ' + document.documentElement.scrollHeight + ' | ' + gl + ' | canvas ' + (cv ? cv.width + 'x' + cv.height : 'none') +
      (errs.length ? '\\nERRORS (' + errs.length + '):\\n' + errs.slice(0, 6).join('\\n') : ' | no errors');
  };
  setInterval(paint, 1000);
  const setAttribute = Element.prototype.setAttribute;
  Element.prototype.setAttribute = function (name, value) {
    return setAttribute.call(this, name, name === 'src' ? find(value) || value : value);
  };
})();
</script>'''.replace('__TABLE__', 'window.__T' if SPLIT else json.dumps(table)).replace('__BUILD__', __import__('time').strftime('%H:%M:%S UTC', __import__('time').gmtime()))

html = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
html = re.sub(r'<link rel="icon" href="[^"]*" />', lambda m: '<link rel="icon" href="%s" />' % fav, html, count=1)
name = re.search(r'<title>(.*?)</title>', html, re.S).group(1).strip()
about = 'Playable preview of Crown of Cinders, a 6x5 tumbling ways slot game with ember multipliers and free spins. Press the round spin button to play rounds with play money; bonus rounds can be bought from the Buy Bonus button. Dark castle and fire artwork with a gold frame.' if name == 'Crown of Cinders' else 'Playable preview of ' + name + ', a 6x5 tumbling ways slot game with cell multipliers and free spins. Press the round spin button to play rounds with play money; bonus rounds can be bought from the Buy Bonus button.'
html = re.sub(r'<title>.*?</title>', lambda m: '<title>%s preview</title>\n<meta name="claude:search" content="%s">' % (name, about), html, count=1, flags=re.S)
if SPLIT:
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.startswith('pack-'):
            os.remove(os.path.join(out, f))
    packs, cur, size = [], {}, 0
    for k, v in table.items():
        if cur and size + len(v) > 9e6:
            packs.append(cur); cur, size = {}, 0
        cur[k] = v; size += len(v)
    packs.append(cur)
    tags = ''
    for i, part in enumerate(packs):
        open(os.path.join(out, 'pack-%d.js' % i), 'w').write('Object.assign((window.__T = window.__T || {}), %s);' % json.dumps(part))
        tags += '<script src="pack-%d.js"></script>\n' % i
    shim = tags + shim
    out = os.path.join(out, 'index.html')
html = html.replace('<head>', '<head>\n' + shim, 1)
open(out, 'w', encoding='utf-8').write(html)
print(out, round(len(html) / 1e6, 1), 'MB', len(table), 'files embedded')
