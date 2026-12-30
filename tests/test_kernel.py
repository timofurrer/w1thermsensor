"""
w1thermsensor
~~~~~~~~~~~~~

A Python package and CLI tool to work with w1 temperature sensors.

:copyright: (c) 2020 by Timo Furrer <tuxtimo@gmail.com>
:license: MIT, see LICENSE for more details.
"""

import importlib
import os
import time

import pytest

import w1thermsensor
from w1thermsensor import Sensor, W1ThermSensor
from w1thermsensor.errors import KernelModuleLoadError
from w1thermsensor.kernel import load_kernel_modules


def test_import_without_kernel_modules(monkeypatch, mocker, tmp_path):
    """Importing the exception must work before the driver is available."""
    monkeypatch.delenv("W1THERMSENSOR_NO_KERNEL_MODULE", raising=False)
    modprobe = mocker.patch("os.system")
    mocker.patch("time.sleep")
    monkeypatch.setattr(W1ThermSensor, "BASE_DIRECTORY", tmp_path / "missing")
    importlib.reload(w1thermsensor)
    modprobe.assert_not_called()


@pytest.mark.parametrize(
    "access",
    [
        W1ThermSensor.get_available_sensors,
        W1ThermSensor,
        lambda: W1ThermSensor(Sensor.DS18B20, "123"),
    ],
)
def test_kernel_load_error_on_sensor_access(access, monkeypatch, mocker, tmp_path):
    """Allow callers to catch driver failures during discovery and direct construction."""
    monkeypatch.delenv("W1THERMSENSOR_NO_KERNEL_MODULE", raising=False)
    monkeypatch.setattr(W1ThermSensor, "BASE_DIRECTORY", tmp_path / "missing")
    mocker.patch("os.system")
    mocker.patch("time.sleep")
    with pytest.raises(KernelModuleLoadError):
        access()


def test_disable_automatic_loading(kernel_module_dir, monkeypatch, mocker):
    """The environment setting must still suppress automatic loading."""
    monkeypatch.setenv("W1THERMSENSOR_NO_KERNEL_MODULE", "1")
    load = mocker.patch("w1thermsensor.kernel.load_kernel_modules")
    assert W1ThermSensor.get_available_sensors() == []
    load.assert_not_called()


def test_kernel_module_load_error(monkeypatch):
    """Test exception if kernel modules cannot be loaded"""
    # given
    monkeypatch.setattr(os, "system", lambda x: True)
    monkeypatch.setattr(os.path, "isdir", lambda x: False)
    monkeypatch.setattr(time, "sleep", lambda x: True)
    expected_error_msg = "Cannot load w1 therm kernel modules"

    # when & then
    with pytest.raises(KernelModuleLoadError, match=expected_error_msg):
        load_kernel_modules()
