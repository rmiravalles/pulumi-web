# Programs

A Pulumi **program** is the code that describes the infrastructure you want. It uses familiar programming languages and Pulumi packages to declare resources and the relationships between them. The program is the source of truth of your desired infrastructure.

The Pulumi program can be a single file or a collection of files that together define the desired infrastructure.

## The Pulumi SDK

The Pulumi SDK provides the core functionality for defining and managing cloud resources. It includes the base classes for resources, input and output types, and utilities for handling dependencies and configuration. Language-specific Pulumi packages, such as `pulumi_azure_native` for Azure, build on top of the SDK to offer resource definitions for specific cloud providers.

## From code to infrastructure

In Python, a program can create resources by constructing provider resource classes. Pulumi evaluates the program, compares the desired resources with the selected stack's state, and proposes changes.

```python
import pulumi_azure_native as azure_native

group = azure_native.resources.ResourceGroup("my-rg")
```

The logical name `my-rg` identifies the resource in Pulumi. Its actual Azure name may differ. Resource outputs can become inputs to other resources, allowing Pulumi to track dependencies.

Use `pulumi preview` to inspect proposed changes before applying them. A preview is not a deployment; `pulumi up` performs the update after confirmation.

> Under the hood, Pulumi evaluates your program, builds a dependency graph from the resources you declared, and calls cloud providers APIs to create, update or delete resources as needed to reach the desired state.

## Anatomy of a Pulumi program

This project's Python program is in `__main__.py`. It defines the Azure infrastructure for this website and exports values that other tools can use. Let's break it down from top to bottom.

### Imports

```python
from urllib.parse import urlparse

import pulumi
import pulumi_azure_native as azure_native
import pulumi_synced_folder as synced_folder

from feedback_infrastructure import FeedbackService
```

`pulumi` provides the core SDK, including outputs and stack exports.
`pulumi_azure_native` provides Azure resource classes, while
`pulumi_synced_folder` provides a resource for synchronizing local files to cloud storage.
`FeedbackService` is a local component defined in`feedback_infrastructure.py`.
The standard Python `urlparse` function is used later to extract a hostname from the website URL.

### Resource group

```python
resource_group = azure_native.resources.ResourceGroup("resource-group")
```

This declares an Azure resource group, a container for related Azure resources.
`"resource-group"` is its Pulumi logical name; the actual Azure name is available as `resource_group.name` and may differ. Other resources use that name to specify which group they belong to.

### Storage account and static website

```python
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
```

The storage account uses the `StorageV2` kind and locally redundant `Standard_LRS` storage. It requires at least TLS 1.2 and disables anonymous public access to blobs. The static website resource enables the account's static website feature and specifies its index and 404 error documents.

`resource_group.name` and `account.name` are Pulumi outputs passed directly as inputs to other resources. Pulumi tracks these relationships to determine dependency order, even when the values are not yet known during a preview.
The static website endpoint is publicly accessible separately from anonymous blob access.

### Website files

```python
synced_folder.AzureBlobFolder(
    "synced-folder",
    path="build/site",
    resource_group_name=resource_group.name,
    storage_account_name=account.name,
    container_name=website.container_name,
)
```

This resource synchronizes the built website files in `build/site` to the static website's Azure Blob Storage container. Passing `website.container_name` connects the folder to the static website resource; the account and resource group outputs identify where to upload the files.

### Feedback component

```python
feedback_service = FeedbackService(
    "feedback",
    resource_group_name=resource_group.name,
    location=resource_group.location,
)
```

The program creates a local component for the website's feedback service, passing it the resource group's name and location. The component groups the service's Azure resources, including a Function App, storage, and monitoring.
Its implementation and exposed outputs are explained in [component resources](component-resources.html).

### Stack outputs

```python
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
```

`pulumi.export` makes values available as outputs of the selected stack.
`originURL` is the storage account's static website URL. Because that URL is a Pulumi output, `apply` transforms it once its value is available: the lambda parses the URL and returns its hostname as `originHostname`. The remaining
exports expose the feedback component's Function App name, monitoring connection string, host storage account name, and queue and table endpoints.
After an update, use `pulumi stack output` to see the stack's outputs.

See how a [project](projects.html) organizes the program and how [stacks](stacks.html) separate its deployments.

[Pulumi programs documentation](https://www.pulumi.com/docs/iac/concepts/programs/)
