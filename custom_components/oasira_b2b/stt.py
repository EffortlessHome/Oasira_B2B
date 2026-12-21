"""Speech-to-text setup for Oasira Home."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .oasira_common.oasira_common.stt import async_setup_entry as _async_setup_entry


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Oasira speech-to-text entity."""
    await _async_setup_entry(hass, config_entry, async_add_entities)
