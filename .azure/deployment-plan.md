# Azure Deployment Plan

> **Status:** Ready for Validation

## Project overview

Build a Markdown-based Pulumi learning site and host it as a public Azure
Storage static website using the `static-website-azure-python` template.

## Requirements

- Subscription: Azure subscription 1 (`78a31efa-9c2e-4a12-9934-2d4a12a7cd3f`),
  confirmed as the Azure CLI default.
- Region: West Europe.
- Publish only Azure resource types and counts from the Pulumi stack.
- Keep the infrastructure extensible; do not provision a database or CDN now.

## Architecture

- Python Pulumi program with Azure Native and Synced Folder providers.
- One resource group, one Standard_LRS StorageV2 account, and the static
  website configuration and site objects.
- Static HTML generated from Markdown.

## Recipe

Pulumi, explicitly requested by the user. The Azure preparation workflow
does not list a Pulumi recipe; validation must not silently replace Pulumi
with another infrastructure tool.

## Provisioning limits

| Resource | Current | Planned | Limit | Evidence |
|---|---:|---:|---:|---|
| Storage accounts in West Europe | 2 | 1 | 250 | Azure quota and usage CLI |
| Resource groups in the subscription | 3 | 1 | 980 | Azure CLI count and [Azure limits](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits) |

Static website configuration and blobs are contained in the storage account.
Storage and requests incur usage-based charges; an exact estimate requires
traffic and storage assumptions. The Azure pricing query returned no rates for
the requested SKU, so no price is asserted here.

## Validation proof

| Check | Result |
|---|---|
| Python tests and site build | Passed locally |
| `pulumi preview --non-interactive` | Passed; 13 resources to create, including the stack, site resources and blobs |
| Azure Storage provider registration | Registered |
| Azure policy | One subscription-level assignment exists; compliance has not been fully verified |
| Azure validation recipe | Blocked: the available validation workflow provides AZD, Azure CLI/Bicep, and Terraform recipes, but no Pulumi recipe |

The site has not been deployed. Do not mark this plan validated until the
appropriate deployment validation is available and completed.

## Execution

- [x] Confirm subscription and regional capacity.
- [x] Complete and approve this deployment plan.
- [x] Build and test the site and Pulumi program.
- [ ] Validate the deployment and review the Pulumi preview.
- [ ] Obtain approval for Azure resource creation, deploy, and verify.
