"""Dual-LED-Board (PCA9536, 0x41) mit AS7343 (0x39) oder TSL2591 (0x29) unter CircuitPython.

Fuer pH und Alkalinitaet mit der 430-nm-LED den AS7343 verwenden: Der TSL2591 ist unter
440 nm fast unempfindlich und misst dort vor allem den langwelligen Auslaeufer der LED.

Kopieren nach CIRCUITPY/, dazu adafruit_as7343 (oder adafruit_tsl2591), adafruit_register
und adafruit_bus_device in lib/. Beispiel:
    import board, adafruit_as7343, dual_led
    i2c = board.I2C()                       # am PyBadge: STEMMA-Buchse
    s = dual_led.SensorAS7343(adafruit_as7343.AS7343(i2c), ("FZ", "FY"))  # LED1, LED2
    m = dual_led.Photometer(dual_led.DualLED(i2c), s)
    m.blind()                               # Probe OHNE Indikator
    a1, a2 = m.absorbanz()                  # Probe MIT Indikator, gleiche Kuevette
"""
import math
import time


class DualLED:
    """Schaltet LED1 (P0) und LED2 (P1); nie beide gleichzeitig."""

    def __init__(self, i2c, adresse=0x41):
        self.i2c, self.adresse = i2c, adresse
        self._schreibe(0x01, 0x00)     # erst Ausgangswerte auf 0 ...
        self._schreibe(0x03, 0x00)     # ... dann alle Pins als Ausgang

    def _schreibe(self, register, wert):
        while not self.i2c.try_lock():
            pass
        try:
            self.i2c.writeto(self.adresse, bytes((register, wert)))
        finally:
            self.i2c.unlock()

    def an(self, nummer):
        if nummer not in (1, 2):
            raise ValueError("LED 1 oder 2")
        self._schreibe(0x01, 0x00)
        self._schreibe(0x01, 1 << (nummer - 1))

    def aus(self):
        self._schreibe(0x01, 0x00)


class SensorAS7343:
    """kanaele: Kanal fuer LED1 und LED2. 430 nm: FZ (oder F2); 527: F4; 575: FY; 590: FXL.
    FZ, FY, FXL und NIR kommen in einem Durchgang, alle anderen brauchen drei (18 Kanaele)."""
    POS = {"FZ": 0, "FY": 1, "FXL": 2, "NIR": 3, "F2": 6, "F3": 7, "F4": 8, "F6": 9,
           "F1": 12, "F7": 13, "F8": 14, "F5": 15}
    STUFEN = tuple(range(12, -1, -1))              # 2048x ... 0,5x

    def __init__(self, sensor, kanaele=("FZ", "FY")):
        self.s, self.pos = sensor, [self.POS[k] for k in kanaele]
        sensor.atime, sensor.astep = 29, 1199      # 100 ms
        self.grenze = min(65535, 30 * 1200)        # hoechster Zaehlwert = 36000
        sensor.smux_mode = 0 if max(self.pos) < 4 else 3
        self.warten = 0                            # all_channels misst auf Anforderung

    def stelle(self, stufe):
        self.s.gain = stufe

    def lies(self, k):
        return self.s.all_channels[self.pos[k - 1]]


class SensorTSL2591:
    """Fuer LEDs ab etwa 500 nm."""
    STUFEN = (0x30, 0x20, 0x10, 0x00)              # MAX, HIGH, MED, LOW
    warten, grenze = 0.12, 36000                   # Standard 100 ms begrenzt auf 36863

    def __init__(self, sensor):
        self.s = sensor

    def stelle(self, stufe):
        self.s.gain = stufe
        time.sleep(0.25)

    def lies(self, k):
        return self.s.raw_luminosity[0]


class Photometer:
    def __init__(self, leds, sensor, pause=0.35, n=5):
        self.leds, self.sensor, self.pause, self.n = leds, sensor, pause, n
        self.i0 = None
        self.gain = [None, None]       # Verstaerkung je LED, setzt blind() automatisch

    def _lese(self, k):
        time.sleep(self.pause)
        s = 0
        for _ in range(self.n):
            w = self.sensor.lies(k)
            if w >= self.sensor.grenze:
                raise RuntimeError("Sensor gesaettigt: Verstaerkung verringern")
            s += w
            time.sleep(self.sensor.warten)
        return s / self.n

    def _waehle_gain(self, k):
        """Hoechste Verstaerkung, bei der LED k den Sensor hoechstens zu 80 % aussteuert."""
        self.leds.an(k)
        for g in self.sensor.STUFEN:
            self.sensor.stelle(g)
            time.sleep(self.pause)
            if self.sensor.lies(k) < 0.8 * self.sensor.grenze:
                return g
        raise RuntimeError("LED zu hell auch bei kleinster Verstaerkung: Blende einsetzen")

    def intensitaeten(self):
        """LED1-LED2-LED2-LED1, je mit eigener Verstaerkung und eigenem Dunkelwert."""
        summe = [0, 0]
        try:
            for k in (1, 2, 2, 1):
                self.leds.aus()
                self.sensor.stelle(self.gain[k - 1])
                dunkel = self._lese(k)
                self.leds.an(k)
                summe[k - 1] += (self._lese(k) - dunkel) / 2
        finally:
            self.leds.aus()
        if min(summe) <= 0:
            raise RuntimeError("Kein Licht am Sensor: LED, Polung und Kuevette pruefen")
        return summe

    def blind(self):
        """Blindwert; legt die Verstaerkung fest, die auch fuer die Probe gilt."""
        try:
            self.gain = [self._waehle_gain(1), self._waehle_gain(2)]
        finally:
            self.leds.aus()
        self.i0 = self.intensitaeten()
        return self.i0

    def absorbanz(self):
        if self.i0 is None:
            raise RuntimeError("Zuerst blind() aufrufen")
        return [math.log(a / b) / math.log(10) for a, b in zip(self.i0, self.intensitaeten())]


def ph_zwei_wellenlaengen(a1, a2, unten, oben, ph50, s):
    """a1 bei 430 nm, a2 bei 575 nm (oder 590 nm); Parameter aus eigener 4PL-Kalibrierung
    von F = A2 / (A1 + A2). Kompensiert die Indikatormenge."""
    f = a2 / (a1 + a2)
    q = (f - unten) / (oben - f)
    if q <= 0:
        raise ValueError("Ausserhalb der Kalibrierung")
    return ph50 + math.log(q) / math.log(10) / s


def ph_mcp(r_n, salz, temp):
    """m-Kresolpurpur, Gesamtskala. r_n = a * (A575/A430) + b mit a, b aus eigener Kalibrierung.
    Liu u. a. 2011 / Yang u. a. 2014, Gl. 4-7; 5-35 Grad C, S 20-40. Probe: r_n=1, 35, 25 -> 7,671."""
    t = temp + 273.15
    e1 = -0.007762 + 4.5174e-5 * t
    e32 = -0.020813 + 2.60262e-4 * t + 1.0436e-4 * (salz - 35)
    a = -246.64209 + 0.315971 * salz + 2.8855e-4 * salz * salz
    b = 7229.23864 - 7.098137 * salz - 0.057034 * salz * salz
    c = 44.493382 - 0.052711 * salz
    return (a + b / t + c * math.log(t) - 0.0781344 * t
            + math.log((r_n - e1) / (1 - r_n * e32)) / math.log(10))


def ph_bpb(r, salz=35.0, temp=25.0, pk=3.513, e1=0.00533, e2=2.232, e3=0.0319):
    """Bromphenolblau, R = A590/A436 (Nand und Ellwood 2018, Gl. 11, 16, 17; 10-35 Grad C).
    pk und e-Werte durch eigene Werte des Geraets ersetzen (Saeurereihe)."""
    r25 = r * (1 + 0.006774 * (25 - temp))
    return pk + 0.00174 * (35 - salz) + math.log((r25 - e1) / (e2 - r25 * e3)) / math.log(10)


def alkalinitaet(m_probe, m_saeure, c_saeure, pht_ende, salz=35.0, temp=25.0):
    """Ein-Punkt-Titration, Ergebnis in umol/kg. Massen in g, c_saeure in mol je kg Saeure.
    pht_ende: Gesamtskala, gemessen NACH dem Austreiben des CO2. Massenbilanz mit HSO4- und HF
    (Dickson u. a. 2003; KS Dickson 1990, KF Perez und Fraga 1987). salz=0: ohne Sulfat und Fluorid."""
    h = 10 ** (-pht_ende)
    d = (m_probe + m_saeure) / m_probe
    if salz <= 0:
        return 1e6 * (c_saeure * m_saeure / m_probe - d * h)
    t = temp + 273.15
    i = 19.924 * salz / (1000 - 1.005 * salz)
    w = math.sqrt(i)
    ln = math.log(t)
    ks = math.exp(-4276.1 / t + 141.328 - 23.093 * ln + (-13856 / t + 324.57 - 47.986 * ln) * w
                  + (35474 / t - 771.54 + 114.723 * ln) * i - 2698 / t * i * w + 1776 / t * i * i
                  + math.log(1 - 0.001005 * salz))
    kf = math.exp(874 / t - 9.68 + 0.111 * math.sqrt(salz))
    st, ft = 0.02824 * salz / 35, 7e-5 * salz / 35
    z = 1 + st / ks
    return 1e6 * (c_saeure * m_saeure / m_probe - st / (1 + ks * z / h) - ft / (1 + kf / h) - d * h / z)
