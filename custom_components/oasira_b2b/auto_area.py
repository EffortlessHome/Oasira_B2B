"""B2B adapter for the shared AutoArea implementation."""

from homeassistant.core import HomeAssistant

from .const import DOMAIN, NAME, RELEVANT_DOMAINS
from .oasira_common.oasira_common.auto_area import (
    AutoAreasError,
    AutoArea as SharedAutoArea,
)


class AutoArea(SharedAutoArea):
    def __init__(self, hass: HomeAssistant, areaid) -> None:
        super().__init__(
            hass,
            areaid,
            domain=DOMAIN,
            name=NAME,
            relevant_domains=RELEVANT_DOMAINS,
        )
