"""Full setup: the platforms load and register real entities and devices.

The other setup tests patch out platform forwarding, so they never reach
Home Assistant's entity and device registries. This one does, so registry
validation added in a new Home Assistant release fails here first.
"""

import logging

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry

from custom_components.pettracer.const import DOMAIN
from custom_components.pettracer.sensor import SENSOR_DESCRIPTIONS


async def test_full_setup_registers_entities(
    hass, mock_pettracer_client_init, mock_device, caplog
):
    """Every entity is added and the device is registered."""
    mock_pettracer_client_init.get_all_devices.return_value = [mock_device]
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_USERNAME: "test@example.com", CONF_PASSWORD: "pw"},
        unique_id="test@example.com",
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED

    # HA logs a rejected entity and carries on, so check the log as well.
    errors = [r.getMessage() for r in caplog.records if r.levelno >= logging.ERROR]
    assert errors == []

    devices = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    assert [d.sw_version for d in devices] == [str(mock_device.sw)]

    base = f"pettracer_{mock_device.id}"
    expected = {base, f"{base}_at_home", f"{base}_charging"} | {
        f"{base}_{d.key}" for d in SENSOR_DESCRIPTIONS
    }
    entities = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    assert {e.unique_id for e in entities} == expected
    for e in entities:
        if e.disabled_by is None:
            state = hass.states.get(e.entity_id)
            assert state is not None, e.entity_id
            assert state.state != "unavailable", e.entity_id
