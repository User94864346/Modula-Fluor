# Gleichungen aus Kapitel 14 des Handbuchs und Kalibrierung auf dem Geraet
import math


def lg(x):
    return math.log(x) / math.log(10)


def ph_4pl(f, p):
    """p = [unten, oben, pH50, s] aus der Pufferkalibrierung, F = A2 / (A1 + A2)."""
    q = (f - p[0]) / (p[1] - f) if f != p[1] else -1
    if q <= 0:
        raise ValueError
    return p[2] + lg(q) / p[3]


def ph_mcp(rn, s, temp):
    """m-Kresolpurpur, Gesamtskala. Probe: rn=1, S 35, 25 Grad -> 7,671."""
    t = temp + 273.15
    e1 = -0.007762 + 4.5174e-5 * t
    e32 = -0.020813 + 2.60262e-4 * t + 1.0436e-4 * (s - 35)
    p = -246.64209 + 0.315971 * s + 2.8855e-4 * s * s
    q = 7229.23864 - 7.098137 * s - 0.057034 * s * s
    r = 44.493382 - 0.052711 * s
    return p + q / t + r * math.log(t) - 0.0781344 * t + lg((rn - e1) / (1 - rn * e32))


def ph_bpb(r, s, temp, pk):
    """Bromphenolblau. Probe: r=1,965, S 35, 25 Grad, pk 3,513 -> 3,469."""
    r = r * (1 + 0.006774 * (25 - temp))
    return pk + 0.00174 * (35 - s) + lg((r - 0.00533) / (2.232 - 0.0319 * r))


def ph_bcp(r, s, temp, pk):
    """Bromkresolpurpur bei 25 Grad."""
    return pk + 0.00129 * (35 - s) + lg((r - 0.00381) / (2.8729 - 0.05104 * r))


def ta(m0, m, c, ph, s, temp):
    """Alkalinitaet in umol/kg. Probe: 100 g, 5 g, 0,05, pH 3,469, S 35, 25 Grad -> 2138."""
    h = 10 ** (-ph)
    d = (m0 + m) / m0
    if s <= 0:
        return 1e6 * (c * m / m0 - d * h)
    t = temp + 273.15
    i = 19.924 * s / (1000 - 1.005 * s)
    w = math.sqrt(i)
    ln = math.log(t)
    ks = math.exp(-4276.1 / t + 141.328 - 23.093 * ln + (-13856 / t + 324.57 - 47.986 * ln) * w
                  + (35474 / t - 771.54 + 114.723 * ln) * i - 2698 / t * i * w + 1776 / t * i * i
                  + math.log(1 - 0.001005 * s))
    kf = math.exp(874 / t - 9.68 + 0.111 * math.sqrt(s))
    st, ft = 0.02824 * s / 35, 7e-5 * s / 35
    z = 1 + st / ks
    return 1e6 * (c * m / m0 - st / (1 + ks * z / h) - ft / (1 + kf / h) - d * h / z)


def gerade(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    q = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / q if q else 0
    return my - b * mx, b


def fit_4pl(punkte):
    """punkte = [[pH, F], ...], mindestens 4 verschiedene pH-Werte. Gibt (p, groesste pH-Abweichung)."""
    ph = [a for a, _ in punkte]
    f = [b for _, b in punkte]
    if len(set(round(x, 2) for x in ph)) < 4:
        raise ValueError
    pm, dp, sm, ds = (min(ph) + max(ph)) / 2, (max(ph) - min(ph)) / 2 + 0.5, 1.0, 0.5
    best = None
    for _ in range(9):
        for i in range(-6, 7):
            for j in range(-5, 6):
                p5, s = pm + dp * i / 6, sm + ds * j / 5
                if s < 0.3:
                    continue
                g = [1 / (1 + 10 ** (s * (p5 - x))) for x in ph]
                u, b = gerade(g, f)
                if b <= 0 or u < -0.05 or u + b > 1.05:
                    continue
                e = sum((u + b * a - c) ** 2 for a, c in zip(g, f))
                if best is None or e < best[0]:
                    best = (e, u, u + b, p5, s)
        if best is None:
            raise ValueError
        pm, sm, dp, ds = best[3], best[4], dp * 0.45, ds * 0.45
    p = list(best[1:])
    ab = 0
    for x, y in punkte:
        try:
            ab = max(ab, abs(ph_4pl(y, p) - x))
        except ValueError:
            ab = 9
    return p, ab


def fit_pk(reihe, ph_von, pk0):
    """Saeurereihe: pK so waehlen, dass TA nicht von der Saeuremenge abhaengt.
    reihe = [[m0, m, c, R, S, T], ...]; gibt (pK, mittlere TA)."""
    def werte(pk):
        return [ta(q[0], q[1], q[2], ph_von(q[3], q[4], q[5], pk), q[4], q[5]) for q in reihe]
    if len(reihe) < 4:
        raise ValueError
    x = [q[1] / q[0] for q in reihe]
    a, b = pk0 - 0.4, pk0 + 0.4
    sa, sb = gerade(x, werte(a))[1], gerade(x, werte(b))[1]
    if sa * sb > 0:
        raise ValueError
    for _ in range(25):
        c = (a + b) / 2
        sc = gerade(x, werte(c))[1]
        if sa * sc <= 0:
            b = c
        else:
            a, sa = c, sc
    w = werte((a + b) / 2)
    return (a + b) / 2, sum(w) / len(w)
