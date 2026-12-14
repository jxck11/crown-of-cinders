"""Spectrogram sheets for review. usage: python spec.py out.png file.wav [file.wav ...] [--cols N] [--fmax Hz] [--bar SEC]"""
import sys, numpy as np, soundfile as sf, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import signal


def sheet(out, files, cols=1, fmax=16000, bar=None, h=2.2, w=14, titles=None):
    rows = int(np.ceil(len(files) / cols))
    fig, ax = plt.subplots(rows, cols, figsize=(w, h * rows), squeeze=False)
    for i, a in enumerate(ax.flat):
        if i >= len(files):
            a.axis('off'); continue
        x, sr = sf.read(files[i], always_2d=True); m = x.mean(1)
        nper = 2048 if len(m) > sr * 2 else 512
        f, t, S = signal.spectrogram(m, sr, nperseg=nper, noverlap=nper * 3 // 4, window='hann')
        D = 10 * np.log10(S + 1e-12); k = f <= fmax
        a.pcolormesh(t, f[k], D[k], vmin=D.max() - 80, vmax=D.max(), cmap='magma', shading='auto', rasterized=True)
        a.set_yscale('symlog', linthresh=1000, linscale=0.6); a.set_ylim(40, fmax)
        a.set_yticks([100, 300, 1000, 2000, 5000, 10000]); a.set_yticklabels(['100', '300', '1k', '2k', '5k', '10k'], fontsize=6)
        a.tick_params(axis='x', labelsize=6)
        a.set_title((titles[i] if titles else os.path.basename(files[i])[:-4]) + f'  {len(m)/sr:.2f}s', fontsize=7, pad=2)
        a.axhline(300, color='c', lw=0.4, alpha=0.6)
        if bar and len(m) / sr > bar * 2:
            for b in np.arange(0, len(m) / sr, bar):
                a.axvline(b, color='w', lw=0.3, alpha=0.35)
    plt.tight_layout(pad=0.4); fig.savefig(out, dpi=110); plt.close(fig)


if __name__ == '__main__':
    a = sys.argv[1:]; kw = {}
    for flag, key, typ in (('--cols', 'cols', int), ('--fmax', 'fmax', float), ('--bar', 'bar', float)):
        if flag in a:
            i = a.index(flag); kw[key] = typ(a[i + 1]); del a[i:i + 2]
    sheet(a[0], a[1:], **kw)
