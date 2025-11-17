import voluptuous as vol
from homeassistant.const import CONF_HOST, CONF_PORT
import homeassistant.helpers.config_validation as cv
import asyncio
import socket
import logging
from homeassistant.helpers import discovery
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
class AABoardUDPProtocol(asyncio.DatagramProtocol):
    """AsyncIO protokoll a bemenetekhez érkező UDP‐csomagok feldolgozására."""

    def __init__(self, hass):
        super().__init__()
        self.hass = hass

    def datagram_received(self, data: bytes, addr):
        """Bejövő UDP üzenetek kezelése, akár többsoros formátumban is."""
        try:
            payload = data.decode("utf-8")
        except UnicodeDecodeError:
            _LOGGER.debug("Nem dekódolható UDP‐üzenet érkezett")
            return

        # Több sorú üzenet feldolgozása
        for raw_line in payload.splitlines():
            msg = raw_line.strip()
            if not msg:
                continue  # üres sor átugrása

            # 1) Digitális bemenetek: input/<idx>/…/<val>
            if msg.startswith("input/"):
                parts = msg.split("/")
                if len(parts) < 3:
                    _LOGGER.debug("Hibás formátumú input üzenet: %s", msg)
                    continue

                idx_str = parts[1]
                val_str = parts[-1]
                try:
                    idx = int(idx_str)
                    state = (val_str == "1")
                except ValueError:
                    _LOGGER.debug("Nem konvertálható bemenetérték: %s", msg)
                    continue

                _LOGGER.debug("UDP jelzés: input %d = %s", idx, state)
                entity = self.hass.data[DOMAIN]["input_entities"].get(idx)
                if entity:
                    self.hass.add_job(entity.async_set_state, state)
                continue

            # 2) OneWire hőmérők: T<idx>[: vagy \\]<value>
            if msg.startswith("T") and (":" in msg or "\\" in msg):
                # kettőspont vagy backslash szerinti split
                if ":" in msg:
                    parts = msg.split(":", 1)
                else:
                    parts = msg.split("\\", 1)

                idx_str = parts[0][1:]
                val_str = parts[1]
                try:
                    idx = int(idx_str)
                    value = float(val_str)
                except ValueError:
                    _LOGGER.debug("OneWire formátumhiba: %s", msg)
                    continue

                _LOGGER.debug("OneWire UDP: sensor %d = %s°C", idx, value)
                sensor = self.hass.data[DOMAIN]["onewire_entities"].get(idx)
                if sensor:
                    self.hass.add_job(sensor.async_set_value, value)
                continue

            # 3) Ismeretlen sorok
            _LOGGER.debug("Ismeretlen UDP üzenet: %s", msg)

CONFIG_SCHEMA = vol.Schema({
    DOMAIN: vol.Schema({
        vol.Required(CONF_HOST): cv.string,
        vol.Optional("output_port", default=9001): cv.port,
        vol.Optional("input_port", default=1201): cv.port,
        vol.Optional("name", default="AABoard"): cv.string,
        vol.Optional("onewire_count", default=0): vol.Coerce(int),

    })
}, extra=vol.ALLOW_EXTRA)

async def async_setup(hass, config):
    conf = config.get(DOMAIN)
    if conf is None:
        return True

    host = conf[CONF_HOST]
    out_port = conf["output_port"]
    in_port = conf["input_port"]
    base_name = conf["name"]
    onewire_count = conf["onewire_count"]

    hass.data[DOMAIN] = {
        "host": host,
        "out_port": out_port,
        "in_port": in_port,
        "name": base_name,
        "input_entities": {},
        "onewire_count": onewire_count,
        "onewire_entities": {},
    }
    # UDP listener létrehozása asyncio endpoint segítségével
    in_port = conf["input_port"]
    transport, protocol = await hass.loop.create_datagram_endpoint(
        lambda: AABoardUDPProtocol(hass),
        local_addr=("0.0.0.0", in_port),
    )
    _LOGGER.info("AABoard Combo UDP listener indítva porton %s", in_port)
    # Transportot elmentjük, ha később le akarjuk állítani
    hass.data[DOMAIN]["udp_transport"] = transport



    # Platformok betöltése
    await discovery.async_load_platform(hass, "switch", DOMAIN, {}, config)
    await discovery.async_load_platform(hass, "binary_sensor", DOMAIN, {}, config)
    await discovery.async_load_platform(hass, "sensor", DOMAIN, {}, config)    
    return True


    while True:
        data, _ = await loop.sock_recv(sock, 1024)
        if not data:
            continue
        msg = data.decode().strip()
        if not msg.startswith("input/"):
            continue
        try:
            _, idx, val = msg.split("/")
            idx = int(idx); state = (val == "1")
        except ValueError:
            continue
        entity = hass.data[DOMAIN]["input_entities"].get(idx)
        if entity:
            hass.add_job(entity.async_set_state(state))
