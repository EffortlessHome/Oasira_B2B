"""B2B adapter for the shared humidity sensor."""

from .const import HUMIDITY_SENSOR_ENTITY_PREFIX, HUMIDITY_SENSOR_PREFIX
from .oasira_common.oasira_common.humidity import HumiditySensor as SharedHumiditySensor


class HumiditySensor(SharedHumiditySensor):
    def __init__(self, hass, auto_area) -> None:
        super().__init__(hass, auto_area)
