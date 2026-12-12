# Component Resources

A Pulumi **component resource** groups related resources into a higher-level
abstraction. Instead of repeating the same set of declarations throughout a
program, you can give that group a name, accept the inputs it needs, and expose
the outputs its callers care about.

In the stack's resource tree, a component appears as a single node with its child resources nested beneath it. This helps visualize the logical structure of your infrastructure. You can see the structure for the feedback service used in this project if you go to the Inventory section of this website and look for the `FeedbackService` component.

In Python, a component resource is implemented as a class that inherits from `pulumi.ComponentResource`. The class constructor creates the child resources and registers any outputs that should be exposed to the component's callers.

## Why use a component?

- **Make infrastructure easier to understand.** A component gives a collection
  of lower-level resources a name that describes its purpose.
- **Reuse a pattern.** Give the component different names and inputs to create
  similar infrastructure in more than one place.
- **Keep implementation details together.** Callers can work with a component's
  inputs and outputs without needing to know every resource it creates.
- **See logical relationships in Pulumi.** Child resources are grouped beneath
  their component in the resource tree shown by `pulumi preview`, `pulumi up`,
  and Pulumi Cloud.
- **Apply consistent practices.** A component can establish defaults and
  resource settings in one place, helping its instances follow the same
  conventions.

> A component does not replace its children with a single cloud resource: Pulumi still manages each child resource individually. It is also not a separate program or stack. It organizes resources within the same Pulumi program and stack.

## Local components and component packages

“Local component” and “component package” describe how a component is shared,
not different kinds of Pulumi resources. In either case, the component groups
child resources under a `ComponentResource`.

- **Local component:** Define the component in the Pulumi program or in another
  module in the same project, then use the language's normal import mechanism.
  It needs no separate Pulumi package installation, but callers use it from the
  language it was written in. The `FeedbackService` below is a local Python
  component.
- **Language package:** You can also publish a component as a regular package
  for its language, such as a Python package on PyPI. This makes it reusable
  across projects, but by itself does not make it usable from other Pulumi
  languages.
- **Pulumi component package:** Package the component with a Pulumi schema and
  plugin so programs in other Pulumi languages can consume it. Consumers can
  use `pulumi package add`; Pulumi generates an SDK for their language. A
  Pulumi package can include multiple components and other Pulumi package
  elements, such as custom resources and functions.

These are sharing and distribution choices: a local component can remain
local, be published as a language package, or be turned into a Pulumi package
if broader or cross-language reuse is needed. See the Pulumi documentation on
[components](https://www.pulumi.com/docs/iac/concepts/components/) and
[packages](https://www.pulumi.com/docs/iac/concepts/packages/).

## The feedback service in this project

This project uses a `FeedbackService` component to keep the infrastructure for
the website's comments together. Its implementation is in
`feedback_infrastructure.py`, and the Pulumi program creates it in
`__main__.py`:

```python
feedback_service = FeedbackService(
    "feedback",
    resource_group_name=resource_group.name,
    location=resource_group.location,
)
```

The component receives the resource group and location it needs. Inside its
constructor it creates a Function App, storage accounts, queues, a table,
monitoring resources, and role assignments. Those are ordinary Azure resources,
but each is assigned the component as its parent:

```python
class FeedbackService(pulumi.ComponentResource):
    def __init__(self, name, resource_group_name, location, opts=None):
        super().__init__("pulumiweb:feedback:FeedbackService", name, {}, opts)
        child_opts = pulumi.ResourceOptions(parent=self)

        function_storage = azure_native.storage.StorageAccount(
            f"{name}-function-storage",
            resource_group_name=resource_group_name,
            account_name=self._storage_account_name(name, "function"),
            location=location,
            kind="StorageV2",
            sku={"name": "Standard_LRS"},
            minimum_tls_version="TLS1_2",
            enable_https_traffic_only=True,
            allow_blob_public_access=False,
            allow_shared_key_access=False,
            opts=child_opts,
        )

        self.function_app_name = function_app.name
        self.analytics_connection_string = pulumi.Output.unsecret(application_insights.connection_string)
        self.host_storage_account_name = function_storage.name
        self.queue_endpoint = pulumi.Output.concat(
            "https://", function_storage.name, ".queue.core.windows.net"
        )
        self.table_endpoint = feedback_storage.primary_endpoints.table
        self.register_outputs({
            "functionAppName": self.function_app_name,
            "analyticsConnectionString": self.analytics_connection_string,
            "hostStorageAccountName": self.host_storage_account_name,
            "queueEndpoint": self.queue_endpoint,
            "tableEndpoint": self.table_endpoint,
        })
```

The excerpt is abbreviated; the component registers five outputs in total:
`functionAppName`, `analyticsConnectionString`, `hostStorageAccountName`,
`queueEndpoint`, and `tableEndpoint`. The main program exports these values for use outside the
component. This keeps the interface focused while the detailed resource
configuration stays inside `FeedbackService`.

Passing `parent=self` to child resources is what makes them appear under the
component in Pulumi's resource tree. `register_outputs` tells Pulumi which
outputs belong to the component and completes its registration.

## When to create one

Components are useful when a group of resources forms a meaningful unit that
you want to reuse, configure through a clear interface, or inspect together.
For a one-off resource or a group with no shared purpose, ordinary resources
may be simpler. A Python component like `FeedbackService` can be imported and
used by other Python Pulumi programs; sharing it across Pulumi languages
requires packaging it as a multi-language component.

Learn more in the
[Pulumi Component Resources documentation](https://www.pulumi.com/docs/iac/concepts/resources/components/).
