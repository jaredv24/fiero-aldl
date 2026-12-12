"""Round dashboard gauges drawn on a Tk canvas.

Each gauge sweeps 240 degrees from its range's low end to its high end, with
the vehicle's normal range shaded green, a needle, and the value in the middle.
The geometry helpers are plain functions so they can be tested without Tk.
"""

import math

SWEEP = 240.0                  # degrees of dial
START = 210.0                  # angle of the low end (0 = 3 o'clock, counterclockwise)


def fraction(value, lo, hi):
    if value is None or hi <= lo:
        return None
    return max(0.0, min(1.0, (value - lo) / (hi - lo)))


def angle(frac):
    """Dial angle in degrees (Tk/maths convention) for a 0..1 fraction."""
    return START - SWEEP * frac


def point(cx, cy, r, deg):
    rad = math.radians(deg)
    return cx + r * math.cos(rad), cy - r * math.sin(rad)


def nice_ticks(lo, hi, n=5):
    """Round tick values covering lo..hi."""
    span = hi - lo
    if span <= 0:
        return [lo]
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    step = next(s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw)
    first = math.ceil(lo / step) * step
    out, v = [], first
    while v <= hi + 1e-9:
        out.append(round(v, 6))
        v += step
    return out


def fmt_tick(v):
    return f"{v:.0f}" if abs(v) >= 10 or v == int(v) else f"{v:g}"


class Gauge:
    """One gauge on its own canvas."""

    def __init__(self, parent, tk, name, units, lo, hi, normal=None, decimals=1,
                 colors=None, size=190):
        c = colors or {}
        self.lo, self.hi, self.decimals, self.size = lo, hi, decimals, size
        self.bg = c.get("bg", "#ffffff")
        self.ink = c.get("ink", "#1d2329")
        self.muted = c.get("muted", "#6b7580")
        self.track = c.get("track", "#d5dbe1")
        self.good = c.get("good", "#2e9e5b")
        self.needle_color = c.get("needle", "#c0392b")
        h = int(size * 1.0)
        self.canvas = tk.Canvas(parent, width=size, height=h, background=self.bg,
                                highlightthickness=0)
        cx, cy, r = size / 2, size * 0.46, size * 0.40
        self.cx, self.cy, self.r = cx, cy, r
        cv = self.canvas
        box = (cx - r, cy - r, cx + r, cy + r)
        cv.create_arc(*box, start=START - SWEEP, extent=SWEEP, style="arc",
                      outline=self.track, width=max(6, size // 22))
        if normal:
            nlo = fraction(normal[0] if normal[0] is not None else lo, lo, hi)
            nhi = fraction(normal[1] if normal[1] is not None else hi, lo, hi)
            if nlo is not None and nhi is not None and nhi > nlo:
                cv.create_arc(*box, start=angle(nhi), extent=SWEEP * (nhi - nlo), style="arc",
                              outline=self.good, width=max(6, size // 22))
        font_small = ("Helvetica", max(8, size // 19))
        for v in nice_ticks(lo, hi):
            a = angle(fraction(v, lo, hi))
            x1, y1 = point(cx, cy, r * 0.80, a)
            x2, y2 = point(cx, cy, r * 0.92, a)
            cv.create_line(x1, y1, x2, y2, fill=self.muted, width=2)
            tx, ty = point(cx, cy, r * 0.64, a)
            cv.create_text(tx, ty, text=fmt_tick(v), fill=self.muted, font=font_small)
        self.needle = cv.create_line(cx, cy, cx, cy - r * 0.8, fill=self.needle_color,
                                     width=max(3, size // 50), capstyle="round")
        cv.create_oval(cx - 5, cy - 5, cx + 5, cy + 5, fill=self.ink, outline="")
        self.value_text = cv.create_text(cx, size * 0.68, text="--", fill=self.ink,
                                         font=("Helvetica", max(14, size // 8), "bold"))
        cv.create_text(cx, size * 0.79, text=units, fill=self.muted, font=font_small)
        cv.create_text(cx, h - size * 0.02, text=name, fill=self.ink, anchor="s",
                       font=("Helvetica", max(9, size // 16), "bold"))
        self.set(None)

    def set(self, value):
        f = fraction(value, self.lo, self.hi)
        if f is None:
            self.canvas.itemconfigure(self.value_text, text="--")
            self.canvas.itemconfigure(self.needle, state="hidden")
            return
        a = angle(f)
        x, y = point(self.cx, self.cy, self.r * 0.82, a)
        self.canvas.coords(self.needle, self.cx, self.cy, x, y)
        self.canvas.itemconfigure(self.needle, state="normal")
        self.canvas.itemconfigure(self.value_text, text=f"{value:.{self.decimals}f}")
