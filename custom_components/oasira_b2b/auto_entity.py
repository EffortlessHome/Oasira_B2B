"""B2B adapter for the shared AutoEntity implementation."""

from typing import Generic

from homeassistant.helpers.entity import Entity

from .oasira_common.oasira_common.auto_entity import AutoEntity as SharedAutoEntity


class AutoEntity(SharedAutoEntity, Generic):
    pass
