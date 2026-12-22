"""Regression tests for the vendored B2B setup module."""

import ast
import asyncio
import types
import unittest
from pathlib import Path


INTEGRATION = Path(__file__).resolve().parents[1] / "custom_components" / "oasira_b2b"
SHARED = INTEGRATION / "oasira_common" / "oasira_common"
SETUP_FILE = SHARED / "b2b.py"


class B2BStartupImportsTest(unittest.TestCase):
    def test_setup_relative_import_modules_exist(self):
        tree = ast.parse(SETUP_FILE.read_text())
        for node in ast.walk(tree):
            if not isinstance(node, ast.ImportFrom) or not node.level or not node.module:
                continue
            directory = SHARED
            for _ in range(node.level - 1):
                directory = directory.parent
            module_path = directory.joinpath(*node.module.split("."))
            with self.subTest(module=node.module, line=node.lineno):
                self.assertTrue(
                    module_path.with_suffix(".py").is_file()
                    or (module_path / "__init__.py").is_file(),
                    f"Missing relative import {'.' * node.level}{node.module}",
                )

    def test_integration_specific_imports_resolve_to_b2b_modules(self):
        tree = ast.parse(SETUP_FILE.read_text())
        imports = {
            (node.level, node.module)
            for node in tree.body
            if isinstance(node, ast.ImportFrom)
        }
        self.assertTrue({
            (3, "card"), (3, "care_stream"), (3, "const"),
            (1, "blueprint_deploy"), (1, "ha_helpers"), (1, "event"),
        }.issubset(imports))
        self.assertFalse(any(
            isinstance(node, ast.ClassDef) and node.name == "HASSComponent"
            for node in tree.body
        ))

    def test_vendored_constants_use_b2b_domain_and_addon(self):
        tree = ast.parse((SHARED / "const.py").read_text())
        values = {
            target.id: node.value.value
            for node in tree.body
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
            for target in node.targets
            if isinstance(target, ast.Name)
        }
        self.assertEqual(values["DOMAIN"], "oasira_b2b")
        self.assertEqual(values["OASIRA_SUPERVISOR_ADDON_SLUG"], "oasira-addon")

    def test_deploy_uses_integration_root(self):
        tree = ast.parse(SETUP_FILE.read_text())
        function = next(
            node for node in tree.body
            if isinstance(node, ast.AsyncFunctionDef)
            and node.name == "handle_deploy_latest_config"
        )
        module = ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[]))
        calls = []

        async def deploy(hass, integration_dir):
            calls.append((hass, integration_dir))

        hass = object()
        namespace = {
            "__file__": str(SETUP_FILE),
            "Path": Path,
            "ServiceCall": object,
            "HASSComponent": types.SimpleNamespace(get_hass=lambda: hass),
            "async_deploy_blueprints": deploy,
        }
        exec(compile(module, str(SETUP_FILE), "exec"), namespace)
        asyncio.run(namespace["handle_deploy_latest_config"](None))
        self.assertEqual(calls, [(hass, str(INTEGRATION))])


if __name__ == "__main__":
    unittest.main()
