"""Enrollment contract tests runnable without a Home Assistant installation."""

import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "oasira_b2b"


def load_config_flow():
    package = types.ModuleType("test_oasira_b2b")
    package.__path__ = [str(ROOT)]
    ha = types.ModuleType("homeassistant")
    entries = types.ModuleType("homeassistant.config_entries")

    class ConfigFlow:
        def __init_subclass__(cls, **kwargs):
            super().__init_subclass__()

    entries.ConfigFlow = ConfigFlow
    entries.ConfigEntry = type("ConfigEntry", (), {})
    entries.OptionsFlow = type("OptionsFlow", (), {})
    ha.config_entries = entries
    core = types.ModuleType("homeassistant.core")
    core.callback = lambda func: func
    data_entry = types.ModuleType("homeassistant.data_entry_flow")
    data_entry.FlowResult = dict
    helpers = types.ModuleType("homeassistant.helpers")
    client = types.ModuleType("homeassistant.helpers.aiohttp_client")
    client.async_get_clientsession = lambda hass: hass.session
    aiohttp = types.ModuleType("aiohttp")
    aiohttp.ClientError = type("ClientError", (Exception,), {})
    aiohttp.ClientTimeout = lambda **kwargs: kwargs
    care = types.ModuleType("test_oasira_b2b.care_stream")
    for name in (
        "CONF_CARE_API_KEY", "CONF_CARE_API_URL", "CONF_NO_MOVEMENT_MINUTES",
        "CONF_SUMMARY_INTERVAL_MINUTES",
    ):
        setattr(care, name, name.lower())
    care.DEFAULT_NO_MOVEMENT_MINUTES = 60
    care.DEFAULT_SUMMARY_INTERVAL_MINUTES = 30
    care.is_valid_care_api_url = lambda url: url.startswith(("https://", "http://"))
    const = types.ModuleType("test_oasira_b2b.const")
    const.DOMAIN = "oasira_b2b"
    modules = {
        "test_oasira_b2b": package,
        "test_oasira_b2b.care_stream": care,
        "test_oasira_b2b.const": const,
        "homeassistant": ha,
        "homeassistant.config_entries": entries,
        "homeassistant.core": core,
        "homeassistant.data_entry_flow": data_entry,
        "homeassistant.helpers": helpers,
        "homeassistant.helpers.aiohttp_client": client,
        "aiohttp": aiohttp,
        "voluptuous": types.ModuleType("voluptuous"),
    }
    spec = importlib.util.spec_from_file_location("test_oasira_b2b.config_flow", ROOT / "config_flow.py")
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module


flow = load_config_flow()


def load_backup():
    package = types.ModuleType("test_oasira_b2b")
    package.__path__ = [str(ROOT)]
    const = types.ModuleType("test_oasira_b2b.const")
    const.DOMAIN = "oasira_b2b"
    aiohttp = types.ModuleType("aiohttp")
    aiohttp.ClientError = type("ClientError", (Exception,), {})
    aiohttp.ClientTimeout = lambda **kwargs: kwargs
    component = types.ModuleType("homeassistant.components.backup")
    for name in ("AgentBackup", "BackupAgent", "BackupAgentError", "BackupNotFound", "OnProgressCallback"):
        setattr(component, name, type(name, (Exception if name.endswith("Error") or name == "BackupNotFound" else object,), {}))
    core = types.ModuleType("homeassistant.core")
    core.HomeAssistant = object
    core.callback = lambda func: func
    client = types.ModuleType("homeassistant.helpers.aiohttp_client")
    client.async_get_clientsession = lambda hass: hass.session
    modules = {
        "test_oasira_b2b": package, "test_oasira_b2b.const": const, "aiohttp": aiohttp,
        "homeassistant": types.ModuleType("homeassistant"),
        "homeassistant.components": types.ModuleType("homeassistant.components"),
        "homeassistant.components.backup": component, "homeassistant.core": core,
        "homeassistant.helpers": types.ModuleType("homeassistant.helpers"),
        "homeassistant.helpers.aiohttp_client": client,
    }
    spec = importlib.util.spec_from_file_location("test_oasira_b2b.backup", ROOT / "backup.py")
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module


backup = load_backup()


class Response:
    status = 201

    def __init__(self, data):
        self.data = data

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def json(self):
        return self.data.copy()


class EnrollmentTests(unittest.IsolatedAsyncioTestCase):
    async def enroll(self, data):
        session = types.SimpleNamespace(post=lambda *args, **kwargs: Response(data))
        return await flow._async_enroll(types.SimpleNamespace(session=session), "https://example.test/api", "CODE", "Hub")

    async def test_care_and_property_contracts(self):
        care = await self.enroll({"api_key": "key", "node_id": "node", "facility_id": "f1", "facility_name": "Care"})
        self.assertEqual((care["product"], care["facility_id"], care["facility_name"]), ("care", "f1", "Care"))
        for marker in (None, "property"):
            result = await self.enroll({
                "api_key": "key", "node_id": "node", "product": marker,
                "property_id": "p1", "property_name": "House", "facility_id": "p1",
            })
            self.assertEqual((result["product"], result["facility_id"], result["facility_name"]), ("property", "p1", "House"))

    async def test_invalid_or_inconsistent_contracts_are_rejected(self):
        for response in (
            {"api_key": "key", "node_id": "node", "product": "property", "facility_id": "f1"},
            {"api_key": "key", "node_id": "node", "product": "property", "property_id": "p1", "facility_id": "f1"},
            {"api_key": "key", "node_id": "node", "product": "care", "property_id": "p1", "facility_id": "p1"},
            {"api_key": "key", "node_id": "node", "product": "other", "facility_id": "f1"},
            {"api_key": "key", "facility_id": "f1"},
        ):
            with self.subTest(response=response), self.assertRaises(flow.EnrollmentError):
                await self.enroll(response)

    async def test_new_entry_records_product_and_displays_it(self):
        class FakeFlow(flow.ConfigFlow):
            def __init__(self):
                self.hass = types.SimpleNamespace(config=types.SimpleNamespace(location_name="Home"))

            def _async_current_entries(self):
                return []

            async def async_set_unique_id(self, value):
                self.unique_id = value

            def _abort_if_unique_id_configured(self):
                pass

            def async_create_entry(self, **kwargs):
                return kwargs

        for product, label in (("care", "Oasira Care"), ("property", "Oasira Property")):
            result = {
                "api_key": "key", "node_id": "node", "facility_id": "scope",
                "facility_name": "Building", "product": product,
            }
            with patch.object(flow, "_async_enroll", return_value=result):
                created = await FakeFlow().async_step_user({
                    "api_url": "https://example.test/api", "enrollment_code": "code", "node_name": "Hub",
                })
            self.assertEqual(created["title"], f"{label} - Building - Hub")
            self.assertEqual(created["data"]["product"], product)

    async def test_reauth_checks_product_and_scope(self):
        class FakeFlow(flow.ConfigFlow):
            def __init__(self, entry):
                self.entry = entry
                self.hass = types.SimpleNamespace()

            def _get_reauth_entry(self):
                return self.entry

            def async_abort(self, reason):
                return {"abort": reason}

            def async_update_reload_and_abort(self, entry, **kwargs):
                return kwargs

        entry = types.SimpleNamespace(data={
            "api_key": "old", "api_url": "https://example.test/api",
            "node_name": "Hub", "facility_id": "p1", "product": "property",
        })
        result = {"api_key": "new", "node_id": "new-node", "facility_id": "p1", "product": "care"}
        with patch.object(flow, "_async_enroll", return_value=result):
            self.assertEqual(await FakeFlow(entry).async_step_reauth_confirm({"enrollment_code": "code"}), {"abort": "wrong_facility"})
        result["product"] = "property"
        with patch.object(flow, "_async_enroll", return_value=result):
            updated = await FakeFlow(entry).async_step_reauth_confirm({"enrollment_code": "code"})
        self.assertEqual(updated["data"]["product"], "property")
        self.assertEqual(updated["data"]["api_key"], "new")
        del entry.data["product"]
        result["product"] = "care"
        with patch.object(flow, "_async_enroll", return_value=result):
            updated = await FakeFlow(entry).async_step_reauth_confirm({"enrollment_code": "code"})
        self.assertEqual(updated["data"]["product"], "care")

    async def test_backup_label_preserves_existing_agent_id(self):
        for product, label in ((None, "Oasira Care"), ("care", "Oasira Care"), ("property", "Oasira Property")):
            hass = types.SimpleNamespace(data={"oasira_b2b": {
                "config_entry": types.SimpleNamespace(data={"product": product}),
                "care_backup_credentials": ("https://example.test", "key"),
            }})
            agents = await backup.async_get_backup_agents(hass)
            self.assertEqual((agents[0].name, agents[0].unique_id), (label, "care_api"))


if __name__ == "__main__":
    unittest.main()
