"""Platform for binary sensor integration."""  # noqa: EXE002

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN, NAME
from .facerecognition import PersonFaceRecognitionSensor
from .oasira_common.oasira_common.binary_sensor import (  # noqa: F401
    checkforlabel,
    SecurityMotionGroup,
    WindowGroup,
    DoorGroup,
    CarbonMonoxideGroup,
    MoistureGroup,
    SmokeGroup,
    SomeoneHomeSensor,
    SmartApplianceSensor,
    InBedSensor,
)
from .oasira_common.oasira_common.ha_helpers import HASSComponent

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(minutes=5)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up entities."""
    HASSComponent.set_hass(hass)
    hass.data.setdefault(DOMAIN, {})["in_bed_add_entities"] = async_add_entities

    # Import and register common binary sensors
    async_add_entities([SomeoneHomeSensor()])
    async_add_entities([SmokeGroup()])
    async_add_entities([MoistureGroup()])
    async_add_entities([CarbonMonoxideGroup()])
    async_add_entities([DoorGroup()])
    async_add_entities([WindowGroup()])
    async_add_entities([SecurityMotionGroup()])

    # B2B-specific sensors
    async_add_entities([PersonFaceRecognitionSensor(hass)])
    async_add_entities([SmartApplianceSensor("smartappliance1")])
    async_add_entities([SmartApplianceSensor("smartappliance2")])
    async_add_entities([SmartApplianceSensor("smartappliance3")])

