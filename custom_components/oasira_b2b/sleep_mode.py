"""B2B adapter for the shared sleep mode switch."""

from .const import DOMAIN, NAME
from .oasira_common.oasira_common.sleep_mode import SleepModeSwitch as SharedSleepModeSwitch


class SleepModeSwitch(SharedSleepModeSwitch):
    def __init__(self) -> None:
        super().__init__(domain=DOMAIN, name=NAME)

