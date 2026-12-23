# ModulaFluor firmware - calibration maths, independent of display and sensor.
# Model: y = a + b * c, fitted by least squares over the blank (c = 0) and all
# standards. With one standard this is exactly the two-point line of OF7.
# Absorbance profiles use y = -log10(I / I_blank), so the blank is A = 0.
import math

_LN10 = math.log(10.0)


def transform(signal, blank, mode):
    if signal is None:
        return None
    if mode == "absorbance":
        if blank is None or blank <= 0 or signal <= 0:
            return None
        return -math.log(signal / blank) / _LN10
    return signal


def points(record, mode):
    blank = record.get("blank")
    if blank is None:
        return []
    pts = [(0.0, transform(blank, blank, mode))]
    for conc, signal in record.get("points", []):
        y = transform(signal, blank, mode)
        if y is not None:
            pts.append((float(conc), y))
    return pts


def fit(record, mode):
    """Return dict(a, b, r2, n, cmax) or None if the calibration is not usable."""
    pts = points(record, mode)
    n = len(pts)
    if n < 2:
        return None
    mean_c = sum(p[0] for p in pts) / n
    mean_y = sum(p[1] for p in pts) / n
    sxx = sum((p[0] - mean_c) ** 2 for p in pts)
    if sxx <= 0:
        return None
    sxy = sum((p[0] - mean_c) * (p[1] - mean_y) for p in pts)
    b = sxy / sxx
    if b <= 0:
        return None
    a = mean_y - b * mean_c
    syy = sum((p[1] - mean_y) ** 2 for p in pts)
    r2 = (sxy * sxy / (sxx * syy)) if syy > 0 else None
    return {"a": a, "b": b, "r2": r2, "n": n, "cmax": max(p[0] for p in pts)}


def concentration(y, model):
    if y is None or model is None:
        return None
    return (y - model["a"]) / model["b"]


def add_point(record, conc, signal):
    # Replace a previous point at the same concentration.
    pts = [p for p in record.get("points", []) if abs(p[0] - conc) > 1e-9]
    pts.append([conc, signal])
    pts.sort()
    record["points"] = pts


def enrichment_factor(enrich):
    """Return (V_extract / V_sample / recovery) or None if no SPE is used."""
    if not enrich:
        return None
    sample = float(enrich.get("sample_ml", 0.0))
    extract = float(enrich.get("extract_ml", 0.0))
    recovery = float(enrich.get("recovery_pct", 100.0)) / 100.0
    if sample <= 0 or extract <= 0 or recovery <= 0:
        return None
    return extract / sample / recovery
