"""B2B adapter for shared event handling."""

from . import const
from .oasira_common.oasira_common.event import EventHandler as SharedEventHandler


class EventHandler(SharedEventHandler):
    def __init__(self, hass) -> None:
        super().__init__(hass, const)
