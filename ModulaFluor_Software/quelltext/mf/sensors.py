# ModulaFluor firmware - one interface for AS7331 (UV), TSL2591 and AS7343 (VIS/NIR).
# MF1.1: automatic port search behind the PCA9546 multiplexer (universal holder).
# Drivers are imported only when an application needs them, to save RAM.
import gc
import sys
import time
import board

MUX_ADDRESS = 0x70
DUAL_ADDRESS = 0x41   # dual LED board (PCA9536): LED 1 = output 0, LED 2 = output 1
# Board code from solder bridges ID1 (P2) and ID2 (P3), closed = 0.
BOARDS = ("527/660", "430/590", "430/575", "?")   # "?" = no bridge set
DRIVERS = {"TSL2591": "adafruit_tsl2591", "AS7343": "adafruit_as7343", "AS7331": "as7331"}
ADDRESSES = {"TSL2591": 0x29, "AS7343": 0x39, "AS7331": 0x74}

_i2c = None
_cache = {}
_mux_present = None   # MF1.1: None = not checked yet, True/False after the first check
_ports = {}           # MF1.1: sensor type -> multiplexer port found by locate() (None = main bus)


class SensorError(Exception):
    def __init__(self, reason, overflow=False):
        super().__init__(reason)
        self.reason = reason
        self.overflow = overflow


def i2c():
    global _i2c
    if _i2c is None:
        _i2c = board.I2C()
    return _i2c


def _locked(action):
    bus = i2c()
    while not bus.try_lock():
        time.sleep(0.001)
    try:
        return action(bus)
    finally:
        bus.unlock()


def mux_present():
    """MF1.1: True if a PCA9546 answers at 0x70. Closing all ports is the probe."""
    global _mux_present
    if _mux_present is None:
        try:
            _locked(lambda bus: bus.writeto(MUX_ADDRESS, b"\x00"))
            _mux_present = True
        except OSError:
            _mux_present = False
    return _mux_present


def select_mux(channel):
    # PCA9546: route the bus to one module port before each access.
    # None means main bus: with a multiplexer present all ports are closed,
    # so no device behind it can answer at the same address.
    if channel is None:
        if not mux_present():
            return
        mask = 0
    else:
        mask = 1 << int(channel)
    try:
        _locked(lambda bus: bus.writeto(MUX_ADDRESS, bytes([mask])))
    except OSError as error:
        forget()
        raise SensorError("MUX_IO") from error


def locate(kind):
    """MF1.1: find the port of a sensor automatically (universal holder).
    Main bus first, then multiplexer ports 0-3. Result is cached until forget()."""
    if kind in _ports:
        return _ports[kind]
    address = ADDRESSES.get(kind)
    port = None
    if mux_present() and address is not None:
        select_mux(None)
        if address not in _locked(lambda bus: bus.scan()):
            for channel in range(4):
                select_mux(channel)
                if address in _locked(lambda bus: bus.scan()):
                    port = channel
                    break
    _ports[kind] = port
    print("locate", kind, "-> port", port)
    return port


def forget():
    """MF1.1: drop cached ports, e.g. after a carrier was moved to another side."""
    global _mux_present
    _mux_present = None
    _ports.clear()


def route(device):
    """Select the bus for one sensor: fixed port from the profile, or 'auto'."""
    if device.mux is None or device.mux == "auto":
        select_mux(locate(device.name))
    else:
        select_mux(device.mux)


def dual_led(number):
    """Switch on LED 1 or 2 of the dual LED board, 0 = both off. The other LED is
    always switched off first. Returns the board code 0-3 (index of BOARDS) or None
    if no board answers. The outputs keep their state when the multiplexer port is closed again."""
    for port in (None, 0, 1, 2, 3) if mux_present() else (None,):
        select_mux(port)
        try:
            for data in (b"\x01\x00", b"\x03\xfc", bytes((1, number))):
                _locked(lambda bus: bus.writeto(DUAL_ADDRESS, data))
            pins = bytearray(1)
            _locked(lambda bus: bus.writeto_then_readfrom(DUAL_ADDRESS, b"\x00", pins))
            return (pins[0] >> 2) & 3
        except OSError:
            pass
    return None


def scan(mux=None):
    select_mux(mux)
    return _locked(lambda bus: bus.scan())


def normalize(raw, gain, ms):
    # Counts referred to gain 1x and 100 ms, so small setting changes stay comparable.
    return raw * 100.0 / (gain * ms)


class AS7331Sensor:
    name = "AS7331"
    channels = ("UVA", "UVB", "UVC")
    gains = (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048)
    times = (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192, 16384)
    unit = "uW/cm2"
    has_temperature = True

    def __init__(self, mux):
        import as7331
        self.mod = as7331
        self.mux = mux
        self.dev = None
        self.gain = 2048
        self.ms = 64
        self.reinit = False
        self.last_status = None
        self.divider = None

    def configure(self, gain, ms, divider=None):
        if gain != self.gain or ms != self.ms or divider != self.divider:
            self.gain = gain
            self.ms = ms
            self.divider = divider
            self.dev = None

    def divider_setting(self):
        """Return None (off) or DIV 0-7. 'auto' keeps the 16-bit output at the
        64 ms scale: factor 2^(1+DIV) = ms/64, as the datasheet suggests for
        conversion times above 64 ms."""
        if self.divider is None:
            return None
        if self.divider == "auto":
            if self.ms <= 64:
                return None
            div = 0
            while (1 << (div + 1)) < self.ms // 64 and div < 7:
                div += 1
            return div
        return max(0, min(7, int(self.divider)))

    def _gain_const(self):
        return getattr(self.mod, "GAIN_{}X".format(self.gain))

    def _time_const(self):
        return getattr(self.mod, "INTEGRATION_TIME_{}MS".format(self.ms))

    def _init(self):
        m = self.mod
        try:
            dev = m.AS7331(i2c())
        except ValueError as error:
            raise OSError("AS7331 probe failed") from error
        dev.gain = self._gain_const()
        dev.integration_time = self._time_const()
        div = self.divider_setting()
        dev.divider = 0 if div is None else div
        dev.divider_enabled = div is not None
        if (dev.gain != self._gain_const() or dev.integration_time != self._time_const()
                or dev.divider_enabled != (div is not None)
                or dev.measurement_mode != m.MEASUREMENT_MODE_COMMAND
                or not dev.measurement_state_configured):
            raise OSError("AS7331 settings readback mismatch")
        return dev

    def read(self, channel):
        # Same robust sequence as PAK-FluoroQuant OF7: at most one re-init,
        # and an overflow is never retried as if it were an I2C problem.
        m = self.mod
        self.reinit = False
        route(self)
        for attempt in range(2):
            try:
                if self.dev is None or not self.dev.measurement_state_configured:
                    self.dev = None
                    self.dev = self._init()
                    self.reinit = True
                result = self.dev.measurement
                if not self.dev.measurement_state_configured:
                    raise m.AS7331MeasurementError("NO_NEW_DATA", None, None)
                self.last_status = self.dev.last_status
                index = self.channels.index(channel)
                warnings = list(self.dev.last_warnings)
                if self.reinit:
                    warnings.append("SENSOR_REINIT")
                return {"signal": float(result[index]), "raw": result[4 + index],
                        "temp": result[3], "warnings": warnings}
            except OSError as error:
                self.dev = None
                print("AS7331 I2C error:", error)
                if attempt:
                    raise SensorError("SENSOR_IO") from error
            except m.AS7331MeasurementError as error:
                if error.reason != "NO_NEW_DATA" or attempt:
                    raise SensorError(error.reason, isinstance(error, m.AS7331Overflow)) from error
                self.dev = None
            time.sleep(0.10)


class TSL2591Sensor:
    name = "TSL2591"
    channels = ("FULL", "IR", "VIS")
    gains = (1, 25, 428, 9876)
    times = (100, 200, 300, 400, 500, 600)
    unit = "cnt"
    has_temperature = False

    def __init__(self, mux):
        import adafruit_tsl2591
        self.mod = adafruit_tsl2591
        self.mux = mux
        self.dev = None
        self.gain = 428
        self.ms = 100
        self.reinit = False

    def configure(self, gain, ms, divider=None):
        if gain != self.gain or ms != self.ms:
            self.gain = gain
            self.ms = ms
            self.dev = None

    def _init(self):
        m = self.mod
        dev = m.TSL2591(i2c())
        dev.gain = {1: m.GAIN_LOW, 25: m.GAIN_MED, 428: m.GAIN_HIGH, 9876: m.GAIN_MAX}[self.gain]
        dev.integration_time = getattr(m, "INTEGRATIONTIME_{}MS".format(self.ms))
        return dev

    def read(self, channel):
        self.reinit = False
        route(self)
        try:
            if self.dev is None:
                self.dev = self._init()
                self.reinit = True
            # Wait two cycles so a complete integration started after the press.
            time.sleep((2 * self.ms + 40) / 1000.0)
            full, infrared = self.dev.raw_luminosity
        except (OSError, ValueError, RuntimeError) as error:
            self.dev = None
            raise SensorError("SENSOR_IO") from error
        limit = 36863 if self.ms == 100 else 65535
        raw = {"FULL": full, "IR": infrared, "VIS": full - infrared}[channel]
        warnings = []
        if full >= limit or infrared >= limit:
            warnings.append("SAT")
        if self.reinit:
            warnings.append("SENSOR_REINIT")
        return {"signal": normalize(raw, self.gain, self.ms), "raw": raw,
                "temp": None, "warnings": warnings}


class AS7343Sensor:
    name = "AS7343"
    # Channel position in the 18-channel auto-SMUX read (Adafruit driver order).
    index = {"FZ": 0, "FY": 1, "FXL": 2, "NIR": 3, "VIS": 4, "F2": 6, "F3": 7,
             "F4": 8, "F6": 9, "F1": 12, "F7": 13, "F8": 14, "F5": 15}
    channels = ("F1", "F2", "FZ", "F3", "F4", "F5", "FY", "FXL", "F6", "F7",
                "F8", "NIR", "VIS")
    gains = (0.5, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048)
    times = (10, 20, 50, 100, 200, 400, 800)
    unit = "cnt"
    has_temperature = False
    ATIME = 29

    def __init__(self, mux):
        import adafruit_as7343
        self.mod = adafruit_as7343
        self.mux = mux
        self.dev = None
        self.gain = 256
        self.ms = 50
        self.reinit = False

    def configure(self, gain, ms, divider=None):
        if gain != self.gain or ms != self.ms:
            self.gain = gain
            self.ms = ms
            self.dev = None

    def _astep(self):
        return max(0, min(65534, int(self.ms / ((self.ATIME + 1) * 0.00278) + 0.5) - 1))

    def _init(self):
        m = self.mod
        dev = m.AS7343(i2c())
        dev.gain = self.gains.index(self.gain)
        dev.atime = self.ATIME
        dev.astep = self._astep()
        dev.smux_mode = m.SmuxMode.CH18
        dev.read_timeout = int(3 * self.ms + 1000)
        return dev

    def read(self, channel):
        self.reinit = False
        route(self)
        try:
            if self.dev is None:
                self.dev = self._init()
                self.reinit = True
            values = self.dev.all_channels
        except (OSError, ValueError, RuntimeError) as error:
            self.dev = None
            raise SensorError("SENSOR_IO") from error
        except Exception as error:
            # The driver raises TimeoutError when data is not ready in time.
            self.dev = None
            raise SensorError("TIMEOUT") from error
        raw = values[self.index[channel]]
        warnings = []
        if raw >= min(65535, (self.ATIME + 1) * (self._astep() + 1)):
            warnings.append("SAT")
        if self.reinit:
            warnings.append("SENSOR_REINIT")
        return {"signal": normalize(raw, self.gain, self.ms), "raw": raw,
                "temp": None, "warnings": warnings}


TYPES = {"AS7331": AS7331Sensor, "TSL2591": TSL2591Sensor, "AS7343": AS7343Sensor}


def get(kind, mux=None):
    key = (kind, mux)
    if key not in _cache:
        if kind not in TYPES:
            raise SensorError("UNKNOWN_SENSOR")
        # Keep only one driver in RAM and collect garbage before loading the next.
        _cache.clear()
        for other in DRIVERS:
            if other != kind:
                sys.modules.pop(DRIVERS[other], None)
        gc.collect()
        try:
            _cache[key] = TYPES[kind](mux)
        except ImportError as error:
            raise SensorError("DRIVER_MISSING") from error
        except MemoryError as error:
            sys.modules.pop(DRIVERS[kind], None)
            gc.collect()
            raise SensorError("LOW_MEMORY") from error
        gc.collect()
    return _cache[key]


def nearest(options, value):
    best = options[0]
    for option in options:
        if abs(option - value) < abs(best - value):
            best = option
    return best
