from homeassistant.components.sensor import SensorEntity
from .const import DOMAIN

async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    """OneWire hőmérők entitásainak létrehozása."""
    if discovery_info is None:
        return

    data = hass.data[DOMAIN]
    count = data["onewire_count"]
    name = data["name"]
    entities = []

    for idx in range(1, count + 1):
        sensor = AABoardOneWireSensor(idx, f"{name} Temp {idx}")
        entities.append(sensor)
        # elmentjük, hogy a listener megtalálja
        data["onewire_entities"][idx] = sensor

    async_add_entities(entities)

class AABoardOneWireSensor(SensorEntity):
    """OneWire hőmérő szenzor entitás."""

    def __init__(self, idx: int, name: str):
        self._idx = idx
        self._attr_name = name
        self._attr_native_unit_of_measurement = "°C"
        self._attr_native_value = None
        self._attr_should_poll = False

    async def async_set_value(self, value: float):
        """Érték frissítése a UDP üzenet alapján."""
        self._attr_native_value = value
        self.async_write_ha_state()
