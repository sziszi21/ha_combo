import socket
from homeassistant.components.switch import SwitchEntity
from .const import DOMAIN

async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    if discovery_info is None:
        return
    data = hass.data[DOMAIN]
    host = data["host"]; port = data["out_port"]; name = data["name"]
    entities = []
    for i in range(1, 13):
        entities.append(AABoardRelaySwitch(host, port, i, f"{name} Relay {i}"))
    async_add_entities(entities)

class AABoardRelaySwitch(SwitchEntity):
    def __init__(self, host, port, idx, name):
        self._host = host; self._port = port
        self._idx = idx; self._attr_name = name
        self._attr_is_on = False; self._attr_should_poll = False

    async def async_turn_on(self, **kwargs):
        msg = f"relay/{self._idx}/1"
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(msg.encode(), (self._host, self._port)); sock.close()
        self._attr_is_on = True; self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        msg = f"relay/{self._idx}/0"
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(msg.encode(), (self._host, self._port)); sock.close()
        self._attr_is_on = False; self.async_write_ha_state()
