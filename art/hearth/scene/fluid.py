"""Small 2D stable-fluids solver (numpy, FFT projection, vorticity confinement) used to simulate
fire, bursts and smoke for the FX flipbooks. Periodic in x (so strips tile), damped at top/bottom."""
import numpy as np


class Fluid:
    def __init__(self, w, h, seed=0, vort=6.0, damp_edges=True):
        self.w, self.h = w, h
        self.u = np.zeros((h, w), np.float32)      # x velocity (px / step unit)
        self.v = np.zeros((h, w), np.float32)      # y velocity (negative = up)
        self.rng = np.random.default_rng(seed)
        self.Y, self.X = np.mgrid[0:h, 0:w].astype(np.float32)
        kx = np.fft.fftfreq(w)[None, :] * 2 * np.pi
        ky = np.fft.fftfreq(h)[:, None] * 2 * np.pi
        self.kx, self.ky = kx.astype(np.float32), ky.astype(np.float32)
        k2 = kx * kx + ky * ky
        k2[0, 0] = 1
        self.k2 = k2.astype(np.float32)
        self.vort = vort
        y = self.Y / (h - 1)
        self.edge = np.clip(np.minimum(y, 1 - y) / 0.06, 0, 1) if damp_edges else np.ones((h, w), np.float32)
        self.fields = {}

    def sample(self, f, x, y):
        w, h = self.w, self.h
        x = np.mod(x, w)
        y = np.clip(y, 0, h - 1.001)
        x0 = np.floor(x).astype(np.int32); y0 = np.floor(y).astype(np.int32)
        fx = x - x0; fy = y - y0
        x0 = x0 % w
        x1 = (x0 + 1) % w; y1 = np.minimum(y0 + 1, h - 1)
        return (f[y0, x0] * (1 - fx) + f[y0, x1] * fx) * (1 - fy) + (f[y1, x0] * (1 - fx) + f[y1, x1] * fx) * fy

    def advect(self, f, dt):
        # second-order (midpoint) backtrace keeps the curls crisp
        xm = self.X - 0.5 * dt * self.u; ym = self.Y - 0.5 * dt * self.v
        um = self.sample(self.u, xm, ym); vm = self.sample(self.v, xm, ym)
        return self.sample(f, self.X - dt * um, self.Y - dt * vm)

    def project(self, div_src=None):
        uh = np.fft.fft2(self.u); vh = np.fft.fft2(self.v)
        d = 1j * self.kx * uh + 1j * self.ky * vh
        if div_src is not None:
            d = d - np.fft.fft2(div_src)
        ph = d / (-self.k2)
        ph[0, 0] = 0
        self.u = (self.u - np.real(np.fft.ifft2(1j * self.kx * ph))).astype(np.float32)
        self.v = (self.v - np.real(np.fft.ifft2(1j * self.ky * ph))).astype(np.float32)

    def confine(self, dt):
        if not self.vort:
            return
        gx = lambda f: (np.roll(f, -1, 1) - np.roll(f, 1, 1)) * 0.5
        gy = lambda f: (np.roll(f, -1, 0) - np.roll(f, 1, 0)) * 0.5
        wz = gx(self.v) - gy(self.u)
        a = np.abs(wz)
        nx, ny = gx(a), gy(a)
        n = np.sqrt(nx * nx + ny * ny) + 1e-5
        nx /= n; ny /= n
        self.u += dt * self.vort * (ny * wz)
        self.v += dt * self.vort * (-nx * wz)

    def step(self, dt, scalars, div_src=None):
        """scalars: dict name -> field, advected with the flow. returns new dict"""
        self.confine(dt)
        self.u *= self.edge; self.v *= self.edge
        self.project(div_src)
        u2 = self.advect(self.u, dt); v2 = self.advect(self.v, dt)
        out = {k: self.advect(f, dt) for k, f in scalars.items()}
        self.u, self.v = u2, v2
        return out
