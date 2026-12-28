# SPDX-FileCopyrightText: Copyright (c) 2022 IO Rodeo
# SPDX-FileCopyrightText: Copyright (c) 2026 Vitalii Serbin (Anpassungen)
# SPDX-License-Identifier: MIT
#
# Abgeleitet von iorodeo_as7331 (https://github.com/iorodeo/iorodeo-as7331),
# MIT License, Copyright (c) 2022 IO Rodeo. Siehe THIRD_PARTY.md.
"""AS7331 driver for PAK-FluoroQuant (UVA-focused, divider disabled).

Based on the IO Rodeo CircuitPython driver iorodeo_as7331 (MIT). Public measurement tuple preserved:
(UVA, UVB, UVC, temperature, UVA_raw, UVB_raw, UVC_raw).
Saturated auxiliary channels return None. UVA saturation, ADC overdrive and
conversion-time overflow always raise AS7331Overflow. A shared MRESOF
is accepted only with attributable UVB/UVC saturation and valid UVA.
The original scaling and seven-field app interface are unchanged.
"""
import time
from micropython import const
from adafruit_bus_device.i2c_device import I2CDevice

DEFAULT_I2C_ADDR = const(0x74)
_REG_ADDR_OSR = const(0x00)
_REG_ADDR_AGEN = const(0x02)
_REG_ADDR_CREG1 = const(0x06)
_REG_ADDR_CREG2 = const(0x07)
_REG_ADDR_CREG3 = const(0x08)
_REG_ADDR_BREAK = const(0x09)
_REG_ADDR_EDGES = const(0x0A)
_REG_ADDR_OPTREG = const(0x0B)
_REG_ADDR_STATUS = const(0x00)
_REG_ADDR_TEMP = const(0x01)
_REG_ADDR_MRES1 = const(0x02)
_REG_ADDR_MRES2 = const(0x03)
_REG_ADDR_MRES3 = const(0x04)
_REG_ADDR_OUTCONVL = const(0x05)
_REG_ADDR_OUTCONVH = const(0x06)
_OSR_MASK_DOS = const(0x07)
_OSR_MASK_SW_RES = const(0x08)
_OSR_MASK_PD = const(0x40)
_OSR_MASK_SS = const(0x80)
_CREG1_MASK_INTEGRATION_TIME = const(0x0F)
_CREG1_MASK_GAIN = const(0xF0)
_CREG2_MASK_EN_TM = const(0x40)
_CREG2_MASK_EN_DIV = const(0x08)
_CREG2_MASK_DIV = const(0x07)
_CREG3_MASK_MMODE = const(0xC0)
_CREG3_MASK_SB = const(0x10)
_CREG3_MASK_RDYOD = const(0x08)
_CREG3_MASK_CCLK = const(0x03)
_STATUS_MASK_POWERSTATE = const(0x01)
_STATUS_MASK_STANDBYSTATE = const(0x02)
_STATUS_MASK_NOTREADY = const(0x04)
_STATUS_MASK_NDATA = const(0x08)
_STATUS_MASK_LDATA = const(0x10)
_STATUS_MASK_ADCOF = const(0x20)
_STATUS_MASK_MRESOF = const(0x40)
_STATUS_MASK_OUTCONVOF = const(0x80)
_AGEN_MASK_DEVID = const(0xF0)
_AGEN_MASK_MUT = const(0x0F)
_AGEN_SHIFT_DEVID = const(4)
DEVICE_STATE_CONFIGURATION = const(2)
DEVICE_STATE_MEASUREMENT = const(3)
ALLOWED_DEVICE_STATES = (DEVICE_STATE_CONFIGURATION, DEVICE_STATE_MEASUREMENT)
DEVICE_STATE_TO_STRING = {2: 'configuration', 3: 'measurement'}
DEVICE_STATE_FROM_STRING = {v: k for k, v in DEVICE_STATE_TO_STRING.items()}
INTEGRATION_TIME_1MS = const(0)
INTEGRATION_TIME_2MS = const(1)
INTEGRATION_TIME_4MS = const(2)
INTEGRATION_TIME_8MS = const(3)
INTEGRATION_TIME_16MS = const(4)
INTEGRATION_TIME_32MS = const(5)
INTEGRATION_TIME_64MS = const(6)
INTEGRATION_TIME_128MS = const(7)
INTEGRATION_TIME_256MS = const(8)
INTEGRATION_TIME_512MS = const(9)
INTEGRATION_TIME_1024MS = const(10)
INTEGRATION_TIME_2048MS = const(11)
INTEGRATION_TIME_4096MS = const(12)
INTEGRATION_TIME_8192MS = const(13)
INTEGRATION_TIME_16384MS = const(14)
_INTEGRATION_TIME_MIN_VAL = const(0)
_INTEGRATION_TIME_MAX_VAL = const(14)
GAIN_2048X = const(0)
GAIN_1024X = const(1)
GAIN_512X = const(2)
GAIN_256X = const(3)
GAIN_128X = const(4)
GAIN_64X = const(5)
GAIN_32X = const(6)
GAIN_16X = const(7)
GAIN_8X = const(8)
GAIN_4X = const(9)
GAIN_2X = const(10)
GAIN_1X = const(11)
_GAIN_MIN_VAL = const(0)
_GAIN_MAX_VAL = const(11)
_GAIN_BIT_SHIFT = const(4)
MEASUREMENT_MODE_CONTINUOUS = const(0x00)
MEASUREMENT_MODE_COMMAND = const(0x40)
MEASUREMENT_MODE_SYNC_START = const(0x80)
MEASUREMENT_MODE_SYNC_START_AND_END = const(0xC0)
ALLOWED_MEASUREMENT_MODES = (0x00, 0x40, 0x80, 0xC0)
MEASUREMENT_MODE_TO_STRING = {
    0x00: 'continuous', 0x40: 'command',
    0x80: 'sync_start', 0xC0: 'sync_start_and_end'
}
STRING_TO_MEASUREMENT_MODE = {v: k for k, v in MEASUREMENT_MODE_TO_STRING.items()}
CCLK_FREQ_1024KHZ = const(0)
CCLK_FREQ_2048KHZ = const(1)
CCLK_FREQ_4096KHZ = const(2)
CCLK_FREQ_8192KHZ = const(3)
_CCLK_MIN_VAL = const(0)
_CCLK_MAX_VAL = const(3)
_DIV_MIN_VAL = const(0)
_DIV_MAX_VAL = const(7)
_FSRA = const(348160)
_FSRB = const(387072)
_FSRC = const(169984)


class AS7331MeasurementError(Exception):
    def __init__(self, reason, status, registers):
        super().__init__(reason)
        self.reason = reason
        self.status = status
        self.registers = registers


class AS7331Overflow(AS7331MeasurementError):
    """An overflow or saturation makes this conversion unsuitable for UVA."""


class ConfigurationStateManager:
    """Restore the preceding state, including when contexts are nested."""
    def __init__(self, obj):
        self.obj = obj
        self.previous_state = None

    def __enter__(self):
        self.previous_state = self.obj.device_state
        if self.previous_state != DEVICE_STATE_CONFIGURATION:
            self.obj.device_state = DEVICE_STATE_CONFIGURATION
        return self

    def __exit__(self, exc_type, exc_value, exc_tb):
        if self.previous_state != DEVICE_STATE_CONFIGURATION:
            self.obj.device_state = self.previous_state


class AS7331:
    """AS7331 I2C sensor, UVA-focused overflow handling."""
    def __init__(self, i2c_bus, address=DEFAULT_I2C_ADDR):
        self.i2c_device = I2CDevice(i2c_bus, address)
        self.software_reset()
        time.sleep(0.005)
        # Clear PD/SS and select CONFIG explicitly after reset.
        self.osr = DEVICE_STATE_CONFIGURATION
        time.sleep(0.005)
        self.state_copy = {
            'gain': self.gain,
            'integration_time': self.integration_time,
            'divider': self.divider,
            'divider_enabled': self.divider_enabled,
            'measurement_mode': self.measurement_mode,
            'cclk': self.cclk,
        }
        self.overflow_exception = True  # API compatibility; UVA checks stay active.
        self.last_status = None
        self.last_registers = None
        self.last_warnings = ()
        self.set_default_config()

    def set_default_config(self):
        self.measurement_mode = MEASUREMENT_MODE_COMMAND
        self.integration_time = INTEGRATION_TIME_256MS
        self.gain = GAIN_16X
        self.standby_state = False
        self.power_down_enabled = False
        self.divider = 0
        self.divider_enabled = False
        self.device_state = DEVICE_STATE_MEASUREMENT

    def read_uint16(self, reg):
        obuffer = bytearray([reg])
        ibuffer = bytearray(2)
        with self.i2c_device as i2c:
            i2c.write_then_readinto(obuffer, ibuffer, out_end=1, in_end=2)
        return ibuffer[0], ibuffer[1]

    def write_uint16(self, reg, lo_byte, hi_byte):
        with self.i2c_device as i2c:
            i2c.write(bytearray([reg, lo_byte, hi_byte]))

    def read_uint8(self, reg):
        obuffer = bytearray([reg])
        ibuffer = bytearray(1)
        with self.i2c_device as i2c:
            i2c.write_then_readinto(obuffer, ibuffer, out_end=1, in_end=1)
        return ibuffer[0]

    def write_uint8(self, reg, val):
        with self.i2c_device as i2c:
            i2c.write(bytearray([reg, val]))

    @property
    def osr(self):
        return self.read_uint8(_REG_ADDR_OSR)

    @osr.setter
    def osr(self, val):
        self.write_uint8(_REG_ADDR_OSR, val)

    @property
    def osr_and_status(self):
        return self.read_uint16(_REG_ADDR_STATUS)

    @property
    def status(self):
        return self.read_uint16(_REG_ADDR_STATUS)[1]

    @property
    def status_as_dict(self):
        val = self.status
        return {name: bool(val & mask) for name, mask in (
            ('powerstate', _STATUS_MASK_POWERSTATE),
            ('standbystate', _STATUS_MASK_STANDBYSTATE),
            ('notready', _STATUS_MASK_NOTREADY),
            ('ndata', _STATUS_MASK_NDATA),
            ('ldata', _STATUS_MASK_LDATA),
            ('adcof', _STATUS_MASK_ADCOF),
            ('mresof', _STATUS_MASK_MRESOF),
            ('outconvof', _STATUS_MASK_OUTCONVOF),
        )}

    @property
    def notready(self):
        return bool(self.status & _STATUS_MASK_NOTREADY)

    @property
    def creg1(self):
        return self.read_uint8(_REG_ADDR_CREG1)

    @creg1.setter
    def creg1(self, val):
        self.write_uint8(_REG_ADDR_CREG1, val)

    @property
    def creg2(self):
        return self.read_uint8(_REG_ADDR_CREG2)

    @creg2.setter
    def creg2(self, val):
        self.write_uint8(_REG_ADDR_CREG2, val)

    @property
    def creg3(self):
        return self.read_uint8(_REG_ADDR_CREG3)

    @creg3.setter
    def creg3(self, val):
        self.write_uint8(_REG_ADDR_CREG3, val)

    @property
    def temp(self):
        return self.read_uint16(_REG_ADDR_TEMP)

    @property
    def temp_as_uint16(self):
        return bytes_to_uint16(*self.temp)

    @property
    def mres1(self):
        return self.read_uint16(_REG_ADDR_MRES1)

    @property
    def mres1_as_uint16(self):
        return bytes_to_uint16(*self.mres1)

    @property
    def mres2(self):
        return self.read_uint16(_REG_ADDR_MRES2)

    @property
    def mres2_as_uint16(self):
        return bytes_to_uint16(*self.mres2)

    @property
    def mres3(self):
        return self.read_uint16(_REG_ADDR_MRES3)

    @property
    def mres3_as_uint16(self):
        return bytes_to_uint16(*self.mres3)

    @property
    def device_state(self):
        return self.osr & _OSR_MASK_DOS

    @device_state.setter
    def device_state(self, val):
        if val not in ALLOWED_DEVICE_STATES:
            raise ValueError('Unknown device state')
        self.osr = (self.osr & ~_OSR_MASK_DOS) | val

    @property
    def measurement_state_configured(self):
        # OSR is readable without consuming the two-byte STATUS/NDATA.
        return (self.osr & (_OSR_MASK_PD | _OSR_MASK_DOS)) == DEVICE_STATE_MEASUREMENT

    @property
    def device_state_as_string(self):
        return DEVICE_STATE_TO_STRING.get(self.device_state, 'unknown')

    def device_state_from_string(self, text):
        if text in DEVICE_STATE_FROM_STRING:
            self.device_state = DEVICE_STATE_FROM_STRING[text]

    def software_reset(self):
        self.osr = self.osr | _OSR_MASK_SW_RES

    def start_measurement(self):
        self.osr = self.osr | _OSR_MASK_SS

    def _get_config(self, reg, mask, shift=0):
        with ConfigurationStateManager(self):
            return (self.read_uint8(reg) & mask) >> shift

    def _set_config(self, reg, mask, val, shift=0, key=None):
        with ConfigurationStateManager(self):
            old = self.read_uint8(reg)
            self.write_uint8(reg, (old & ~mask) | ((val << shift) & mask))
            if key is not None:
                self.state_copy[key] = val

    @property
    def gain(self):
        return self._get_config(_REG_ADDR_CREG1, _CREG1_MASK_GAIN, 4)

    @gain.setter
    def gain(self, val):
        if not 0 <= val <= 11:
            raise ValueError('Unknown gain')
        self._set_config(_REG_ADDR_CREG1, _CREG1_MASK_GAIN, val, 4, 'gain')

    @property
    def gain_value(self):
        return gain_to_value(self.gain)

    @property
    def gain_as_string(self):
        return '{}x'.format(self.gain_value)

    @property
    def integration_time(self):
        return self._get_config(_REG_ADDR_CREG1, _CREG1_MASK_INTEGRATION_TIME)

    @integration_time.setter
    def integration_time(self, val):
        if not 0 <= val <= 14:
            raise ValueError('Unknown integration time')
        self._set_config(_REG_ADDR_CREG1, _CREG1_MASK_INTEGRATION_TIME,
                         val, key='integration_time')

    @property
    def integration_time_value(self):
        return integration_time_to_value(self.integration_time)

    @property
    def integration_time_as_string(self):
        return '{}ms'.format(self.integration_time_value)

    @property
    def divider(self):
        return self._get_config(_REG_ADDR_CREG2, _CREG2_MASK_DIV)

    @divider.setter
    def divider(self, val):
        if not 0 <= val <= 7:
            raise ValueError('Divider out of range')
        self._set_config(_REG_ADDR_CREG2, _CREG2_MASK_DIV, val, key='divider')

    @property
    def divider_enabled(self):
        return bool(self._get_config(_REG_ADDR_CREG2, _CREG2_MASK_EN_DIV, 3))

    @divider_enabled.setter
    def divider_enabled(self, val):
        self._set_config(_REG_ADDR_CREG2, _CREG2_MASK_EN_DIV,
                         bool(val), 3, 'divider_enabled')

    @property
    def time_measurement_enabled(self):
        return bool(self._get_config(_REG_ADDR_CREG2, _CREG2_MASK_EN_TM, 6))

    @time_measurement_enabled.setter
    def time_measurement_enabled(self, val):
        self._set_config(_REG_ADDR_CREG2, _CREG2_MASK_EN_TM, bool(val), 6)

    @property
    def measurement_mode(self):
        return self._get_config(_REG_ADDR_CREG3, _CREG3_MASK_MMODE)

    @measurement_mode.setter
    def measurement_mode(self, val):
        if val not in ALLOWED_MEASUREMENT_MODES:
            raise ValueError('Unknown measurement mode')
        self._set_config(_REG_ADDR_CREG3, _CREG3_MASK_MMODE,
                         val, key='measurement_mode')

    @property
    def measurement_mode_as_string(self):
        return MEASUREMENT_MODE_TO_STRING.get(self.measurement_mode, 'unknown')

    @property
    def standby_state(self):
        return bool(self._get_config(_REG_ADDR_CREG3, _CREG3_MASK_SB, 4))

    @standby_state.setter
    def standby_state(self, val):
        self._set_config(_REG_ADDR_CREG3, _CREG3_MASK_SB, bool(val), 4)

    @property
    def power_down_enabled(self):
        return bool(self._get_config(_REG_ADDR_OSR, _OSR_MASK_PD, 6))

    @power_down_enabled.setter
    def power_down_enabled(self, val):
        self._set_config(_REG_ADDR_OSR, _OSR_MASK_PD, bool(val), 6)

    # Alias used in the supplied application's older initialization code.
    @property
    def power_down_enable(self):
        return self.power_down_enabled

    @power_down_enable.setter
    def power_down_enable(self, val):
        self.power_down_enabled = val

    @property
    def cclk(self):
        return self._get_config(_REG_ADDR_CREG3, _CREG3_MASK_CCLK)

    @cclk.setter
    def cclk(self, val):
        if not 0 <= val <= 3:
            raise ValueError('Clock out of range')
        self._set_config(_REG_ADDR_CREG3, _CREG3_MASK_CCLK, val, key='cclk')

    @property
    def cclk_value(self):
        return cclk_to_value(self.cclk)

    @property
    def cclk_as_string(self):
        return '{:.1f}kHz'.format(self.cclk_value)

    @property
    def chip_id(self):
        return self._get_config(_REG_ADDR_AGEN, _AGEN_MASK_DEVID, 4)

    @property
    def conversion_factor(self):
        # Preserve the conversion scale of the supplied driver/calibrations.
        return 1.0 / (
            gain_to_value(self.state_copy['gain'])
            * integration_time_to_value(self.state_copy['integration_time'])
            * cclk_to_value(self.state_copy['cclk'])
        )

    @property
    def divider_factor(self):
        if self.state_copy['divider_enabled']:
            return 1 << (1 + self.state_copy['divider'])
        return 1

    @property
    def measurement_sleep_dt(self):
        return 0.001 * integration_time_to_value(self.state_copy['integration_time'])

    @property
    def raw_values(self):
        self.last_status = None
        self.last_registers = None
        self.last_warnings = ()
        self.start_measurement()
        interval = self.measurement_sleep_dt
        time.sleep(interval)
        deadline = time.monotonic() + max(2.0, interval)
        while True:
            status = self.status
            self.last_status = status
            if (not (status & _STATUS_MASK_NOTREADY)
                    and (status & _STATUS_MASK_NDATA)):
                break
            if time.monotonic() >= deadline:
                reason = "TIMEOUT" if status & _STATUS_MASK_NOTREADY else "NO_NEW_DATA"
                raise AS7331MeasurementError(reason, status, None)
            time.sleep(0.005)

        # In CMD mode no second measurement starts until the next trigger.
        # Save the status above (which consumes NDATA), then read this same
        # conversion's registers without entering configuration state.
        a = self.mres1_as_uint16
        b = self.mres2_as_uint16
        c = self.mres3_as_uint16
        temp_raw = self.temp_as_uint16
        self.last_registers = (a, b, c, temp_raw)
        if status & _STATUS_MASK_ADCOF:
            raise AS7331Overflow("ADCOF", status, self.last_registers)
        if status & _STATUS_MASK_OUTCONVOF:
            raise AS7331Overflow("OUTCONVOF", status, self.last_registers)
        if a == 0xFFFF:
            raise AS7331Overflow("UVA_SAT", status, self.last_registers)
        b_sat = b == 0xFFFF
        c_sat = c == 0xFFFF
        if status & _STATUS_MASK_MRESOF and not (b_sat or c_sat):
            raise AS7331Overflow("MRESOF_UNASSIGNED", status, self.last_registers)
        if b_sat:
            self.last_warnings += ("UVB_SAT",)
        if c_sat:
            self.last_warnings += ("UVC_SAT",)
        factor = self.divider_factor
        return (a * factor, None if b_sat else b * factor,
                None if c_sat else c * factor, temp_raw)

    @property
    def measurement(self):
        common = self.conversion_factor
        a, b, c, t = self.raw_values
        return (a * _FSRA * common,
                None if b is None else b * _FSRB * common,
                None if c is None else c * _FSRC * common,
                temp_raw_to_celsius(t), a, b, c)

    @property
    def values(self):
        return self.measurement[:4]


def gain_to_value(gain):
    return 1 << (11 - gain)


def integration_time_to_value(integration_time):
    return 1 << integration_time


def cclk_to_value(cclk):
    return 1024.0 * (1 << cclk)


def temp_raw_to_celsius(val):
    return 0.05 * val - 66.9


def bytes_to_uint16(lo_byte, hi_byte):
    return (hi_byte << 8) + lo_byte
