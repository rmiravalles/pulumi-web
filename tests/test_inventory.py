import unittest

from inventory import summarize_resources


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


if __name__ == "__main__":
    unittest.main()
