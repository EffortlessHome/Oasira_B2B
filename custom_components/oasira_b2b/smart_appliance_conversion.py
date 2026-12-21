"""B2B adapter for the shared smart appliance switch."""

from .const import DOMAIN, NAME
from .oasira_common.oasira_common.smart_appliance_conversion import (
    SmartApplianceConversionSwitch as SharedSmartApplianceConversionSwitch,
)


class SmartApplianceConversionSwitch(SharedSmartApplianceConversionSwitch):
    def __init__(self, name) -> None:
        super().__init__(name, domain=DOMAIN, integration_name=NAME)
