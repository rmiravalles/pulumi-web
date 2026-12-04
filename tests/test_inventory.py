import json
import subprocess
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from inventory import summarize_resources, write_inventory


class InventoryTests(unittest.TestCase):
    def test_counts_only_current_azure_custom_resources(self):
        state = {
            "deployment": {
                "resources": [
                    {"type": "azure-native:storage:StorageAccount", "custom": True, "id": "secret-name"},
                    {"type": "azure-native:storage:StorageAccount", "custom": True, "id": "other-name"},
                    {"type": "azure-native:resources:ResourceGroup", "custom": True},
                    {"type": "azure-native:storage:StorageAccount", "custom": True, "delete": True},
                    {"type": "azure-native:example:Component", "custom": False},
                    {"type": "pulumi:providers:azure-native", "custom": True},
                    {"type": "aws:s3/bucket:Bucket", "custom": True},
                ]
            }
        }
        self.assertEqual(summarize_resources(state), [
            {"type": "azure-native:resources:ResourceGroup", "count": 1},
            {"type": "azure-native:storage:StorageAccount", "count": 2},
        ])

    def test_rejects_malformed_state_instead_of_publishing_empty_inventory(self):
        with self.assertRaises(ValueError):
            summarize_resources({"deployment": {}})

    def test_publishes_safe_summary_and_component_children(self):
        root = "urn:pulumi:dev::example::pulumi:pulumi:Stack::example-dev"
        component = "urn:pulumi:dev::example::pulumiweb:feedback:FeedbackService::private-component"
        state = {"deployment": {"resources": [
            {"urn": root, "type": "pulumi:pulumi:Stack", "custom": False},
            {
                "type": "azure-native:resources:ResourceGroup", "custom": True,
                "outputs": {"location": "westeurope", "secret": "private-value"},
                "id": "private-group",
            },
            {"urn": component, "type": "pulumiweb:feedback:FeedbackService"},
            {
                "type": "azure-native:storage:StorageAccount", "custom": True,
                "parent": component, "id": "private-account",
            },
            {
                "type": "azure-native:storage:StorageAccount", "custom": True,
                "parent": component, "id": "private-old-account", "delete": True,
            },
            {"type": "azure-native:storage:StorageAccount", "custom": True, "parent": root},
            {"type": "pulumi:providers:azure-native", "custom": True, "parent": component},
        ]}}
        responses = [
            subprocess.CompletedProcess([], 0, stdout=json.dumps(state)),
            subprocess.CompletedProcess([], 0, stdout="example-app\n"),
            subprocess.CompletedProcess([], 0, stdout="InstrumentationKey=00000000-0000-0000-0000-000000000000\n"),
        ]
        with tempfile.TemporaryDirectory() as temp, patch("inventory.subprocess.run", side_effect=responses):
            output = Path(temp) / "inventory.json"
            write_inventory(output)
            data = json.loads(output.read_text(encoding="utf-8"))

        self.assertEqual(data["summary"]["project"], "example")
        self.assertEqual(data["summary"]["stack"], "dev")
        self.assertEqual(data["summary"]["region"], "westeurope")
        self.assertEqual(data["summary"]["resourceCount"], 3)
        self.assertIsNotNone(datetime.fromisoformat(data["summary"]["generatedAt"]).tzinfo)
        self.assertEqual(data["components"], [{
            "type": "pulumiweb:feedback:FeedbackService",
            "resources": [{"type": "azure-native:storage:StorageAccount", "count": 1}],
        }])
        self.assertEqual(data["feedbackEndpoint"], "https://example-app.azurewebsites.net/api/feedback")
        self.assertEqual(data["analyticsConnectionString"], "InstrumentationKey=00000000-0000-0000-0000-000000000000")
        self.assertNotIn("private-", json.dumps(data))
        self.assertNotIn("private-value", json.dumps(data))

    def test_rejects_missing_analytics_connection_string(self):
        root = "urn:pulumi:dev::example::pulumi:pulumi:Stack::example-dev"
        state = {"deployment": {"resources": [
            {"urn": root, "type": "pulumi:pulumi:Stack"},
            {"type": "azure-native:resources:ResourceGroup", "outputs": {"location": "westeurope"}},
        ]}}
        responses = [
            subprocess.CompletedProcess([], 0, stdout=json.dumps(state)),
            subprocess.CompletedProcess([], 0, stdout="example-app\n"),
            subprocess.CompletedProcess([], 0, stdout=""),
        ]
        with tempfile.TemporaryDirectory() as temp, patch("inventory.subprocess.run", side_effect=responses):
            with self.assertRaisesRegex(ValueError, "connection string"):
                write_inventory(Path(temp) / "inventory.json")

    def test_rejects_missing_snapshot_metadata(self):
        state = {"deployment": {"resources": []}}
        with tempfile.TemporaryDirectory() as temp, patch(
            "inventory.subprocess.run",
            return_value=subprocess.CompletedProcess([], 0, stdout=json.dumps(state)),
        ):
            with self.assertRaisesRegex(ValueError, "stack|region"):
                write_inventory(Path(temp) / "inventory.json")


if __name__ == "__main__":
    unittest.main()
