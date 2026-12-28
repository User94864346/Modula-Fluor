# Dual-LED-Board (PCA9536, 0x41) mit AS7343 (0x39) oder TSL2591 (0x29)
import math
import time

POS = {"FZ": 0, "FY": 1, "FXL": 2, "NIR": 3, "F2": 6, "F3": 7, "F4": 8, "F6": 9,
       "F1": 12, "F7": 13, "F8": 14, "F5": 15}


class Fehler(Exception):
    pass


def _senden(i2c, adresse, daten):
    while not i2c.try_lock():
        time.sleep(0.001)
    try:
        i2c.writeto(adresse, daten)
    finally:
        i2c.unlock()


def suche(i2c):
    """Gefundene Adressen. Ein Multiplexer PCA9546 (0x70) wird auf allen Ports geoeffnet."""
    def scan():
        while not i2c.try_lock():
            time.sleep(0.001)
        try:
            return i2c.scan()
        finally:
            i2c.unlock()
    gefunden = scan()
    if 0x70 in gefunden:
        _senden(i2c, 0x70, bytes((0x0F,)))
        gefunden = scan()
    return gefunden


BOARDS = ("527/660", "430/590", "430/575", "?")   # Kennung: ID1 (P2), ID2 (P3), zu = 0


class LEDs:
    def __init__(self, i2c):
        self.i2c = i2c
        _senden(i2c, 0x41, bytes((1, 0)))      # erst Ausgangswerte auf 0
        _senden(i2c, 0x41, b"\x03\xfc")         # LED-Pins als Ausgang, Kennung als Eingang
        p = bytearray(1)
        while not i2c.try_lock():
            time.sleep(0.001)
        try:
            i2c.writeto_then_readfrom(0x41, b"\x00", p)
        finally:
            i2c.unlock()
        self.board = BOARDS[(p[0] >> 2) & 3]

    def an(self, nummer):
        self.aus()                             # nie beide LEDs gleichzeitig
        _senden(self.i2c, 0x41, bytes((1, nummer)))   # LED 1 = Bit 0, LED 2 = Bit 1

    def aus(self):
        _senden(self.i2c, 0x41, bytes((1, 0)))


class AS7343:
    name = "AS7343"
    stufen = tuple(range(12, -1, -1))          # 2048x ... 0,5x
    warten = 0
    grenze = 36000                             # 30 * 1200 Zaehlschritte, 100 ms

    def __init__(self, i2c, kanaele):
        import adafruit_as7343
        self.s = adafruit_as7343.AS7343(i2c)
        self.pos = [POS[k] for k in kanaele]
        self.s.atime, self.s.astep = 29, 1199
        self.s.smux_mode = 0 if max(self.pos) < 4 else 3

    def stelle(self, stufe):
        self.s.gain = stufe

    def lies(self, k):
        return self.s.all_channels[self.pos[k - 1]]


class TSL2591:
    name = "TSL2591"
    stufen = (0x30, 0x20, 0x10, 0x00)          # MAX, HIGH, MED, LOW
    warten, grenze = 0.12, 36000               # 100 ms

    def __init__(self, i2c, kanaele):
        import adafruit_tsl2591
        self.s = adafruit_tsl2591.TSL2591(i2c)
        self.s.integration_time = 0

    def stelle(self, stufe):
        self.s.gain = stufe
        time.sleep(0.25)

    def lies(self, k):
        return self.s.raw_luminosity[0]        # CH0


class Photometer:
    def __init__(self, i2c, kanaele, tsl_erlaubt=False, board=None, pause=0.35, n=5):
        da = suche(i2c)
        if 0x41 not in da:
            raise Fehler("Dual-LED-Board fehlt")
        self.leds = LEDs(i2c)
        if board and self.leds.board not in (board, "?"):
            raise Fehler("Falsches Board " + self.leds.board)
        if 0x39 in da:
            self.sensor = AS7343(i2c, kanaele)
        elif 0x29 in da and tsl_erlaubt:
            self.sensor = TSL2591(i2c, kanaele)
        else:
            raise Fehler("AS7343 fehlt")
        self.pause, self.n = pause, n
        self.i0 = None
        self.gain = [None, None]
        self.drift = 0

    def _lese(self, k):
        time.sleep(self.pause)
        s = 0
        for _ in range(self.n):
            w = self.sensor.lies(k)
            if w >= self.sensor.grenze:
                raise Fehler("Sensor gesaettigt")
            s += w
            time.sleep(self.sensor.warten)
        return s / self.n

    def _waehle(self, k):
        self.leds.an(k)
        for g in self.sensor.stufen:           # hoechstens 80 % aussteuern
            self.sensor.stelle(g)
            time.sleep(self.pause)
            if self.sensor.lies(k) < 0.8 * self.sensor.grenze:
                return g
        raise Fehler("LED zu hell")

    def intensitaeten(self):
        """LED 1-2-2-1, je mit eigener Verstaerkung und eigenem Dunkelwert."""
        w = [[], []]
        try:
            for k in (1, 2, 2, 1):
                self.leds.aus()
                self.sensor.stelle(self.gain[k - 1])
                dunkel = self._lese(k)
                self.leds.an(k)
                w[k - 1].append(self._lese(k) - dunkel)
        finally:
            self.leds.aus()
        if min(w[0]) <= 0 or min(w[1]) <= 0:
            raise Fehler("Kein Licht am Sensor")
        self.drift = max(abs(a - b) / (a + b) * 2 for a, b in w)
        return [(a + b) / 2 for a, b in w]

    def blind(self):
        self.i0 = None
        try:
            self.gain = [self._waehle(1), self._waehle(2)]
        finally:
            self.leds.aus()
        i0 = self.intensitaeten()
        if min(i0) < 200:
            raise Fehler("Zu wenig Licht")
        self.i0 = i0
        return i0

    def absorbanz(self):
        if self.i0 is None:
            raise Fehler("Zuerst Blindwert")
        return [math.log(a / b) / math.log(10) for a, b in zip(self.i0, self.intensitaeten())]
