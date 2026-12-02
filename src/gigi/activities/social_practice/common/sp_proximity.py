"""VL53L1X time-of-flight IR distance sensor for waking Gigi.

The sensor sits on the same I2C bus as the PCA9685 servo board. Gigi's
README names ``/dev/i2c-3``, while its motor code tries ``GIGI_I2C_BUS``
(default 1) and then 1 and 5, so this module tries ``GIGI_I2C_BUS``, 3, 1
and 5 in that order. Check on the robot with ``sudo i2cdetect -y <bus>``: the
sensor answers at ``0x29``, the servo board at ``0x40``. The sensor only
measures distance; it never identifies or tracks a person.

Install its library once on the robot (needs internet):

    .venv/bin/pip install vl53l1x

Everything is optional: if the library, the bus or the sensor is missing,
``Proximity.available`` is False and every reading returns None, so the
activity falls back to waking on a spoken greeting or the Enter key. Nothing
here can crash the activity.

This module does not import ``gigi``.
"""

from __future__ import annotations

import os
import time
from typing import Any, Callable

DEFAULT_BUS = 3
DEFAULT_ADDRESS = 0x29
WAKE_DISTANCE_MM = 1200   # Someone within about 1.2 m.
AWAY_DISTANCE_MM = 2000   # Treated as gone beyond about 2 m.


def _open_vl53l1x(bus: int, address: int) -> Any:
    import VL53L1X  # Pimoroni "vl53l1x" package; imported lazily on purpose.

    sensor = VL53L1X.VL53L1X(i2c_bus=bus, i2c_address=address)
    sensor.open()
    sensor.start_ranging(2)  # 2 = medium range (up to about 3 m), steady readings.
    return sensor


def _candidate_buses() -> list[int]:
    buses: list[int] = []
    env = os.environ.get("GIGI_I2C_BUS", "").strip()
    if env.isdigit():
        buses.append(int(env))
    for bus in (DEFAULT_BUS, 1, 5):
        if bus not in buses:
            buses.append(bus)
    return buses


class Proximity:
    """Distance readings in millimetres, or None when unavailable."""

    def __init__(
        self,
        bus: int | None = None,
        address: int = DEFAULT_ADDRESS,
        enabled: bool = True,
        opener: Callable[[int, int], Any] | None = None,
        verbose: bool = True,
    ) -> None:
        self.sensor: Any = None
        self.reason = ""
        self.verbose = verbose
        if not enabled:
            self.reason = "disabled"
            return
        buses = [bus] if bus is not None else _candidate_buses()
        errors = []
        for candidate in buses:
            try:
                self.sensor = (opener or _open_vl53l1x)(candidate, address)
                bus = candidate
                break
            except ImportError:
                self.reason = "library 'vl53l1x' not installed"
                break
            except Exception as exc:  # No bus, no device, permissions, wiring...
                errors.append(f"bus {candidate}: {exc}")
        if self.sensor is None and not self.reason:
            self.reason = f"sensor not found at {hex(address)} ({'; '.join(errors)})"
        if self.verbose:
            if self.sensor is not None:
                print(f"[Proximity] VL53L1X ready on bus {bus} at {hex(address)}")
            else:
                print(f"[Proximity] Not used: {self.reason}")

    @property
    def available(self) -> bool:
        return self.sensor is not None

    def distance_mm(self) -> int | None:
        if self.sensor is None:
            return None
        try:
            value = int(self.sensor.get_distance())
        except Exception as exc:
            if self.verbose:
                print(f"[Proximity] Reading failed, sensor disabled ({exc})")
            self.close()
            self.reason = f"reading failed ({exc})"
            return None
        # 0 or negative means "no target / out of range" on this sensor.
        return value if value > 0 else None

    def is_close(self, mm: int = WAKE_DISTANCE_MM) -> bool:
        distance = self.distance_mm()
        return distance is not None and distance < mm

    def wait_until_farther_than(
        self, mm: int = AWAY_DISTANCE_MM, seconds: float = 20.0, timeout: float = 120.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> bool:
        """True once nobody is within ``mm`` for ``seconds`` in a row."""
        if not self.available:
            return False
        clear_since: float | None = None
        waited = 0.0
        step = 0.25
        while waited < timeout:
            distance = self.distance_mm()
            if not self.available:
                return False
            if distance is None or distance > mm:
                clear_since = waited if clear_since is None else clear_since
                if waited - clear_since >= seconds:
                    return True
            else:
                clear_since = None
            sleep(step)
            waited += step
        return False

    def close(self) -> None:
        sensor, self.sensor = self.sensor, None
        if sensor is not None:
            for method in ("stop_ranging", "close"):
                try:
                    getattr(sensor, method)()
                except Exception:
                    pass
