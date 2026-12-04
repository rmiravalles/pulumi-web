"""Azure static website based on Pulumi's static-website-azure-python template."""

from urllib.parse import urlparse

import pulumi
import pulumi_azure_native as azure_native
import pulumi_synced_folder as synced_folder

from feedback_infrastructure import FeedbackService

resource_group = azure_native.resources.ResourceGroup("resource-group")

account = azure_native.storage.StorageAccount(
    "account",
    resource_group_name=resource_group.name,
    kind="StorageV2",
    sku={"name": "Standard_LRS"},
    minimum_tls_version="TLS1_2",
    allow_blob_public_access=False,
)

website = azure_native.storage.StorageAccountStaticWebsite(
    "website",
    resource_group_name=resource_group.name,
    account_name=account.name,
    index_document="index.html",
    error404_document="error.html",
)

synced_folder.AzureBlobFolder(
    "synced-folder",
    path="build/site",
    resource_group_name=resource_group.name,
    storage_account_name=account.name,
    container_name=website.container_name,
)

feedback_service = FeedbackService(
    "feedback",
    resource_group_name=resource_group.name,
    location=resource_group.location,
)

pulumi.export("originURL", account.primary_endpoints.web)
pulumi.export(
    "originHostname",
    account.primary_endpoints.web.apply(lambda endpoint: urlparse(endpoint).hostname),
)
pulumi.export("feedbackFunctionAppName", feedback_service.function_app_name)
pulumi.export("analyticsConnectionString", feedback_service.analytics_connection_string)
pulumi.export("feedbackHostStorageAccountName", feedback_service.host_storage_account_name)
pulumi.export("feedbackQueueEndpoint", feedback_service.queue_endpoint)
pulumi.export("feedbackTableEndpoint", feedback_service.table_endpoint)
