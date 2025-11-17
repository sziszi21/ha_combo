from homeassistant.components.binary_sensor import BinarySensorEntity
from .const import DOMAIN

async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    if discovery_info is None:
        return
    name = hass.data[DOMAIN]["name"]
    sensors = []
    for i in range(1, 15):
        sensor = AABoardInputSensor(i, f"{name} Input {i}")
        hass.data[DOMAIN]["input_entities"][i] = sensor
        sensors.append(sensor)
    async_add_entities(sensors)

class AABoardInputSensor(BinarySensorEntity):
    def __init__(self, idx, name):
        self._idx = idx; self._attr_name = name
        self._attr_is_on = False; self._attr_should_poll = False

    async def async_set_state(self, new_state: bool):
        self._attr_is_on = new_state
        self.async_write_ha_state()
