"""Tests for the PetTracer sensor platform."""

from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

import pytest

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, EntityCategory
from pettracer.types import Device
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.pettracer.const import DOMAIN
from custom_components.pettracer.sensor import (
    SENSOR_DESCRIPTIONS,
    PetTracerSensor,
)


async def test_sensor_setup(hass, mock_pettracer_client_init, mock_device):
    """Test sensor entities are created."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_USERNAME: "test@example.com",
            CONF_PASSWORD: "test_password",
        },
        entry_id="test_entry",
    )
    entry.add_to_hass(hass)

    # Set the entry state to SETUP_IN_PROGRESS to allow async_config_entry_first_refresh
    entry._async_set_state(hass, ConfigEntryState.SETUP_IN_PROGRESS, None)

    mock_pettracer_client_init.get_all_devices.return_value = [mock_device]

    with patch("custom_components.pettracer.PetTracerClient") as mock_client:
        mock_client.return_value = mock_pettracer_client_init

        from custom_components.pettracer import async_setup_entry
        from custom_components.pettracer.sensor import async_setup_entry as sensor_setup

        # Setup integration
        with patch(
            "homeassistant.config_entries.ConfigEntries.async_forward_entry_setups"
        ):
            await async_setup_entry(hass, entry)

        # Setup sensor platform
        entities = []

        def mock_add_entities(new_entities, update_before_add):
            entities.extend(new_entities)

        await sensor_setup(hass, entry, mock_add_entities)

        # Should create 12 sensors per device (AtHome moved to binary_sensor)
        assert len(entities) == 12


async def test_battery_sensor(hass, mock_device):
    """Test battery level sensor."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "battery_level")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    assert sensor.unique_id == "pettracer_12345_battery_level"
    assert sensor.name == "Battery Level"
    assert sensor._attr_has_entity_name is True
    assert sensor._attr_suggested_object_id == "pettracer_12345_battery_level"
    assert sensor.device_class == SensorDeviceClass.BATTERY
    assert sensor.native_unit_of_measurement == "%"
    assert sensor.state_class == SensorStateClass.MEASUREMENT

    # Test battery conversion (4100mV should be 83%)
    battery = sensor.native_value
    assert battery == 83



async def test_battery_voltage_sensor(hass, mock_device):
    """Test battery voltage sensor."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "battery_voltage")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    assert sensor.unique_id == "pettracer_12345_battery_voltage"
    assert sensor.name == "Battery Voltage"
    assert sensor.device_class == SensorDeviceClass.VOLTAGE
    assert sensor.native_unit_of_measurement == "mV"
    assert sensor.state_class == SensorStateClass.MEASUREMENT
    assert sensor.entity_category == EntityCategory.DIAGNOSTIC
    assert sensor.native_value == 4100


async def test_latitude_sensor(hass, mock_device):
    """Test latitude sensor."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "latitude")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    assert sensor.unique_id == "pettracer_12345_latitude"
    assert sensor.name == "Latitude"
    assert sensor.state_class == SensorStateClass.MEASUREMENT
    assert sensor.native_value == 51.5074


async def test_longitude_sensor(hass, mock_device):
    """Test longitude sensor."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "longitude")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    assert sensor.unique_id == "pettracer_12345_longitude"
    assert sensor.name == "Longitude"
    assert sensor.state_class == SensorStateClass.MEASUREMENT
    assert sensor.native_value == -0.1278


async def test_gps_accuracy_sensor(hass, mock_device):
    """Test GPS accuracy sensor."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "gps_accuracy")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    assert sensor.unique_id == "pettracer_12345_gps_accuracy"
    assert sensor.name == "GPS Accuracy"
    assert sensor.device_class == SensorDeviceClass.DISTANCE
    assert sensor.native_unit_of_measurement == "m"
    assert sensor.state_class == SensorStateClass.MEASUREMENT
    assert sensor.entity_category == EntityCategory.DIAGNOSTIC
    assert sensor.native_value == 10


async def test_last_contact_sensor(hass, mock_device):
    """Test last contact sensor."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "last_contact")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    assert sensor.unique_id == "pettracer_12345_last_contact"
    assert sensor.name == "Last Contact"
    assert sensor.device_class == SensorDeviceClass.TIMESTAMP
    assert sensor.native_value == datetime(2026, 1, 11, 10, 30, 0, tzinfo=UTC)


async def test_satellites_sensor(hass, mock_device):
    """Test satellites sensor."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "satellites")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    assert sensor.unique_id == "pettracer_12345_satellites"
    assert sensor.name == "Satellites"
    assert sensor.state_class == SensorStateClass.MEASUREMENT
    assert sensor.entity_category == EntityCategory.DIAGNOSTIC
    assert sensor.native_value == 8


async def test_signal_strength_sensor(hass, mock_device):
    """Test signal strength sensor."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "signal_strength")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    assert sensor.unique_id == "pettracer_12345_signal_strength"
    assert sensor.name == "Signal Strength"
    assert sensor.device_class == SensorDeviceClass.SIGNAL_STRENGTH
    assert sensor.native_unit_of_measurement == "dBm"
    assert sensor.state_class == SensorStateClass.MEASUREMENT
    assert sensor.entity_category == EntityCategory.DIAGNOSTIC
    assert sensor.native_value == -65


async def test_position_time_sensor(hass, mock_device):
    """Test position time sensor."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "position_time")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    assert sensor.unique_id == "pettracer_12345_position_time"
    assert sensor.name == "Position Time"
    assert sensor.device_class == SensorDeviceClass.TIMESTAMP
    assert sensor.native_value == datetime(2026, 1, 11, 10, 30, 0, tzinfo=UTC)


async def test_status_sensor(hass, mock_device):
    """Test status sensor."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "status")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    assert sensor.unique_id == "pettracer_12345_status"
    assert sensor.name == "Status"
    assert sensor.entity_category == EntityCategory.DIAGNOSTIC
    assert sensor.native_value == 0


async def test_mode_sensor(hass, mock_device):
    """Test mode sensor."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "mode")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    assert sensor.unique_id == "pettracer_12345_mode"
    assert sensor.name == "Mode"
    assert sensor.native_value == "Fast"
    assert sensor.extra_state_attributes == {"mode_number": 1}


async def test_mode_sensor_all_modes(hass, mock_device):
    """Test mode sensor with all valid mode values."""
    from custom_components.pettracer.const import (
        MODE_FAST,
        MODE_FAST_PLUS,
        MODE_LIVE,
        MODE_NORMAL,
        MODE_NORMAL_PLUS,
        MODE_SLOW,
        MODE_SLOW_PLUS,
    )

    coordinator = MagicMock()

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "mode")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    # Test all mode mappings
    test_cases = [
        (MODE_LIVE, "Live"),
        (MODE_FAST_PLUS, "Fast+"),
        (MODE_FAST, "Fast"),
        (MODE_NORMAL_PLUS, "Normal+"),
        (MODE_NORMAL, "Normal"),
        (MODE_SLOW_PLUS, "Slow+"),
        (MODE_SLOW, "Slow"),
    ]

    for mode_value, mode_name in test_cases:
        mock_device.mode = mode_value
        coordinator.data = {"devices": [mock_device]}

        assert sensor.native_value == mode_name
        assert sensor.extra_state_attributes == {"mode_number": mode_value}


async def test_mode_sensor_unrecognized(hass, mock_device):
    """Test mode sensor with unrecognized mode value."""
    coordinator = MagicMock()

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "mode")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    # Set an unrecognized mode value
    mock_device.mode = 999
    coordinator.data = {"devices": [mock_device]}

    assert sensor.native_value == "Unrecognized"
    assert sensor.extra_state_attributes == {"mode_number": 999}


async def test_sensor_no_position(hass, mock_device_no_position):
    """Test sensors with no position data."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device_no_position]}

    for key in ("latitude", "longitude", "gps_accuracy", "satellites", "signal_strength", "position_time"):
        description = next(d for d in SENSOR_DESCRIPTIONS if d.key == key)
        sensor = PetTracerSensor(coordinator, mock_device_no_position, description)
        assert sensor.native_value is None


async def test_sensor_device_info(hass, mock_device):
    """Test sensor device info."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "battery_level")
    sensor = PetTracerSensor(coordinator, mock_device, description)
    device_info = sensor.device_info

    assert device_info["identifiers"] == {(DOMAIN, 12345)}
    assert device_info["name"] == "Fluffy"
    assert device_info["manufacturer"] == "PetTracer"
    assert device_info["model"] == "GPS Collar"
    assert device_info["sw_version"] == "656393"


async def test_sensor_device_info_reflects_pet_rename(hass, mock_device):
    """Renaming the pet must update device_info without changing identifiers."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "battery_level")
    sensor = PetTracerSensor(coordinator, mock_device, description)
    assert sensor.device_info["name"] == "Fluffy"

    mock_device.details.name = "Buddy"
    coordinator.data = {"devices": [mock_device]}

    assert sensor.device_info["name"] == "Buddy"
    # Stable identifiers never move, regardless of the pet's current name.
    assert sensor.unique_id == "pettracer_12345_battery_level"
    assert sensor._attr_suggested_object_id == "pettracer_12345_battery_level"
    assert sensor.device_info["identifiers"] == {(DOMAIN, 12345)}


async def test_sensor_coordinator_update(hass, mock_device):
    """Test sensor updates from coordinator."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "latitude")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    # Initial value
    assert sensor.native_value == 51.5074

    # Update device position
    mock_device.lastPos.posLat = 51.5100
    coordinator.data = {"devices": [mock_device]}

    # Value should update
    assert sensor.native_value == 51.5100


async def test_multiple_devices_sensors(hass, mock_device, mock_device_no_position):
    """Test sensors with multiple devices."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device, mock_device_no_position]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "battery_level")
    sensor1 = PetTracerSensor(coordinator, mock_device, description)
    sensor2 = PetTracerSensor(coordinator, mock_device_no_position, description)

    assert sensor1.unique_id == "pettracer_12345_battery_level"
    assert sensor2.unique_id == "pettracer_12346_battery_level"
    # Entity name is identical across pets; the pet's name lives on the device,
    # not the entity, so renaming a pet can't affect this.
    assert sensor1.name == "Battery Level"
    assert sensor2.name == "Battery Level"
    # The suggested entity_id slug is keyed on device.id, not the pet's name.
    assert sensor1._attr_suggested_object_id == "pettracer_12345_battery_level"
    assert sensor2._attr_suggested_object_id == "pettracer_12346_battery_level"


async def test_sensor_no_details(hass, device_payload):
    """Test sensor when device has no details."""
    device = Device.from_dict(
        device_payload(id=99999, details=None, bat=None, lastPos=None, sw=None)
    )

    coordinator = MagicMock()
    coordinator.data = {"devices": [device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "battery_level")
    sensor = PetTracerSensor(coordinator, device, description)

    assert sensor.unique_id == "pettracer_99999_battery_level"
    assert sensor.name == "Battery Level"
    assert sensor._attr_suggested_object_id == "pettracer_99999_battery_level"
    assert sensor.native_value is None

    device_info = sensor.device_info
    assert device_info["sw_version"] is None


async def test_position_time_unparseable(hass, device_payload):
    """Test position time is None when the library can't parse timeMeasure."""
    payload = device_payload()
    payload["lastPos"]["timeMeasure"] = "not-a-real-datetime"
    device = Device.from_dict(payload)

    coordinator = MagicMock()
    coordinator.data = {"devices": [device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "position_time")
    sensor = PetTracerSensor(coordinator, device, description)

    assert sensor.native_value is None


async def test_mode_sensor_none_mode(hass, mock_device):
    """Test mode sensor returns None when device.mode is None."""
    coordinator = MagicMock()

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "mode")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    mock_device.mode = None
    coordinator.data = {"devices": [mock_device]}

    assert sensor.native_value is None
    assert sensor.extra_state_attributes == {}


async def test_battery_percentage_edge_cases(hass, mock_device):
    """Test battery percentage calculation with edge cases."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [mock_device]}

    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "battery_level")
    sensor = PetTracerSensor(coordinator, mock_device, description)

    # Test minimum voltage (3600mV = 0%)
    mock_device.bat = 3600
    assert sensor.native_value == 0

    # Test maximum voltage (4200mV = 100%)
    mock_device.bat = 4200
    assert sensor.native_value == 100

    # Test below minimum (should cap at 0%)
    mock_device.bat = 3500
    assert sensor.native_value == 0

    # Test above maximum (should cap at 100%)
    mock_device.bat = 4300
    assert sensor.native_value == 100

    # Test mid-range (3900mV = 50%)
    mock_device.bat = 3900
    assert sensor.native_value == 50

    # Test 3800mV (should be 33%)
    mock_device.bat = 3800
    assert sensor.native_value == 33

    # Test 4000mV (should be 66%)
    mock_device.bat = 4000
    assert sensor.native_value == 66

    # Test 4100mV (should be 83%)
    mock_device.bat = 4100
    assert sensor.native_value == 83


def _charge_state_sensor(device):
    """Build a Charge State sensor whose coordinator holds just this device."""
    coordinator = MagicMock()
    coordinator.data = {"devices": [device]}
    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "charge_state")
    return PetTracerSensor(coordinator, device, description)


async def test_charge_state_sensor_metadata(hass, mock_device):
    """Test the Charge State sensor is an enum with the three documented states."""
    sensor = _charge_state_sensor(mock_device)

    assert sensor.unique_id == "pettracer_12345_charge_state"
    assert sensor.name == "Charge State"
    assert sensor._attr_suggested_object_id == "pettracer_12345_charge_state"
    assert sensor.device_class == SensorDeviceClass.ENUM
    assert sensor.options == ["charging", "charged", "off_charger"]


@pytest.mark.parametrize(
    ("chg", "flags", "expected"),
    [
        # Values seen live on 2026-11-06 across a full charge cycle.
        (1, 6, "charging"),
        (0, 2, "charged"),
        (0, 0, "off_charger"),
        # Bit 0x20 flips on and off for collars nowhere near a charger.
        (0, 32, "off_charger"),
        (0, 34, "charged"),
        # Only bit 0x02 means on charger; 0x04 tracks chg.
        (0, 4, "off_charger"),
        # chg wins: a charging collar is charging even without the bit.
        (1, 0, "charging"),
        # Not enough data to decide.
        (0, None, None),
        (None, 2, None),
        (None, None, None),
    ],
)
async def test_charge_state_values(hass, device_payload, chg, flags, expected):
    """Test charge state is derived from chg and the on-charger flags bit."""
    device = Device.from_dict(device_payload(chg=chg, flags=flags))
    sensor = _charge_state_sensor(device)

    assert sensor.native_value == expected
    assert sensor.extra_state_attributes == {"chg": chg, "flags": flags}


async def test_charge_state_device_missing(hass, mock_device):
    """Test charge state is unknown when the device drops out of coordinator data."""
    sensor = _charge_state_sensor(mock_device)
    sensor.coordinator.data = {"devices": []}

    assert sensor.native_value is None
    assert sensor.extra_state_attributes == {}


async def test_charge_state_through_real_setup(
    hass, mock_pettracer_client_init, device_payload
):
    """Test the Charge State entity is written to hass and follows coordinator updates."""
    from homeassistant.helpers import entity_registry as er

    mock_pettracer_client_init.get_all_devices.return_value = [
        Device.from_dict(device_payload(chg=1, flags=6))
    ]
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_USERNAME: "test@example.com", CONF_PASSWORD: "test_password"},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    entity_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, "pettracer_12345_charge_state"
    )
    # HA derives the entity_id from the device (pet) name, as the README documents.
    assert entity_id == "sensor.fluffy_charge_state"
    state = hass.states.get(entity_id)
    assert state.state == "charging"
    assert state.attributes["options"] == ["charging", "charged", "off_charger"]
    assert state.attributes["chg"] == 1
    assert state.attributes["flags"] == 6

    # Fast charge ends: chg drops, on-charger bit stays set.
    mock_pettracer_client_init.get_all_devices.return_value = [
        Device.from_dict(device_payload(chg=0, flags=2))
    ]
    await hass.data[DOMAIN][entry.entry_id].async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == "charged"


@pytest.mark.parametrize("key", ["battery_level", "last_contact", "charge_state"])
async def test_sensor_availability(hass, mock_device, real_coordinator, key):
    """Sensors are unavailable while polling fails or once the collar is removed."""
    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == key)
    coordinator = real_coordinator([mock_device])
    sensor = PetTracerSensor(coordinator, mock_device, description)
    assert sensor.available is True

    coordinator.last_update_success = False
    assert sensor.available is False

    coordinator.async_set_updated_data({"devices": []})
    assert sensor.available is False
